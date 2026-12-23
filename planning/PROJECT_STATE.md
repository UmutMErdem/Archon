# PROJECT_STATE.md
> Last updated: 2026-12-23. Source of truth: actual code.

## Version & platform
| Param | Value |
|---|---|
| Version | v0.1.0 (tagged 2026-10-14) |
| Platform | Markdown manifesto + Python 3.10–3.14 scripts (stdlib runtime) |
| Build status | ✅ black, ruff, pytest (~97 % coverage), `sync_matrix.py --check`, `validate_manifesto.py` |

## Architecture
- AI agents read [architecture.md](../architecture.md) → `architecture/00_detection.md` … `rules.md`, then load personas.
- 31 personas (30–400 lines, D-009), each with Hard Rules, Detect/Fix pitfalls, and sourced budget references (D-008). Generic audit rules from the PCB design guide live in the engine (D-010).
- `profiles/` binds personas to an EDA tool, fabricator, or sourcing region with dated, sourced values (D-011); loaded in Phase 0 Step 2b.
- [resources.md](../resources.md) lists verified third-party agent resources with risk and target personas (D-012); recommended in Phase 0 Step 2c, never installed without approval; `install_resource.py` installs pinned skill files after confirmation (D-013), single skills with `--skill` (D-014). `find_resource.py` finds skills by need across installed skills, resources.md, and GitHub, for any agent (D-015).
- [detection_signals.md](../detection_signals.md) is the persona registry (signals, domain, file, interface label).
- `scripts/archon_core.py` is shared by every script; `validate_manifesto.py` enforces all cross-file contracts.
- `scripts/team.py` runs work with one agent up to a department, sized by independent tasks, with a model per level (D-018).
- `scripts/memory.py` keeps one note per connected project in a folder the user chose and can sync it through Claude Code hooks (D-017).
- `scripts/autostart.py` starts Archon in every new Claude Code session through user-level hooks (D-019).
- `expertise/` holds checked persona rules and lessons; `scripts/expertise.py` is its only writer and also loads personas by tier (D-016).
- `sync_matrix.py` is the only writer of [CROSS_DOMAIN_MATRIX.md](../CROSS_DOMAIN_MATRIX.md).
- `bootstrap_target.py`, `detect_domain.py`, `graphify_helper.py` operate on target projects.

## Open items
- None. All milestones M-001…M-018 are done: [ROADMAP.md](ROADMAP.md)
- All KI-001…KI-051 and F-01…F-23 are closed: [KNOWN_ISSUES.md](KNOWN_ISSUES.md), [OPTIMIZATIONS.md](OPTIMIZATIONS.md)
