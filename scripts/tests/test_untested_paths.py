"""Behaviour that mutation testing showed no other test protects."""

import io
import os
import shutil
import subprocess

import pytest
from test_detect_domain import make
from test_find_resource import SHA, fake_api, item, skill
from test_install_resource import answers, fake_fetch, make_tarball

import archon_core
import create_persona as cp
import detect_domain as dd
import find_resource as fr
import install_resource as ir
import skill_scan
import validate_manifesto as vm

needs_git = pytest.mark.skipif(shutil.which("git") is None, reason="git not installed")


def git(root, *args):
    user = ["-c", "user.name=t", "-c", "user.email=t@example.com", "-c", "core.autocrlf=false"]
    subprocess.run(["git", *user, *args], cwd=root, check=True, capture_output=True)


def strong(**counts):
    return {f"{k}.md": {"strong": n, "weak": 0, "hits": []} for k, n in counts.items()}


def test_tier1_has_most_files_and_ties_use_interfaces(tmp_path):
    registry = {f"{n}.md": {"label": n.upper(), "domain": n} for n in "abcd"}
    for name, target in (("a", "D"), ("b", "A"), ("c", "A"), ("d", "A")):
        text = f"## Cross-Domain Interfaces\n- **→ {target}:** x\n"
        (tmp_path / f"{name}.md").write_text(text, encoding="utf-8")
    tier1, tier2, _ = dd.assign_tiers(strong(b=1, c=2, d=1, a=5), registry, str(tmp_path))
    assert tier1 == "a.md" and tier2 == ["c.md", "d.md", "b.md"]


def test_path_patterns_match_at_any_depth(tmp_path):
    make(tmp_path, "x/.github/workflows/security-scan.yml", "dags/a.py", "y/dags/b.py")
    files, dirs = archon_core.workspace_paths(str(tmp_path))
    index = dd.name_index(files)
    assert dd.match_count(".github/workflows/*security*", files, dirs, index) == 1
    assert dd.match_count("dags/", files, dirs, index) == 2
    assert (
        dd.match_count("*.config.*", ["a/x.config.js"], [], dd.name_index(["a/x.config.js"])) == 1
    )


@needs_git
def test_git_listing_without_deleted_skipped_and_submodule_paths(tmp_path):
    repo = tmp_path / "repo"
    make(repo, "keep.ino", "gone.ino", "build/x.ino", "sub/s.ino", "ign/platformio.ini")
    git(repo / "sub", "init", "-q")
    git(repo / "sub", "add", ".")
    git(repo / "sub", "commit", "-qm", "x")
    (repo / ".gitignore").write_text("ign/\n", encoding="utf-8")
    (repo / ".gitmodules").write_text("", encoding="utf-8")
    git(repo, "init", "-q")
    git(repo, "add", "-f", "keep.ino", "gone.ino", "build", ".gitignore", ".gitmodules", "sub")
    (repo / "gone.ino").unlink()
    make(repo, "new.ino")
    files, _ = archon_core.workspace_paths(str(repo))
    assert sorted(files) == [".gitignore", ".gitmodules", "keep.ino", "new.ino"]
    assert archon_core.workspace_paths(str(repo / "ign"))[0] == ["platformio.ini"]


class Response(io.BytesIO):
    def __init__(self, size):
        super().__init__(b"x" * size)


def test_download_writes_everything_and_stops_at_the_limit(tmp_path, monkeypatch):
    seen = []
    monkeypatch.setattr(
        ir.urllib.request, "urlopen", lambda req, timeout: seen.append(req) or Response(200_000)
    )
    ir.download("o/r", SHA, tmp_path / "f")
    assert (tmp_path / "f").stat().st_size == 200_000
    assert seen[0].full_url == f"https://codeload.github.com/o/r/tar.gz/{SHA}"
    monkeypatch.setattr(ir, "MAX_DOWNLOAD", 100_000)
    with pytest.raises(ValueError, match="200 MB"):
        ir.download("o/r", SHA, tmp_path / "g")


@pytest.mark.parametrize("top", ["C:", "/abs", "\\abs"])
def test_absolute_archive_paths_are_refused(tmp_path, top):
    make_tarball(tmp_path / "t.tgz", {"SKILL.md": "x"}, top=top)
    with pytest.raises(ValueError, match="unsafe path"):
        ir.unpack(str(tmp_path / "t.tgz"), str(tmp_path / "d"))


def test_the_prompt_shows_everything_the_scan_found():
    scan = {
        "description": "d",
        "code": [f"{n}.py" for n in range(8)],
        "hosts": ["h.example"],
        "secrets": ["A_TOKEN"],
        "hooks": True,
        "warnings": ["w"],
        "risk": "high",
    }
    text = skill_scan.format_scan("n", scan)
    for part in ("high risk", "0.py", "(+2 more)", "h.example", "A_TOKEN", "hooks", "w"):
        assert part in text


def test_second_batch_only_when_the_first_was_short():
    items = [item(f"o/r{n}", "KiCad review", 100 - n) for n in range(4)]
    base, looked = fake_api(items, {"o/r0": ["README.md"]}), []

    def fetch(path, params=None):
        looked.append(path)
        return base(path, params)

    found, _ = fr.search_github(["kicad review"], set(), 2, fetch)
    assert [c["full_name"] for c in found] == ["o/r1", "o/r2"]
    looked.clear()

    def limited(path, params=None):
        looked.append(path)
        if "/repos/" in path:
            raise OSError("limit")
        return base(path, params)

    assert fr.search_github(["kicad review"], set(), 2, limited)[1] == ["limit"]
    assert not any("r2" in p or "r3" in p for p in looked)


def test_resource_rows_show_what_the_offer_needs(capsys):
    assert fr.main(["kicad review", "--offline"]) == 0
    out = capsys.readouterr().out
    assert "https://github.com/aklofas/kicad-happy, license MIT, for hardware_design.md" in out


@pytest.mark.parametrize("header", ["| A | Source |", "| A | Checked |"])
def test_values_table_needs_both_columns(header):
    text = f"---\nprofile: x\n---\n## Values\n{header}\n|---|---|\n| 1 | 2 |\n"
    assert "## Values: table needs Source and Checked columns" in vm.check_profile(text, [], {})


def test_empty_interface_label_is_an_error():
    registry = archon_core.load_registry()
    registry["devops.md"] = dict(registry["devops.md"], label="—")
    errors = vm.check_registry(registry, archon_core.list_persona_files())
    assert "detection_signals.md: personas/devops.md has an empty Interface Label" in errors


def test_missing_anchor_fails_the_registration(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(cp, "REPO_ROOT", str(tmp_path))
    (tmp_path / "README.md").write_text("no list", encoding="utf-8")
    assert cp.apply(str(tmp_path / "README.md"), cp.register_readme, "x.md") is False
    assert "add it manually" in capsys.readouterr().out


def test_user_scope_is_never_used_by_default(tmp_path):
    fetch = fake_fetch({"skills/a/SKILL.md": skill("x")})
    argv = ["R-05", "--agent", "claude-code", "--target", str(tmp_path)]
    assert ir.main(argv, ask=answers("y"), fetch=fetch) == 0
    assert (tmp_path / ".claude" / "skills" / "a").is_dir()
    assert not os.path.exists(os.path.expanduser("~/.claude"))
