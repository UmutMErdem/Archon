import datetime
import os

import pytest

import expertise as ex
import validate_manifesto as vm
from archon_core import list_persona_files, read_text

PERSONA = """---
domain: "Demo"
expert_role: "You are a Senior Demo Engineer."
inherits:
  base: "$primary"
  overrides: "tests"
---
# Demo Persona

## Expert Role
> You are a **Senior Demo Engineer**.

## Hard Rules
- **NEVER** guess → critical
- **MUST** keep 5 V rails below 5.5 V → high

## Domain-Specific Discovery Questions
- Which board?

### Performance Budget
- **Latency (µs):** Measure: scope. Reference: 12 cycles.

## Common Pitfalls
- **Loose wire:** fails. Detect: pull | push. Fix: crimp. → low

## Cross-Domain Interfaces
- **→ DevOps:** images
"""
URL = "https://example.com/spec"


@pytest.fixture
def demo(tmp_path, monkeypatch):
    (tmp_path / "personas").mkdir()
    (tmp_path / "personas" / "demo.md").write_text(PERSONA, encoding="utf-8")
    monkeypatch.setattr(ex, "PERSONAS_DIR", str(tmp_path / "personas"))
    monkeypatch.setattr(ex, "EXPERTISE_DIR", str(tmp_path / "expertise"))
    monkeypatch.setattr(ex, "list_persona_files", lambda: ["demo.md"])
    return tmp_path


def key_of(text):
    return next(k for k, (_, b) in ex.persona_claims(PERSONA).items() if text in b)


def records(tmp_path):
    return (tmp_path / "expertise" / "demo.md").read_text(encoding="utf-8")


def lesson(*extra):
    return ex.main(
        ["lesson", "demo", "--topic", "Wire", "--lesson", "a | b", "--check", "look", *extra]
    )


def test_tier2_keeps_every_rule_reachable(demo, capsys):
    assert ex.main(["load", "demo"]) == 0
    out = capsys.readouterr().out
    for part in ("**NEVER** guess", "5.5 V", "→ DevOps", "Latency", "Loose wire", "$primary"):
        assert part in out
    assert "Which board?" not in out and "crimp" not in out
    assert ex.main(["load", "demo", "--topic", "wire"]) == 0
    assert "crimp" in capsys.readouterr().out
    assert ex.main(["load", "demo", "--topic", "nothing"]) == 1
    assert ex.main(["load", "demo", "--tier", "1"]) == 0
    full = capsys.readouterr().out
    assert all(line in full for line in PERSONA.split("---\n", 2)[2].splitlines())


def test_every_real_persona_bullet_is_in_tier2_or_a_topic():
    for persona in list_persona_files():
        content = read_text(os.path.join(ex.PERSONAS_DIR, persona))
        index, _ = ex.format_persona(persona)
        for heading in ex.INDEX_HEADINGS:
            for bullet in ex.section_bullets(content, heading):
                assert ex.title_of(bullet) in index, (persona, bullet)
        assert len(index) < 9000, persona


def test_next_puts_facts_with_numbers_first_and_skips_checked(demo, capsys):
    assert ex.main(["next", "demo", "--limit", "2"]) == 0
    assert [line[:8] for line in capsys.readouterr().out.splitlines()] == [
        key_of("5.5 V"),
        key_of("Latency"),
    ]
    assert ex.main(["check", "demo", key_of("5.5 V"), "confirmed", "--source", URL]) == 0
    capsys.readouterr()
    ex.main(["next", "demo", "--limit", "1"])
    assert key_of("Latency") in capsys.readouterr().out
    claims = ex.load_records("demo.md")[1]
    later = datetime.date.today() + datetime.timedelta(days=ex.RECHECK_DAYS + 1)
    assert key_of("5.5 V") in dict(ex.next_claims(PERSONA, claims, later))


def test_wrong_rule_is_replaced_wherever_it_is_shown(demo, capsys):
    key = key_of("Latency")
    assert ex.main(["check", "demo", key, "wrong", "--source", URL]) == 2
    assert ex.main(["check", "demo", key, "wrong", "--source", "a forum", "--note", "x"]) == 2
    assert ex.main(["check", "demo", "00000000", "confirmed", "--source", URL]) == 2
    assert not (demo / "expertise").exists()
    assert ex.main(["check", "demo", key, "wrong", "--source", URL, "--note", "29 cycles"]) == 0
    for argv in (["--tier", "1"], ["--topic", "latency"]):
        capsys.readouterr()
        ex.main(["load", "demo", *argv])
        assert f"WRONG, use instead:** 29 cycles ({URL})" in capsys.readouterr().out
    ex.main(["status", "demo"])
    assert "correct in the persona" in capsys.readouterr().out
    assert ex.main(["check", "demo", key, "unsourced", "--note", "Arm site"]) == 0
    assert records(demo).count(key) == 1
    assert (demo / "personas" / "demo.md").read_text(encoding="utf-8") == PERSONA


def test_lesson_needs_a_primary_source_or_two_projects(demo, capsys):
    for name in ("p1", "p2"):
        (demo / name).mkdir()
    assert lesson("--source", "bench test", "--target", str(demo / "p1")) == 0
    again = ["lesson", "demo", "--id", "L-01", "--target"]
    assert ex.main([*again, str(demo / "p1")]) == 0
    assert ex.load_records("demo.md")[0][0]["status"] == "candidate"
    capsys.readouterr()
    ex.main(["load", "demo"])
    assert "L-01 [hypothesis, test before use]" in capsys.readouterr().out
    assert ex.main([*again, str(demo / "p2")]) == 0
    assert ex.load_records("demo.md")[0][0]["status"] == "verified"
    assert lesson("--source", URL) == 0
    first, second = ex.load_records("demo.md")[0]
    assert second["status"] == "verified" and first["lesson"] == "a | b"
    assert "p1" not in records(demo) and "p2" not in records(demo)
    assert ex.check_records("demo.md", records(demo), PERSONA) == []


def test_rejected_lessons_are_kept_but_not_loaded(demo, capsys):
    lesson("--source", URL)
    assert ex.main(["lesson", "demo", "--id", "L-01", "--reject", "disproved by test"]) == 0
    capsys.readouterr()
    ex.main(["load", "demo"])
    assert "L-01" not in capsys.readouterr().out and "disproved" in records(demo)
    lesson("--source", URL)
    assert ex.load_records("demo.md")[0][1]["id"] == "L-02"


def test_bad_input_writes_nothing(demo):
    assert ex.main(["lesson", "demo", "--topic", "x"]) == 2
    assert ex.main(["lesson", "demo", "--id", "L-09"]) == 2
    assert lesson("--source", "a\n| L-99 | verified |") == 2
    assert lesson("--source", "t", "--target", str(demo / "missing")) == 2
    assert ex.main(["status", "gone"]) == 2
    assert not (demo / "expertise").exists()


def test_reworded_rule_must_be_pruned(demo, capsys):
    ex.main(["check", "demo", key_of("5.5 V"), "confirmed", "--source", URL])
    lesson("--source", URL)
    changed = PERSONA.replace("5.5 V", "5.6 V")
    errors = ex.check_records("demo.md", records(demo), changed)
    assert len(errors) == 1 and "prune demo.md" in errors[0]
    (demo / "personas" / "demo.md").write_text(changed, encoding="utf-8")
    assert ex.main(["prune", "demo", "--promoted", "L-01"]) == 0
    assert ex.check_records("demo.md", records(demo), changed) == []
    assert ex.load_records("demo.md") == ([], [])


@pytest.mark.parametrize(
    ("old", "new", "message"),
    [
        (URL, "forum", "verified needs an https source"),
        ("| verified |", "| sure |", "status is not one of"),
        ("| look |", "|  |", "are required"),
        ("| L-01 |", "| X |", "unique L-NN"),
        ("| ID |", "| No |", "table header"),
    ],
)
def test_validator_finds_hand_edits(demo, old, new, message):
    lesson("--source", URL)
    text = records(demo).replace(old, new)
    assert any(message in e for e in ex.check_records("demo.md", text, PERSONA))


def test_active_lessons_are_limited(demo, monkeypatch):
    monkeypatch.setattr(ex, "MAX_LESSONS", 1)
    assert lesson("--source", URL) == 0
    assert lesson("--source", URL) == 2


def test_validator_reports_a_file_without_persona(tmp_path, monkeypatch):
    (tmp_path / "ghost.md").write_text("x", encoding="utf-8")
    monkeypatch.setattr(vm, "EXPERTISE_DIR", str(tmp_path))
    assert vm.check_expertise({}) == ["expertise/ghost.md: no persona with this name"]
