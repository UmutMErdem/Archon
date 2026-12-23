# Changelog

All notable changes to Archon are documented here. Format: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased]

### Added
- `scripts/autostart.py`: automatic start. `install` adds user-level Claude Code hooks, so every new session begins with a short Archon briefing and the project's memory; `show` prints the briefing for other agents (D-019).
- Phase 1 and `scripts/team.py`: agent teams with levels (director, team lead, senior, mid, junior). The plan decides the size, the main model leads and reviews, smaller models take smaller tasks, and a stuck task moves up a level (D-018).
- Phase 0.9 and `scripts/memory.py`: persistent memory in a folder of plain Markdown notes. It loads at the start of a session, follows the project's documents, and saves lasting facts; Claude Code can run it automatically through hooks. Phase 0 and `bootstrap_target.py` ask for it once, with an Obsidian vault as one option, and keep a refusal (D-017).
- Phase 0.8 and `scripts/expertise.py`: personas specialize through rules checked at primary sources and lessons proven in projects; changes to a persona need the user's approval (D-016).
- Persona `application_engineering.md` (application engineering and technical sales, 31 personas in total) with reciprocal interfaces in eight personas and its standards in `compliance.md`; MiroFish reviewed and added under "Not listed" in `resources.md`.
- `resources.md`: R-84 to R-93 (SkillSpector, Turkish Anti-AI Skill, Obsidian Skills, Rust Skills, Go Skills, KubeShark, Compose Performance Skills, Ghidra MCP, FreeCAD Robust MCP, TIA Portal MCP) from a review of the 1000 most viewed skills on a public ranking; three more candidates under "Not listed".
- `resources.md`: R-78 to R-83 (Academic Research Skills, Arena, Task Observer, Supabase MCP, Unlimited OCR, Frugon) from transcripts of 48 short videos; outdated reasons under "Not listed" corrected.
- `scripts/find_resource.py`: finds skills for a need among installed skills, `resources.md`, and GitHub; `--inspect` scans a repository without running it (`scripts/skill_scan.py`). Phase 0 Step 2c now has the agent search by itself (D-015).
- `install_resource.py`: `--agent` and `--scope` for the skill folders of different agents, `--repo` / `--ref` for repositories outside `resources.md` (D-015).
- CI runs on Windows and macOS as well as Linux.
- `resources.md`: 37 resources (R-41 to R-77), among them KiCad review, bare-metal and FreeRTOS guides, embedded debugger and serial MCP servers, text-to-CAD, and fresh-eyes design review; more rejected candidates with reasons (D-014).
- `install_resource.py --skill <name>`: install single skills of a collection (D-014).
- `llm_applications.md`: judge calibration and red-team-on-deploy Hard Rules; pitfalls for uncalibrated judges, untested provider failover, lost agent state, and multi-hop retrieval. `ai_ml.md`: distillation pitfall.
- `scripts/install_resource.py` and the Install Methods table in `resources.md`: every resource pinned to a commit; skill resources are installed after a per-resource confirmation without running their code, the rest are manual from the pinned README (D-013).
- `resources.md`: registry of 40 verified third-party agent resources with risk level and target personas; recommended in Phase 0 Step 2c and installed only with the user's approval; validator category RESOURCES (D-012).
- `profiles/` with `PROFILE_TEMPLATE.md`: tool, vendor, and region bindings (D-011). Shipped: `eda_kicad.md`, `fab_jlcpcb.md`, `sourcing_base.md` (procedure and procurement workbook), `sourcing_tr.md`. Phase 0 Step 2b loads them; validator category PROFILE; `bootstrap_target.py --profile`.
- `hardware_design.md`: schematic conventions, schematic equivalence, design rule tests, independent calculation check, layer connectivity report, release manifest.
- Engine rules from the PCB design guide (D-010): evidence tags `[verified]` / `[hypothesis]` / `[estimate]`, absolute dates, justified not-applicable verdicts, rule traceability (`rules.md`); source precedence and explicit-only approval (`05_orchestration.md`); supersede-not-delete and session handoff (`06_maintenance.md`, `files_spec.md`).
- `hardware_design.md`: source-document gate, stack-up, material, PDN and grounding, interface electrical reference, EMC layout, via/HDI/flex, DFM/DFA/DFT references, cost and sourcing optimization, design gates, simulation, bare-board, assembly, and bring-up tests.
- `compliance.md`: IPC-2152, IPC-4101, IPC-4761, IPC-6012, IPC-A-600, IPC-2581, IPC-D-356, IEC 60664-1, IEC 61010-1, CISPR 32, CISPR 11, IEC 61000-4-2, IEC 61249-2-21, J-STD-020 / J-STD-033, IEC 60204-1.
- `detection_signals.md`: KiCad 6+ `*.kicad_sch` / `*.kicad_pro` and Altium `*.PcbDoc` signals.
- Personas: `llm_applications.md`, `automotive.md`, `medical_device.md` (30 personas in total).
- Every persona has a `## Hard Rules` section (MUST/NEVER with KNOWN_ISSUES severity), Detect/Fix pitfalls, measured performance budgets with sourced references, and a System Mapping example row; enforced by the validator (DEPTH).
- `compliance.md`: EU Cyber Resilience Act, NIS2, DORA, EN 18031, SLSA, SBOM, OpenTelemetry, ISO/IEC 42001, and tables for LLM applications, automotive, and medical device software.

### Fixed
- Audit of all scripts and instructions: KI-044 to KI-051 (installer and scanner, domain detection, bootstrap, persona generator, validator, Phase 0 wording, test isolation).

### Changed
- Tier 2 personas load as Hard Rules, interfaces, and topic titles; other topics are read when needed (F-23).
- Domain detection is about six times faster on large folders, and Phase 0 no longer loads the whole of `resources.md` (F-18 to F-20).
- Validator: new error categories BULLET and PATH; persona frontmatter accepts only `domain`, `expert_role`, `inherits`.
- `install_resource.py` requires `--agent` or `--dest`; it no longer defaults to `.claude/skills` (KI-043).
- Risk level **high** also covers resources that control physical hardware; Claude SEO (R-32) is re-rated to medium (D-014).
- Persona size limit raised from 200 to 400 lines; template section ranges widened; Hard Rules may be conditional with `(if <trigger>)` (D-009).
- Performance budgets no longer state invented targets; they give a measurement method and a reference value with its source.
- RFC 7807 replaced by RFC 9457 in `compliance.md`.

### Fixed
- `detect_domain.py` no longer reads build outputs and tool caches (`.pio`, `.pioenvs`, `.piolibdeps`, `cmake-build-*`, `.vscode/ipch`) and honors the target repo's `.gitignore` through `git ls-files`; the skip list is shared with `validate_manifesto.py` in `archon_core.py` (KI-042).
- `install_resource.py` records installs outside the target as `~/…` or an absolute path instead of a long `../` path (KI-041).
- `hardware_design.md` values corrected after a web check: PCIe and MIPI D-PHY impedance, ENIG gold, PTH fill, flex bend radius, courtyard, via stubs, Tg margin, I²C capacitance, RS-485 failsafe (KI-040).
- Placeholder detection no longer flags angle brackets inside inline code.

## [0.1.0] - 2026-10-14

### Added
- `scripts/archon_core.py` shared module, `scripts/detect_domain.py` tier proposer.
- Interface Label and Weak Signals columns in `detection_signals.md`.
- `Practices & Guidelines (non-normative)` table and missing standards in `compliance.md`.
- Validator checks: inheritance, placeholders, registry/README/Phase 0 registration, canonical labels, glob overlaps, matrix freshness, link anchors.
- `--check` for `sync_matrix.py`; argparse CLIs with `--force` for `bootstrap_target.py` and `create_persona.py`.
- `pyproject.toml`, pinned `requirements-dev.txt` / `requirements-graphify.txt`, Python 3.10 + 3.14 CI matrix.
- `planning/` documents for Archon itself.

### Changed
- `CROSS_DOMAIN_MATRIX.md` is generated by `sync_matrix.py` only, with one undirected diagram.
- Every validator finding except persona size fails the run.
- Finding IDs for target projects are `KI-NNN` / `F-NN`.
- Phase 0 Step 3, tier rules, graph linking, deferred-module rule, and reply-language rule clarified.
- Standards refreshed: INP, WCAG 2.2, RFC 9110, EU Machinery Regulation 2023/1230, WHATWG Fetch.

### Removed
- `generate_diagram.py`, `resolve_asymmetry.py`, `domain_utils.py`, `scripts/migrations/`, `requirements.txt`.
- `recommended_tools` / `compliance` lists from persona frontmatter.

### Fixed
- KI-001…KI-038 from the 2026-10-13 review, see [planning/KNOWN_ISSUES.md](planning/KNOWN_ISSUES.md).

### Security
- `graphify_helper.py` installs only with `--install`, pinned to `graphifyy==0.9.90`.
- `create_persona.py` rejects path-traversal filenames.
- CI token limited to `contents: read`.
