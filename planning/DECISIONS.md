# DECISIONS.md
> Design/architecture decision log. Newest first.
---
## D-019 · Automatic start is a user-level hook with a short briefing
**Date:** 2026-12-23
**Decision:** `scripts/autostart.py install` adds SessionStart and Stop hooks to the user's Claude Code settings. The SessionStart hook prints at most about 2,000 characters: personas found by file signals, the commands to load them, and where the engine is. The model loads a persona only when the work needs it.
**Rationale:** The user asked that Archon run by itself in later sessions. A hook runs every time, an instruction file is only advice, and no project file changes. Loading a full persona at every start would cost context in sessions that only ask a question, and hook output is cut at 10,000 characters. The memory hook stays a separate entry because its note may fill that limit. Claude Code runs a handler once when user and project settings both define it (https://code.claude.com/docs/en/hooks), so older per-project hooks may stay.
**Impact:** The settings hold the absolute path of this folder and of the Python that ran `install`; run it again after moving either. Agents without hooks use `show` from their global instruction file.

---

## D-018 · Agent teams are sized by independent work, and levels set authority and model
**Date:** 2026-12-23
**Decision:** New Phase 1 (`architecture/09_team.md`) and `scripts/team.py`. A plan lists tasks with owned files, size, risk, and check. The number of tasks that can run side by side decides between solo, pair, team, and department. Levels (junior, mid, senior, lead, director) set what an agent may decide and which model it uses: the main model leads, reviews, and does senior work; for Claude, Sonnet does mid and Haiku junior work.
**Rationale:** The user asked for ranks, a workflow, and swarm behavior like Antigravity's `/swarm`. From its documentation come the coordinator that does not implement, public briefs, one shared board, and a verifier per two to four workers. Anthropic reports 3–10 times the tokens for multi-agent work and warns against splitting by role (plan, build, test) because context is lost at every handoff, so ranks are not process stages: one agent takes one piece from start to check. Sources: https://antigravity.google/docs/swarm/ and https://claude.com/resources/articles/building-multi-agent-systems-when-and-how-to-use-them.
**Impact:** The script starts no agents; the lead uses its own tool, or does the tasks in turn. Ownership is checked in the plan and again at the end, not enforced while agents write. Other model families name their models with `--models`. First use (2026-12-23): four Sonnet workers and one Haiku worker on a web project used about 630,000 tokens; every result was accepted after the lead checked it, and the lead still found 18 broken formulas that no task covered. No comparison with a single agent was made.

---
## D-017 · Persistent memory is a folder of notes, filled from the project's documents
**Date:** 2026-12-23
**Decision:** New Phase 0.9 (`architecture/08_memory.md`) and `scripts/memory.py`. The user picks a folder; each connected project has one Markdown note with a state block and a facts block between markers. The state block is copied from PROJECT_STATE, KNOWN_ISSUES, ROADMAP, and DECISIONS; facts are added one at a time. Optional Claude Code hooks load the note at the start, sync it when the agent stops, and ask at most once an hour for an update of PROJECT_STATE.md if files changed after it.
**Rationale:** Memory must work for every agent and without a certain app, so it is files and a stdlib script; Obsidian only displays them. Copying from documents instead of summarizing a transcript keeps the documents the one source of truth, costs no tokens, and never sends a conversation anywhere. A hook cannot judge what matters, so it only asks the agent. Rejected: transcript summaries (invented or leaked content), an entry in the repository (notes are personal), and hooks for all projects at once (each project is the user's choice).
**Impact:** Settings and session times live in `~/.archon/`. Agents without hook support run `load` and `sync` themselves as Phase 0.9 says. The secret filter knows common formats only.

---
## D-016 · Personas specialize through evidence, not by rewriting themselves
**Date:** 2026-12-23
**Decision:** New Phase 0.8 (`architecture/07_expertise.md`), `scripts/expertise.py`, and `expertise/<persona>.md`. While working, the agent checks the persona rules that decide its output at a primary source and records confirmed, wrong, or unsourced. Lessons start as candidates and become verified with an https primary source or after two separate projects. The persona changes only in an edit the user approved. Tier 2 personas are loaded as Hard Rules, interfaces, and topic titles; the other topics are read when needed.
**Rationale:** Letting an agent edit its own persona makes mistakes permanent, turns one project's habit into a general rule, and grows the file every session. A separate record with sources keeps errors reversible and visible. The key of a check is a hash of the rule text, so an edited rule counts as unchecked. Project names are stored as anonymous IDs because this repository is public. The first trial with two rules of `embedded_iot.md` found one wrong (EN 18031) and one incomplete (interrupt latency).
**Impact:** Validator category EXPERTISE. At most five checks per session and 30 active lessons per persona limit the cost. The script can require a source but cannot judge it; reading the source stays the agent's duty. Tool and vendor facts still belong in profiles (D-011).

---
## D-015 · Archon finds skills by need, for any agent
**Date:** 2026-12-23
**Decision:** Phase 0 Step 2c no longer only filters `resources.md`. The agent names one to three needs, and `scripts/find_resource.py` looks at installed skills, then `resources.md`, then GitHub. `--inspect` and `install_resource.py --repo` handle repositories outside the registry: pinned commit, static scan (`skill_scan.py`), confirmation, record in AGENTS.md. `install_resource.py` requires `--agent` or `--dest`; CI also runs on Windows and macOS.
**Rationale:** The user should not have to collect links, and other users of this repository work in other domains with other agents. A hand-kept list cannot cover every need, and `.claude/skills` as the default was wrong for every agent but one. GitHub was chosen because its search API is documented and open; skills.sh disallows automated access to `/api/` in robots.txt, so the agent uses that site's own CLI instead. Three query forms per need are used because "kicad skill" alone misses kicad-happy, the strongest KiCad result.
**Impact:** `resources.md` is now the reviewed shortlist, not the limit of what can be found. The static scan reports facts and a minimum risk; it cannot prove a skill safe, so reading it and the user's approval stay mandatory. Without `GITHUB_TOKEN`, GitHub allows 10 searches a minute (three per need) and 60 other requests an hour (two per repository looked at), so give at most three needs per run and expect three to six runs an hour.

---
## D-014 · Single-skill installs and hardware control as high risk
**Date:** 2026-12-23
**Decision:** `install_resource.py` gets `--skill <name>` (repeatable, one resource per call) to copy only named skill folders. The **high** risk level now also covers resources that control physical hardware (flash, reset, halt, serial commands). 37 resources were added (R-41 to R-77) and R-32 was re-rated from low to medium because it now bundles hooks and scripts.
**Rationale:** Collections such as R-42 hold 150 skills, and each installed skill puts its description into every session's context; copying all of them costs more than it helps. A debugger or serial MCP keeps data local, so it was only medium by the old definition, yet it can reset a board that is holding a load in the air. Installing from a moving branch (`npx skills`, `/plugin marketplace`) stays manual because it breaks the pinning rule of D-013.
**Impact:** 17 resources are `copy`, 60 `manual`. Popularity is not a listing criterion: a tool that repeats Archon's personas, planning documents, or an existing row goes to "Not listed" with the reason.

---
## D-013 · Ask-then-install for agent resources
**Date:** 2026-12-06
**Decision:** `resources.md` gets an Install Methods table: every resource is pinned to a full commit SHA and is either `copy` (skill folders copied from the pinned tarball) or `manual` (user installs from the README at the pinned commit). `scripts/install_resource.py` asks before each resource with `N` as the default, needs the ID typed back for high risk, refuses to overwrite an installed skill without `--force`, and appends the install to the target's AGENTS.md. The validator checks the table (one pinned row per resource).
**Rationale:** Someone who clones Archon got recommendations but no defined way to install them, so each agent improvised commands from READMEs. Running install commands from a markdown table would let whoever edits the table run code on users' machines; the installer therefore only downloads files at a pinned commit and never executes anything from a resource. Plugins, MCP servers, CLIs, apps, and unlicensed repositories stay manual.
**Impact:** 10 resources are `copy`, 30 `manual`. Changing a pinned SHA is a reviewed change to resources.md. Stdlib only (urllib, tarfile with safe-member filtering).

---
## D-012 · Agent resources registry
**Date:** 2026-12-06
**Decision:** New `resources.md` lists third-party agent resources (skills, plugins, MCP servers, CLIs, apps): ID, source, license, risk (low/medium/high), target personas (`any`, `personal`, or persona files), use, and check date. Phase 0 Step 2c recommends at most five matching rows; nothing is installed without the user's explicit approval of each resource, and installs are recorded in the target's AGENTS.md. Rejected candidates stay in a "Not listed" table with the reason. The validator checks the table (category RESOURCES).
**Rationale:** The user collected tools from social-media posts and wanted Archon to offer them where they help, making it a general controller across domains. Many posts carried wrong repository names or inflated claims, so every row is verified on GitHub and dated, and the risk level makes data flow visible (proxies, background capture, third-party APIs).
**Impact:** Personas stay tool-neutral; a new resource is one table row. Rows older than 180 days are re-checked before recommending.

---
## D-011 · Profiles bind personas to tools, vendors, and regions
**Date:** 2026-11-21
**Decision:** New `profiles/` folder. A profile (`type: eda | fab | sourcing`) holds what is specific to one EDA tool, fabricator, or sourcing region: bindings from persona rules to that tool, a Values table where every row has a Source and a Checked date, a procedure, and pitfalls. `extends` lets a regional profile reuse a base (`sourcing_tr.md` → `sourcing_base.md`). Phase 0 Step 2b loads profiles by `applies_to` and `signals`, re-verifies values older than 180 days, and records them in the target's AGENTS.md; `bootstrap_target.py --profile` does the same. The validator checks the contract (category PROFILE).
**Rationale:** The PCB guide mixed generic rules with KiCad commands, one fabricator's capability numbers, Turkish suppliers, and one workbook layout. In a persona these would be wrong for every other tool, fabricator, or country; dropping them lost real value. A dated, sourced profile keeps them usable and makes staleness visible.
**Impact:** Personas stay vendor-neutral. Adding a tool, fabricator, or region is a new profile file, not a persona edit. Profile values rank at Source Precedence level 4, below the live vendor page.

## D-010 · Generic audit rules taken from the PCB design guide
**Date:** 2026-11-21
**Decision:** Five rules from the user's PCB design guide (v3.1, sections 0.2, 0.6–0.8) become domain-independent engine rules: evidence tags `[verified]` / `[hypothesis]` / `[estimate]`, absolute dates, justified not-applicable verdicts with "applicable when unsure", explicit-only user approval, superseding instead of deleting decisions, plus a source precedence order and a session handoff section in PROJECT_STATE.md. PCB-specific content goes into `personas/hardware_design.md` only.
**Rationale:** Each rule prevents a failure that is not specific to PCBs: unrun tests reported as done, relative dates that lose meaning in the next session, silently skipped conditional rules, another agent's message taken as approval, and a later session repeating an approach that already failed.
**Impact:** `architecture/rules.md`, `05_orchestration.md`, `06_maintenance.md`, `files_spec.md`. Personas may write conditional Hard Rules as `**MUST** (if <trigger>) …`.

## D-009 · Persona size limit 400 lines
**Date:** 2026-11-21
**Decision:** `MAX_PERSONA_LINES` goes from 200 to 400; template ranges widen (Hard Rules 5–12, questions 5–10, budgets 4–8, domain sections 3 or more, pitfalls 5–16). The size check stays warning-only (D-006).
**Rationale:** 200 lines was set when personas were checklists. Since D-008 a deep domain such as PCB design needs sourced numeric rules (stack-up, PDN, creepage, termination) that do not fit. A Tier 1 persona is loaded whole, so the limit still caps context cost: 400 lines is roughly 15–25 k tokens.
**Impact:** Only `hardware_design.md` uses the extra room now. New depth must change an audit verdict, not restate textbook material.

## D-008 · Persona depth format: hard rules, Detect/Fix pitfalls, references not targets
**Date:** 2026-10-14
**Decision:** Every persona has `## Hard Rules` (5–8 MUST/NEVER rules ending in a KNOWN_ISSUES severity), pitfalls in the form `**Title:** failure. Detect: … Fix: … → severity`, Performance Budget items as `**Metric (unit):** Measure: … Reference: …`, and a filled `- Example:` row in System Mapping. `validate_manifesto.py` enforces the shapes (category DEPTH).
**Rationale:** The review found personas described what to document but not how to judge it: no MUST/NEVER rules, one-line pitfalls without detection hints or severity, and 9 budgets with no numbers while others hardcoded arbitrary targets (e.g. "1000 req/s"), which contradicts the "do not invent" rule.
**Impact:** A Reference is a sanity check with its source (standard, vendor guidance, physics), never the project's target; the target goes into the target project's ARCHITECTURE.md or is reported as "not found in source". Security and physical-safety rules are always `critical`.

## D-007 · Pinned, split requirements
**Date:** 2026-10-14
**Decision:** `requirements.txt` is replaced by `requirements-dev.txt` (pinned black/ruff/pytest/pytest-cov) and optional `requirements-graphify.txt` (pinned `graphifyy`). Tool config lives in `pyproject.toml`.
**Rationale:** Unpinned `black>=23` changes its stable style every January and breaks CI by itself; CI never needed graphify because tests mock it.
**Impact:** Bump pins deliberately; keep `GRAPHIFY_REQUIREMENT` in `scripts/graphify_helper.py` equal to the graphify pin.

## D-006 · Validator findings are errors
**Date:** 2026-10-14
**Decision:** Every check except persona size sets the exit code. No `--strict` flag.
**Rationale:** Five warning-only checks (consistency, compliance, collisions, matrix sync) let real drift pass CI. All data was fixed in the same change, so a strict default costs nothing.
**Impact:** New checks must be clean on the current repo when they land.

## D-005 · `$primary` inheritance token
**Date:** 2026-10-14
**Decision:** `inherits.base` may be `$primary`, meaning the Tier 1 persona of the analyzed folder. `qa_testing.md` uses it.
**Rationale:** QA inherited `web_mobile_apps.md` unconditionally, so embedded projects got web packaging rules. The orchestration doc already described dynamic inheritance.
**Impact:** Validator accepts `$primary`; `05_orchestration.md` documents it.

## D-004 · Persona frontmatter without tool/standard lists
**Date:** 2026-10-14
**Decision:** `recommended_tools` and `compliance` were removed from persona frontmatter.
**Rationale:** They duplicated the body sections and had already drifted in 21 files (hyphens stripped: `NIST SP 80053`, `JLink`). No script consumed them.
**Impact:** Body sections are the single source; `PERSONA_TEMPLATE.md` and `create_persona.py` updated.

## D-003 · Interface labels live in the registry
**Date:** 2026-10-14
**Decision:** `detection_signals.md` gets an **Interface Label** column; interface bullets must use it verbatim and the resolver matches exactly (label, domain name, or file stem).
**Rationale:** 36 label spellings for 27 personas forced a fuzzy resolver that mapped `Testing`→cybersecurity and `Compliance`→security_compliance (which produced a bogus interface pair).
**Impact:** `create_persona.py` registers the label in one place; no code edit is needed for a new persona.

## D-002 · One generator for CROSS_DOMAIN_MATRIX.md
**Date:** 2026-10-14
**Decision:** `generate_diagram.py` merged into `sync_matrix.py`, which renders the table and a single undirected, completeness-colored diagram. `--check` guards freshness in CI.
**Rationale:** Two writers disagreed on section boundaries; `generate_diagram.py` appended ~252 orphan lines per run. Two diagrams of the same 212 edges doubled the file.
**Impact:** Matrix went from 734 to 371 lines; completeness column removed from `detection_signals.md` (it is a quality metric, not routing data).

## D-001 · Target-project finding IDs are KI-NNN / F-NN
**Date:** 2026-10-14
**Decision:** `files_spec.md` and `06_maintenance.md` use `KI-NNN` (issues) and `F-NN` (optimizations) instead of `I-NNN` / `O-NN`.
**Rationale:** Matches the maintainer's convention used across their projects; avoids two ID schemes in one target repo.
**Impact:** Existing target projects using `I-NNN` keep working but new output uses the new IDs.
