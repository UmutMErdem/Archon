"""Start Archon by itself in every project: a short briefing at the start of each agent session.

`install` connects it to Claude Code once per machine, for all projects. Any other agent can run
`show` from its own global instruction file. The briefing only points to the engine: it changes no
file in a project.
"""

import argparse
import json
import os
import sys

import memory
from archon_core import REPO_ROOT, load_registry, setup_utf8
from detect_domain import assign_tiers, score

ENGINE_FILES = ("architecture.md", "detection_signals.md", "personas")
PROJECT_MARKS = (".git", "AGENTS.md", "PROJECT_STATE.md", "planning")
SCRIPT = os.path.abspath(__file__)
HOOKS = {"SessionStart": [SCRIPT, memory.SCRIPT], "Stop": [memory.SCRIPT]}


def is_project(target):
    """False for Archon itself, the home folder, and folders that only collect projects."""
    target = os.path.realpath(target)
    if all(os.path.exists(os.path.join(target, name)) for name in ENGINE_FILES):
        return False
    home = os.path.normcase(os.path.realpath(os.path.expanduser("~")))
    own = os.path.normcase(target)
    if home == own or home.startswith(own.rstrip(os.sep) + os.sep) or own == os.path.dirname(own):
        return False
    if any(os.path.exists(os.path.join(target, name)) for name in PROJECT_MARKS):
        return True
    with os.scandir(target) as entries:
        return not any(e.is_dir() and os.path.exists(os.path.join(e.path, ".git")) for e in entries)


def persona_lines(target, run):
    registry = load_registry()
    tier1, others, _ = assign_tiers(score(target, registry), registry)
    if tier1 is None:
        found = f"tie between {', '.join(others)}" if others else "no strong signal"
        return [
            f"- Personas: {found}. Take the one AGENTS.md names, or ask the user, then run: "
            f"{run('expertise.py')} load <persona> --tier 1"
        ]
    lines = [f"- Load command: {run('expertise.py')} load {tier1} --tier 1"]
    if others:
        lines.append(f"- Supporting, when the task touches them (--tier 2): {', '.join(others)}")
    lines.append(
        "- These come from file signals; if AGENTS.md or the user names others, use those."
    )
    return lines


def memory_line(target, run):
    config = memory.load_json(memory.config_path())
    if config.get("off"):
        return None
    if memory.note_path(config, target) if config.get("dir") else False:
        return "- Memory: connected; loaded and synced by its own hook."
    step = "is not connected" if config.get("dir") else "has no folder yet"
    return (
        f"- Memory: {step}. After substantial work, offer it once ({run('memory.py')} --help); "
        "do not connect without a yes."
    )


def briefing(target):
    root = REPO_ROOT.replace(os.sep, "/")
    python = sys.executable.replace(os.sep, "/")

    def run(script):
        return f'"{python}" "{root}/scripts/{script}"'

    if memory.find_doc(target, "AGENTS.md") and memory.find_doc(target, "PROJECT_STATE.md"):
        state = "documented: read its AGENTS.md and PROJECT_STATE.md first, then only what changed"
    else:
        state = (
            "without Archon documents: work from the code, and create documents only if the user "
            "asks for them or agrees"
        )
    lines = [
        "# Archon is active (automatic start set up by the user on this machine)",
        f"ARCHON_ROOT: {root}",
        "The user's instructions and the project's own files win over Archon.",
        "",
        "FIRST STEP of every task that reviews, plans, debugs, or changes something in this "
        "project, however small it looks: run the load command below, before you open project "
        "files. Its Hard Rules and corrections decide what counts as a finding. Only a question "
        "that needs no project file goes without it. Do not announce this step.",
        f"- Project: {state}.",
        *persona_lines(target, run),
        "- Rules: ARCHON_ROOT/architecture.md is the index. Read a module when the work needs it.",
        f'- Missing a skill: {run("find_resource.py")} "<need>"; install only what the user '
        "approved.",
        "- Several independent tasks: ARCHON_ROOT/architecture/09_team.md sizes the team.",
        memory_line(target, run),
    ]
    return "\n".join(line for line in lines if line)


def settings_path():
    folder = os.environ.get("CLAUDE_CONFIG_DIR") or os.path.join(os.path.expanduser("~"), ".claude")
    return os.path.join(folder, "settings.json")


def cmd_install(_args):
    path = memory.write_hooks(settings_path(), HOOKS, install=True)
    print(f"✅ Archon starts by itself in every new Claude Code session: {path}")
    print("ℹ️  Keep this Archon folder where it is; after moving it, run install again")


def cmd_remove(_args):
    path = memory.write_hooks(settings_path(), HOOKS, install=False)
    print(f"✅ Automatic start removed: {path}")


def cmd_show(args):
    target = os.path.abspath(args.target)
    if not os.path.isdir(target):
        raise memory.NoteError(f"Not a directory: {target}")
    print(briefing(target) if is_project(target) else "ℹ️  Not a single project; nothing to load")


def cmd_hook(_args):
    try:
        event = json.loads(sys.stdin.read() or "{}")
    except ValueError as exc:
        raise memory.NoteError(f"The hook input is not JSON: {exc}") from exc
    # A resumed session still has the briefing.
    if event.get("source") in ("resume", "fork"):
        return
    target = os.environ.get("CLAUDE_PROJECT_DIR") or event.get("cwd") or "."
    if is_project(target):
        print(briefing(target))


def main(argv=None):
    setup_utf8()
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    commands = parser.add_subparsers(dest="command", required=True)
    for name, function, text in (
        ("install", cmd_install, "Start Archon in every Claude Code session of this user"),
        ("remove", cmd_remove, "Undo install"),
        ("show", cmd_show, "Print the briefing for a project; for agents without hooks"),
        ("hook", cmd_hook, "Run by the agent's hook; reads the event from stdin"),
    ):
        sub = commands.add_parser(name, help=text, description=text)
        sub.set_defaults(function=function)
        if name == "show":
            sub.add_argument("--target", default=".", help="Project folder (default: current)")
    args = parser.parse_args(argv)
    try:
        args.function(args)
    except (memory.NoteError, OSError) as exc:
        print(f"❌ {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
