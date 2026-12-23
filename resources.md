# Agent Resources Registry

Third-party skills, plugins, MCP servers, and CLIs that an AI agent can install to work better in a domain. This registry holds the ones Archon has reviewed; `scripts/find_resource.py` also searches installed skills and GitHub for needs it does not cover. Archon recommends them in Phase 0 Step 2c ([00_detection.md](architecture/00_detection.md)); personas stay tool-neutral, so a resource is listed here once and mapped to personas through **Applies to**.

> **Last Reviewed:** 2026-12-23. Stars, licenses, and repositories change: re-check a row whose **Checked** date is older than 180 days before recommending it.

## Install policy

1. Never install a resource without the user's explicit approval of that resource in the conversation. Approval of one resource does not extend to another.
2. Before asking, state the source URL, license, risk level, what it runs, and where data goes.
3. Read the skill or plugin files before installing; install from a tagged release or a recorded commit, not a moving branch.
4. **high** risk needs the user to accept the data flow in their own words. A resource that sends code or prompts to a third party is never installed in a project that handles secrets, personal data, or export-controlled material without that acceptance.
5. Record each installed resource in the target's AGENTS.md: ID, version or commit, date, and who approved it.
6. Install with `python scripts/install_resource.py R-NN --agent <agent> --target <project>`; `--agent` selects the skill folder of the agent in use, `--scope user` installs for all projects. It asks before each resource (a high-risk one also needs its ID typed back), downloads only the pinned commit, copies skill files, never runs code from the resource, and records the install in the target's AGENTS.md. For a collection, `--skill <name>` (repeatable) installs only the named skills: every installed skill adds its description to each session's context. A repository found by `find_resource.py` that is not listed here is installed with `--repo <owner/repo> --ref <sha>`: the script scans it first and shows code files, hosts, credentials, hooks, and warnings before asking. The scan finds facts, it does not prove a skill safe. Resources marked **manual** in the Install Methods table are installed by the user from their README.

**Risk levels**

| Risk | Meaning |
|---|---|
| low | Instructions only (skill or CLAUDE.md text); runs nothing by itself |
| medium | Runs local code, a CLI, a local MCP server, or a self-hosted app; data stays on the user's machine or their own server |
| high | Intercepts model traffic, shell commands, or tool output; records sessions in the background; drives a signed-in browser; attacks a running system; controls physical hardware (flash, reset, halt, serial commands); or sends code or prompts to a third-party service |

**Applies to:** persona files, `any` (useful in every project), or `personal` (never recommended for a project; only on the user's request).

## Registry

| ID | Resource | Kind | Source | License | Risk | Applies to | Use | Checked |
|---|---|---|---|---|---|---|---|---|
| R-01 | Cloudflare Security Audit | skill | [cloudflare/security-audit-skill](https://github.com/cloudflare/security-audit-skill) | MIT | low | any | Multi-phase security audit with independently verified findings; complements a diff-only review | 2026-12-06 |
| R-02 | book-to-skill | cli | [virgiliojr94/book-to-skill](https://github.com/virgiliojr94/book-to-skill) | MIT | medium | any | Turns long standards, guides, and books into on-demand skills that load only the relevant chapter, instead of growing a persona | 2026-12-06 |
| R-03 | No AI Slop | skill | [petergyang/no-ai-slop](https://github.com/petergyang/no-ai-slop) | MIT | low | any | Removes common AI writing patterns from generated documentation | 2026-12-06 |
| R-04 | I Have ADHD | skill | [ayghri/i-have-adhd](https://github.com/ayghri/i-have-adhd) | MIT | low | any | Direct, structured answers without padding (overlaps caveman) | 2026-12-06 |
| R-05 | Superpowers | skill | [obra/superpowers](https://github.com/obra/superpowers) | MIT | low | any | Brainstorm, plan, TDD, systematic debugging, verification before completion; loads at every session start, so prefer single skills | 2026-12-06 |
| R-06 | Matt Pocock Skills | skill | [mattpocock/skills](https://github.com/mattpocock/skills) | MIT | low | any | Engineering skills from a working `.agents` directory | 2026-12-06 |
| R-07 | Karpathy-inspired CLAUDE.md | skill | [multica-ai/andrej-karpathy-skills](https://github.com/multica-ai/andrej-karpathy-skills) | none | low | any | Coding-behavior guidelines; no license, so link to it and never copy its text into a project | 2026-12-06 |
| R-08 | Everything Claude Code (ECC) | plugin | [affaan-m/ECC](https://github.com/affaan-m/ECC) | MIT | medium | any | Large harness (hundreds of skills, agents, commands, hooks); install single parts only, the whole set fills the context | 2026-12-06 |
| R-09 | Claude Code Templates | cli | [davila7/claude-code-templates](https://github.com/davila7/claude-code-templates) | MIT | medium | any | Registry and CLI for agents, commands, skills, hooks, and MCP configurations | 2026-12-06 |
| R-10 | Anthropic official plugins | plugin | [anthropics/claude-plugins-official](https://github.com/anthropics/claude-plugins-official) | Apache-2.0 | low | any | `claude-code-setup` (suggests hooks, skills, MCP for a codebase), `claude-md-management`, `security-guidance`, language LSPs such as `pyright-lsp` | 2026-12-06 |
| R-11 | Caveman | skill | [JuliusBrussee/caveman](https://github.com/JuliusBrussee/caveman) | Apache-2.0 | low | any | Shorter agent output; the skill is low risk, its optional local proxy counts as high | 2026-12-06 |
| R-12 | RTK | cli | [rtk-ai/rtk](https://github.com/rtk-ai/rtk) | Apache-2.0 | high | any | Hook that rewrites shell commands and filters their output to cut tokens; local only | 2026-12-06 |
| R-13 | Headroom | cli | [headroomlabs-ai/headroom](https://github.com/headroomlabs-ai/headroom) | Apache-2.0 | high | any | Compresses tool output, logs, and RAG chunks before they reach the model | 2026-12-06 |
| R-14 | OmniRoute | app | [cheaper-inference/OmniRoute](https://github.com/cheaper-inference/OmniRoute) | MIT | high | any | Gateway that routes prompts to many model providers and fails over on limits; code and prompts leave for third parties | 2026-12-06 |
| R-15 | claude-mem | plugin | [thedotmack/claude-mem](https://github.com/thedotmack/claude-mem) | Apache-2.0 | high | any | Persistent memory captured from every session; overlaps Archon's planning documents | 2026-12-06 |
| R-16 | herdr | app | [herdrdev/herdr](https://github.com/herdrdev/herdr) | Apache-2.0 | medium | any | Runtime for running and supervising several coding agents | 2026-12-06 |
| R-17 | gitdiagram | app | [ahmedkhaleel2004/gitdiagram](https://github.com/ahmedkhaleel2004/gitdiagram) | MIT | medium | any | Interactive architecture diagram of a repository; self-host it for private code | 2026-12-06 |
| R-18 | gitreverse | app | [filiksyos/gitreverse](https://github.com/filiksyos/gitreverse) | MIT | medium | any | Reconstructs a plausible build prompt from a repository | 2026-12-06 |
| R-19 | Strix | cli | [usestrix/strix](https://github.com/usestrix/strix) | Apache-2.0 | high | cybersecurity.md, web_mobile_apps.md, api_design.md | AI penetration testing of a running application with proof-of-concept findings; only against systems the user owns or is authorized to test | 2026-12-06 |
| R-20 | Ghidra | app | [NationalSecurityAgency/ghidra](https://github.com/NationalSecurityAgency/ghidra) | Apache-2.0 | medium | cybersecurity.md, systems_programming.md, embedded_iot.md | Disassembly and decompilation of binaries and firmware; check its security advisories before installing | 2026-12-06 |
| R-21 | REA | skill | [morluto/rea](https://github.com/morluto/rea) | MIT | medium | cybersecurity.md, systems_programming.md | Agent-driven reverse engineering from application behavior; only on software the user may analyze | 2026-12-06 |
| R-22 | CLI-Anything | cli | [HKUDS/CLI-Anything](https://github.com/HKUDS/CLI-Anything) | Apache-2.0 | medium | mechanical_cad.md, game_dev.md, ar_vr_xr.md | Builds an agent-usable CLI for desktop software that has no MCP (CAD, 3D, diagram tools) | 2026-12-06 |
| R-23 | Teardown | skill | [elvarofficial/teardown](https://github.com/elvarofficial/teardown) | MIT | low | mechanical_cad.md, robotics.md, technical_writing.md | Interactive 3D explainer of a machine as one offline HTML file | 2026-12-06 |
| R-24 | diagram-design | skill | [cathrynlavery/diagram-design](https://github.com/cathrynlavery/diagram-design) | MIT | low | technical_writing.md, ui_ux_design.md | Editorial diagrams with consistent styling; Archon-generated documentation still uses Mermaid | 2026-12-06 |
| R-25 | UI UX Pro Max | skill | [nextlevelbuilder/ui-ux-pro-max-skill](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill) | MIT | low | ui_ux_design.md, web_mobile_apps.md, mobile_native.md | Design-system guidance for building UI | 2026-12-06 |
| R-26 | 21st.dev Magic MCP | mcp | [21st-dev/magic-mcp](https://github.com/21st-dev/magic-mcp) | ISC | high | ui_ux_design.md, web_mobile_apps.md | Generates React components from a hosted component library; prompts go to 21st.dev with an API key | 2026-12-06 |
| R-27 | Playwright MCP | mcp | [microsoft/playwright-mcp](https://github.com/microsoft/playwright-mcp) | Apache-2.0 | medium | qa_testing.md, web_mobile_apps.md | Agent-driven browser automation in a separate browser profile | 2026-12-06 |
| R-28 | Chrome DevTools MCP | mcp | [ChromeDevTools/chrome-devtools-mcp](https://github.com/ChromeDevTools/chrome-devtools-mcp) | Apache-2.0 | high | qa_testing.md, web_mobile_apps.md | Debugging, performance traces, and network inspection in Chrome; can act on a signed-in browser | 2026-12-06 |
| R-29 | Firecrawl | app | [firecrawl/firecrawl](https://github.com/firecrawl/firecrawl) | AGPL-3.0 | high | data_engineering.md, llm_applications.md | Web crawling and extraction for agents; the hosted API receives the URLs, self-hosting falls under AGPL obligations | 2026-12-06 |
| R-30 | Perplexity MCP | mcp | [perplexityai/modelcontextprotocol](https://github.com/perplexityai/modelcontextprotocol) | MIT | high | llm_applications.md, technical_writing.md | Live web search with citations; paid API key, queries go to Perplexity | 2026-12-06 |
| R-31 | HyperFrames | app | [heygen-com/hyperframes](https://github.com/heygen-com/hyperframes) | Apache-2.0 | medium | ui_ux_design.md, technical_writing.md | Video and motion graphics for product demos and explainers | 2026-12-06 |
| R-32 | Claude SEO | plugin | [AgriciDaniel/claude-seo](https://github.com/AgriciDaniel/claude-seo) | MIT | medium | web_mobile_apps.md | Technical, content, and AI-search SEO audit with prioritized fixes; bundles hooks and Python scripts, optional extensions call paid SEO APIs | 2026-12-23 |
| R-33 | OpenSEO | app | [every-app/open-seo](https://github.com/every-app/open-seo) | MIT | medium | web_mobile_apps.md | Self-hosted keyword research, rank tracking, and site audits with MCP support | 2026-12-06 |
| R-34 | Open Notebook | app | [lfnovo/open-notebook](https://github.com/lfnovo/open-notebook) | MIT | medium | llm_applications.md, ai_ml.md, technical_writing.md | Self-hosted NotebookLM alternative; documents go to the model provider you configure | 2026-12-06 |
| R-35 | ComfyUI | app | [Comfy-Org/ComfyUI](https://github.com/Comfy-Org/ComfyUI) | GPL-3.0 | medium | game_dev.md, ar_vr_xr.md, ui_ux_design.md, ai_ml.md | Local image and video generation with a node graph | 2026-12-06 |
| R-36 | PaddleOCR | cli | [PaddlePaddle/PaddleOCR](https://github.com/PaddlePaddle/PaddleOCR) | Apache-2.0 | medium | data_engineering.md, ai_ml.md, llm_applications.md | Local OCR and document parsing to structured data | 2026-12-06 |
| R-37 | OfficeCLI | cli | [iOfficeAI/OfficeCLI](https://github.com/iOfficeAI/OfficeCLI) | Apache-2.0 | medium | technical_writing.md, erp_enterprise.md | Agent read and edit access to Word, Excel, and PowerPoint files | 2026-12-06 |
| R-38 | Hermes Agent | app | [NousResearch/hermes-agent](https://github.com/NousResearch/hermes-agent) | MIT | high | llm_applications.md | Self-improving autonomous agent with chat-app integrations; study it as an agent design, not as a project dependency | 2026-12-06 |
| R-39 | LifeOS | app | [danielmiessler/LifeOS](https://github.com/danielmiessler/LifeOS) | MIT | medium | personal | AI-assisted personal life operating system | 2026-12-06 |
| R-40 | AI Job Search | skill | [ai-job-search-dev/ai-job-search](https://github.com/ai-job-search-dev/ai-job-search) | MIT | medium | personal | Job applications: tailored CV, cover letter, interview practice | 2026-12-06 |
| R-41 | kicad-happy | skill | [aklofas/kicad-happy](https://github.com/aklofas/kicad-happy) | MIT | medium | hardware_design.md | KiCad schematic, PCB, and Gerber review, EMC pre-check, SPICE on detected subcircuits, BOM and JLCPCB preparation; bundled Python scripts run locally, part searches send part numbers to LCSC, DigiKey, Mouser, or element14 | 2026-12-23 |
| R-42 | Low-level dev skills | skill | [mohitmishra786/low-level-dev-skills](https://github.com/mohitmishra786/low-level-dev-skills) | MIT | low | embedded_iot.md, systems_programming.md | 150 small C/C++, Rust, and bare-metal guides; pick single ones with `--skill`, e.g. `freertos`, `openocd-jtag`, `linker-scripts`, `gdb`, `static-analysis` | 2026-12-23 |
| R-43 | Embedded Debugger MCP | mcp | [Adancurusul/embedded-debugger-mcp](https://github.com/Adancurusul/embedded-debugger-mcp) | MIT | high | embedded_iot.md | probe-rs or OpenOCD access for agents: memory, breakpoints, RTT, fault diagnosis, flashing; it can halt, reset, or reprogram a powered board | 2026-12-23 |
| R-44 | Serial MCP Server | mcp | [Adancurusul/serial-mcp-server](https://github.com/Adancurusul/serial-mcp-server) | MIT | high | embedded_iot.md | Serial port access with reviewable JSON send/expect macros and a no-hardware simulation mode; it can send commands to a powered board | 2026-12-23 |
| R-45 | KiCAD MCP Server | mcp | [mixelpixx/KiCAD-MCP-Server](https://github.com/mixelpixx/KiCAD-MCP-Server) | MIT | medium | hardware_design.md | Lets an agent edit KiCad 9 and 10 projects; close the KiCad editors first and work on a committed copy | 2026-12-23 |
| R-46 | text-to-cad | plugin | [earthtojake/text-to-cad](https://github.com/earthtojake/text-to-cad) | MIT | medium | mechanical_cad.md, robotics.md, hardware_design.md | Parametric parts as build123d Python with STEP, STL, and DXF export, printability checks, linear static FEA, and KiCad board review; needs its `cad` CLI, whose installer turns on automatic updates | 2026-12-23 |
| R-47 | Trail of Bits skills | plugin | [trailofbits/skills](https://github.com/trailofbits/skills) | CC-BY-SA-4.0 | medium | cybersecurity.md, systems_programming.md | Security audit plugins from a security firm: C/C++ review for hosted code, static analysis, variant analysis; some bundle hooks, so install single plugins | 2026-12-23 |
| R-48 | Claude-BugHunter | skill | [elementalsouls/Claude-BugHunter](https://github.com/elementalsouls/Claude-BugHunter) | MIT | high | cybersecurity.md | 88 bug-bounty and red-team skills; only against systems the user owns or is authorized in writing to test | 2026-12-23 |
| R-49 | Vigil SOC | app | [Vigil-SOC/vigil](https://github.com/Vigil-SOC/vigil) | Apache-2.0 | high | cybersecurity.md, devops.md | Self-hosted AI security operations center; findings go to the configured model provider and approved response actions run on live systems | 2026-12-23 |
| R-50 | Ponytail | skill | [DietrichGebert/ponytail](https://github.com/DietrichGebert/ponytail) | MIT | low | any | Smallest complete change: reuse before new code, one small test per piece of new logic; only the core skill is copied, the full plugin adds hooks and usage recording | 2026-12-23 |
| R-51 | Elephant-Goldfish Model (EGM) | plugin | [google/elephant-goldfish-model](https://github.com/google/elephant-goldfish-model) | Apache-2.0 | low | any | Design documents reviewed by fresh subagents that have not seen the conversation, before implementation starts | 2026-12-23 |
| R-52 | Open Code Review | cli | [alibaba/open-code-review](https://github.com/alibaba/open-code-review) | Apache-2.0 | high | any | Diff review with deterministic file selection and line-level comments; sends code to the configured model endpoint, or uses the running agent in delegation mode | 2026-12-23 |
| R-53 | Plannotator | app | [backnotprop/plannotator](https://github.com/backnotprop/plannotator) | Apache-2.0 | medium | any | Local browser page to annotate plans, documents, and diffs and send the comments back to the agent; set `PLANNOTATOR_SHARE=disabled` for private work | 2026-12-23 |
| R-54 | Planning with Files | skill | [OthmanAdi/planning-with-files](https://github.com/OthmanAdi/planning-with-files) | MIT | medium | any | Goal, findings, and progress files that survive a context reset, kept active by hooks; overlaps Archon's planning documents, so use one of the two | 2026-12-23 |
| R-55 | ICM Architect | skill | [RinDig/icm-architect](https://github.com/RinDig/icm-architect) | MIT | low | any | Designs or restructures a folder as an agent workspace with numbered stages and a check after each; proposes a migration map before moving files | 2026-12-23 |
| R-56 | gstack | skill | [garrytan/gstack](https://github.com/garrytan/gstack) | MIT | high | any | 82 review, QA, and shipping skills plus a destructive-command guard; second-model review sends code to another provider unless turned off | 2026-12-23 |
| R-57 | Vercel skills CLI | cli | [vercel-labs/skills](https://github.com/vercel-labs/skills) | MIT | medium | any | `npx skills` finds and installs skills from skills.sh for many agents; it installs moving branches and sends anonymous telemetry (`DISABLE_TELEMETRY=1`), so use it to search and pin the result here | 2026-12-23 |
| R-58 | Fast Anything | cli | [EL4CTEO/fast-anything](https://github.com/EL4CTEO/fast-anything) | Apache-2.0 | medium | systems_programming.md, web_mobile_apps.md, data_engineering.md | Profiles a slow command, tests a fix in a private copy, and accepts it only when output is identical and the gain exceeds the noise; runs the project's code | 2026-12-23 |
| R-59 | Trail-code | cli | [trailhq/Trail-Code](https://github.com/trailhq/Trail-Code) | MIT | high | any | Code map plus team learnings captured from agent conversations; overlaps Graphify and Archon's planning documents | 2026-12-23 |
| R-60 | Context7 | mcp | [upstash/context7](https://github.com/upstash/context7) | MIT | high | any | Current library documentation for agents; queries go to context7.com | 2026-12-23 |
| R-61 | Codex plugin for Claude Code | plugin | [openai/codex-plugin-cc](https://github.com/openai/codex-plugin-cc) | Apache-2.0 | high | any | Second-opinion review by OpenAI Codex; code goes to OpenAI under the user's own account | 2026-12-23 |
| R-62 | unslop | skill | [heydamir/unslop](https://github.com/heydamir/unslop) | CC-BY-4.0 | low | ui_ux_design.md, web_mobile_apps.md | Finds generic AI-looking interface patterns and reworks a screen pass by pass | 2026-12-23 |
| R-63 | Awesome DESIGN.md | skill | [VoltAgent/awesome-design-md](https://github.com/VoltAgent/awesome-design-md) | MIT | low | ui_ux_design.md, web_mobile_apps.md | DESIGN.md files describing known brands' design systems; use as reference, never to imitate a brand | 2026-12-23 |
| R-64 | Stitch skills | skill | [google-labs-code/stitch-skills](https://github.com/google-labs-code/stitch-skills) | Apache-2.0 | high | ui_ux_design.md, web_mobile_apps.md, mobile_native.md | Google Stitch designs to React or React Native code; needs an API key, prompts go to Google | 2026-12-23 |
| R-65 | App Store Compliance | skill | [mjmirza/app-store-compliance](https://github.com/mjmirza/app-store-compliance) | OpenRoots ORA-2.3 | medium | mobile_native.md | Checks an app against 128 App Store and Google Play rejection patterns; custom license, free for individuals and below USD 20M revenue | 2026-12-23 |
| R-66 | Founder skills | skill | [Jakeschincariol/founder-skill](https://github.com/Jakeschincariol/founder-skill) | MIT | low | personal | Eleven skills that question a business idea: pricing, offer, competitors, finances, launch | 2026-12-23 |
| R-67 | last30days | skill | [mvanhorn/last30days-skill](https://github.com/mvanhorn/last30days-skill) | MIT | high | personal | Researches a topic across Reddit, X, YouTube, and other sites from the last 30 days; can search as the user's logged-in account | 2026-12-23 |
| R-68 | Agent Reach | cli | [Panniantong/Agent-Reach](https://github.com/Panniantong/Agent-Reach) | MIT | high | personal | Reads social and video sites for agents, some through the user's own logins; the PyPI package `agent-reach` is an unrelated project | 2026-12-23 |
| R-69 | Zotero | app | [zotero/zotero](https://github.com/zotero/zotero) | AGPL-3.0 | medium | personal | Reference manager for papers and datasheets: collects sources, inserts citations, builds the bibliography | 2026-12-23 |
| R-70 | claude-video | skill | [bradautomates/claude-video](https://github.com/bradautomates/claude-video) | MIT | high | any | Turns a video link or file into timestamped frames and a transcript; with a Gemini, Groq, or OpenAI key the video or audio goes to that provider, local WhisperX keeps it on the machine | 2026-12-23 |
| R-71 | CodeBurn | cli | [getagentseal/codeburn](https://github.com/getagentseal/codeburn) | MIT | medium | any | Token use and cost per project, model, and task from local agent logs; the CLI sends nothing, the desktop and tray apps have telemetry on by default | 2026-12-23 |
| R-72 | Impeccable | plugin | [pbakaus/impeccable](https://github.com/pbakaus/impeccable) | Apache-2.0 | medium | ui_ux_design.md, web_mobile_apps.md | Design critique, audit, and polish commands with a 63-rule detector that needs no model; its hook scans every edited UI file | 2026-12-23 |
| R-73 | OpenDesign | app | [nexu-io/open-design](https://github.com/nexu-io/open-design) | Apache-2.0 | medium | ui_ux_design.md, web_mobile_apps.md | Local design studio for web, mobile, slides, and video; prompts go to the model provider you configure | 2026-12-23 |
| R-74 | design-extract | cli | [Manavarya09/design-extract](https://github.com/Manavarya09/design-extract) | MIT | medium | ui_ux_design.md, web_mobile_apps.md | Extracts design tokens, components, and accessibility fixes from a website; use it on your own sites, never to copy a brand | 2026-12-23 |
| R-75 | Browser Harness | cli | [browser-use/browser-harness](https://github.com/browser-use/browser-harness) | MIT | high | qa_testing.md, web_mobile_apps.md | Agent control of the user's running, signed-in Chrome; prefer Playwright MCP (R-27) with its separate profile for tests | 2026-12-23 |
| R-76 | n8n-MCP | mcp | [czlonkowski/n8n-mcp](https://github.com/czlonkowski/n8n-mcp) | MIT | high | devops.md, data_engineering.md, erp_enterprise.md | Builds, validates, and tests n8n workflows; it can change every live workflow its API key reaches, so use a staging instance | 2026-12-23 |
| R-77 | career-ops | app | [career-ops-hq/career-ops](https://github.com/career-ops-hq/career-ops) | MIT | medium | personal | Job search: scores postings, adapts the CV, drafts applications, never sends them | 2026-12-23 |
| R-78 | Academic Research Skills | plugin | [Imbad0202/academic-research-skills](https://github.com/Imbad0202/academic-research-skills) | CC-BY-NC-4.0 | high | ai_ml.md, technical_writing.md | Literature review, source and citation checks, and a simulated peer review; non-commercial use only. The plugin hooks every write, edit, and shell call, and optional checks send text to other model providers | 2026-12-23 |
| R-79 | Arena | skill | [Jakeschincariol/arena-skill](https://github.com/Jakeschincariol/arena-skill) | MIT | medium | any | Tournament of subagents over one task when normal attempts keep failing; expensive (91 subagent calls with `--quick`, 595 by default), so agree on the size first | 2026-12-23 |
| R-80 | Task Observer | skill | [rebelytics/one-skill-to-rule-them-all](https://github.com/rebelytics/one-skill-to-rule-them-all) | CC-BY-4.0 | high | personal | Logs corrections and repeated work in every session and proposes skill updates for review; pays off with a large skill library, needs a session-start hook | 2026-12-23 |
| R-81 | Supabase MCP | mcp | [supabase/mcp](https://github.com/supabase/mcp) | Apache-2.0 | high | db_architect.md, web_mobile_apps.md | Schema, query, and configuration access for projects on Supabase; connect a development project, not production data | 2026-12-23 |
| R-82 | Unlimited OCR | cli | [baidu/Unlimited-OCR](https://github.com/baidu/Unlimited-OCR) | MIT | medium | data_engineering.md, ai_ml.md, llm_applications.md | Parses documents of dozens to hundreds of pages in one pass; needs an NVIDIA GPU and runs model code from its Hugging Face repository (`trust_remote_code`). PaddleOCR (R-36) is the lighter choice | 2026-12-23 |
| R-83 | Frugon | cli | [Rodiun/frugon](https://github.com/Rodiun/frugon) | MIT | high | llm_applications.md | Finds LLM calls that a cheaper model could serve, from local request logs. Analysis is offline; `capture` proxies model traffic and `--measure` sends sampled prompts to the providers you configure | 2026-12-23 |
| R-84 | SkillSpector | cli | [NVIDIA/SkillSpector](https://github.com/NVIDIA/SkillSpector) | Apache-2.0 | high | cybersecurity.md, llm_applications.md | Scans an agent skill for prompt injection, data theft, and unsafe code before it is installed. The default scan sends skill text to the configured model provider; `--no-llm` stays static, apart from package lookups at OSV.dev. Its verdict is a lead, not proof: it also scores harmless skills as critical | 2026-12-23 |
| R-85 | Turkish Anti-AI Skill | skill | [yucezerey/turkish-anti-ai-skill](https://github.com/yucezerey/turkish-anti-ai-skill) | MIT | low | technical_writing.md | Writes and edits Turkish text without translated sentence patterns, checks TDK spelling, and keeps technical terms and facts unchanged | 2026-12-23 |
| R-86 | Obsidian Skills | skill | [obsidianmd/obsidian-skills](https://github.com/obsidianmd/obsidian-skills) | MIT | medium | personal | Obsidian's own guides for its Markdown, Bases, and Canvas files; `obsidian-cli` and `obsidian-headless` drive the app and its sync, so pick single ones with `--skill`, e.g. `obsidian-markdown` | 2026-12-23 |
| R-87 | Rust Skills | skill | [leonardomso/rust-skills](https://github.com/leonardomso/rust-skills) | MIT | low | systems_programming.md | 268 short rules for idiomatic, safe, and fast Rust (2024 edition) | 2026-12-23 |
| R-88 | Go Skills | skill | [samber/cc-skills-golang](https://github.com/samber/cc-skills-golang) | MIT | low | systems_programming.md, api_design.md | 46 guides for production Go: testing, concurrency, security, observability; pick single ones with `--skill`, e.g. `golang-concurrency` | 2026-12-23 |
| R-89 | KubeShark | skill | [LukasNiessen/kubernetes-skill](https://github.com/LukasNiessen/kubernetes-skill) | MIT | low | devops.md, cloud_architecture.md | Kubernetes manifests with security contexts, narrow RBAC, resource limits, and current APIs | 2026-12-23 |
| R-90 | Compose Performance Skills | skill | [skydoves/compose-performance-skills](https://github.com/skydoves/compose-performance-skills) | Apache-2.0 | low | mobile_native.md | 26 guides for Jetpack Compose: recomposition, stability, lists, R8, and measurement; pick single ones with `--skill` | 2026-12-23 |
| R-91 | Ghidra MCP | mcp | [bethington/ghidra-mcp](https://github.com/bethington/ghidra-mcp) | Apache-2.0 | medium | cybersecurity.md, systems_programming.md, embedded_iot.md | Lets an agent read and annotate a program open in Ghidra (R-20); needs the exact Ghidra version of its release and Java 25. Keep it on loopback and leave script execution off | 2026-12-23 |
| R-92 | FreeCAD Robust MCP | mcp | [spkane/freecad-addon-robust-mcp-server](https://github.com/spkane/freecad-addon-robust-mcp-server) | Apache-2.0 | medium | mechanical_cad.md | Builds and edits FreeCAD models and macros; the bridge runs Python with the user's file and network rights, so stop it when it is not needed | 2026-12-23 |
| R-93 | TIA Portal MCP | mcp | [bulaofen0036-coder/TIA_Portal_Openness_MCP](https://github.com/bulaofen0036-coder/TIA_Portal_Openness_MCP) | MIT | high | automation.md | Creates and changes Siemens TIA Portal V20/V21 projects, PLC blocks, and WinCC screens through a prebuilt executable; write approval is left to the MCP client, so work on a copy of the project and review it before any download to a PLC | 2026-12-23 |

## Install Methods

How `scripts/install_resource.py` installs each resource. **copy**: download the repository at **Ref** and copy every skill folder (a folder with `SKILL.md`) under **Path** into the target project; nothing from the resource is executed; `--skill` narrows it to named folders. **manual**: the script only shows the README at **Ref**; the user installs it.

| ID | Method | Ref | Path |
|---|---|---|---|
| R-01 | copy | c1c8a8c1471069fb0e188eeaff69b8e8db6564a8 | skills/security-audit |
| R-02 | copy | 7675fe1c59cd0999953a0935c5617185370724e9 | . |
| R-03 | copy | 000650b156983f5159695b441477f4e63b25dc85 | skills/no-ai-slop |
| R-04 | copy | cac5dd3efd9edbc241056c5059e0d7cf6da89311 | skills/i-have-adhd |
| R-05 | copy | 22f0b463e7a5e579904dd6211a520321035526f7 | skills |
| R-06 | copy | f72828b1963140a33111a18bb3c4c64ebac305bc | skills |
| R-07 | manual | 2c606141936f1eeef17fa3043a72095b4765b9c2 | - |
| R-08 | manual | 4adeee6732a12d1540f49a4d50a38ce8c97f9a53 | - |
| R-09 | manual | 28ca40e4858b33fd711d7765e0ea174e3d1e6f7c | - |
| R-10 | manual | 669039194fe272fe458c3c112cb6441b6dcc25a2 | - |
| R-11 | copy | c1b12c1771c2314a7f2ea0ec7d503f50e323f6c4 | plugins/caveman/skills |
| R-12 | manual | 96c09ae6a5a7aa634de1b239321b738d58c45112 | - |
| R-13 | manual | d72e56fbbc58373058f89fd8476604e6f1baaefa | - |
| R-14 | manual | 3f3bb5cf68eac5458d8252f6ffa97c0f0347c825 | - |
| R-15 | manual | b1887292f0eb8026d74f7c23f32c1ca879291e70 | - |
| R-16 | manual | fc0f99a5c54e40e60270c4f91c20ebaef03bb924 | - |
| R-17 | manual | e2861f1d2649df81d4799dcada26b2346401cdc8 | - |
| R-18 | manual | fcfd78cccd87d1932838bf8bdabe240de10b3226 | - |
| R-19 | manual | 8215c77901eb6db6aa31aa719483460b0b9cf8a4 | - |
| R-20 | manual | 2cd632d165458b778557647ad81bd0b3ac93b68e | - |
| R-21 | manual | d08c33279d2ca2f0e289c2f1c013f68eedfaff94 | - |
| R-22 | manual | 34f519533bc175d2fe287ab8316b0dd99bb9cc43 | - |
| R-23 | copy | a91262ac1109051e014662d42ecb0b7bc1f113b1 | . |
| R-24 | copy | d493a68c765801dc4dd656f023d30534df41f51a | skills/diagram-design |
| R-25 | copy | 9b553f6f9ae69c4fa6d9cbeccc97f96d4c229d87 | .claude/skills |
| R-26 | manual | 6b5299e8a83ceffa73d4fc4e148905bb3eeeeb55 | - |
| R-27 | manual | 1c3292069e5e04b6f206734eaa64464c6fc10cea | - |
| R-28 | manual | dff6128a7aca57ad2b8655285adeacd00a1b4d5f | - |
| R-29 | manual | 60e708c9588cdd027f24cd1b6de29abc0c6c3cb0 | - |
| R-30 | manual | 51c650ae75515583d976dd473fe98d2d296c0f48 | - |
| R-31 | manual | 9ff5d718b696ff4bd96e7467ece9140168f8034a | - |
| R-32 | manual | f599db7b1f4dbc3208ae0991792fc4b52181290a | - |
| R-33 | manual | 67c22388ece0ed8a7cdc0ea99120875263459a53 | - |
| R-34 | manual | ef2ef536f0a22af363c03429333af699f0e643ca | - |
| R-35 | manual | 738cdaa347236403a112d06f4cd66cab2d19ae61 | - |
| R-36 | manual | 5cf92330404ea5860077b488557bdce2268e980e | - |
| R-37 | manual | 257d8763d4ef5d464d998380c044dcf9866b094a | - |
| R-38 | manual | a58c96e7a24e5a5ef385c6d02932b6885c81e13d | - |
| R-39 | manual | 94bd8f25a2d4375f7e98be17b3a87acee3691be5 | - |
| R-40 | manual | 3de60409b24e11a2153086a5a626030ca96ceb2e | - |
| R-41 | copy | 84dd153ff6bb4f9489d8d2d1876bdc94b338bda1 | skills |
| R-42 | copy | 92ded2dd7e5bd291ad798571dfca5b226b229a2c | skills |
| R-43 | manual | b6d4d8b3c35178104c2e45a7a180cca1f8adf81a | - |
| R-44 | manual | 6c05e3808dac7f797a574d3f4a2e38f940d7ee4b | - |
| R-45 | manual | 3eecdf3679eeab273f65cb96e241bc5893e321bb | - |
| R-46 | manual | 505e299a1bfe506a31c20a655f677c1bed951533 | - |
| R-47 | manual | c8b882174a4a67ef0ff56ea9eb1f02fd62e764e5 | - |
| R-48 | manual | bffea524abb2a9e5c841e9019d36c57ce5494bbd | - |
| R-49 | manual | a78842f051338bb34e35d32dc02503f331804a26 | - |
| R-50 | copy | c01848810e995f356b91dfcf5d1d24fa8c5dda67 | skills/ponytail |
| R-51 | manual | b60338cdfbccfd2783ada25473513f3b2a20ac5f | - |
| R-52 | manual | a5f10efa1469f3e59fde8b6326e674a8eafb448c | - |
| R-53 | manual | 98a2eba87382eaebbf9d1b6b544082540172d4ff | - |
| R-54 | manual | 82adfce16fc17cafae3b4c1d6999208fe8645a7c | - |
| R-55 | copy | 8bc2f5610d3843b3ffa31a142effe6b6337fef3c | . |
| R-56 | manual | 31479eb0b95cfd92aacf575fd0c2779d468694fd | - |
| R-57 | manual | cf40f6eb937e8ec9212250622e95d59b276f6802 | - |
| R-58 | manual | c598c374061fbbf64dfcf3e736ffc50bd4fdc002 | - |
| R-59 | manual | 2f727aa8bc67f462b200a7b494bac2551ba89456 | - |
| R-60 | manual | ef58ddf64c640beb812532e278d27ffc31f6f963 | - |
| R-61 | manual | db52e28f4d9ded852ab3942cea316258ae4ef346 | - |
| R-62 | copy | 7b01aa91a3f0074dadc00d6d4b3d098ab12dcbfd | skills/unslop |
| R-63 | manual | 990a5dcc995de6690a4af28ad65c2cad0b2eb475 | - |
| R-64 | manual | 5f0a59a4b58fd4e1eac60b95447bfb8005412902 | - |
| R-65 | manual | c952ae55e4c284e7f04523d6f672d53365207d9f | - |
| R-66 | copy | fd9385b0cfe1b96bebce3898fbd506d73eff5a9d | skills |
| R-67 | manual | d95277f2d684b4004383158cd71772e82dfd5cdb | - |
| R-68 | manual | 1571cbd75eab08709e5ae3781d9e14a2b0ffd893 | - |
| R-69 | manual | 9007b363d8f61e855a8b455442c39ac133188fb9 | - |
| R-70 | copy | 03ceb42f7fa2c4439aca01752118044baabffb8f | skills/watch |
| R-71 | manual | d355902ac233b4c8ea65596dc0f4126fc679581b | - |
| R-72 | manual | 3c761b60f7ef4c27c8254692b7138b63ff9a90df | - |
| R-73 | manual | 10d1412092580a9d57a48a20ef1bd57c1094a634 | - |
| R-74 | manual | a6e441460743aa0db478f01363b2c6876bbd761e | - |
| R-75 | manual | 7e378be413d4d16eefd72b7592453b8d5cafea17 | - |
| R-76 | manual | b633d400451723bcf6a14b2e95122b60fd51c522 | - |
| R-77 | manual | bbbdcc62ebb025d089e1a3fcf8dc863130cc201d | - |
| R-78 | manual | 0d9b09564fc85049a959973f3199411fadad7628 | - |
| R-79 | copy | df07b8e518e10cdecd8cd7712d9958b6f396250e | skills/arena |
| R-80 | manual | b7563257b82723a5c5a9f30b20a06999953f7077 | - |
| R-81 | manual | f3e9cf1d11165998acdf5bc9b54a62ea2008cbd1 | - |
| R-82 | manual | 8dd699a59e36ed1eba6c28ba7d6f17e73fb0f925 | - |
| R-83 | manual | 21a2955cb1edaf84c80d69c172271dec12fdb3cb | - |
| R-84 | manual | c41a67a6e4a1832d0af964e4880f3f930863f602 | - |
| R-85 | copy | 2abf2ffbba4392109dac78d510265859febd2c4e | skills |
| R-86 | copy | 43d0e1faa2c671b07264cfd5e2406d6f5745eba5 | plugins/obsidian/skills |
| R-87 | copy | 0e94a9e517cb2539bfd30694f5d785f610c27374 | . |
| R-88 | copy | 545e9d9aaf00df6a5ac8ff6c7bb3f977a6621bbf | skills |
| R-89 | copy | 34f93c1e409156958cc7c410ab1aa88ab512f10f | . |
| R-90 | copy | 1b32f81724c0d71fe9ef093ca44697f559fdab6e | . |
| R-91 | manual | 19c36f19df7175efed0c190f25ca6d7921809886 | - |
| R-92 | manual | beddb6aed03cb43847e425731d8c58cd0befa3d6 | - |
| R-93 | manual | 94f4f44245b796b9088cd0c0c806f4731e526962 | - |

## Not listed

| Resource | Reason |
|---|---|
| Ghost Downloader 3 | Advertised for bypassing bot detection |
| "Watermarks Remover" skill | Meant to hide that text came from an AI; no verifiable repository |
| Day Trader skills | Trading guidance is outside Archon's scope |
| BLA, ReClarity | BLA weaves decoy code into the project's own source, which harms maintenance and review; ReClarity (21 stars at review time) only undoes BLA |
| AI Website Cloner Template | Rebuilds other sites with their content and assets, a copyright risk; design-extract (R-74) reads a design system without copying the site |
| prompts.chat | Generic role prompts; overlaps the personas without their sources and standards |
| AppFlowy, Cal.com, OpenProject, OpenWhispr, Cap, VoiceStudio, Chatwoot, Open Generative AI | End-user applications; an agent does not work better in a project because of them |
| MiroFish | Simulates social-media reactions with AI agents (AGPL-3.0). No measured forecast accuracy in its README; an open report shows different results for the same input; uploads go to Zep Cloud and the chosen model service; the API listens on all network interfaces and accepts an unchecked file-name parameter. Not evidence for demand, price, or sales |
| Miro | Hosted product; diagram-design (R-24) produces diagrams as files in the project |
| Harness² | Research framework for benchmark runs (Linux, Python 3.12), not an agent resource for a project |
| napkin | No commits since 2026-02; a mistake log per repository duplicates KNOWN_ISSUES.md and agent memory |
| agency-agents | Hundreds of role prompts; overlaps Archon's personas without their sources, standards, and severities |
| t3code `test-t3-app` skill | Tests the t3code repository only |
| KiStack | Same scope as kicad-happy (R-41), with less analysis tooling |
| PlatformIO MCP servers (powerdragonfire, jl-codes) | 11 and 58 stars at review time; the `pio` CLI already covers build, upload, monitor, and test |
| Humanizer, Understand Anything, Claude HUD | Overlap No AI Slop (R-03) and Graphify; a status line does not change a project's result |
| Connected Papers, SciSpace, Jenni | Hosted products, nothing to download |
| tlk-hex | 18 stars and a non-standard license at review time |
| Google Stitch, Nano Banana 2 | Hosted products, nothing to download |
| Prompt packs sent by DM (animations, drone POV, image styles, CV, security prompts, command lists) | No public source |
| App stack services (Vercel, Stripe, Clerk, Sentry, …) | Project services, already covered by persona toolchains |
| BetterSPICE | Commons Clause license, not open source; `spice` in kicad-happy (R-41) runs on ngspice |
| dotnet-skills | 299 skills in one repository, and one pipes a download into a shell |
| turkce-humanizer | Same purpose as Turkish Anti-AI Skill (R-85) |
