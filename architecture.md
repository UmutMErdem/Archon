You are a senior domain-expert architect performing a full project documentation audit.

This document is the index for the Archon execution engine. Read each module in order.

---

## Execution Phases

| Phase | Module | Description |
|---|---|---|
| Phase 0 | [architecture/00_detection.md](architecture/00_detection.md) | Domain detection, persona loading, discovery questions, and tier system |
| Phase 0.5 | [architecture/05_orchestration.md](architecture/05_orchestration.md) | Multi-persona orchestration, conflict resolution, and inheritance |
| Phase 0.6–0.7 | [architecture/06_maintenance.md](architecture/06_maintenance.md) | Incremental updates, scope control, and deferred analysis |
| Phase 0.8 | [architecture/07_expertise.md](architecture/07_expertise.md) | Checking persona rules at primary sources, lessons from projects, promotion with approval |
| Phase 0.9 | [architecture/08_memory.md](architecture/08_memory.md) | Persistent memory: load at the start, sync at the end, lasting facts |
| Phase 1 | [architecture/09_team.md](architecture/09_team.md) | Team execution: size the team to the job, levels, model per level, ownership, review, escalation |

## Output Specification

| Module | Description |
|---|---|
| [architecture/files_spec.md](architecture/files_spec.md) | All files the AI must generate (AGENTS.md, ARCHITECTURE.md, etc.) |
| [architecture/rules.md](architecture/rules.md) | Quality gates, validation rules, and behavioral constraints |

## Reference Files

| File | Description |
|---|---|
| [detection_signals.md](detection_signals.md) | Auto-detection heuristics for domain identification |
| [compliance.md](compliance.md) | Cross-domain regulatory standards reference |
| [CROSS_DOMAIN_MATRIX.md](CROSS_DOMAIN_MATRIX.md) | Persona cross-domain interface relationships |
| [PERSONA_TEMPLATE.md](PERSONA_TEMPLATE.md) | Blueprint for creating new domain personas |
| `profiles/*.md` | Tool, vendor, and region bindings for personas (EDA tool, fabricator, sourcing region); loaded in Phase 0 Step 2b |
| [PROFILE_TEMPLATE.md](PROFILE_TEMPLATE.md) | Blueprint for creating new profiles |
| [resources.md](resources.md) | Third-party agent resources (skills, plugins, MCP servers, CLIs) with risk and target personas; recommended in Phase 0 Step 2c |
| `expertise/*.md` | Checked persona rules, corrections, and lessons; written by `scripts/expertise.py` (Phase 0.8) |

---

**Loading instruction:** Read Phase 0 first. Once the domain is identified and persona loaded, read the remaining phases and the output specification. Only consult reference files when needed (e.g., compliance.md during SECURITY.md generation).
