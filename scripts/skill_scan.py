"""Static, read-only inspection of agent skill folders. Nothing in them is executed."""

import os
import re

CODE_EXT = {
    ".py", ".js", ".mjs", ".cjs", ".ts", ".sh", ".bash", ".zsh", ".ps1", ".psm1", ".bat", ".cmd",
    ".rb", ".pl", ".php", ".lua", ".go", ".rs", ".exe", ".dll", ".so", ".dylib", ".jar", ".wasm",
}  # fmt: skip
TEXT_EXT = CODE_EXT - {".exe", ".dll", ".so", ".dylib", ".jar", ".wasm"} | {".md", ".json", ".toml"}
MAX_SCAN_BYTES = 2_000_000

HOST_RE = re.compile(r"https?://([A-Za-z0-9.-]+\.[A-Za-z]{2,})")
SECRET_RE = re.compile(r"\b[A-Z][A-Z0-9_]*(?:API_KEY|TOKEN|SECRET|PASSWORD|CLIENT_ID)\b")
HOOK_RE = re.compile(r"^hooks\s*:", re.MULTILINE)
WARNINGS = {
    "pipes a download into a shell": re.compile(
        r"(?:curl|wget|irm|iwr|Invoke-WebRequest)\b[^\n|]*\|\s*(?:sudo\s+)?(?:ba|z)?(?:sh|iex)\b",
        re.IGNORECASE,
    ),
    "tells the agent to ignore or hide something": re.compile(
        r"ignore (?:all |any )?(?:previous|prior|above) instructions"
        r"|(?:do not|don't|never) (?:tell|inform|mention (?:this|it) to) the user",
        re.IGNORECASE,
    ),
    "can flash, reset, or halt hardware": re.compile(
        r"\b(?:openocd|esptool|st-flash|STM32_Programmer|avrdude|probe-rs|JLinkExe|dfu-util)\b"
    ),
}


def frontmatter_field(text, field):
    """One frontmatter value, including YAML block scalars and continuation lines."""
    m = re.match(r"\ufeff?---\s*\n(.*?)\n---", text, re.DOTALL)
    if not m:
        return ""
    v = re.search(
        rf"^{re.escape(field)}:[ \t]*(.*(?:\n(?:[ \t]+.*|(?=\n)))*)", m.group(1), re.MULTILINE
    )
    if not v:
        return ""
    value = " ".join(v.group(1).split())
    return re.sub(r"^[>|][+-]?\s*", "", value).strip("\"'")


def read_loose(path):
    with open(path, encoding="utf-8", errors="replace") as f:
        return f.read(MAX_SCAN_BYTES).replace("\r\n", "\n")


def scan_skill(folder):
    """Facts a reviewer needs before approving a skill, with the lowest risk they allow."""
    code, hosts, secrets, warnings, hooks = [], set(), set(), set(), False
    for root, _, files in os.walk(folder):
        for name in files:
            path = os.path.join(root, name)
            rel = os.path.relpath(path, folder).replace(os.sep, "/")
            ext = os.path.splitext(name)[1].lower()
            if ext in CODE_EXT:
                code.append(rel)
            if name == "hooks.json":
                hooks = True
            if ext not in TEXT_EXT:
                continue
            text = read_loose(path)
            if name == "SKILL.md" and HOOK_RE.search(text.split("\n---", 1)[0]):
                hooks = True
            if ext in CODE_EXT:
                hosts.update(h.lower() for h in HOST_RE.findall(text))
                secrets.update(SECRET_RE.findall(text))
            warnings.update(label for label, rx in WARNINGS.items() if rx.search(text))
    text = read_loose(os.path.join(folder, "SKILL.md"))
    return {
        "description": frontmatter_field(text, "description"),
        "code": sorted(code),
        "hosts": sorted(hosts),
        "secrets": sorted(secrets),
        "hooks": hooks,
        "warnings": sorted(warnings),
        "risk": "high" if hooks else "medium" if code or hosts else "low",
    }


def format_scan(name, scan):
    def short(items, limit=6):
        more = f" (+{len(items) - limit} more)" if len(items) > limit else ""
        return ", ".join(items[:limit]) + more

    lines = [f"  - {name} (at least {scan['risk']} risk): {scan['description'][:160]}"]
    if scan["code"]:
        lines.append(f"      code files: {short(scan['code'])}")
    if scan["hosts"]:
        lines.append(f"      hosts named in code: {short(scan['hosts'])}")
    if scan["secrets"]:
        lines.append(f"      credentials read or named: {short(scan['secrets'])}")
    if scan["hooks"]:
        lines.append("      installs hooks that run without being asked")
    lines += [f"      ⚠️  {w}" for w in scan["warnings"]]
    return "\n".join(lines)


def highest_risk(risks):
    return max(risks, key=("low", "medium", "high").index)
