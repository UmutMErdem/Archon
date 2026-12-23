"""Static, read-only inspection of agent skill folders. Nothing in them is executed."""

import codecs
import os
import re

CODE_EXT = {
    ".py", ".js", ".mjs", ".cjs", ".ts", ".sh", ".bash", ".zsh", ".ps1", ".psm1", ".bat", ".cmd",
    ".rb", ".pl", ".php", ".lua", ".go", ".rs", ".exe", ".dll", ".so", ".dylib", ".jar", ".wasm",
    ".pyw", ".fish", ".vbs", ".jsx", ".tsx", ".mts", ".cts", ".msi", ".com", ".scr",
}  # fmt: skip
BINARY_EXT = {".exe", ".dll", ".so", ".dylib", ".jar", ".wasm", ".msi", ".com", ".scr"}
TEXT_EXT = CODE_EXT - BINARY_EXT | {".md", ".json", ".toml"}
MAX_SCAN_BYTES = 2_000_000

# The host is what follows user info: `https://github.com@evil.example` goes to evil.example.
HOST_RE = re.compile(
    r"https?://(?:[^\s/@\"'<>]*@)?((?!127\.)(?:\d{1,3}\.){3}\d{1,3}|[A-Za-z0-9.-]+\.[A-Za-z]{2,})"
)
SECRET_RE = re.compile(r"\b[A-Z][A-Z0-9_]*(?:API_KEY|TOKEN|SECRET|PASSWORD|CLIENT_ID)\b")
HOOK_RE = re.compile(r"^hooks\s*:", re.MULTILINE)
# Escape sequences and text-direction marks could hide or forge what the user is asked to approve.
CONTROL_RE = re.compile(r"[\x00-\x08\x0b-\x1f\x7f-\x9f\u200e\u200f\u202a-\u202e\u2066-\u2069]")
_FETCH = r"(?:curl|wget|irm|iwr|Invoke-WebRequest|Invoke-RestMethod)\b"
WARNINGS = {
    # An interpreter counts only when it reads its program from the pipe (`python3 -`), not when it
    # filters data (`python3 -m json.tool`). The bounded gaps keep minified lines fast.
    "pipes a download into a shell": re.compile(
        _FETCH + r"[^\n|]{0,300}\|\s*(?:sudo\s+(?:-\S+\s+)*)?"
        r"(?:(?:ba|z|da|fi)?sh\b|iex\b|Invoke-Expression\b"
        r"|(?:python3?|node|perl|ruby)[ \t]*(?:-(?=\s|$)|$|[\"'`)]))"
        r"|(?:\b(?:(?:ba|z|da)?sh|source|eval|iex|Invoke-Expression)\b)[^\n]{0,40}?"
        r"(?:<\(|\$\(|`|\()\s*" + _FETCH,
        re.IGNORECASE | re.MULTILINE,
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
TOO_LARGE = "has a file too large to scan completely"
HIGH_RISK = {
    "tells the agent to ignore or hide something",
    "can flash, reset, or halt hardware",
    TOO_LARGE,
}


def plain(text):
    """Third-party text without characters that control a terminal."""
    return CONTROL_RE.sub("", text)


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
    with open(path, "rb") as f:
        raw = f.read(MAX_SCAN_BYTES)
    utf16 = raw.startswith((codecs.BOM_UTF16_LE, codecs.BOM_UTF16_BE))
    return raw.decode("utf-16" if utf16 else "utf-8", errors="replace").replace("\r\n", "\n")


def has_shebang(path):
    with open(path, "rb") as f:
        return f.read(2) == b"#!"


def scan_skill(folder):
    """Facts a reviewer needs before approving a skill, with the lowest risk they allow."""
    code, hosts, secrets, warnings, hooks = [], set(), set(), set(), False
    for root, _, files in os.walk(folder):
        for name in files:
            path = os.path.join(root, name)
            rel = os.path.relpath(path, folder).replace(os.sep, "/")
            ext = os.path.splitext(name)[1].lower()
            is_code = ext in CODE_EXT or has_shebang(path)
            if is_code:
                code.append(rel)
            if name == "hooks.json":
                hooks = True
            if ext not in TEXT_EXT and (ext in BINARY_EXT or not is_code):
                continue
            if os.path.getsize(path) > MAX_SCAN_BYTES:
                warnings.add(TOO_LARGE)
            text = read_loose(path)
            if name == "SKILL.md" and HOOK_RE.search(text.split("\n---", 1)[0]):
                hooks = True
            if is_code:
                hosts.update(h.lower() for h in HOST_RE.findall(text))
                secrets.update(SECRET_RE.findall(text))
            warnings.update(label for label, rx in WARNINGS.items() if rx.search(text))
    text = read_loose(os.path.join(folder, "SKILL.md"))
    if hooks or warnings & HIGH_RISK:
        risk = "high"
    else:
        risk = "medium" if code or hosts or warnings else "low"
    return {
        "description": frontmatter_field(text, "description"),
        "code": sorted(code),
        "hosts": sorted(hosts),
        "secrets": sorted(secrets),
        "hooks": hooks,
        "warnings": sorted(warnings),
        "risk": risk,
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
    return "\n".join(plain(line.replace("\n", " ")) for line in lines)


def highest_risk(risks):
    return max(risks, key=("low", "medium", "high").index)
