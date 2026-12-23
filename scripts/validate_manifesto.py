"""Archon manifesto linter. Every finding except persona size is an error (exit 1)."""

import argparse
import datetime
import fnmatch
import os
import re
import sys
import urllib.parse
from collections import Counter

import expertise
import sync_matrix
from archon_core import (
    COMPLIANCE_PATH,
    DETECTION_PATH,
    EXPERTISE_DIR,
    INHERIT_PRIMARY,
    INTERFACE_RE,
    MATRIX_PATH,
    PERSONAS_DIR,
    PROFILES_DIR,
    README_PATH,
    REPO_ROOT,
    REQUIRED_HEADINGS,
    RESOURCES_PATH,
    SIGNALS_PATH,
    extract_section,
    iter_interfaces,
    list_persona_files,
    list_profile_files,
    load_registry,
    parse_frontmatter,
    read_text,
    resolve_domain_to_persona_file,
    section_bullets,
    setup_utf8,
    split_list,
    strip_code,
    strip_comments,
    strip_fences,
    table_rows,
    workspace_paths,
)

MIN_PERSONA_LINES = 30
MAX_PERSONA_LINES = 400

REQUIRED_FRONTMATTER_KEYS = ["domain", "expert_role", "inherits"]
PLACEHOLDER_RE = re.compile(r"<(?!https?:|mailto:|[^<>\s]+@)[A-Za-z][^<>\n]{2,}>")
EXTENSION_GLOB_RE = re.compile(r"\*\.[\w.]+")


def compliance_key(text):
    """Identifier part of a standard: the text before the first ` (` or ` —`."""
    return re.split(r"\s+\(|\s+—", text.strip(), maxsplit=1)[0].strip()


def split_ids(key):
    # Only a spaced slash separates IDs, so `ISO/IEC 27001` and `TCP/IP` stay whole.
    return [p.strip() for p in re.split(r"\s+/\s+", key) if p.strip()]


def canonical_compliance_ids(compliance_md):
    ids = set()
    for row in table_rows(compliance_md):
        cell = row[0]
        if not cell or cell in ("Standard", "Practice"):
            continue
        key = compliance_key(cell)
        ids.add(key)
        ids.update(split_ids(key))
    return ids


def check_compliance_ids(content, ids):
    errors = []
    for bullet in section_bullets(content, "## Compliance & Standards"):
        key = compliance_key(bullet)
        if key not in ids and not all(p in ids for p in split_ids(key)):
            errors.append(f"Compliance ID '{key}' not found in compliance.md column 1")
    return errors


def check_bullet_shape(content):
    """A line that is not a well-formed bullet would be skipped by every other check."""
    errors = []
    for heading, is_good, shape in (
        ("## Compliance & Standards", re.compile(r"- \S").match, "- <Standard ID> (...)"),
        ("## Cross-Domain Interfaces", INTERFACE_RE.match, "- **→ <Label>:** ..."),
    ):
        body = strip_comments(strip_fences(extract_section(content, heading) or ""))
        errors += [
            f"{heading}: line does not match '{shape}': {line.strip()[:70]}"
            for line in body.splitlines()
            if line.strip() and not is_good(line.strip())
        ]
    return errors


def check_template_integrity(content):
    errors = []
    meta, fm_err = parse_frontmatter(content)
    if fm_err:
        return [f"Frontmatter error: {fm_err}"]
    for key in REQUIRED_FRONTMATTER_KEYS:
        if key not in meta:
            errors.append(f"Frontmatter missing required key: '{key}'")
        elif meta[key] in ("", [], {}):
            errors.append(f"Frontmatter key '{key}' is empty")
    errors += [
        f"Frontmatter key '{key}' is not allowed, use the body sections"
        for key in meta
        if key not in REQUIRED_FRONTMATTER_KEYS
    ]
    prose = strip_fences(content)
    for heading in REQUIRED_HEADINGS:
        end = r"\S" if heading.endswith(" ") else r"[ \t]*$"  # `System Mapping → <title>`
        if not re.search(r"^" + re.escape(heading) + end, prose, re.MULTILINE):
            errors.append(f"Missing required heading: '{heading.strip()}'")
    return errors


def check_inherits(content, persona_files, own_name=None):
    meta, fm_err = parse_frontmatter(content)
    if fm_err or "inherits" not in meta:
        return []
    inherits = meta["inherits"]
    if inherits == "none":
        return []
    if not isinstance(inherits, dict) or "base" not in inherits:
        return ["'inherits' must be \"none\" or a block with a 'base' key"]
    errors = []
    base = inherits["base"]
    if base != INHERIT_PRIMARY and base not in persona_files:
        errors.append(f"inherits.base '{base}' does not exist in personas/")
    if base == own_name:
        errors.append("inherits.base points to the persona itself")
    for key in ("base_reason", "overrides"):
        if not inherits.get(key):
            errors.append(f"inherits.{key} is missing or empty")
    return errors


def check_placeholders(content):
    # Inline code may legitimately contain angle brackets (`/proc/<pid>/fd`, `<limit>` tags).
    return [f"Unfilled placeholder '{m}'" for m in PLACEHOLDER_RE.findall(strip_code(content))]


SEVERITY = r"→ (critical|high|medium|low)$"
HARD_RULE_RE = re.compile(r"^\*\*(MUST|NEVER)\*\* .+ " + SEVERITY)
PITFALL_RE = re.compile(r"^\*\*[^*]+:\*\* .+ Detect: .+ Fix: .+ " + SEVERITY)
BUDGET_RE = re.compile(r"^\*\*[^*]+ \([^)]+\):\*\* Measure: .+ Reference: .+")
DEPTH_RULES = [
    ("## Hard Rules", HARD_RULE_RE, 5, "- **MUST|NEVER** <rule> → <severity>"),
    ("## Common Pitfalls", PITFALL_RE, 5, "- **Title:** ... Detect: ... Fix: ... → <severity>"),
    (
        "### Performance Budget",
        BUDGET_RE,
        4,
        "- **Metric (unit):** Measure: ... Reference: ...",
    ),
]


def check_depth(content):
    """Hard rules, pitfalls and budgets follow PERSONA_TEMPLATE.md; System Mapping has an example."""
    errors = []
    for heading, pattern, minimum, shape in DEPTH_RULES:
        bullets = section_bullets(content, heading)
        bad = [b for b in bullets if not pattern.match(b)]
        errors += [f"{heading}: bullet does not match '{shape}': {b[:70]}" for b in bad]
        if len(bullets) < minimum:
            errors.append(f"{heading}: {len(bullets)} bullet(s), at least {minimum} required")
    mapping = extract_section(content, "### System Mapping") or ""
    if not re.search(r"^- Example: ", mapping, re.MULTILINE):
        errors.append("### System Mapping: add one '- Example: ' row")
    return errors


def check_frontmatter_body_consistency(content):
    meta, fm_err = parse_frontmatter(content)
    if fm_err or not meta:
        return []
    errors = []
    if not re.search(r"^# .+ Persona[ \t]*$", content, re.MULTILINE):
        errors.append("Missing title '# <Domain> Persona'")
    if not re.search(r"## Expert Role\s*>\s*You are an? \*\*.+?\*\*", content):
        errors.append("## Expert Role must start with '> You are a **<Senior Title>**'")

    fm_role = meta.get("expert_role", "")
    body = re.search(r"## Expert Role\s*>\s*You are an? \*\*(.+?)\*\*", content)
    if body and fm_role and body.group(1).strip().lower() not in fm_role.lower():
        errors.append(
            f"Frontmatter expert_role does not contain body Expert Role title '{body.group(1).strip()}'"
        )

    fm_domain = meta.get("domain", "")
    title = re.search(r"^# (.+?) Persona", content, re.MULTILINE)
    if title and fm_domain:
        fm_words = set(re.findall(r"[a-z]{3,}", fm_domain.lower()))
        body_words = set(re.findall(r"[a-z]{3,}", title.group(1).lower()))
        smaller, larger = sorted((fm_words, body_words), key=len)
        matched = sum(
            1 for s in smaller if any(s[:5] == w[: min(len(s), len(w), 5)] for w in larger)
        )
        if smaller and matched < len(smaller) * 0.5:
            errors.append(
                f"Frontmatter domain '{fm_domain}' does not match heading '# {title.group(1).strip()} Persona'"
            )
    return errors


def check_persona_size(persona_path):
    with open(persona_path, encoding="utf-8") as f:
        line_count = sum(1 for _ in f)
    name = os.path.basename(persona_path)
    if line_count < MIN_PERSONA_LINES:
        return [f"{name}: Too short ({line_count} lines, minimum {MIN_PERSONA_LINES})"]
    if line_count > MAX_PERSONA_LINES:
        return [f"{name}: Too long ({line_count} lines, maximum {MAX_PERSONA_LINES})"]
    return []


PROFILE_TYPES = ("eda", "fab", "sourcing")
PROFILE_KEYS = ["profile", "type", "applies_to", "last_verified"]
PROFILE_HEADINGS = ["## Scope", "## Bindings", "## Values", "## Procedure", "## Pitfalls"]
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def is_date(text):
    try:
        return bool(DATE_RE.match(text) and datetime.date.fromisoformat(text))
    except ValueError:
        return False


def check_profile(content, persona_files, profile_metas, own_name=None):
    """Frontmatter, type, targets, base, headings, and a sourced, dated Values table."""
    meta, fm_err = parse_frontmatter(content)
    if fm_err:
        return [f"Frontmatter error: {fm_err}"]
    errors = [f"Frontmatter missing required key: '{k}'" for k in PROFILE_KEYS if not meta.get(k)]
    if meta.get("type") and meta["type"] not in PROFILE_TYPES:
        errors.append(f"type '{meta['type']}' is not one of {', '.join(PROFILE_TYPES)}")
    for target in split_list(meta.get("applies_to", "")):
        if target not in persona_files:
            errors.append(f"applies_to '{target}' does not exist in personas/")
    if meta.get("last_verified") and not is_date(str(meta["last_verified"])):
        errors.append("last_verified must be YYYY-MM-DD")
    base = meta.get("extends")
    if base:
        if base == own_name:
            errors.append("extends points to the profile itself")
        elif base not in profile_metas:
            errors.append(f"extends '{base}' does not exist in profiles/")
        elif profile_metas[base].get("type") != meta.get("type"):
            errors.append(f"extends '{base}' has a different type")
    for heading in PROFILE_HEADINGS:
        if not re.search(r"^" + re.escape(heading) + r"\s*$", content, re.MULTILINE):
            errors.append(f"Missing required heading: '{heading}'")
    rows = table_rows(extract_section(content, "## Values") or "")
    if not rows:
        return errors + ["## Values: add a table with Source and Checked columns"]
    header = [c.lower() for c in rows[0]]
    if "source" not in header or "checked" not in header:
        return errors + ["## Values: table needs Source and Checked columns"]
    if len(rows) < 2:
        errors.append("## Values: table has no rows")
    src, chk = header.index("source"), header.index("checked")
    for row in rows[1:]:
        name = row[0] if row else "?"
        if len(row) <= max(src, chk) or row[src] in ("", "-", "—"):
            errors.append(f"## Values: row '{name}' has no Source")
        elif not is_date(row[chk]):
            errors.append(f"## Values: row '{name}' needs a YYYY-MM-DD Checked date")
    return errors


RESOURCE_COLUMNS = [
    "id",
    "resource",
    "kind",
    "source",
    "license",
    "risk",
    "applies to",
    "use",
    "checked",
]
RESOURCE_KINDS = {"skill", "plugin", "mcp", "cli", "app"}
RESOURCE_RISKS = {"low", "medium", "high"}
RESOURCE_SCOPES = {"any", "personal"}
SOURCE_LINK_RE = re.compile(r"^\[[^\]]+\]\((https://[^)\s]+)\)$")


def check_resources(content, persona_files):
    """Registry rows: unique IDs, known kind and risk, https source, real personas, dated check."""
    rows = table_rows(extract_section(content, "## Registry") or "")
    if not rows or [c.lower() for c in rows[0]] != RESOURCE_COLUMNS:
        return ["## Registry: table header must be " + " | ".join(RESOURCE_COLUMNS)]
    errors, seen = [], set()
    for row in rows[1:]:
        if len(row) != len(RESOURCE_COLUMNS):
            errors.append(f"row '{row[0]}' has {len(row)} cells, expected {len(RESOURCE_COLUMNS)}")
            continue
        rid, name, kind, source, lic, risk, applies, use, checked = row
        if not name:
            errors.append(f"{rid}: Resource is empty")
        if not re.fullmatch(r"R-\d{2,}", rid) or rid in seen:
            errors.append(f"row '{rid}': ID must be a unique R-NN")
        seen.add(rid)
        if kind not in RESOURCE_KINDS:
            errors.append(f"{rid}: kind '{kind}' is not one of {', '.join(sorted(RESOURCE_KINDS))}")
        if not SOURCE_LINK_RE.match(source):
            errors.append(f"{rid}: Source must be a markdown link to an https URL")
        if not lic:
            errors.append(f"{rid}: License is empty (write 'none' if the repository has none)")
        if risk not in RESOURCE_RISKS:
            errors.append(f"{rid}: risk '{risk}' is not one of low, medium, high")
        targets = split_list(applies)
        scopes = [t for t in targets if t in RESOURCE_SCOPES]
        if not targets or (scopes and len(targets) > 1):
            errors.append(f"{rid}: Applies to is 'any', 'personal', or a list of persona files")
        for t in targets:
            if t not in RESOURCE_SCOPES and t not in persona_files:
                errors.append(f"{rid}: Applies to '{t}' does not exist in personas/")
        if not use:
            errors.append(f"{rid}: Use is empty")
        if not is_date(checked):
            errors.append(f"{rid}: Checked must be YYYY-MM-DD")
    return errors


INSTALL_COLUMNS = ["id", "method", "ref", "path"]
SHA_RE = re.compile(r"^[0-9a-f]{40}$")


def check_install_table(content):
    """Every registry ID has one pinned install row; copy rows name a path."""
    ids = [r[0] for r in table_rows(extract_section(content, "## Registry") or "")[1:]]
    rows = table_rows(extract_section(content, "## Install Methods") or "")
    if not rows or [c.lower() for c in rows[0]] != INSTALL_COLUMNS:
        return ["## Install Methods: table header must be " + " | ".join(INSTALL_COLUMNS)]
    errors, seen = [], []
    for row in rows[1:]:
        if len(row) != len(INSTALL_COLUMNS):
            errors.append(f"## Install Methods: row '{row[0]}' has {len(row)} cells, expected 4")
            continue
        rid, method, ref, sub = row
        seen.append(rid)
        if rid not in ids:
            errors.append(f"## Install Methods: {rid} is not in the Registry")
        if method not in ("copy", "manual"):
            errors.append(f"## Install Methods: {rid} method '{method}' is not copy or manual")
        if not SHA_RE.match(ref):
            errors.append(f"## Install Methods: {rid} Ref must be a full 40-character commit SHA")
        if method == "copy" and (
            sub in ("", "-")
            or ".." in sub.split("/")
            or sub.startswith("/")
            or set(sub) & set("\\:")
        ):
            errors.append(
                f"## Install Methods: {rid} copy needs a relative Path inside the repository"
            )
    errors += [f"## Install Methods: {rid} has no install row" for rid in ids if rid not in seen]
    errors += [
        f"## Install Methods: {rid} listed twice"
        for rid in sorted(set(seen))
        if seen.count(rid) > 1
    ]
    return errors


def check_expertise(contents):
    errors = []
    for name in list_profile_files(EXPERTISE_DIR):
        if name not in contents:
            errors.append(f"expertise/{name}: no persona with this name")
            continue
        text = read_text(os.path.join(EXPERTISE_DIR, name))
        found = expertise.check_records(name, text, contents[name]) + check_placeholders(text)
        errors += [f"expertise/{name}: {msg}" for msg in found]
    return errors


def check_registry(registry, persona_files):
    on_disk = set(persona_files)
    errors = [
        f"detection_signals.md references missing personas/{f}"
        for f in sorted(set(registry) - on_disk)
    ]
    errors += [
        f"personas/{f} is not registered in detection_signals.md"
        for f in sorted(on_disk - set(registry))
    ]
    listed_rows = re.findall(
        r"^\|.*\| `personas/([\w.-]+)` \|", read_text(SIGNALS_PATH), re.MULTILINE
    )
    errors += [
        f"detection_signals.md: personas/{f} has {n} rows"
        for f, n in sorted(Counter(listed_rows).items())
        if n > 1
    ]
    labels = Counter(row["label"] for row in registry.values())
    errors += [
        f"detection_signals.md: interface label '{label}' is used by {n} personas"
        for label, n in sorted(labels.items())
        if n > 1
    ]
    errors += [
        f"detection_signals.md: personas/{f} has an empty Interface Label"
        for f, row in sorted(registry.items())
        if not row["label"] or row["label"] == "—"
    ]

    readme = read_text(README_PATH) if os.path.exists(README_PATH) else ""
    errors += [
        f"personas/{f} is not listed in README.md"
        for f in sorted(on_disk)
        if f"(personas/{f})" not in readme
    ]
    count = re.search(r"Domain Expert Personas \((\d+) personas\)", readme)
    if not count or int(count.group(1)) != len(on_disk):
        errors.append(f"README.md persona count is not '({len(on_disk)} personas)'")

    detection = read_text(DETECTION_PATH) if os.path.exists(DETECTION_PATH) else ""
    question = re.search(r"technical domain of this project\? \(e\.g\., (.*?)\)\"", detection)
    listed = {s.strip() for s in question.group(1).split(",")} if question else set()
    errors += [
        f"architecture/00_detection.md Step 1 question does not list '{registry[f]['label']}'"
        for f in sorted(on_disk & set(registry))
        if registry[f]["label"] not in listed
    ]
    return errors


def check_interfaces(contents, registry):
    """Labels must be canonical and resolvable, unique per persona, and symmetric."""
    errors = []
    canonical = {row["label"] for row in registry.values()}
    links = {}
    for pf, content in contents.items():
        targets = []
        for label, _ in iter_interfaces(content):
            target = resolve_domain_to_persona_file(label, registry)
            if target is None:
                errors.append(f"UNRESOLVED: {pf}: interface target '{label}' matches no persona")
                continue
            if label not in canonical:
                errors.append(
                    f"LABEL: {pf}: '{label}' is not canonical, use '{registry[target]['label']}'"
                )
            if target == pf:
                errors.append(f"SELF: {pf}: interface points to itself")
            targets.append(target)
        for target, n in Counter(targets).items():
            if n > 1:
                errors.append(f"DUPLICATE: {pf}: {n} bullets point to {target}, merge them")
        links[pf] = set(targets)

    for source, targets in sorted(links.items()):
        for target in sorted(targets):
            if source not in links.get(target, set()):
                errors.append(
                    f"ASYMMETRY: {source} → {target}, but {target} has no '→ {registry.get(source, {}).get('label', source)}' bullet"
                )
    return errors


def _signal_globs(cell):
    globs = []
    for token in re.findall(r"`([^`]+)`", cell):
        globs += [g.strip() for g in re.split(r",\s*", token) if g.strip()]
    return globs


def _glob_overlap(a, b):
    """Exact duplicates, or one specific pattern matching another. A bare `*.ext` glob
    overlapping a named file is expected: the more specific signal wins (00_detection.md)."""
    if a == b:
        return True
    if EXTENSION_GLOB_RE.fullmatch(a) or EXTENSION_GLOB_RE.fullmatch(b):
        return False
    wild = set("*?[")
    if not (wild & set(a)) and fnmatch.fnmatch(a, b):
        return True
    return not (wild & set(b)) and fnmatch.fnmatch(b, a)


def check_signal_collisions(registry):
    rows = [
        (f"personas/{f}", _signal_globs(row["signals"] + " " + row["weak"]))
        for f, row in sorted(registry.items())
    ]
    errors = []
    for i, (pa, ga) in enumerate(rows):
        for pb, gb in rows[i + 1 :]:
            for a in ga:
                for b in gb:
                    if _glob_overlap(a, b):
                        errors.append(f"Signal '{a}' ({pa}) overlaps '{b}' ({pb})")
    return errors


def check_matrix_sync():
    expected = sync_matrix.render_matrix(*sync_matrix.collect())
    current = read_text(MATRIX_PATH) if os.path.exists(MATRIX_PATH) else ""
    if current != expected:
        return ["CROSS_DOMAIN_MATRIX.md is stale. Run: python scripts/sync_matrix.py"]
    return []


def github_slug(heading):
    slug = heading.strip().lower()
    slug = re.sub(r"[^\w\- ]", "", slug)
    return slug.replace(" ", "-")


def heading_slugs(md_text):
    slugs, seen = set(), Counter()
    for line in strip_fences(md_text).splitlines():
        m = re.match(r"^#{1,6}\s+(.*?)\s*#*\s*$", line)
        if m:
            base = github_slug(re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", m.group(1)))
            slugs.add(base if not seen[base] else f"{base}-{seen[base]}")
            seen[base] += 1
    return slugs


def _markdown_files():
    files, _ = workspace_paths(REPO_ROOT)
    return [os.path.join(REPO_ROOT, f) for f in files if f.endswith(".md")]


def _display_path(path):
    try:
        return os.path.relpath(path, REPO_ROOT).replace(os.sep, "/")
    except ValueError:  # different drive on Windows
        return path


# A link is found by its `](target "title")` part, so its text may be empty, nested, or an image.
_TARGET = r"(<[^<>\n]*>|(?:[^\s()<>]|\([^\s()]*\))+)"
_TITLE = r"""(?:\s+(?:"[^"]*"|'[^']*'|\([^)]*\)))?"""
LINK_RES = (
    re.compile(r"\]\(\s*" + _TARGET + _TITLE + r"\s*\)"),
    re.compile(r"^ {0,3}\[[^\]\n]+\]:\s*" + _TARGET, re.MULTILINE),
    re.compile(r"""<(?:a|img)\b[^>]*?\b(?:href|src)=["']([^"']+)["']"""),
)
MACHINE_PATH_RE = re.compile(
    r"(?<![A-Za-z])[A-Za-z]:[\\/]+\w|file:///\w|(?<![\w.~>])/(?:home|Users)/[a-z]"
)
TEXT_FILES = (".md", ".py", ".toml", ".yml", ".txt")


def link_targets(md):
    prose = strip_comments(strip_code(md))
    return [m.strip("<>") for rx in LINK_RES for m in rx.findall(prose)]


def exists_exactly(path, base):
    """True if path exists with this letter case, also on Windows and macOS."""
    if not os.path.exists(path):
        return False
    stop = os.path.commonpath([path, base])
    while path != stop:
        path, name = os.path.split(path)
        if name not in os.listdir(path):
            return False
    return True


def check_machine_paths(files=None):
    if files is None:
        # Tests need such paths as input.
        files = [
            os.path.join(REPO_ROOT, f)
            for f in workspace_paths(REPO_ROOT)[0]
            if f.endswith(TEXT_FILES) and not f.startswith("scripts/tests/")
        ]
    errors = []
    for path in sorted(files):
        for n, line in enumerate(read_text(path).splitlines(), 1):
            if m := MACHINE_PATH_RE.search(line):
                errors.append(f"{_display_path(path)}:{n}: machine-specific path '{m.group(0)}…'")
    return errors


def check_broken_links(md_files=None):
    errors = []
    md_files = md_files if md_files is not None else _markdown_files()
    slug_cache = {}
    for md_path in sorted(md_files):
        content = read_text(md_path)
        rel = _display_path(md_path)
        for url in link_targets(content):
            if re.match(r"(?!file:)[a-z][a-z0-9+.-]+:", url, re.IGNORECASE):
                continue
            if url.startswith("file:") or re.match(r"[A-Za-z]:", url):
                errors.append(f"{rel}: machine-specific link '{url}'")
                continue
            path_part, _, anchor = url.partition("#")
            target = (
                os.path.abspath(md_path)
                if not path_part
                else os.path.normpath(
                    os.path.join(
                        os.path.abspath(os.path.dirname(md_path)), urllib.parse.unquote(path_part)
                    )
                )
            )
            if not exists_exactly(target, os.path.abspath(os.path.dirname(md_path))):
                errors.append(f"{rel}: broken link '{url}'")
                continue
            if anchor and target.endswith(".md"):
                if target not in slug_cache:
                    slug_cache[target] = heading_slugs(read_text(target))
                if anchor.lower() not in slug_cache[target]:
                    errors.append(f"{rel}: broken anchor '{url}'")
    return errors


def run():
    """Run every check. Returns (errors, warnings) as lists of (category, message)."""
    errors, warnings = [], []
    registry = load_registry(SIGNALS_PATH)
    if not registry:
        return [("CONFIG", f"{SIGNALS_PATH} not found or has no persona rows")], []
    compliance_ids = canonical_compliance_ids(read_text(COMPLIANCE_PATH))
    persona_files = list_persona_files(PERSONAS_DIR)
    contents = {pf: read_text(os.path.join(PERSONAS_DIR, pf)) for pf in persona_files}

    for pf, content in contents.items():
        for category, found in (
            ("TEMPLATE", check_template_integrity(content)),
            ("INHERITS", check_inherits(content, persona_files, pf)),
            ("PLACEHOLDER", check_placeholders(content)),
            ("CONSISTENCY", check_frontmatter_body_consistency(content)),
            ("COMPLIANCE", check_compliance_ids(content, compliance_ids)),
            ("DEPTH", check_depth(content)),
            ("BULLET", check_bullet_shape(content)),
        ):
            errors += [(category, f"personas/{pf}: {msg}") for msg in found]
        warnings += [("SIZE", w) for w in check_persona_size(os.path.join(PERSONAS_DIR, pf))]

    profile_files = list_profile_files(PROFILES_DIR)
    profile_texts = {f: read_text(os.path.join(PROFILES_DIR, f)) for f in profile_files}
    profile_metas = {f: parse_frontmatter(t)[0] or {} for f, t in profile_texts.items()}
    for pf, content in profile_texts.items():
        found = check_profile(content, persona_files, profile_metas, pf) + check_placeholders(
            content
        )
        errors += [("PROFILE", f"profiles/{pf}: {msg}") for msg in found]

    if os.path.exists(RESOURCES_PATH):
        resources_md = read_text(RESOURCES_PATH)
        found = check_resources(resources_md, persona_files) + check_install_table(resources_md)
        errors += [("RESOURCES", f"resources.md: {msg}") for msg in found]

    errors += [("EXPERTISE", e) for e in check_expertise(contents)]
    errors += [("REGISTRY", e) for e in check_registry(registry, persona_files)]
    errors += [("INTERFACE", e) for e in check_interfaces(contents, registry)]
    errors += [("SIGNALS", e) for e in check_signal_collisions(registry)]
    errors += [("MATRIX", e) for e in check_matrix_sync()]
    errors += [("LINK", e) for e in check_broken_links()]
    errors += [("PATH", e) for e in check_machine_paths()]
    return errors, warnings


def main(argv=None):
    setup_utf8()
    argparse.ArgumentParser(description=__doc__).parse_args(argv)
    print("🛡️  Archon manifesto validator")
    errors, warnings = run()
    for category, msg in warnings:
        print(f"  ⚠️  {category}: {msg}")
    for category, msg in errors:
        print(f"  ❌ {category}: {msg}")
    counts = Counter(c for c, _ in errors)
    if errors:
        summary = ", ".join(f"{c}={n}" for c, n in sorted(counts.items()))
        print(f"\n❌ {len(errors)} error(s): {summary}")
        return 1
    print(f"\n✅ Manifesto is clean ({len(warnings)} warning(s)).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
