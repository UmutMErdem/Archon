import io
import json
import os
import subprocess
import sys

import pytest

import autostart
import memory
from archon_core import REPO_ROOT


@pytest.fixture
def project(tmp_path, monkeypatch):
    monkeypatch.delenv("CLAUDE_CONFIG_DIR", raising=False)
    monkeypatch.delenv("CLAUDE_PROJECT_DIR", raising=False)
    root = tmp_path / "blinky"
    root.mkdir()
    (root / "platformio.ini").write_text("[env:esp32]\n", encoding="utf-8")
    return root


def start(monkeypatch, capsys, target, source="startup"):
    event = {"hook_event_name": "SessionStart", "cwd": str(target), "source": source}
    monkeypatch.setattr(sys, "stdin", io.StringIO(json.dumps(event)))
    assert autostart.main(["hook"]) == 0
    return capsys.readouterr().out


def test_briefing_names_the_persona_and_working_commands(monkeypatch, capsys, project):
    out = start(monkeypatch, capsys, project)
    assert "embedded_iot.md --tier 1" in out
    assert "without Archon documents" in out
    assert len(out) < 2500
    assert os.listdir(project) == ["platformio.ini"]
    assert REPO_ROOT.replace(os.sep, "/") in out


def test_documented_project_without_signals(monkeypatch, capsys, tmp_path):
    (tmp_path / "planning").mkdir()
    for name in ("AGENTS.md", "PROJECT_STATE.md"):
        (tmp_path / "planning" / name).write_text("# x\n", encoding="utf-8")
    out = start(monkeypatch, capsys, tmp_path)
    assert "read its AGENTS.md and PROJECT_STATE.md first" in out
    assert "no strong signal" in out


def test_tie_is_left_to_the_user(monkeypatch, project):
    monkeypatch.setattr(autostart, "assign_tiers", lambda *_: (None, ["a.md", "b.md"], []))
    assert "tie between a.md, b.md" in autostart.briefing(str(project))


def test_supporting_personas_are_listed(monkeypatch, project):
    monkeypatch.setattr(autostart, "assign_tiers", lambda *_: ("a.md", ["b.md"], []))
    assert "(--tier 2): b.md" in autostart.briefing(str(project))


def test_silent_where_there_is_no_single_project(monkeypatch, capsys, tmp_path):
    (tmp_path / "one" / ".git").mkdir(parents=True)
    home = os.path.expanduser("~")
    for folder in (tmp_path, home, os.path.dirname(home), os.path.abspath(os.sep), REPO_ROOT):
        assert start(monkeypatch, capsys, folder) == ""
    assert start(monkeypatch, capsys, tmp_path / "one") != ""


def test_resumed_session_is_not_briefed_again(monkeypatch, capsys, project):
    assert start(monkeypatch, capsys, project, "resume") == ""
    assert start(monkeypatch, capsys, project, "compact") != ""


def test_memory_line_follows_the_users_choice(project, tmp_path, capsys):
    assert "has no folder yet" in autostart.briefing(str(project))
    memory.main(["setup", "--dir", str(tmp_path / "vault")])
    assert "is not connected" in autostart.briefing(str(project))
    memory.main(["connect", "--target", str(project)])
    assert "Memory: connected" in autostart.briefing(str(project))
    memory.main(["setup", "--off"])
    assert "Memory" not in autostart.briefing(str(project))
    capsys.readouterr()


def test_install_twice_and_remove_keep_other_settings(project):
    path = autostart.settings_path()
    os.makedirs(os.path.dirname(path))
    guard = {"matcher": "Bash", "hooks": [{"type": "command", "command": "guard.exe hook"}]}
    notify = {"hooks": [{"type": "command", "command": "notify"}]}
    before = {"model": "opus", "hooks": {"PreToolUse": [guard], "Stop": [notify]}}
    with open(path, "w", encoding="utf-8") as f:
        json.dump(before, f)
    assert autostart.main(["install"]) == autostart.main(["install"]) == 0
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    assert data["model"] == "opus"
    assert data["hooks"]["PreToolUse"] == [guard]
    assert data["hooks"]["Stop"][0] == notify
    assert [len(g["hooks"]) for g in data["hooks"]["SessionStart"]] == [2]
    assert autostart.main(["remove"]) == 0
    with open(path, encoding="utf-8") as f:
        assert json.load(f) == before


def test_installed_commands_run(project):
    autostart.main(["install"])
    with open(autostart.settings_path(), encoding="utf-8") as f:
        hooks = json.load(f)["hooks"]["SessionStart"][0]["hooks"]
    event = json.dumps({"hook_event_name": "SessionStart", "cwd": str(project), "session_id": "s"})
    runs = [
        subprocess.run(
            [h["command"], *h["args"]], input=event, capture_output=True, text=True, check=False
        )
        for h in hooks
    ]
    assert [r.returncode for r in runs] == [0, 0]
    assert "Archon is active" in runs[0].stdout


def test_damaged_settings_are_left_alone(project, capsys):
    path = autostart.settings_path()
    os.makedirs(os.path.dirname(path))
    with open(path, "w", encoding="utf-8") as f:
        f.write("{ broken")
    assert autostart.main(["install"]) == 1
    with open(path, encoding="utf-8") as f:
        assert f.read() == "{ broken"
    assert "Cannot read" in capsys.readouterr().err


def test_show_and_bad_input(monkeypatch, project, capsys):
    assert autostart.main(["show", "--target", str(project)]) == 0
    assert "Archon is active" in capsys.readouterr().out
    assert autostart.main(["show", "--target", REPO_ROOT]) == 0
    assert "nothing to load" in capsys.readouterr().out
    assert autostart.main(["show", "--target", str(project / "missing")]) == 1
    monkeypatch.setattr(sys, "stdin", io.StringIO("no json"))
    assert autostart.main(["hook"]) == 1
