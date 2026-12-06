# Agent Resources Registry

Third-party skills, plugins, MCP servers, and CLIs that an AI agent can install to work better in a domain. Archon recommends them in Phase 0 Step 2c ([00_detection.md](architecture/00_detection.md)); personas stay tool-neutral, so a resource is listed here once and mapped to personas through **Applies to**.

> **Last Reviewed:** 2026-12-06. Stars, licenses, and repositories change: re-check a row whose **Checked** date is older than 180 days before recommending it.

## Install policy

1. Never install a resource without the user's explicit approval of that resource in the conversation. Approval of one resource does not extend to another.
2. Before asking, state the source URL, license, risk level, what it runs, and where data goes.
3. Read the skill or plugin files before installing; install from a tagged release or a recorded commit, not a moving branch.
4. **high** risk needs the user to accept the data flow in their own words. A resource that sends code or prompts to a third party is never installed in a project that handles secrets, personal data, or export-controlled material without that acceptance.
5. Record each installed resource in the target's AGENTS.md: ID, version or commit, date, and who approved it.
6. Install with `python scripts/install_resource.py R-NN --target <project>`. It asks before each resource (a high-risk one also needs its ID typed back), downloads only the pinned commit, copies skill files, never runs code from the resource, and records the install in the target's AGENTS.md. Resources marked **manual** in the Install Methods table are installed by the user from their README.

**Risk levels**

| Risk | Meaning |
|---|---|
| low | Instructions only (skill or CLAUDE.md text); runs nothing by itself |
| medium | Runs local code, a CLI, a local MCP server, or a self-hosted app; data stays on the user's machine or their own server |
| high | Intercepts model traffic, shell commands, or tool output; records sessions in the background; drives a signed-in browser; attacks a running system; or sends code or prompts to a third-party service |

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
| R-32 | Claude SEO | skill | [AgriciDaniel/claude-seo](https://github.com/AgriciDaniel/claude-seo) | MIT | low | web_mobile_apps.md | Technical, content, and AI-search SEO audit with prioritized fixes | 2026-12-06 |
| R-33 | OpenSEO | app | [every-app/open-seo](https://github.com/every-app/open-seo) | MIT | medium | web_mobile_apps.md | Self-hosted keyword research, rank tracking, and site audits with MCP support | 2026-12-06 |
| R-34 | Open Notebook | app | [lfnovo/open-notebook](https://github.com/lfnovo/open-notebook) | MIT | medium | llm_applications.md, ai_ml.md, technical_writing.md | Self-hosted NotebookLM alternative; documents go to the model provider you configure | 2026-12-06 |
| R-35 | ComfyUI | app | [Comfy-Org/ComfyUI](https://github.com/Comfy-Org/ComfyUI) | GPL-3.0 | medium | game_dev.md, ar_vr_xr.md, ui_ux_design.md, ai_ml.md | Local image and video generation with a node graph | 2026-12-06 |
| R-36 | PaddleOCR | cli | [PaddlePaddle/PaddleOCR](https://github.com/PaddlePaddle/PaddleOCR) | Apache-2.0 | medium | data_engineering.md, ai_ml.md, llm_applications.md | Local OCR and document parsing to structured data | 2026-12-06 |
| R-37 | OfficeCLI | cli | [iOfficeAI/OfficeCLI](https://github.com/iOfficeAI/OfficeCLI) | Apache-2.0 | medium | technical_writing.md, erp_enterprise.md | Agent read and edit access to Word, Excel, and PowerPoint files | 2026-12-06 |
| R-38 | Hermes Agent | app | [NousResearch/hermes-agent](https://github.com/NousResearch/hermes-agent) | MIT | high | llm_applications.md | Self-improving autonomous agent with chat-app integrations; study it as an agent design, not as a project dependency | 2026-12-06 |
| R-39 | LifeOS | app | [danielmiessler/LifeOS](https://github.com/danielmiessler/LifeOS) | MIT | medium | personal | AI-assisted personal life operating system | 2026-12-06 |
| R-40 | AI Job Search | skill | [ai-job-search-dev/ai-job-search](https://github.com/ai-job-search-dev/ai-job-search) | MIT | medium | personal | Job applications: tailored CV, cover letter, interview practice | 2026-12-06 |

## Install Methods

How `scripts/install_resource.py` installs each resource. **copy**: download the repository at **Ref** and copy every skill folder (a folder with `SKILL.md`) under **Path** into the target project; nothing from the resource is executed. **manual**: the script only shows the README at **Ref**; the user installs it.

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
| R-32 | manual | b209a0976b2bf5b1363c537c2505a53c2680316f | - |
| R-33 | manual | 67c22388ece0ed8a7cdc0ea99120875263459a53 | - |
| R-34 | manual | ef2ef536f0a22af363c03429333af699f0e643ca | - |
| R-35 | manual | 738cdaa347236403a112d06f4cd66cab2d19ae61 | - |
| R-36 | manual | 5cf92330404ea5860077b488557bdce2268e980e | - |
| R-37 | manual | 257d8763d4ef5d464d998380c044dcf9866b094a | - |
| R-38 | manual | a58c96e7a24e5a5ef385c6d02932b6885c81e13d | - |
| R-39 | manual | 94bd8f25a2d4375f7e98be17b3a87acee3691be5 | - |
| R-40 | manual | 3de60409b24e11a2153086a5a626030ca96ceb2e | - |

## Not listed

| Resource | Reason |
|---|---|
| Ghost Downloader 3 | Advertised for bypassing bot detection |
| "Watermarks Remover" skill | Meant to hide that text came from an AI; no verifiable repository |
| "Day Trader" skill pack | No verifiable repository; trading guidance is outside Archon's scope |
| "Academic Research Skills" | The advertised repository could not be found |
| "Unlimited OCR" (Baidu) | Model could not be identified; PaddleOCR (R-36) is Baidu's open OCR project |
| BLA, ReClarity | No repositories found |
| tlk-hex | 18 stars and a non-standard license at review time |
| Google Stitch, Nano Banana 2 | Hosted products, nothing to download |
| Prompt packs sent by DM (animations, drone POV, image styles, CV, security prompts, command lists) | No public source |
| App stack services (Supabase, Vercel, Stripe, Clerk, Sentry, …) | Project services, already covered by persona toolchains |
