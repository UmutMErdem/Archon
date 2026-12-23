import io
import os
import subprocess
import sys
from unittest.mock import MagicMock, patch

import pytest

import bootstrap_target as bt
import memory
from archon_core import read_text

SPEC_FILES = 12


def run(tmp_path, *extra):
    return bt.main(["--target", str(tmp_path), "--primary", "embedded_iot.md", *extra])


def test_parse_files_spec_matches_spec():
    spec, sections = bt.parse_files_spec(read_text(bt.FILES_SPEC_PATH))
    assert len(spec) == SPEC_FILES
    assert "KNOWN_ISSUES.md" in spec and "ARCHITECTURE.md" in spec
    assert len(sections) == 13
    assert sections[0] == "Main Idea & Project Recap" and sections[4] == "Build, Deploy & Run"


def test_scaffold_creates_spec_files_without_machine_links(tmp_path, capsys):
    assert run(tmp_path, "--supporting", "hardware_design.md") == 0
    created = sorted(p.name for p in tmp_path.iterdir())
    assert len(created) == SPEC_FILES
    for p in tmp_path.iterdir():
        text = p.read_text(encoding="utf-8")
        assert "file:///" not in text
        assert "[Document" not in text
    agents = (tmp_path / "AGENTS.md").read_text(encoding="utf-8")
    assert "Tier 1 (Primary)" in agents and "personas/embedded_iot.md" in agents
    assert "Tier 2 (Supporting)" in agents and "personas/hardware_design.md" in agents
    state = (tmp_path / "PROJECT_STATE.md").read_text(encoding="utf-8")
    assert bt.SCAFFOLD_STATUS in state and "Archon version" in state
    arch = (tmp_path / "ARCHITECTURE.md").read_text(encoding="utf-8")
    assert "## 5. Build, Deploy & Run" in arch and "## 13. Known Problems & TODO" in arch
    assert "KI-NNN" in (tmp_path / "KNOWN_ISSUES.md").read_text(encoding="utf-8")
    assert f"Written ({SPEC_FILES})" in capsys.readouterr().out


def test_existing_files_preserved(tmp_path, capsys):
    (tmp_path / "AGENTS.md").write_text("hand written\n", encoding="utf-8")
    assert run(tmp_path) == 0
    assert (tmp_path / "AGENTS.md").read_text(encoding="utf-8") == "hand written\n"
    assert "Skipped, already exist (1): AGENTS.md" in capsys.readouterr().out

    assert run(tmp_path, "--force") == 0
    assert "hand written" not in (tmp_path / "AGENTS.md").read_text(encoding="utf-8")


@patch("subprocess.run")
def test_graphify_setup(mock_run, tmp_path):
    mock_run.return_value = MagicMock(returncode=0)
    (tmp_path / ".gitignore").write_text("node_modules/", encoding="utf-8")
    assert run(tmp_path, "--graphify", "--install-graphify") == 0
    assert (tmp_path / "scripts" / "graphify_helper.py").exists()
    assert (tmp_path / ".gitignore").read_text(encoding="utf-8") == (
        "node_modules/\n\n# Graphify Outputs\ngraphify-out/\n"
    )
    assert (tmp_path / ".graphifyignore").exists()
    cmd = mock_run.call_args[0][0]
    assert cmd[-2:] == ["--build", "--install"]
    arch = (tmp_path / "ARCHITECTURE.md").read_text(encoding="utf-8")
    assert "graphify-out/graph.html" in arch and "graph.svg" not in arch
    assert "Graphify Knowledge Graph" in (tmp_path / "ONBOARDING.md").read_text(encoding="utf-8")


@patch("subprocess.run")
def test_graphify_failure_and_rerun_skips(mock_run, tmp_path, capsys):
    mock_run.return_value = MagicMock(returncode=1)
    assert run(tmp_path, "--graphify") == 1
    assert "--install" not in mock_run.call_args[0][0]
    assert "Failed: graphify build" in capsys.readouterr().out
    assert run(tmp_path, "--graphify") == 1
    assert "scripts/graphify_helper.py" in capsys.readouterr().out


def test_interactive_mode(tmp_path, monkeypatch):
    files = bt.list_persona_files()
    primary = files.index("devops.md") + 1
    support = files.index("cloud_architecture.md") + 1
    answers = f"{tmp_path}\n{primary}\n{support},999,x\nn\n"
    monkeypatch.setattr("sys.stdin", io.StringIO(answers))
    assert bt.main([]) == 0
    agents = (tmp_path / "AGENTS.md").read_text(encoding="utf-8")
    assert "personas/devops.md" in agents and "personas/cloud_architecture.md" in agents


def test_missing_primary_is_an_error(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr("sys.stdin", io.StringIO(f"{tmp_path}\n\n\nn\n"))
    try:
        bt.main([])
    except SystemExit as e:
        assert e.code == 2
    assert "--target and --primary are required" in capsys.readouterr().err


def test_archon_version_fallback(monkeypatch):
    def boom(*a, **k):
        raise OSError

    monkeypatch.setattr(bt.subprocess, "run", boom)
    assert bt.archon_version() == "unknown"


def test_profiles_listed_with_their_base(tmp_path):
    assert run(tmp_path, "--profile", "sourcing_tr.md", "--profile", "eda_kicad.md") == 0
    agents = (tmp_path / "AGENTS.md").read_text(encoding="utf-8")
    section = agents.split("## Active Profiles", 1)[1]
    assert section.index("sourcing_base.md") < section.index("sourcing_tr.md")
    assert "eda_kicad.md" in section and "last verified 20" in section
    assert section.count("sourcing_base.md") == 1


@patch("subprocess.run")
def test_a_helper_already_in_the_target_is_not_executed(mock_run, tmp_path):
    mock_run.return_value = MagicMock(returncode=0, stdout="x")
    (tmp_path / "scripts").mkdir()
    own = tmp_path / "scripts" / "graphify_helper.py"
    own.write_text("raise SystemExit('not ours')\n", encoding="utf-8")
    (tmp_path / ".gitignore").write_bytes("# Çıktı\n".encode("cp1254"))
    assert run(tmp_path, "--graphify") == 0
    assert str(tmp_path) not in mock_run.call_args[0][0][1]
    assert (tmp_path / ".gitignore").read_bytes().endswith(b"graphify-out/\n")


def test_help_does_not_prompt(capsys):
    with pytest.raises(SystemExit) as e:
        bt.main(["--help"])
    out = capsys.readouterr().out
    assert e.value.code == 0 and "Target project workspace path" not in out


def test_supporting_personas_are_unique_and_limited(tmp_path):
    names = ["devops.md", "devops.md", "api_design.md", "qa_testing.md"]
    assert run(tmp_path, *(a for n in names for a in ("--supporting", n))) == 0
    assert (tmp_path / "AGENTS.md").read_text(encoding="utf-8").count("personas/devops.md") == 1
    with pytest.raises(SystemExit):
        run(tmp_path, *(a for n in [*names, "robotics.md"] for a in ("--supporting", n)))


def test_file_as_target_and_unwritable_file(tmp_path, capsys):
    (tmp_path / "f").write_text("x", encoding="utf-8")
    with pytest.raises(SystemExit):
        run(tmp_path / "f")
    (tmp_path / "AGENTS.md").mkdir()
    assert run(tmp_path, "--force") == 1
    assert "Stopped:" in capsys.readouterr().out


def test_version_snapshot_names_commit_and_branch(tmp_path):
    def git(*args):
        user = ["-c", "user.name=t", "-c", "user.email=t@example.com"]
        subprocess.run(["git", *user, *args], cwd=tmp_path, check=True, capture_output=True)

    git("init", "-q", "-b", "trunk")
    git("commit", "-q", "--allow-empty", "-m", "x")
    assert run(tmp_path) == 0
    state = (tmp_path / "PROJECT_STATE.md").read_text(encoding="utf-8")
    assert "| Branch | trunk |" in state and "| Git commit | N/A |" not in state


def test_piped_input_is_utf8(tmp_path):
    lines = f"{tmp_path / 'klasör-Şı'}\n1\n\nn\n"
    script = os.path.join(bt.REPO_ROOT, "scripts", "bootstrap_target.py")
    env = {**os.environ, "PYTHONIOENCODING": "cp1254", "PYTHONUTF8": "0"}
    done = subprocess.run([sys.executable, script], input=lines.encode(), env=env, check=False)
    assert done.returncode == 0 and (tmp_path / "klasör-Şı" / "AGENTS.md").exists()


@pytest.mark.parametrize(
    ("answers", "config", "expected"),
    [
        (["C:/notes"], {}, "C:/notes"),
        (["no"], {}, "no"),
        ([""], {}, ""),
        (["y"], {"dir": "D:/vault"}, "D:/vault"),
        (["n"], {"dir": "D:/vault"}, ""),
        ([], {"off": True}, ""),
    ],
)
def test_memory_question_depends_on_the_earlier_answer(monkeypatch, answers, config, expected):
    memory.save_json(memory.config_path(), config)
    replies = iter(answers)
    monkeypatch.setattr(bt, "prompt", lambda _text: next(replies))
    assert bt.ask_memory() == expected
    assert list(replies) == []


def test_bootstrap_connects_the_memory(tmp_path):
    args = ["--target", str(tmp_path / "app"), "--primary", "embedded_iot.md"]
    assert bt.main([*args, "--memory", str(tmp_path / "vault")]) == 0
    assert (tmp_path / "vault" / "app.md").exists()
    assert bt.main([*args, "--memory", "no"]) == 0
    assert memory.load_json(memory.config_path())["off"] is True
