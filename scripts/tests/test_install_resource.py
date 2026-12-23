import io
import os
import tarfile

import pytest

import install_resource as ir


def make_tarball(path, files, top="repo-abc"):
    with tarfile.open(path, "w:gz") as tar:
        for name, text in files.items():
            data = text.encode("utf-8")
            info = tarfile.TarInfo(f"{top}/{name}")
            info.size = len(data)
            tar.addfile(info, io.BytesIO(data))


def fake_fetch(files):
    def fetch(repo, ref, dest):
        make_tarball(dest, files)

    return fetch


def answers(*replies):
    it = iter(replies)
    return lambda _prompt: next(it)


SKILLS = {
    "skills/alpha/SKILL.md": "a",
    "skills/alpha/ref.md": "r",
    "skills/group/beta/SKILL.md": "b",
    "README.md": "x",
}


def test_real_registry_loads_with_install_rows():
    res = ir.load_resources()
    assert len(res) >= 40
    assert all(r["method"] in ("copy", "manual") and len(r["ref"]) == 40 for r in res.values())
    assert (
        res["R-01"]["method"] == "copy" and res["R-01"]["repo"] == "cloudflare/security-audit-skill"
    )


def test_list_filters_by_persona(capsys):
    assert ir.main(["--list", "--persona", "cybersecurity.md"]) == 0
    out = capsys.readouterr().out
    assert "R-19" in out and "R-01" in out and "R-32" not in out


def test_declined_install_changes_nothing(tmp_path, capsys):
    assert (
        ir.main(
            ["R-01", "--agent", "claude-code", "--target", str(tmp_path)],
            ask=answers("n"),
            fetch=fake_fetch(SKILLS),
        )
        == 0
    )
    assert not (tmp_path / ".claude").exists() and not (tmp_path / "AGENTS.md").exists()
    assert "Skipped." in capsys.readouterr().out


def test_no_answer_counts_as_no(tmp_path):
    def eof(_prompt):
        raise EOFError

    assert (
        ir.main(
            ["R-01", "--agent", "claude-code", "--target", str(tmp_path)],
            ask=eof,
            fetch=fake_fetch(SKILLS),
        )
        == 0
    )
    assert not (tmp_path / ".claude").exists()


def test_approved_install_copies_skills_and_records(tmp_path):
    (tmp_path / "AGENTS.md").write_text("# AGENTS.md\n\nexisting\n", encoding="utf-8")
    res = dict(ir.load_resources()["R-05"], path="skills")
    args = ir.argparse.Namespace(
        target=str(tmp_path),
        dest=None,
        agent="claude-code",
        scope="project",
        force=False,
        skill=None,
    )
    assert ir.install(res, args, answers("y"), fake_fetch(SKILLS), "2026-12-06") == "installed"
    skills = tmp_path / ".claude" / "skills"
    assert sorted(os.listdir(skills)) == ["alpha", "beta"]
    assert (skills / "alpha" / "ref.md").exists()
    agents = (tmp_path / "AGENTS.md").read_text(encoding="utf-8")
    assert "existing" in agents and ir.AGENTS_HEADING in agents
    assert "R-05 Superpowers" in agents and "2026-12-06" in agents


def test_existing_skill_needs_force(tmp_path, capsys):
    res = dict(ir.load_resources()["R-05"], path="skills")
    (tmp_path / ".claude" / "skills" / "alpha").mkdir(parents=True)
    args = ir.argparse.Namespace(
        target=str(tmp_path),
        dest=None,
        agent="claude-code",
        scope="project",
        force=False,
        skill=None,
    )
    assert ir.install(res, args, answers("y"), fake_fetch(SKILLS)) == "failed"
    assert "already installed: alpha" in capsys.readouterr().out
    args.force = True
    assert ir.install(res, args, answers("y"), fake_fetch(SKILLS)) == "installed"


def test_high_risk_needs_id_typed_back(tmp_path):
    res = dict(ir.load_resources()["R-05"], risk="high", path="skills")
    args = ir.argparse.Namespace(
        target=str(tmp_path),
        dest=None,
        agent="claude-code",
        scope="project",
        force=False,
        skill=None,
    )
    assert ir.install(res, args, answers("y", "yes"), fake_fetch(SKILLS)) == "skipped"
    assert ir.install(res, args, answers("y", "R-05"), fake_fetch(SKILLS)) == "installed"


def test_root_skill_uses_repo_name(tmp_path):
    res = dict(ir.load_resources()["R-23"])
    args = ir.argparse.Namespace(
        target=str(tmp_path),
        dest=str(tmp_path / "s"),
        agent="claude-code",
        scope="project",
        force=False,
        skill=None,
    )
    fetch = fake_fetch({"SKILL.md": "t", "assets/x.js": "y"})
    assert ir.install(res, args, answers("y"), fetch) == "installed"
    assert (tmp_path / "s" / "teardown" / "assets" / "x.js").exists()


def test_manual_resource_only_shows_readme(tmp_path, capsys):
    def never(*_):
        raise AssertionError("manual resources must not be downloaded")

    assert (
        ir.main(
            ["R-14", "--agent", "claude-code", "--target", str(tmp_path)], ask=never, fetch=never
        )
        == 0
    )
    out = capsys.readouterr().out
    assert "does not run install commands" in out and "/blob/" in out


def test_unsafe_archive_is_rejected(tmp_path):
    bad = tmp_path / "bad.tar.gz"
    make_tarball(bad, {"../escape/SKILL.md": "x"})
    with pytest.raises(ValueError, match="unsafe path"):
        ir.extract_skills(str(bad), ".", str(tmp_path / "d"), "x")
    assert not (tmp_path / "escape").exists()


def test_missing_path_and_no_skill(tmp_path):
    tar = tmp_path / "t.tar.gz"
    make_tarball(tar, {"README.md": "x"})
    with pytest.raises(ValueError, match="not found"):
        ir.extract_skills(str(tar), "skills", str(tmp_path / "d"), "x")
    with pytest.raises(ValueError, match="no SKILL.md"):
        ir.extract_skills(str(tar), ".", str(tmp_path / "d"), "x")


def test_cli_errors(tmp_path, capsys):
    with pytest.raises(SystemExit):
        ir.main(["R-01"])
    with pytest.raises(SystemExit):
        ir.main(["R-99", "--agent", "claude-code", "--target", str(tmp_path)])


def test_display_dest_inside_target_home_and_elsewhere(tmp_path, monkeypatch):
    home = tmp_path / "home"
    target = tmp_path / "proj"
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setenv("USERPROFILE", str(home))
    assert ir.display_dest(str(target / ".claude" / "skills"), str(target)) == ".claude/skills"
    assert ir.display_dest(str(home / ".claude" / "skills"), str(target)) == "~/.claude/skills"
    other = tmp_path / "shared" / "skills"
    assert ir.display_dest(str(other), str(target)) == str(other).replace(os.sep, "/")


def test_record_for_user_level_install_has_no_dotdot_path(tmp_path, monkeypatch):
    home = tmp_path / "home"
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setenv("USERPROFILE", str(home))
    (tmp_path / "proj").mkdir()
    res = dict(ir.load_resources()["R-03"])
    ir.record(
        str(tmp_path / "proj"), res, str(home / ".claude" / "skills"), ["no-ai-slop"], "2026-12-06"
    )
    agents = (tmp_path / "proj" / "AGENTS.md").read_text(encoding="utf-8")
    assert "→ `~/.claude/skills/` (no-ai-slop)" in agents and ".." not in agents


def test_skill_filter_installs_only_named(tmp_path, capsys):
    base = ["R-05", "--agent", "claude-code", "--target", str(tmp_path)]
    fetch = fake_fetch(SKILLS)
    assert ir.main([*base, "--skill", "beta"], ask=answers("y"), fetch=fetch) == 0
    assert os.listdir(tmp_path / ".claude" / "skills") == ["beta"]
    assert "(beta)" in (tmp_path / "AGENTS.md").read_text(encoding="utf-8")
    assert "Only: beta" in capsys.readouterr().out


def test_unknown_skill_installs_nothing(tmp_path, capsys):
    argv = [
        "R-05",
        "--agent",
        "claude-code",
        "--target",
        str(tmp_path),
        "--skill",
        "alpha",
        "--skill",
        "nope",
    ]
    assert ir.main(argv, ask=answers("y"), fetch=fake_fetch(SKILLS)) == 1
    assert "no such skill under 'skills': nope" in capsys.readouterr().out
    assert not (tmp_path / ".claude").exists()


def test_skill_filter_needs_one_resource(tmp_path):
    with pytest.raises(SystemExit):
        ir.main(
            [
                "R-05",
                "R-06",
                "--agent",
                "claude-code",
                "--target",
                str(tmp_path),
                "--skill",
                "alpha",
            ]
        )
