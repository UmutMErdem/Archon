"""Install agent resources from resources.md, one at a time, after the user agrees.

Only resources with method `copy` are installed: the repository is downloaded at its
pinned commit and every skill folder (a folder with SKILL.md) under the listed path is
copied into the target. Nothing from the resource is executed. Resources with method
`manual` are shown with their README at the pinned commit; the user installs them.
"""

import argparse
import datetime
import os
import re
import shutil
import sys
import tarfile
import tempfile
import urllib.request

from archon_core import (
    RESOURCES_PATH,
    extract_section,
    read_text,
    setup_utf8,
    split_list,
    table_rows,
    write_text,
)

TARBALL_URL = "https://codeload.github.com/{repo}/tar.gz/{ref}"
README_URL = "https://github.com/{repo}/blob/{ref}/README.md"
REPO_RE = re.compile(r"\(https://github\.com/([^/)\s]+/[^/)\s]+)\)")
AGENTS_HEADING = "## Installed Agent Resources"
MAX_DOWNLOAD = 200 * 1024 * 1024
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
    for m in tar.getmembers():
        parts = m.name.replace("\\", "/").split("/")
        if m.name.startswith(("/", "\\")) or ".." in parts or ":" in parts[0]:
            raise ValueError(f"unsafe path in archive: {m.name}")
        if not (m.isfile() or m.isdir()):
            continue  # links and devices are never extracted
        yield m


def extract_skills(tar_path, sub, dest_dir, fallback_name, force=False):
    """Copy each folder that holds SKILL.md under `sub` into dest_dir. Returns installed names."""
    with tempfile.TemporaryDirectory() as tmp:
        with tarfile.open(tar_path, "r:gz") as tar:
            for m in _safe_members(tar):
                tar.extract(m, tmp, **EXTRACT_KW)
        tops = os.listdir(tmp)
        if len(tops) != 1:
            raise ValueError("unexpected archive layout")
        base = os.path.normpath(os.path.join(tmp, tops[0], sub))
        if not os.path.isdir(base):
            raise ValueError(f"path '{sub}' not found at the pinned commit")
        skills = [root for root, _, files in os.walk(base) if "SKILL.md" in files]
        skills = [s for s in skills if not any(s != o and s.startswith(o + os.sep) for o in skills)]
        if not skills:
            raise ValueError(f"no SKILL.md under '{sub}'")
        plan = [
            (s, fallback_name if s == base and sub == "." else os.path.basename(s)) for s in skills
        ]
        clashes = [n for _, n in plan if os.path.exists(os.path.join(dest_dir, n))]
        if clashes and not force:
            raise FileExistsError(f"already installed: {', '.join(clashes)} (use --force)")
        os.makedirs(dest_dir, exist_ok=True)
        for src, name in plan:
            target = os.path.join(dest_dir, name)
            shutil.rmtree(target, ignore_errors=True)
            shutil.copytree(src, target, ignore=shutil.ignore_patterns(".git*"), symlinks=False)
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


def record(target_dir, res, dest_dir, names, today):
    path = os.path.join(target_dir, "AGENTS.md")
    rel = display_dest(dest_dir, target_dir)
    line = (
        f"- {res['id']} {res['name']} @ `{res['ref'][:12]}` → `{rel}/` ({', '.join(names)}); "
        f"risk {res['risk']}; approved by the user at the install prompt, {today}"
    )
    content = read_text(path) if os.path.exists(path) else "# AGENTS.md\n"
    if AGENTS_HEADING not in content:
        content = content.rstrip("\n") + f"\n\n{AGENTS_HEADING}\n"
    write_text(path, content.rstrip("\n") + "\n" + line + "\n")


def print_list(resources, persona=None):
    for res in resources.values():
        if persona and persona not in res["applies"] and "any" not in res["applies"]:
            continue
        print(f"{res['id']:<5} {res['method']:<6} {res['risk']:<6} {res['name']}")


def install(res, args, ask, fetch=download, today=None):
    print("\n" + describe(res))
    if res.get("method") != "copy":
        print("  Manual install: Archon does not run install commands. Follow the README at the")
        print(f"  pinned commit: {README_URL.format(repo=res['repo'], ref=res['ref'])}")
        return "manual"
    if not confirm(res, ask):
        print("  Skipped.")
        return "skipped"
    dest = os.path.abspath(args.dest or os.path.join(args.target, ".claude", "skills"))
    with tempfile.TemporaryDirectory() as tmp:
        tar_path = os.path.join(tmp, "repo.tar.gz")
        try:
            fetch(res["repo"], res["ref"], tar_path)
            names = extract_skills(
                tar_path, res["path"], dest, res["repo"].split("/")[1], args.force
            )
        except (OSError, ValueError, tarfile.TarError) as e:
            print(f"  ❌ Not installed: {e}")
            return "failed"
    record(args.target, res, dest, names, today or datetime.date.today().isoformat())
    print(f"  ✅ Installed {', '.join(names)} into {dest}")
    return "installed"


def main(argv=None, ask=input, fetch=download):
    setup_utf8()
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("ids", nargs="*", help="Resource IDs from resources.md, e.g. R-01")
    parser.add_argument("--list", action="store_true", help="List resources and exit")
    parser.add_argument("--persona", help="With --list: only rows for this persona file or any")
    parser.add_argument("--target", help="Target project directory (records go to its AGENTS.md)")
    parser.add_argument("--dest", help="Skill folder (default: <target>/.claude/skills)")
    parser.add_argument("--force", action="store_true", help="Replace an installed skill folder")
    args = parser.parse_args(argv)

    resources = load_resources()
    if args.list:
        print_list(resources, args.persona)
        return 0
    if not args.ids or not args.target:
        parser.error("give one or more resource IDs and --target")
    unknown = [i for i in args.ids if i not in resources]
    if unknown:
        parser.error(f"unknown resource ID(s): {', '.join(unknown)}")
    args.target = os.path.abspath(args.target)
    results = [install(resources[i], args, ask, fetch) for i in dict.fromkeys(args.ids)]
    return 1 if "failed" in results else 0


if __name__ == "__main__":
    sys.exit(main())
