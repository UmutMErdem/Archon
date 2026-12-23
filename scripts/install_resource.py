"""Install agent skills into any agent's skill folder, one resource at a time, after the user agrees.

Only resources with method `copy` are installed: the repository is downloaded at its
pinned commit and every skill folder (a folder with SKILL.md) under the listed path is
copied into the target. Nothing from the resource is executed. `--repo` does the same for a
repository found with find_resource.py, after a static scan. Resources with method
`manual` are shown with their README at the pinned commit; the user installs them.
"""

import argparse
import datetime
import http.client
import os
import posixpath
import re
import shutil
import stat
import sys
import tarfile
import tempfile
import urllib.request
import zlib

from archon_core import (
    AGENT_SKILL_DIRS,
    RESOURCES_PATH,
    extract_section,
    is_link,
    read_text,
    setup_utf8,
    split_list,
    table_rows,
    write_text,
)
from skill_scan import format_scan, highest_risk, plain, read_loose, scan_skill

TARBALL_URL = "https://codeload.github.com/{repo}/tar.gz/{ref}"
README_URL = "https://github.com/{repo}/blob/{ref}/README.md"
REPO_RE = re.compile(r"\(https://github\.com/([^/)\s]+/[^/)\s]+)\)")
REPO_NAME_RE = re.compile(r"^[A-Za-z0-9-]+/[A-Za-z0-9._-]+$")
SHA_RE = re.compile(r"^[0-9a-f]{40}$")
LICENSE_NAMES = ("LICENSE", "LICENCE", "COPYING")
AGENTS_HEADING = "## Installed Agent Resources"
MAX_DOWNLOAD = 200 * 1024 * 1024
MAX_UNPACKED = 1024 * 1024 * 1024
# What a refused, broken, or malicious download can raise.
FETCH_ERRORS = (
    OSError,
    ValueError,
    EOFError,
    zlib.error,
    tarfile.TarError,
    http.client.HTTPException,
)
EXTRACT_KW = {"filter": "data"} if hasattr(tarfile, "data_filter") else {}


def load_resources(path=RESOURCES_PATH):
    """{ID: fields} merged from the Registry and Install tables."""
    content = read_text(path)
    out = {}
    for row in table_rows(extract_section(content, "## Registry") or "")[1:]:
        rid, name, kind, source, lic, risk, applies, use, checked = row
        m = REPO_RE.search(source)
        out[rid] = {
            "id": rid,
            "name": name,
            "kind": kind,
            "repo": m.group(1) if m else "",
            "license": lic,
            "risk": risk,
            "applies": split_list(applies),
            "use": use,
            "checked": checked,
        }
    for rid, method, ref, sub in table_rows(extract_section(content, "## Install Methods") or "")[
        1:
    ]:
        if rid in out:
            out[rid].update(method=method, ref=ref, path=sub)
    return out


def describe(res):
    return (
        f"{res['id']} {res['name']} ({res['kind']}, risk {res['risk']}, license {res['license']})\n"
        f"  Use: {res['use']}\n"
        f"  Source: https://github.com/{res['repo']} @ {res['ref'][:12]}"
    )


def confirm(res, ask):
    """Explicit yes for this resource; a high-risk one also needs its ID typed back."""
    try:
        if ask(f"Install {res['id']} {res['name']}? [y/N] ").strip().lower() not in ("y", "yes"):
            return False
        if res["risk"] == "high":
            typed = ask(f"{res['id']} is high risk. Type {res['id']} to accept its data flow: ")
            return typed.strip() == res["id"]
    except EOFError:
        return False
    return True


def download(repo, ref, dest_file):
    req = urllib.request.Request(
        TARBALL_URL.format(repo=repo, ref=ref), headers={"User-Agent": "archon-installer"}
    )
    with urllib.request.urlopen(req, timeout=60) as resp, open(dest_file, "wb") as f:
        total = 0
        while chunk := resp.read(1 << 16):
            total += len(chunk)
            if total > MAX_DOWNLOAD:
                raise ValueError("download larger than 200 MB")
            f.write(chunk)


def _safe_members(tar):
    total = 0
    for m in tar:
        total += m.size
        if total > MAX_UNPACKED:
            raise ValueError("archive unpacks to more than 1 GB")
        parts = m.name.replace("\\", "/").split("/")
        if m.name.startswith(("/", "\\")) or ".." in parts or ":" in parts[0]:
            raise ValueError(f"unsafe path in archive: {m.name}")
        if not (m.isfile() or m.isdir()):
            continue  # links and devices are never extracted
        yield m


def unpack(tar_path, dest, sub="."):
    """Extract `sub` and the license files into dest and return the repository's root folder.

    The rest stays packed: one file name that Windows does not allow, somewhere else in the
    repository, must not stop the install.
    """
    sub, tops = posixpath.normpath(sub.replace("\\", "/")), set()
    with tarfile.open(tar_path, "r:gz") as tar:
        for m in _safe_members(tar):
            top, _, rel = m.name.partition("/")
            tops.add(top)
            is_license = "/" not in rel and rel.upper().startswith(LICENSE_NAMES)
            if sub != "." and not is_license and rel != sub and not rel.startswith(sub + "/"):
                continue
            if ":" in rel:  # would write a hidden alternate stream on Windows
                raise ValueError(f"unsafe path in archive: {m.name}")
            tar.extract(m, dest, **EXTRACT_KW)
    if len(tops) != 1:
        raise ValueError("unexpected archive layout")
    root = os.path.join(dest, tops.pop())
    os.makedirs(root, exist_ok=True)
    return root


def find_skills(root, sub, fallback_name, only=None):
    """(folder, name) of each skill under `sub`, limited to the names in `only`."""
    base = os.path.normpath(os.path.join(root, sub))
    if os.path.relpath(base, root).split(os.sep)[0] == os.pardir or not os.path.isdir(base):
        raise ValueError(f"path '{sub}' not found at the pinned commit")
    skills = [folder for folder, _, files in os.walk(base) if "SKILL.md" in files]
    if not only:
        skills = [s for s in skills if not any(s != o and s.startswith(o + os.sep) for o in skills)]
    if not skills:
        raise ValueError(f"no SKILL.md under '{sub}'")
    plan = [(s, fallback_name if s == root else os.path.basename(s)) for s in skills]
    if only:
        missing = sorted(set(only) - {n for _, n in plan})
        if missing:
            raise ValueError(f"no such skill under '{sub}': {', '.join(missing)}")
        plan = [(s, n) for s, n in plan if n in only]
    names = [n.casefold() for _, n in plan]  # Windows and macOS fold `Review` into `review`
    double = sorted({n for _, n in plan if names.count(n.casefold()) > 1})
    if double:
        same = [s for s, n in plan if n.casefold() == double[0].casefold()]
        where = [os.path.relpath(s, root).replace(os.sep, "/") for s in same]
        raise ValueError(f"several copies of '{double[0]}', choose one with --path: {where}")
    return plan


def remove_tree(path):
    """Remove a folder, including read-only files, which Windows refuses to delete."""
    for root, dirs, files in os.walk(path):
        dirs[:] = [d for d in dirs if not is_link(os.path.join(root, d))]
        for name in files:
            if not is_link(os.path.join(root, name)):
                os.chmod(os.path.join(root, name), stat.S_IRUSR | stat.S_IWUSR)
    shutil.rmtree(path)


def swap_in(plan, dest_dir):
    """Copy every skill beside its target first, then swap them in; undo all if one fails."""
    staging = tempfile.mkdtemp(prefix=".archon-", dir=dest_dir)
    new, old = os.path.join(staging, "new"), os.path.join(staging, "old")
    os.mkdir(old)
    moved = []
    try:
        for src, name in plan:
            ignore = shutil.ignore_patterns(".git*")
            shutil.copytree(src, os.path.join(new, name), ignore=ignore)
        try:
            for _, name in plan:
                target = os.path.join(dest_dir, name)
                if os.path.exists(target):
                    os.replace(target, os.path.join(old, name))
                    moved.append((os.path.join(old, name), target))
                os.replace(os.path.join(new, name), target)
                moved.append((target, os.path.join(new, name)))
        except OSError:
            for now, before in reversed(moved):
                os.replace(now, before)
            raise
    finally:
        remove_tree(staging)


def extract_skills(tar_path, sub, dest_dir, fallback_name, force=False, only=None):
    """Copy the skill folders under `sub` into dest_dir. Returns installed names."""
    with tempfile.TemporaryDirectory() as tmp:
        plan = find_skills(unpack(tar_path, tmp, sub), sub, fallback_name, only)
        clashes = [n for _, n in plan if os.path.exists(os.path.join(dest_dir, n))]
        if clashes and not force:
            raise FileExistsError(f"already installed: {', '.join(clashes)} (use --force)")
        os.makedirs(dest_dir, exist_ok=True)
        swap_in(plan, dest_dir)
        return [n for _, n in plan]


def display_dest(dest_dir, target_dir):
    """Path relative to the target when inside it, else `~/...` under home, else absolute."""
    dest_dir = os.path.abspath(dest_dir)
    try:
        rel = os.path.relpath(dest_dir, target_dir)
    except ValueError:  # different drive on Windows
        rel = None
    if rel is not None and rel != os.pardir and not rel.startswith(os.pardir + os.sep):
        return rel.replace(os.sep, "/")
    home = os.path.abspath(os.path.expanduser("~"))
    try:
        in_home = os.path.commonpath([dest_dir, home]) == home
    except ValueError:
        in_home = False
    if in_home:
        return "~/" + os.path.relpath(dest_dir, home).replace(os.sep, "/")
    return dest_dir.replace(os.sep, "/")


def read_agents(target_dir):
    path = os.path.join(target_dir, "AGENTS.md")
    try:
        return read_text(path) if os.path.exists(path) else "# AGENTS.md\n"
    except UnicodeDecodeError as e:
        raise ValueError(f"{path} is not UTF-8, so the install could not be recorded") from e


def record(target_dir, res, dest_dir, names, today):
    rel = display_dest(dest_dir, target_dir)
    line = (
        f"- {res['id']} {res['name']} @ `{res['ref'][:12]}` → `{rel}/` ({', '.join(names)}); "
        f"risk {res['risk']}; approved by the user at the install prompt, {today}"
    )
    content = read_agents(target_dir)
    heading = re.search(rf"^{re.escape(AGENTS_HEADING)}[ \t]*$", content, re.MULTILINE)
    if not heading:
        content = content.rstrip("\n") + f"\n\n{AGENTS_HEADING}\n"
        end = len(content)
    else:
        following = re.compile(r"^#{1,2} ", re.MULTILINE).search(content, heading.end())
        end = following.start() if following else len(content)
    rest = f"\n{content[end:]}" if content[end:] else ""
    write_text(
        os.path.join(target_dir, "AGENTS.md"), content[:end].rstrip("\n") + f"\n{line}\n{rest}"
    )


def print_list(resources, persona=None):
    for res in resources.values():
        if persona and persona not in res["applies"] and "any" not in res["applies"]:
            continue
        print(f"{res['id']:<5} {res['method']:<6} {res['risk']:<6} {res['name']}")


def skill_dir(agent, scope, target):
    project_dir, user_dir = AGENT_SKILL_DIRS[agent]
    base, rel = (target, project_dir) if scope == "project" else (os.path.expanduser("~"), user_dir)
    return os.path.join(base, *rel.split("/"))


def scan_unreviewed(res, tar_path, only):
    """Print what a repository outside resources.md contains and set its risk and license."""
    with tempfile.TemporaryDirectory() as tmp:
        root = unpack(tar_path, tmp, res["path"])
        plan = find_skills(root, res["path"], res["repo"].split("/")[1], only)
        scans = [(name, scan_skill(folder)) for folder, name in plan]
        files = [f for f in os.listdir(root) if f.upper().startswith(LICENSE_NAMES)]
        first = ""
        if files and os.path.isfile(os.path.join(root, files[0])):
            first = read_loose(os.path.join(root, files[0])).strip().split("\n")[0].strip()
        res["license"] = plain(first[:60]) or "none found (all rights reserved)"
        res["risk"] = highest_risk([res["known_risk"], *(s["risk"] for _, s in scans)])
    print("\n" + describe(res))
    print("  Not reviewed by Archon. Static scan:")
    for name, scan in scans:
        print(format_scan(name, scan))


def install(res, args, ask, fetch=download, today=None):
    reviewed = "method" in res
    if reviewed:
        print("\n" + describe(res))
    if reviewed and res["method"] != "copy":
        print("  Manual install: Archon does not run install commands. Follow the README at the")
        print(f"  pinned commit: {README_URL.format(repo=res['repo'], ref=res['ref'])}")
        return "manual"
    if reviewed and args.skill:
        print(f"  Only: {', '.join(args.skill)}")
    if reviewed and not confirm(res, ask):
        print("  Skipped.")
        return "skipped"
    dest = os.path.abspath(args.dest or skill_dir(args.agent, args.scope, args.target))
    with tempfile.TemporaryDirectory() as tmp:
        tar_path = os.path.join(tmp, "repo.tar.gz")
        try:
            read_agents(
                args.target
            )  # before copying: an install that cannot be recorded is refused
            fetch(res["repo"], res["ref"], tar_path)
            if not reviewed:
                scan_unreviewed(res, tar_path, args.skill)
                if not confirm(res, ask):
                    print("  Skipped.")
                    return "skipped"
            names = extract_skills(
                tar_path, res["path"], dest, res["repo"].split("/")[1], args.force, args.skill
            )
        except FETCH_ERRORS as e:
            print(f"  ❌ Not installed: {e}")
            return "failed"
    record(args.target, res, dest, names, today or datetime.date.today().isoformat())
    print(f"  ✅ Installed {', '.join(names)} into {dest}")
    return "installed"


def main(argv=None, ask=input, fetch=download):
    setup_utf8()
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("ids", nargs="*", help="Resource IDs from resources.md, e.g. R-01")
    parser.add_argument("--repo", help="Install from this owner/repo, not listed in resources.md")
    parser.add_argument("--ref", help="With --repo: full commit SHA from find_resource.py")
    parser.add_argument("--path", default=".", help="With --repo: folder that holds the skills")
    parser.add_argument("--list", action="store_true", help="List resources and exit")
    parser.add_argument("--persona", help="With --list: only rows for this persona file or any")
    parser.add_argument("--target", help="Target project directory (records go to its AGENTS.md)")
    parser.add_argument(
        "--agent",
        choices=sorted(AGENT_SKILL_DIRS),
        help="Agent that will use the skill; 'universal' (.agents/skills) covers Codex, Cursor, "
        "Gemini CLI, GitHub Copilot, OpenCode, and others",
    )
    parser.add_argument("--scope", choices=["project", "user"], default="project")
    parser.add_argument("--dest", help="Skill folder, instead of --agent and --scope")
    parser.add_argument(
        "--skill", action="append", help="Install only this skill of the resource (repeatable)"
    )
    parser.add_argument("--force", action="store_true", help="Replace an installed skill folder")
    args = parser.parse_args(argv)

    resources = load_resources()
    if args.list:
        print_list(resources, args.persona)
        return 0
    if bool(args.ids) == bool(args.repo) or not args.target:
        parser.error("give --target and either resource IDs or --repo")
    if args.repo:
        if not REPO_NAME_RE.match(args.repo) or not SHA_RE.match(args.ref or ""):
            parser.error("--repo needs owner/name and --ref a full 40-character commit SHA")
        res = {"id": args.repo, "name": "(unlisted)", "kind": "skill", "use": "see the scan below"}
        listed = [r for r in resources.values() if r["repo"].lower() == args.repo.lower()]
        known_risk = highest_risk(["low", *(r["risk"] for r in listed)])
        res.update(repo=args.repo, ref=args.ref, path=args.path, known_risk=known_risk)
        chosen = [res]
    else:
        if args.skill and len(set(args.ids)) != 1:
            parser.error("--skill needs exactly one resource ID")
        unknown = [i for i in args.ids if i not in resources]
        if unknown:
            parser.error(f"unknown resource ID(s): {', '.join(unknown)}")
        chosen = [resources[i] for i in dict.fromkeys(args.ids)]
    if not (args.dest or args.agent) and any(r.get("method") != "manual" for r in chosen):
        parser.error("--agent (or --dest) is required: agents read different skill folders")
    args.target = os.path.abspath(args.target)
    if not os.path.isdir(args.target):
        parser.error(f"not a directory: {args.target}")
    results = [install(r, args, ask, fetch) for r in chosen]
    return 1 if "failed" in results else 0


if __name__ == "__main__":
    sys.exit(main())
