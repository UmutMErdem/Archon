"""Shared parsing, naming and path helpers for every Archon script."""

import contextlib
import fnmatch
import io
import os
import re
import subprocess
import sys

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PERSONAS_DIR = os.path.join(REPO_ROOT, "personas")
PROFILES_DIR = os.path.join(REPO_ROOT, "profiles")
EXPERTISE_DIR = os.path.join(REPO_ROOT, "expertise")
SIGNALS_PATH = os.path.join(REPO_ROOT, "detection_signals.md")
COMPLIANCE_PATH = os.path.join(REPO_ROOT, "compliance.md")
RESOURCES_PATH = os.path.join(REPO_ROOT, "resources.md")
MATRIX_PATH = os.path.join(REPO_ROOT, "CROSS_DOMAIN_MATRIX.md")
README_PATH = os.path.join(REPO_ROOT, "README.md")
DETECTION_PATH = os.path.join(REPO_ROOT, "architecture", "00_detection.md")
TEMPLATE_PATH = os.path.join(REPO_ROOT, "PERSONA_TEMPLATE.md")
FILES_SPEC_PATH = os.path.join(REPO_ROOT, "architecture", "files_spec.md")

REQUIRED_HEADINGS = [
    "## Expert Role",
    "## Hard Rules",
    "## Domain-Specific Discovery Questions",
    "## Key Focus Areas for ARCHITECTURE.md",
    "### System Mapping → ",
    "### Detailed Specifications",
    "### Performance Budget",
    "### Domain-Specific Sections",
    "## Compliance & Standards",
    "## Common Pitfalls",
    "## Recommended Toolchain",
    "## Domain-Specific Testing",
    "## Cross-Domain Interfaces",
]

# Tool caches, environments, and build outputs. They hold vendored or generated files
# (framework examples, CMake trees) whose signals do not describe the project itself.
SKIP_DIRS = {
    ".git",
    ".arena",
    ".venv",
    "venv",
    "node_modules",
    "__pycache__",
    ".pytest_cache",
    ".ruff_cache",
    "graphify-out",
    "dist",
    "build",
    ".pio",
    ".pioenvs",
    ".piolibdeps",
    ".gradle",
    ".mypy_cache",
    ".next",
    ".terraform",
    ".tox",
    "Pods",
    "vendor",
}
# Matched against a directory name or its last two path parts.
SKIP_DIR_GLOBS = ("cmake-build-*", ".vscode/ipch")

# Skill folder of each agent: (inside a project, below the user's home directory).
# `universal` is the Agent Skills folder shared by Codex, Cursor, Gemini CLI, GitHub Copilot,
# OpenCode, Cline, Windsurf, Zed, and others. Source: docs/agents.md of vercel-labs/skills
# at cf40f6eb937e8ec9212250622e95d59b276f6802, checked 2026-12-23.
AGENT_SKILL_DIRS = {
    "universal": (".agents/skills", ".agents/skills"),
    "claude-code": (".claude/skills", ".claude/skills"),
    "antigravity": (".agents/skills", ".gemini/config/skills"),
    "openclaw": (".agents/skills", ".openclaw/skills"),
    "hermes-agent": (".agents/skills", ".hermes/skills"),
    "codebuddy": (".codebuddy/skills", ".codebuddy/skills"),
    "continue": (".continue/skills", ".continue/skills"),
    "trae": (".trae/skills", ".trae/skills"),
}

INTERFACE_RE = re.compile(r"^-\s*\*\*→\s*([^*:]+?)\s*(?::\*\*|\*\*:)\s*(.*)$")
INHERIT_PRIMARY = "$primary"

COMPLETENESS_LEVELS = [
    (22, "Sparse"),
    (26, "Moderate"),
    (32, "Thorough"),
    (float("inf"), "Comprehensive"),
]


def setup_utf8():
    for stream in (sys.stdout, sys.stderr):
        with contextlib.suppress(AttributeError):
            stream.reconfigure(encoding="utf-8")
    # A pipe would be read in the Windows code page and store `Ağ` as `AÄŸ`. A console is
    # already Unicode. PowerShell may put a byte order mark first, hence `-sig`.
    with contextlib.suppress(AttributeError, io.UnsupportedOperation, ValueError):
        if not sys.stdin.isatty():
            sys.stdin.reconfigure(encoding="utf-8-sig")


def is_link(path):
    """Symbolic link or Windows junction (os.path.isjunction needs Python 3.12)."""
    try:
        info = os.lstat(path)
    except OSError:
        return False
    mount_point = 0xA0000003  # IO_REPARSE_TAG_MOUNT_POINT
    return os.path.islink(path) or getattr(info, "st_reparse_tag", 0) == mount_point


def read_text(path):
    with open(path, encoding="utf-8-sig") as f:
        return f.read()


def write_text(path, text):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def list_persona_files(personas_dir=PERSONAS_DIR):
    return sorted(f for f in os.listdir(personas_dir) if f.endswith(".md"))


def is_skipped_path(rel_path):
    """True if any directory in the `/`-separated relative path is a skipped directory."""
    parts = [p for p in rel_path.split("/") if p]
    for i, name in enumerate(parts):
        tail = "/".join(parts[max(0, i - 1) : i + 1])
        if name in SKIP_DIRS or any(
            fnmatch.fnmatchcase(name, g) or fnmatch.fnmatchcase(tail, g) for g in SKIP_DIR_GLOBS
        ):
            return True
    return False


def _git_files(root):
    """Tracked and untracked, not-ignored files under root, or None if git cannot list them."""

    def listing(*args):
        done = subprocess.run(["git", *args, "-z"], cwd=root, capture_output=True, check=True)
        return [e for e in done.stdout.decode("utf-8", errors="replace").split("\0") if e]

    try:
        entries = listing("ls-files", "-t", "--cached", "--others", "--exclude-standard")
        tagged = [(e[0], e[2:]) for e in entries]
        if not tagged:  # empty, or a folder that a parent repository ignores
            ignored = subprocess.run(
                ["git", "check-ignore", "-q", "."], cwd=root, capture_output=True, check=False
            )
            return None if ignored.returncode == 0 else []
        # One stat per file from Python, or `ls-files --deleted`, takes over a second at 20k files.
        gone = set(listing("diff-files", "--diff-filter=D", "--name-only", "--relative"))
    except (OSError, subprocess.CalledProcessError):
        return None
    gone |= {p for tag, p in tagged if tag == "S"}  # left out by a sparse checkout
    paths = [p for p in dict.fromkeys(p for _, p in tagged) if p not in gone and p[-1] != "/"]
    if ".gitmodules" in paths:
        paths = [p for p in paths if not os.path.isdir(os.path.join(root, p))]
    return paths


def workspace_paths(root):
    """Relative file and directory paths of a workspace, without skipped directories.

    Inside a git work tree the listing comes from `git ls-files`, so every `.gitignore`
    (nested ones and negations included) applies. Elsewhere it walks the tree and only
    SKIP_DIRS / SKIP_DIR_GLOBS apply. Directory paths end with `/`. Links and git submodules
    are not entered: they mostly hold other projects.
    """
    files = _git_files(root)
    if files is None:
        files, dirs = [], set()
        for current, subdirs, names in os.walk(root):
            rel = os.path.relpath(current, root).replace(os.sep, "/")
            rel = "" if rel == "." else rel + "/"
            subdirs[:] = [
                d
                for d in subdirs
                if not is_skipped_path(rel + d) and not is_link(os.path.join(current, d))
            ]
            dirs.update(rel + d + "/" for d in subdirs)
            files += [rel + n for n in names]
        return files, sorted(dirs)
    files = [f for f in files if not is_skipped_path(f.rsplit("/", 1)[0] if "/" in f else "")]
    dirs = {f[: i + 1] for f in files for i, c in enumerate(f) if c == "/"}
    return files, sorted(dirs)


def list_profile_files(profiles_dir=PROFILES_DIR):
    if not os.path.isdir(profiles_dir):
        return []
    return sorted(f for f in os.listdir(profiles_dir) if f.endswith(".md"))


def split_list(value):
    """Comma-separated frontmatter value (`"a.md, b.md"`) or a YAML inline list."""
    if isinstance(value, list):
        return [v.strip() for v in value if v.strip()]
    return [v.strip() for v in str(value).split(",") if v.strip()]


def _parse_scalar(value):
    value = value.strip()
    if value.startswith("[") and value.endswith("]"):
        return [a or b for a, b in re.findall(r'"([^"]*)"|\'([^\']*)\'', value[1:-1])]
    if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
        return value[1:-1]
    return value


def parse_frontmatter(content):
    """Return (metadata, error). One level of nesting is supported (e.g. `inherits:`)."""
    # Only whole `---` lines are markers: a value such as `domain: "A --- B"` is not.
    parts = re.split(r"^---[ \t]*$", content.lstrip(), maxsplit=2, flags=re.MULTILINE)
    if parts[0] or len(parts) < 2:
        return None, "Missing frontmatter start marker '---'"
    if len(parts) < 3:
        return None, "Missing frontmatter end marker '---'"

    meta = {}
    parent = None
    for raw in parts[1].splitlines():
        if not raw.strip() or raw.strip().startswith("#") or ":" not in raw:
            continue
        key, value = raw.split(":", 1)
        nested = raw[:1] in (" ", "\t")
        key = key.strip()
        if nested and parent is not None:
            meta[parent][key] = _parse_scalar(value)
            continue
        if value.strip() == "":
            meta[key] = {}
            parent = key
        else:
            meta[key] = _parse_scalar(value)
            parent = None
    return meta, None


def strip_fences(md):
    """Markdown without fenced code blocks. A fence closes with the same character, as long or longer."""
    out, fence = [], ""
    for line in md.splitlines():
        m = re.match(r"^[ \t]*(`{3,}|~{3,})(.*)$", line)
        if fence:
            if m and m.group(1).startswith(fence) and not m.group(2).strip():
                fence = ""
        elif m and not (m.group(1)[0] == "`" and "`" in m.group(2)):
            fence = m.group(1)
        else:
            out.append(line)
    return "\n".join(out)


def strip_code(md):
    """Markdown prose: no fenced blocks and no inline code of any backtick length."""
    return re.sub(r"(?<!`)(`+)(?!`)[^\n]*?(?<!`)\1(?!`)", "", strip_fences(md))


def strip_comments(md):
    return re.sub(r"<!--.*?-->", "", md, flags=re.DOTALL)


def extract_section(content, heading):
    """Body of a heading, up to the next heading of the same or a higher level, or EOF."""
    level = len(heading) - len(heading.lstrip("#"))
    m = re.search(
        r"^" + re.escape(heading) + r"[^\n]*\n(.*?)(?=^#{1," + str(level) + r"} |\Z)",
        content,
        re.DOTALL | re.MULTILINE,
    )
    return m.group(1) if m else None


def table_rows(section):
    """Cells of each markdown table row in a section, separator rows excluded."""
    lines = [line.strip() for line in section.splitlines()]
    rows = [
        [c.strip() for c in re.split(r"(?<!\\)\|", line.removeprefix("|").removesuffix("|"))]
        for line in lines
        if line.startswith("|")
    ]
    return [r for r in rows if not all(re.fullmatch(r":?-+:?", c) for c in r)]


def section_bullets(content, heading):
    body = extract_section(content, heading) or ""
    return [line.strip()[2:].strip() for line in body.splitlines() if line.strip().startswith("- ")]


def iter_interfaces(content):
    """(target_label, description) for every `- **→ Label:** text` bullet."""
    out = []
    for line in (extract_section(content, "## Cross-Domain Interfaces") or "").splitlines():
        m = INTERFACE_RE.match(line.strip())
        if m:
            out.append((m.group(1).strip(), m.group(2).strip()))
    return out


def count_sections(content):
    return sum(
        1 for h in REQUIRED_HEADINGS if re.search(r"^" + re.escape(h), content, re.MULTILINE)
    )


def completeness(content):
    sections = count_sections(content)
    interfaces = len(iter_interfaces(content))
    compliance = len(section_bullets(content, "## Compliance & Standards"))
    score = sections + interfaces + compliance
    label = next(name for limit, name in COMPLETENESS_LEVELS if score <= limit)
    return {
        "sections": sections,
        "interfaces": interfaces,
        "compliance": compliance,
        "score": score,
        "label": label,
    }


def load_registry(signals_path=SIGNALS_PATH):
    """persona file -> {domain, label, signals, weak} from the detection_signals.md table."""
    if not os.path.exists(signals_path):
        return {}
    registry = {}
    for line in read_text(signals_path).splitlines():
        parts = [p.strip() for p in line.split("|")]
        if len(parts) >= 7 and parts[3].startswith("`personas/"):
            registry[parts[3].strip("`").replace("personas/", "")] = {
                "signals": parts[1],
                "domain": parts[2],
                "label": parts[4],
                "weak": parts[5],
            }
    return registry


def _norm(text):
    return re.sub(r"[\s/&:_()-]", "", text).lower()


def resolve_domain_to_persona_file(label, registry):
    """Exact (normalized) match on interface label, domain name or file stem."""
    key = _norm(label)
    for fn, row in registry.items():
        if key in (_norm(row["label"]), _norm(row["domain"]), _norm(fn[:-3])):
            return fn
    return None


def display_name(persona_file, registry):
    row = registry.get(persona_file)
    return row["label"] if row else persona_file[:-3].replace("_", " ").title()


def node_id(persona_file):
    return persona_file[:-3].replace("_", "")
