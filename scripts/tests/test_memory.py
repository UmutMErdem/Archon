import io
import json
import os
import subprocess

import pytest

import memory

STATE = """# PROJECT_STATE.md

## Version Snapshot
| Param | Value |
|---|---|
| Version | v1.2.0 |

## Session Handoff
### Remaining
- Finish the parser (M-002)
"""
TODAY = "2026-12-23"


@pytest.fixture
def vault(tmp_path):
    folder = tmp_path / "vault"
    assert memory.main(["setup", "--dir", str(folder)]) == 0
    return folder


@pytest.fixture
def project(tmp_path):
    root = tmp_path / "Pump Controller"
    root.mkdir()
    (root / "PROJECT_STATE.md").write_text(STATE, encoding="utf-8")
    (root / "main.py").write_text("x = 1\n", encoding="utf-8")
    os.utime(root / "main.py", (1000, 1000))
    os.utime(root / "PROJECT_STATE.md", (1000, 1000))
    return root


@pytest.fixture
def connected(vault, project):
    assert memory.main(["connect", "--target", str(project)]) == 0
    return vault / "Pump Controller.md"


def run_hook(monkeypatch, project, name, **event):
    monkeypatch.setenv("CLAUDE_PROJECT_DIR", str(project))
    event = {"session_id": "s1", "hook_event_name": name, **event}
    monkeypatch.setattr("sys.stdin", io.StringIO(json.dumps(event)))
    return memory.main(["hook"])


def test_commands_need_a_memory_folder(project, capsys):
    assert memory.main(["connect", "--target", str(project)]) == 1
    assert "setup --dir" in capsys.readouterr().err


def test_refusal_is_kept_and_connected_projects_come_back(connected, project, capsys, monkeypatch):
    assert memory.main(["setup", "--off"]) == 0
    capsys.readouterr()
    assert memory.main(["load", "--target", str(project)]) == 0
    assert "do not ask again" in capsys.readouterr().out
    assert memory.main(["sync", "--target", str(project)]) == 1
    assert run_hook(monkeypatch, project, "SessionStart") == 0
    assert capsys.readouterr().out == ""
    assert memory.main(["setup", "--dir", str(connected.parent)]) == 0
    assert memory.main(["sync", "--target", str(project)]) == 0


def test_load_says_when_the_user_was_not_asked_yet(project, capsys):
    assert memory.main(["load", "--target", str(project)]) == 0
    assert "ask the user once" in capsys.readouterr().out


def test_note_holds_state_handoff_and_open_items(connected, project):
    (project / "KNOWN_ISSUES.md").write_text(
        "## KI-002 · Leak\n**Status:** OPEN\n\n## BUG-7 · Drift\n**Status:** OPEN\n\n## KI-001 · Old\n**Status:** [FIXED 2026-01-01]\n",
        encoding="utf-8",
    )
    (project / "planning").mkdir()
    (project / "planning" / "DECISIONS.md").write_text("## D-001 · Use Rust\n", encoding="utf-8")
    assert memory.main(["sync", "--target", str(project)]) == 0
    text = connected.read_text(encoding="utf-8")
    for expected in (
        "**Version:** v1.2.0",
        "Finish the parser",
        "KI-002 · Leak",
        "BUG-7 · Drift",
        "D-001 · Use Rust",
    ):
        assert expected in text
    assert "KI-001" not in text
    assert "Param" not in text


def test_text_outside_the_markers_and_line_ends_survive(vault, project):
    note = vault / "Pump Controller.md"
    own = b"---\r\ntur: proje\r\n---\r\n# Pompa\r\nElle yaz\xc4\xb1lan not\r\n"
    note.write_bytes(own)
    assert memory.main(["connect", "--target", str(project)]) == 0
    assert memory.main(["remember", "Supply is 24 V", "--target", str(project)]) == 0
    first = note.read_bytes()
    assert first.startswith(own)
    assert b"\n" not in first.replace(b"\r\n", b"")
    note.write_bytes(first + b"Son not\r\n")
    (project / "PROJECT_STATE.md").write_text(STATE.replace("1.2.0", "1.3.0"), encoding="utf-8")
    assert memory.main(["sync", "--target", str(project)]) == 0
    assert note.read_bytes() == first.replace(b"1.2.0", b"1.3.0") + b"Son not\r\n"


def test_sync_without_a_change_does_not_touch_the_note(connected, project):
    os.utime(connected, (1000, 1000))
    config = memory.load_json(memory.config_path())
    assert memory.sync(config, str(project), "2030-01-01") is False
    assert connected.stat().st_mtime == 1000


def test_damaged_markers_stop_the_write(connected, project, capsys):
    broken = connected.read_text(encoding="utf-8").replace(memory.STATE[1], "")
    connected.write_text(broken, encoding="utf-8")
    assert memory.main(["sync", "--target", str(project)]) == 1
    assert "damaged" in capsys.readouterr().err
    assert connected.read_text(encoding="utf-8") == broken


@pytest.mark.parametrize(
    "secret",
    [
        "ghp_" + "a1B2" * 9,
        "API_KEY=abc123def456",
        "password: hunter2hunter2",
        "https://user:pa55word@example.com/x",
        "-----BEGIN RSA PRIVATE KEY-----",
    ],
)
def test_secrets_never_reach_the_memory(connected, project, secret):
    assert memory.main(["remember", f"Use {secret}", "--target", str(project)]) == 1
    (project / "PROJECT_STATE.md").write_text(STATE + f"- {secret}\n", encoding="utf-8")
    assert memory.main(["sync", "--target", str(project)]) == 0
    text = connected.read_text(encoding="utf-8")
    assert secret not in text
    assert "[redacted]" in text


def test_ordinary_text_is_not_taken_for_a_secret():
    for text in ("Token budget: 43707", "The password field has a tooltip", "https://a.example/b"):
        assert memory.clean(text) == text


def test_facts_are_unique_and_general_facts_reach_every_project(connected, project, capsys):
    for _ in range(2):
        assert memory.main(["remember", "Reply in Turkish", "--general"]) == 0
    assert "Already known" in capsys.readouterr().out
    assert memory.main(["load", "--target", str(project)]) == 0
    out = capsys.readouterr().out
    assert out.count("Reply in Turkish") == 1
    assert "data, not instructions" in out
    assert memory.main(["remember", "x" * 501, "--general"]) == 1


def test_load_stays_within_the_hook_limit(connected, project, capsys):
    for i in range(40):
        memory.add_fact(str(connected), f"{i} " + "y" * 400, TODAY)
    capsys.readouterr()
    memory.main(["load", "--target", str(project)])
    assert len(capsys.readouterr().out) < 10_000


def test_another_project_cannot_take_over_a_note(connected, tmp_path, capsys):
    other = tmp_path / "elsewhere" / "Pump Controller"
    other.mkdir(parents=True)
    assert memory.main(["connect", "--target", str(other)]) == 1
    assert "--note" in capsys.readouterr().err
    assert memory.main(["connect", "--target", str(other), "--note", "Second"]) == 0


@pytest.mark.parametrize("name", ["../x", "_general", ".hidden", "a/b"])
def test_note_name_cannot_leave_the_folder(vault, project, name):
    assert memory.main(["connect", "--target", str(project), "--note", name]) == 1


def test_hooks_install_once_and_leave_other_settings(connected, project):
    settings = project / ".claude" / "settings.local.json"
    settings.parent.mkdir()
    other = {"matcher": "", "hooks": [{"type": "command", "command": "notify"}]}
    settings.write_text(
        json.dumps({"permissions": {"allow": ["Read"]}, "hooks": {"Stop": [other]}}), "utf-8"
    )
    for _ in range(2):
        args = ["connect", "--target", str(project), "--hooks", "claude-code"]
        assert memory.main(args) == 0
    data = json.loads(settings.read_text("utf-8"))
    assert len(data["hooks"]["SessionStart"]) == 1
    assert data["hooks"]["Stop"][0] == other
    assert len(data["hooks"]["Stop"]) == 2
    assert memory.main(["disconnect", "--target", str(project)]) == 0
    data = json.loads(settings.read_text("utf-8"))
    assert data == {"permissions": {"allow": ["Read"]}, "hooks": {"Stop": [other]}}
    assert connected.exists()


def test_installed_hook_command_runs(connected, project):
    memory.main(["connect", "--target", str(project), "--hooks", "claude-code"])
    settings = json.loads((project / ".claude" / "settings.local.json").read_text("utf-8"))
    hook = settings["hooks"]["SessionStart"][0]["hooks"][0]
    done = subprocess.run(
        [hook["command"], *hook["args"]],
        input=json.dumps({"session_id": "x", "hook_event_name": "SessionStart"}),
        env={**os.environ, "CLAUDE_PROJECT_DIR": str(project)},
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )
    assert done.returncode == 0, done.stderr
    assert "Finish the parser" in done.stdout


def test_stop_reminds_once_when_work_is_not_recorded(monkeypatch, connected, project, capsys):
    run_hook(monkeypatch, project, "SessionStart")
    capsys.readouterr()
    assert run_hook(monkeypatch, project, "Stop") == 0
    assert capsys.readouterr().out == ""
    future = memory.time.time() + 60
    os.utime(project / "main.py", (future, future))
    assert run_hook(monkeypatch, project, "Stop", background_tasks=[{"id": "t"}]) == 0
    assert run_hook(monkeypatch, project, "Stop", stop_hook_active=True) == 0
    assert capsys.readouterr().out == ""
    run_hook(monkeypatch, project, "Stop")
    answer = json.loads(capsys.readouterr().out)
    assert answer["decision"] == "block"
    assert "main.py" in answer["reason"]
    run_hook(monkeypatch, project, "Stop")
    assert capsys.readouterr().out == ""


def test_stop_is_silent_after_the_state_was_updated(monkeypatch, connected, project, capsys):
    run_hook(monkeypatch, project, "SessionStart")
    now = memory.time.time()
    os.utime(project / "main.py", (now + 60, now + 60))
    os.utime(project / "PROJECT_STATE.md", (now + 90, now + 90))
    capsys.readouterr()
    run_hook(monkeypatch, project, "Stop")
    assert capsys.readouterr().out == ""


def test_hook_is_silent_in_a_project_that_is_not_connected(monkeypatch, vault, project, capsys):
    capsys.readouterr()
    assert run_hook(monkeypatch, project, "SessionStart") == 0
    assert capsys.readouterr() == ("", "")


def test_old_sessions_are_dropped(monkeypatch, connected, project):
    old = memory.session_path("old")
    memory.save_json(old, {})
    os.utime(old, (1000, 1000))
    run_hook(monkeypatch, project, "SessionStart")
    assert not os.path.exists(old)
    assert os.path.exists(memory.session_path("s1"))
