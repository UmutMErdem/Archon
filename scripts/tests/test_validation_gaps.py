"""Manifesto defects that an earlier validator accepted, and correct text that it rejected."""

import os
from unittest.mock import MagicMock, patch

import pytest
from test_create_persona import ARGS, repo  # noqa: F401
from test_validation import GOOD_PERSONA

import create_persona as cp
import sync_matrix
import validate_manifesto as vm
from archon_core import list_persona_files, load_registry, parse_frontmatter, read_text, table_rows


def links(tmp_path, text):
    (tmp_path / "real.md").write_text("# T\n\n## See [docs](real.md) now\n", encoding="utf-8")
    (tmp_path / "a(1).md").write_text("x", encoding="utf-8")
    page = tmp_path / "page.md"
    page.write_text(text, encoding="utf-8")
    return vm.check_broken_links([str(page)])


@pytest.mark.parametrize(
    "text",
    [
        '[x](nope.md "Title")',
        "[x](<no such.md>)",
        "[x][ref]\n\n[ref]: nope.md",
        "![](nope.png)",
        "[see [1]](nope.md)",
        "[![b](https://x.y/a.svg)](nope.md)",
        '<img src="nope.png">',
        "a ``` b [x](nope.md)\n\n```\ncode\n```",
        "[x](REAL.md)",
        "[x](C:/Windows/notepad.exe)",
    ],
)
def test_dead_links_in_every_form_are_found(tmp_path, text):
    assert len(links(tmp_path, text)) == 1


@pytest.mark.parametrize(
    "text",
    [
        "~~~\n[x](nope.md)\n~~~",
        "````\n```\n[x](nope.md)\n```\n````",
        "``[x](nope.md) ` ``",
        "<!-- [x](nope.md) -->",
        "[x](a(1).md)",
        '[x](real.md#see-docs-now "Title")',
        "[x](vscode://file/x)",
    ],
)
def test_correct_text_has_no_link_errors(tmp_path, text):
    assert links(tmp_path, text) == []


@pytest.mark.parametrize(
    "line", ["- → Baking: x", "- **→ Baking** x", "* **→ Baking:** x", "- **-> Baking:** x"]
)
def test_malformed_interface_bullets_are_errors(line):
    good = "## Cross-Domain Interfaces\n<!-- note -->\n- **→ DevOps:** x\n"
    assert vm.check_bullet_shape(good) == []
    assert len(vm.check_bullet_shape(good + line + "\n")) == 1


@pytest.mark.parametrize("line", ["* FOO 123", "1. FOO 123", "FOO 123"])
def test_compliance_lines_must_be_bullets(line):
    assert len(vm.check_bullet_shape(f"## Compliance & Standards\n- A (x)\n{line}\n")) == 1


def test_headings_are_verbatim_and_outside_code():
    missing = "Missing required heading: '## Hard Rules'"
    assert missing not in vm.check_template_integrity(GOOD_PERSONA + "## Hard Rules\n")
    assert missing in vm.check_template_integrity(GOOD_PERSONA + "## Hard Rules Disabled\n")
    assert missing in vm.check_template_integrity(GOOD_PERSONA + "```\n## Hard Rules\n```\n")


def test_frontmatter_keys_and_markers():
    extra = GOOD_PERSONA.replace("inherits:", 'tools: "Terraform"\ninherits:')
    assert any("'tools' is not allowed" in e for e in vm.check_template_integrity(extra))
    meta, err = parse_frontmatter('---\ndomain: "A --- B"\nrole: "x"\n---\nbody')
    assert err is None and meta == {"domain": "A --- B", "role": "x"}


def test_byte_order_mark_is_ignored(tmp_path):
    (tmp_path / "p.md").write_bytes(b"\xef\xbb\xbf---\na: b\n---\n")
    assert parse_frontmatter(read_text(tmp_path / "p.md")) == ({"a": "b"}, None)


def test_placeholders_skip_code_blocks_and_autolinks():
    text = "```\nkubectl get <pod-name>\n```\n<https://example.com/a>\n"
    assert vm.check_placeholders(text) == []
    assert vm.check_placeholders(text + "<real placeholder>") == [
        "Unfilled placeholder '<real placeholder>'"
    ]


def test_table_separators_indentation_and_escaped_pipes():
    table = "| A | B |\n| --- | :---: |\n  | 1 | x \\| y |\n| - | 2 |\n"
    assert table_rows(table) == [["A", "B"], ["1", "x \\| y"], ["-", "2"]]


def test_impossible_dates_are_rejected():
    assert vm.is_date("2026-12-23")
    assert not vm.is_date("2026-13-45") and not vm.is_date("20261223")


def test_machine_paths_are_found_in_any_text_file(tmp_path):
    page = tmp_path / "a.py"
    for bad in ('P = "d:/github/x"', "see file:///x", "cd /home/ann/x", r"C:\Users\x"):
        page.write_text(bad, encoding="utf-8")
        assert len(vm.check_machine_paths([str(page)])) == 1, bad
    page.write_text("https://x.y/home/ann std::/x `d:/…` a:b\n", encoding="utf-8")
    assert vm.check_machine_paths([str(page)]) == []


def test_pipe_in_an_interface_does_not_break_the_matrix():
    registry = load_registry()
    a, b = list_persona_files()[:2]
    levels = {a: "Sparse", b: "Sparse"}
    text = sync_matrix.render_matrix([(a, b, "x | y")], levels, registry)
    row = next(line for line in text.splitlines() if "x \\| y" in line)
    assert len(table_rows(row)[0]) == 3


def test_duplicate_registry_row(repo_copy, monkeypatch):
    path = repo_copy / "detection_signals.md"
    text = path.read_text(encoding="utf-8")
    row = next(line for line in text.splitlines() if "personas/devops.md" in line)
    path.write_text(text + row + "\n", encoding="utf-8")
    monkeypatch.setattr(vm, "SIGNALS_PATH", str(path))
    errors = vm.check_registry(load_registry(str(path)), list_persona_files())
    assert errors == ["detection_signals.md: personas/devops.md has 2 rows"]


def with_args(**changes):
    args = list(ARGS)
    for flag, value in changes.items():
        args[args.index(f"--{flag}") + 1] = value
    return args


@pytest.mark.parametrize(
    ("changes", "message"),
    [
        ({"label": "Q|R"}, "without '|'"),
        ({"label": "A\nB"}, "one line"),
        ({"label": "A, B"}, "comma"),
        ({"label": "Dev Ops"}, "already used by another persona (devops.md)"),
        ({"signals": "`a|b`"}, "without '|'"),
        ({"filename": "devops.md"}, "--label must stay 'DevOps'"),
    ],
)
def test_values_that_break_the_registry_are_refused(repo, capsys, changes, message):  # noqa: F811
    before = {p: p.read_bytes() for p in repo.rglob("*.md")}
    assert cp.main([*with_args(**changes), "--force"]) == 2
    assert message in capsys.readouterr().out
    assert before == {p: p.read_bytes() for p in repo.rglob("*.md")}


@patch("subprocess.run", return_value=MagicMock(returncode=0))
def test_force_updates_the_same_persona(_run, repo):  # noqa: F811
    assert cp.main(ARGS) == 0
    assert cp.main([*with_args(signals="`*.qasm`, `*.qpy`"), "--force"]) == 0
    row = load_registry(os.path.join(repo, "detection_signals.md"))["quantum_computing.md"]
    assert row["signals"] == "`*.qasm`, `*.qpy`" and row["label"] == "Quantum"
    assert f"({len(list_persona_files()) + 1} personas)" in (repo / "README.md").read_text(
        encoding="utf-8"
    )


def test_persona_and_profile_basics_cannot_be_dropped(monkeypatch):
    path = os.path.join(vm.PERSONAS_DIR, "devops.md")
    text = read_text(path)
    assert vm.check_frontmatter_body_consistency(text) == []
    no_role = text.replace("> You are a **", "> **")
    assert len(vm.check_frontmatter_body_consistency(no_role)) == 1
    no_title = "\n".join(line for line in text.splitlines() if not line.startswith("# "))
    assert len(vm.check_frontmatter_body_consistency(no_title)) == 1
    own = '---\ninherits:\n  base: "a.md"\n  base_reason: "r"\n  overrides: "o"\n---\n'
    assert vm.check_inherits(own, ["a.md"], "a.md")
    assert vm.check_inherits(own, ["a.md"], "b.md") == []

    profile = read_text(os.path.join(vm.PROFILES_DIR, "fab_jlcpcb.md"))
    personas, metas = list_persona_files(), {"fab_jlcpcb.md": {"type": "fab"}}
    looped = profile.replace("type:", 'extends: "fab_jlcpcb.md"\ntype:', 1)
    assert vm.check_profile(looped, personas, metas, "fab_jlcpcb.md") == [
        "extends points to the profile itself"
    ]
    head, _, rest = profile.partition("|---|---|---|---|\n")
    empty = head + "|---|---|---|---|\n" + rest[rest.index("\n\n") :]
    assert vm.check_profile(empty, personas, metas) == ["## Values: table has no rows"]
