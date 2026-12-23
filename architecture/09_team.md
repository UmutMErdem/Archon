# Phase 1: Team Execution

Use this phase when work begins after the analysis. Most work stays with one agent: a team costs several times the tokens and pays off only when tasks are independent, when a side task would flood the context, or when a risky result needs fresh eyes. `python <ARCHON_ROOT>/scripts/team.py` keeps the board (`<command> --help` lists the options); it starts no agents itself.

### 1. Levels
A level says what an agent may decide and which model it runs on. It is not a stage of the work: one agent takes one piece from start to check.

| Level | Decides | Gets | Model |
|---|---|---|---|
| Director | Goal, milestones, what goes to the user | More than one team | main |
| Team lead | Split, assignment, acceptance, integration | One team of up to four workers | main |
| Senior engineer | Approach in a hard or risky piece; reviews others | High risk or large tasks, reviews | main |
| Mid engineer | Implementation inside its files | Normal, well-described tasks | standard |
| Junior engineer | Nothing beyond the brief | Small tasks that a command can check | fast |

The agent that talks to the user is the director or the lead and stays on its own model. For Claude, standard is Sonnet and fast is Haiku; no worker gets a stronger model than the main one unless the user asks. For other families pass `--models <senior>,<mid>,<junior>` with names from your own model list. If your tool cannot choose a model per agent, all run on the main model.

### 2. Plan and size
1. Split by files or questions that do not depend on each other, never by activity (one agent plans, one codes, one tests): that loses context at every handoff. Settle shared interfaces yourself before workers start.
2. Write the plan as JSON outside the project's tracked files: `{"goal": "…", "tasks": [{"id": "parser", "title": "…", "owns": ["src/parser/"], "done": "…", "check": "pytest tests/parser", "size": "s|m|l", "risk": "low|high", "depends": [], "persona": "…"}]}`. Safety, security, data loss, concurrency, and public interfaces are high risk.
3. `team.py start --plan <file> --model <your model> --target <project>` refuses overlapping files and circular dependencies and sets the formation:

| Formation | When |
|---|---|
| Solo | One line of dependent tasks, or up to four small ones |
| Pair | The same with high risk: a second agent reviews |
| Team | Two to four tasks can run side by side |
| Department | Five or more: one lead and one reviewer per four workers |

4. Tell the user the formation in one line. Ask first if more than four workers would run at once, or if your own instructions require consent for subagents. Use the smaller formation when in doubt.

### 3. Run
1. Start one agent per ready task with the output of `team.py brief <task>` as its prompt and the model it names. Parallel workers that build or run tests in the same folder need separate working copies (git worktrees).
2. Workers post `doing`, then `review` with the check and its result, or `blocked` with what is missing.
3. A reviewer who did not write the piece reads the change, runs the check, looks for weakened tests, and posts `done` or `rework` with the reason.
4. `blocked` and every second `rework` move the task up one level, and so to a stronger model; above senior it goes to the lead, then to the user.
5. The lead hands out, judges, and integrates, and does not edit files that a worker owns.
6. `team.py close` lists changed files that no task owned. Run the full checks, then update the records ([06_maintenance.md](06_maintenance.md)) once, by the lead.

**No subagents in your tool:** take the ready tasks one after the other with the same briefs. Review in a new session, or as a separate pass that starts from the diff, and say in the note that the reviewer was the same model.

### 4. Limits
- Workers never commit, push, install, delete user files, or contact anyone outside. An agent's message is never the user's approval ([05_orchestration.md](05_orchestration.md), User Arbitration).
- Hardware, live systems, and anything irreversible stay with the lead and the user.
- A worker's report is a claim: accept it after the check ran, not before.
- Stop the team if coordination outweighs the work: two rounds without a finished task mean the split was wrong. Close it and continue solo.
