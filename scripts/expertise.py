"""Load a persona economically, and record what real use proves right, wrong, or missing in it.

Records live in expertise/<persona>.md. This script never edits a persona: a proven correction or
lesson enters the persona only as a reviewed change that the user approved.
"""

import argparse
import datetime
import hashlib
import os
import re
import subprocess
import sys

from archon_core import (
    EXPERTISE_DIR,
    PERSONAS_DIR,
    extract_section,
    list_persona_files,
    parse_frontmatter,
    read_text,
    section_bullets,
    setup_utf8,
    table_rows,
    write_text,
)

LESSON_COLUMNS = ["ID", "Status", "Topic", "Lesson", "Check", "Source", "Projects", "Updated"]
CLAIM_COLUMNS = ["Claim", "Result", "Rule", "Note", "Source", "Checked"]
STATUSES = ("candidate", "verified", "rejected")
RESULTS = ("confirmed", "wrong", "unsourced")
# Always shown. Everything else in a Tier 2 persona is listed by title and read by topic.
CORE_HEADINGS = ("## Expert Role", "## Hard Rules", "## Cross-Domain Interfaces")
CLAIM_HEADINGS = (
    "## Hard Rules",
    "### Detailed Specifications",
    "### Performance Budget",
    "### Domain-Specific Sections",
    "## Compliance & Standards",
    "## Common Pitfalls",
    "## Domain-Specific Testing",
)
INDEX_HEADINGS = CLAIM_HEADINGS[1:] + ("## Recommended Toolchain",)
MAX_LESSONS = 30
RECHECK_DAYS = 365
MIN_PROJECTS = 2
SOURCE_RE = re.compile(r"https://\S+")
TITLE_RE = re.compile(r"\*\*(?!MUST\*\*|NEVER\*\*)([^*]+?):?\*\*")
SEVERITY_ORDER = ("critical", "high", "medium", "low")


def claim_key(bullet):
    """Changes with the wording, so a reworded rule counts as unchecked again."""
    return hashlib.sha256(" ".join(bullet.split()).encode()).hexdigest()[:8]


def title_of(bullet):
    m = TITLE_RE.match(bullet)
    text = m.group(1) if m else re.sub(r"[*`]", "", bullet)
    return text if len(text) <= 70 else text[:69].rstrip() + "…"


def persona_claims(content):
    """{key: (heading, bullet)} for every rule that can be right or wrong."""
    return {claim_key(b): (h, b) for h in CLAIM_HEADINGS for b in section_bullets(content, h)}


def load_records(persona, folder=None):
    """(lessons, claims) as lists of dicts keyed by lowercase column name."""
    path = os.path.join(folder or EXPERTISE_DIR, persona)
    text = read_text(path) if os.path.exists(path) else ""

    def rows(heading, columns):
        table = table_rows(extract_section(text, heading) or "")[1:]
        keys = [c.lower() for c in columns]
        return [
            {k: c.replace("\\|", "|") for k, c in zip(keys, r, strict=False)}
            for r in table
            if len(r) == len(keys)
        ]

    return rows("## Lessons", LESSON_COLUMNS), rows("## Checked Claims", CLAIM_COLUMNS)


def render_records(persona, lessons, claims):
    def table(columns, rows):
        out = ["| " + " | ".join(columns) + " |", "|" + "---|" * len(columns)]
        for r in rows:
            cells = [re.sub(r"(?<!\\)\|", r"\\|", r[c.lower()]) for c in columns]
            out.append("| " + " | ".join(cells) + " |")
        return out

    return "\n".join(
        [
            f"# Expertise: {persona}",
            "",
            f"> Written by `scripts/expertise.py` for [{persona}](../personas/{persona}).",
            "> Rules: [07_expertise.md](../architecture/07_expertise.md).",
            "",
            "## Lessons",
            *table(LESSON_COLUMNS, lessons),
            "",
            "## Checked Claims",
            *table(CLAIM_COLUMNS, claims),
            "",
        ]
    )


def save_records(persona, lessons, claims):
    os.makedirs(EXPERTISE_DIR, exist_ok=True)
    write_text(
        os.path.join(EXPERTISE_DIR, persona),
        render_records(persona, lessons, sorted(claims, key=lambda c: (c["result"], c["claim"]))),
    )


def project_id(target):
    """Anonymous but stable: this repository may be public and must not name the user's projects."""
    done = subprocess.run(
        ["git", "rev-list", "--max-parents=0", "HEAD"],
        cwd=target,
        capture_output=True,
        text=True,
        check=False,
    )
    roots = sorted(done.stdout.split()) if done.returncode == 0 else []
    seed = roots[0] if roots else os.path.normcase(os.path.realpath(target))
    return hashlib.sha256(seed.encode()).hexdigest()[:8]


def lesson_is_proven(lesson):
    projects = [p for p in lesson["projects"].split(", ") if p]
    return bool(SOURCE_RE.fullmatch(lesson["source"])) or len(projects) >= MIN_PROJECTS


def is_overdue(claim, today):
    age = today - datetime.date.fromisoformat(claim["checked"])
    return age.days > RECHECK_DAYS


def next_claims(content, claims, today):
    """Rules to check first: those that state a number (they can be plainly wrong), most severe first."""
    done = {c["claim"] for c in claims if not is_overdue(c, today)}

    def order(item):
        bullet = item[1][1]
        m = re.search(r"→ (\w+)$", bullet)
        rank = SEVERITY_ORDER.index(m.group(1)) if m and m.group(1) in SEVERITY_ORDER else 4
        return not re.search(r"\d", bullet), rank

    return sorted(((k, v) for k, v in persona_claims(content).items() if k not in done), key=order)


def bullet_line(bullet, claims):
    row = claims.get(claim_key(bullet))
    if row and row["result"] == "wrong":
        return f"- ~~{bullet}~~ **WRONG, use instead:** {row['note']} ({row['source']})"
    if row and row["result"] == "unsourced":
        return f"- {bullet} [estimate: no primary source found]"
    return f"- {bullet}"


def format_persona(persona, tier=2, topics=()):
    content = read_text(os.path.join(PERSONAS_DIR, persona))
    lessons, claim_rows = load_records(persona)
    claims = {c["claim"]: c for c in claim_rows}
    words = [t.lower() for t in topics]

    def wanted(heading, bullet):
        return any(w in heading.lower() or w in title_of(bullet).lower() for w in words)

    out = [f"# {persona}" + (f" (topics: {', '.join(topics)})" if topics else f" (Tier {tier})")]
    if topics:
        hits = [(h, b) for h in INDEX_HEADINGS for b in section_bullets(content, h) if wanted(h, b)]
        for heading in dict.fromkeys(h for h, _ in hits):
            out += ["", heading, *(bullet_line(b, claims) for h, b in hits if h == heading)]
    elif tier == 1:
        body = re.split(r"^---[ \t]*$", content, maxsplit=2, flags=re.MULTILINE)[-1].strip()
        for line in body.splitlines():
            out.append(bullet_line(line[2:].strip(), claims) if line.startswith("- ") else line)
    else:
        inherits = (parse_frontmatter(content)[0] or {}).get("inherits")
        if isinstance(inherits, dict):
            out.append(f"Inherits: {inherits.get('base')}. Overrides: {inherits.get('overrides')}")
        for heading in CORE_HEADINGS:
            body = (extract_section(content, heading) or "").strip()
            out += ["", heading]
            out += [
                bullet_line(line[2:].strip(), claims) if line.startswith("- ") else line
                for line in body.splitlines()
            ]
        out += ["", "## Further topics (titles only; read one with `--topic <text>`)"]
        for heading in INDEX_HEADINGS:
            titles = [title_of(b) for b in section_bullets(content, heading)]
            out.append(f"- {heading.lstrip('# ')}: {' · '.join(titles)}")

    shown = [
        x
        for x in lessons
        if x["status"] != "rejected"
        and (not words or any(w in f"{x['topic']} {x['lesson']}".lower() for w in words))
    ]
    if shown:
        out += ["", "## Lessons from earlier projects"]
        for x in sorted(shown, key=lambda x: x["status"] != "verified"):
            tag = "verified" if x["status"] == "verified" else "hypothesis, test before use"
            out.append(f"- {x['id']} [{tag}] {x['topic']}: {x['lesson']} Check: {x['check']}")
    return "\n".join(out) + "\n", bool(topics) and len(out) == 1


def check_records(persona, text, content):
    """Validator findings for one expertise file."""
    errors = []
    lessons, claims = [], []
    for heading, columns, rows in (
        ("## Lessons", LESSON_COLUMNS, lessons),
        ("## Checked Claims", CLAIM_COLUMNS, claims),
    ):
        table = table_rows(extract_section(text, heading) or "")
        if not table or table[0] != columns:
            errors.append(f"{heading}: table header must be {' | '.join(columns)}")
            continue
        for row in table[1:]:
            if len(row) == len(columns):
                rows.append(dict(zip([c.lower() for c in columns], row, strict=True)))
            else:
                errors.append(f"{heading}: row '{row[0]}' needs {len(columns)} cells")

    seen = set()
    for x in lessons:
        if not re.fullmatch(r"L-\d{2,}", x["id"]) or x["id"] in seen:
            errors.append(f"{x['id']}: ID must be a unique L-NN")
        seen.add(x["id"])
        if x["status"] not in STATUSES:
            errors.append(f"{x['id']}: status is not one of {', '.join(STATUSES)}")
        if not all(x[k] for k in ("topic", "lesson", "check", "source")):
            errors.append(f"{x['id']}: topic, lesson, check, and source are required")
        if x["status"] == "verified" and not lesson_is_proven(x):
            errors.append(f"{x['id']}: verified needs an https source or {MIN_PROJECTS} projects")
        if not valid_date(x["updated"]):
            errors.append(f"{x['id']}: Updated must be YYYY-MM-DD")
    active = sum(x["status"] != "rejected" for x in lessons)
    if active > MAX_LESSONS:
        errors.append(f"{active} active lessons, at most {MAX_LESSONS}: promote or reject some")

    known, seen = persona_claims(content), set()
    for c in claims:
        if c["claim"] not in known:
            errors.append(
                f"claim {c['claim']}: the rule changed or is gone, run "
                f"python scripts/expertise.py prune {persona}"
            )
        if c["claim"] in seen:
            errors.append(f"claim {c['claim']}: listed twice")
        seen.add(c["claim"])
        if c["result"] not in RESULTS:
            errors.append(f"claim {c['claim']}: result is not one of {', '.join(RESULTS)}")
        if c["result"] != "unsourced" and not SOURCE_RE.fullmatch(c["source"]):
            errors.append(f"claim {c['claim']}: needs an https primary source")
        if c["result"] != "confirmed" and not c["note"]:
            errors.append(f"claim {c['claim']}: needs a note")
        if not valid_date(c["checked"]):
            errors.append(f"claim {c['claim']}: Checked must be YYYY-MM-DD")
    return errors


def valid_date(text):
    try:
        return datetime.date.fromisoformat(text).isoformat() == text
    except ValueError:
        return False


def cmd_load(args, _today):
    text, empty = format_persona(args.persona, args.tier, args.topic)
    print(text, end="")
    if empty:
        print("No topic matched; run without --topic to list them.")
    return 1 if empty else 0


def cmd_status(args, today):
    for persona in [args.persona] if args.persona else list_persona_files():
        lessons, claims = load_records(persona)
        if not args.persona and not lessons and not claims:
            continue
        rules = persona_claims(read_text(os.path.join(PERSONAS_DIR, persona)))
        current = [c for c in claims if c["claim"] in rules]
        count = {s: sum(x["status"] == s for x in lessons) for s in STATUSES}
        result = {r: sum(c["result"] == r for c in current) for r in RESULTS}
        overdue = sum(is_overdue(c, today) for c in current)
        print(
            f"{persona}: {len(current)}/{len(rules)} rules checked "
            f"({result['confirmed']} confirmed, {result['wrong']} wrong, "
            f"{result['unsourced']} unsourced, {overdue} overdue); lessons: "
            f"{count['verified']} verified, {count['candidate']} candidate, "
            f"{count['rejected']} rejected"
        )
        for c in current:
            if c["result"] == "wrong":
                print(f"  correct in the persona: {c['claim']} {c['rule']}: {c['note']}")
        for x in lessons:
            if x["status"] == "verified":
                print(f"  ready to promote: {x['id']} {x['lesson']}")
    return 0


def cmd_next(args, today):
    content = read_text(os.path.join(PERSONAS_DIR, args.persona))
    for key, (heading, bullet) in next_claims(content, load_records(args.persona)[1], today)[
        : args.limit
    ]:
        print(f"{key} [{heading.lstrip('# ')}] {bullet}")
    return 0


def cmd_check(args, today):
    lessons, claims = load_records(args.persona)
    rules = persona_claims(read_text(os.path.join(PERSONAS_DIR, args.persona)))
    if args.claim not in rules:
        raise ValueError(f"no rule has the key {args.claim}; list keys with `next`")
    if args.result != "unsourced" and not SOURCE_RE.fullmatch(args.source):
        raise ValueError("--source must be the https address of a primary source")
    if args.result != "confirmed" and not args.note:
        raise ValueError("--note is required: the correct value, or where you searched")
    row = {
        "claim": args.claim,
        "result": args.result,
        "rule": title_of(rules[args.claim][1]),
        "note": args.note,
        "source": args.source,
        "checked": today.isoformat(),
    }
    save_records(args.persona, lessons, [c for c in claims if c["claim"] != args.claim] + [row])
    print(f"✅ {args.persona} {args.claim}: {args.result}")
    return 0


def cmd_lesson(args, today):
    lessons, claims = load_records(args.persona)
    if args.id:
        lesson = next((x for x in lessons if x["id"] == args.id), None)
        if not lesson:
            raise ValueError(f"{args.id} does not exist in expertise/{args.persona}")
    else:
        if not all((args.topic, args.lesson, args.check, args.source)):
            raise ValueError("a new lesson needs --topic, --lesson, --check, and --source")
        numbers = [int(x["id"][2:]) for x in lessons]
        lesson = {"id": f"L-{max(numbers, default=0) + 1:02d}", "status": "", "projects": ""}
        lessons.append(lesson)
    for field in ("topic", "lesson", "check", "source"):
        if getattr(args, field):
            lesson[field] = getattr(args, field)
    if args.target:
        if not os.path.isdir(args.target):
            raise ValueError(f"--target does not exist: {args.target}")
        projects = [p for p in lesson["projects"].split(", ") if p]
        lesson["projects"] = ", ".join(dict.fromkeys([*projects, project_id(args.target)]))
    if args.reject:
        lesson["status"], lesson["source"] = "rejected", args.reject
    else:
        lesson["status"] = "verified" if lesson_is_proven(lesson) else "candidate"
    lesson["updated"] = today.isoformat()
    if sum(x["status"] != "rejected" for x in lessons) > MAX_LESSONS:
        raise ValueError(f"{MAX_LESSONS} active lessons already: promote or reject one first")
    save_records(args.persona, lessons, claims)
    print(f"✅ {args.persona} {lesson['id']}: {lesson['status']}")
    return 0


def cmd_prune(args, _today):
    lessons, claims = load_records(args.persona)
    rules = persona_claims(read_text(os.path.join(PERSONAS_DIR, args.persona)))
    kept = [c for c in claims if c["claim"] in rules]
    lessons = [x for x in lessons if x["id"] not in args.promoted]
    save_records(args.persona, lessons, kept)
    print(f"✅ {args.persona}: {len(claims) - len(kept)} outdated check(s) removed")
    return 0


def build_parser():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)

    def add(name, func, text, optional=False):
        p = sub.add_parser(name, help=text, description=text)
        p.add_argument("persona", nargs="?" if optional else None, help="e.g. embedded_iot.md")
        p.set_defaults(func=func)
        return p

    p = add("load", cmd_load, "Print a persona for its tier, with corrections and lessons")
    p.add_argument("--tier", type=int, choices=(1, 2), default=2)
    p.add_argument("--topic", action="append", default=[], help="Text in a topic title; repeatable")
    add("status", cmd_status, "Show how much of a persona is checked, and what to promote", True)
    p = add("next", cmd_next, "List the rules to check first, with their keys")
    p.add_argument("--limit", type=int, default=5)
    p = add("check", cmd_check, "Record the result of checking one rule at a primary source")
    p.add_argument("claim", help="Key from `next`")
    p.add_argument("result", choices=RESULTS)
    p.add_argument("--source", default="-", help="https address of the primary source")
    p.add_argument("--note", default="", help="Correct value, or where you searched")
    p = add("lesson", cmd_lesson, "Add a lesson, or add evidence to one with --id")
    p.add_argument("--id")
    for name in ("topic", "lesson", "check", "source"):
        p.add_argument(f"--{name}")
    p.add_argument("--target", help="Project where it was reproduced; stored as an anonymous ID")
    p.add_argument(
        "--reject", metavar="REASON", help="Keep it as disproved, so it is not relearned"
    )
    p = add("prune", cmd_prune, "Drop checks of reworded rules, and lessons now in the persona")
    p.add_argument("--promoted", action="append", default=[], metavar="L-NN")
    return parser


def main(argv=None):
    setup_utf8()
    args = build_parser().parse_args(argv)
    if args.persona and not args.persona.endswith(".md"):
        args.persona += ".md"
    try:
        if args.persona and args.persona not in list_persona_files():
            raise ValueError(f"personas/{args.persona} does not exist")
        for name, value in vars(args).items():
            if isinstance(value, str) and re.search(r"[\r\n]", value):
                raise ValueError(f"{name} must be one line")
        return args.func(args, datetime.date.today())
    except (OSError, ValueError) as e:
        print(f"❌ {e}")
        return 2


if __name__ == "__main__":
    sys.exit(main())
