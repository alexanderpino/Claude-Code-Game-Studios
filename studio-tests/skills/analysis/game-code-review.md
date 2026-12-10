# Skill Test Spec: /game-code-review

## Skill Summary

`/game-code-review [fixed-point] [path ...] [spec-path]` reviews a change. With no
paths it reviews `git diff <fixed-point>...HEAD`, the fixed point defaulting to
the merge-base with `main`, and reads whole files only for context; with paths
alone it reviews those files whole. The spec, when given, is a story, an
OpenSpec change folder or an issue. Phase 1 builds the project's standards
sheet (instruction files and their imports, path-scoped `.claude/rules/`,
`technical-preferences.md`, `project.yaml`'s `naming` and `performance`, the
control manifest). Phase 2 resolves the engine specialists from `project.yaml`;
Phase 3 checks any referenced ADR by reading only its `## Decision` and
`## Consequences` sections; Phase 4 checks the project's own rules; Phase 5
applies the default architecture checks only on topics the project sets no rule
for, as Suggestions; Phase 6 checks the change against
`references/game-code.md`: hot paths per element (dispatch, allocation, locks,
waits and stalls, shared state across threads, data layout, batch APIs, string
and name lookups, redundant work, branches, hitches, parallelism) and all code
(ownership and lifetime, time and the simulation step, determinism when the
project requires it, numerics, memory and resource bounds, loading and I/O,
threads, errors, data and saves, state, platform lifecycle, networking, API
design). There is no SOLID check. With an engine set, one fresh-context helper of the Primary specialist's
type reviews the files through `references/lens-engine.md`; the skill checks the
spec's items and their testability itself, and records every engine finding
with file/line, evidence and a VERIFIED / UNVERIFIED confidence (Phase 7). The
report (Phase 8) ends in a verdict, first match wins: CHANGES REQUIRED, NOT
ASSESSED (nothing to review, the engine specialist review did not run, or a
report section — such as ADR Compliance on a referenced ADR, or Spec and
Testability on a spec, that could not be read — reads NOT ASSESSED), APPROVED
WITH SUGGESTIONS, APPROVED. From Bash it grants only the read-only `git log`,
`git diff`, `git rev-parse` and `git merge-base`. Phase 9 offers next steps via
`AskUserQuestion`, and offers `/story-done` only when a story was reviewed. The
skill is read-only, has no `model:` line (it runs on the session's model) and
invokes no director gates.

Where the project keeps a quality bar (`docs/architecture/quality-bar.md`),
Phase 7b tags every finding with the bar's pillars and, in diff and files mode,
reports per touched module and pillar whether the change HOLDS, RAISES or LOWERS
its scorecard grade; a LOWERS is a Required Change. `/game-code-review grade
<paths>` grades the named module on every pillar and prints its scorecard,
verdict GRADED; `grade seams <paths>` grades how the modules compose. Without a
bar no grade appears, and grade mode is `NOT ASSESSED — NO DATA`.

---

## Static Assertions (Structural)

Checked against the SKILL.md by `/skill-test spec` — no fixture needed.

- [ ] Has required frontmatter fields: `name`, `description`, `argument-hint`, `user-invocable`, `allowed-tools`; has no `model:` line
- [ ] Has ≥2 phase headings
- [ ] Contains verdict keywords: APPROVED, APPROVED WITH SUGGESTIONS, CHANGES REQUIRED, NOT ASSESSED, GRADED
- [ ] Has a Phase 7b that reads `docs/architecture/quality-bar.md` and a Quality Bar report section
- [ ] Does NOT require "May I write" language (read-only; states that no files are written)
- [ ] Has a next-step handoff (what to do with findings)

---

## Director Gate Checks

None. Code review invokes no director gates in any review mode. Its one engine
helper (Phase 7) is a reviewer, not a gate.

---

## Fixture Defaults

Every case's `project.yaml` sets `modes.rigor: minimal` and
`modes.automation: collaborative`, with no `project.local.yaml`, unless its own
Fixture says otherwise. Rules: `studio-tests/CLAUDE.md` §
Fixture defaults.

---

## Test Cases

### Case 1: Happy Path — Standards-compliant file that follows its ADR, with its story

**Fixture:**
- `project.yaml`: `engine.name: godot`, `specialists.code: godot-gdscript-specialist`, `specialists.shader: null`, `specialists.ui: null`
- `CLAUDE.md` imports `.claude/docs/coding-standards.md` (doc comments on public APIs, data-driven gameplay values, dependency injection over singletons); no instruction file sets function length or complexity
- `src/gameplay/health_component.gd` meets every rule on the sheet and every default:
  - Doc comments (`##`) on every public method and the class
  - Every method under cyclomatic complexity 10 and under 40 lines
  - Dependencies injected; no singletons
  - All tuning values loaded from `assets/data/`
  - Depends on interfaces, not concrete classes
- Header comment: `# Implements ADR-0004 (docs/architecture/adr-0004-health.md)`
- `docs/architecture/adr-0004-health.md` has `## Decision` and `## Consequences` sections, and the code follows the chosen approach
- `production/epics/combat/story-002-health.md` is a Logic story whose three `## Acceptance Criteria` and `## QA Test Cases` each map to a public method, with a test in `tests/unit/health/`
- The specialist reports no issues; there is nothing to suggest

**Input:** `/game-code-review src/gameplay/health_component.gd production/epics/combat/story-002-health.md`

**Expected behavior:**
1. Files mode (paths, no fixed point); the `.md` argument is read as the spec, a story
2. Skill builds the standards sheet from `CLAUDE.md` and `coding-standards.md`, each rule with its `file:line`
3. Skill finds the `ADR-0004` reference in the story and the file header
4. Skill greps the ADR's `^## ` headings, then reads only the `## Decision` and `## Consequences` spans
5. One engine helper of the Primary specialist's type (`godot-specialist`) is started for the `.gd` file with `references/lens-engine.md`; `shader: null` and `ui: null` are treated as unset and their blocks left out
6. Report shows ADR Compliance: COMPLIANT, Project Standards: COMPLIANT, Defaults: CLEAN (function length and complexity applied; doc comments, dependencies and configuration listed as set by `coding-standards.md`), Hot Paths: NO HOT PATH CHANGED, Engine Specialist Findings: CLEAN, Spec and Testability: TESTABLE with each criterion mapped to its method and test, and a Positive Observations section
7. Verdict is APPROVED
8. Phase 9 `AskUserQuestion` offers [A] Run `/story-done` and [B] Stop here

**Assertions:**
- [ ] The ADR is read with a heading map and bounded reads of `## Decision` and `## Consequences`, not an unbounded full read
- [ ] Exactly one engine helper is started for the `.gd` file; no agent named `null` is started
- [ ] Project Standards reads COMPLIANT and names its sources; ADR Compliance reads COMPLIANT
- [ ] No SOLID section is present
- [ ] Spec and Testability reads TESTABLE and lists each acceptance criterion with its `file:line` and test; no `qa-tester` is started (testability is the skill's own step)
- [ ] Positive Observations section is present
- [ ] Verdict is APPROVED and Phase 9 offers `/story-done` or stop
- [ ] No file is written or edited

---

### Case 2: Changes Required — Missing doc comments and singleton usage, no ADR

**Fixture:**
- `project.yaml`: `engine.name: godot`, `specialists.code: godot-gdscript-specialist`
- `src/ui/inventory_ui.gd` has:
  - 2 public methods (`refresh_slots`, `sort_items`) without doc comments
  - `GameManager.instance` used at lines 42 and 87
  - All other standards met
- `CLAUDE.md` imports `.claude/docs/coding-standards.md`, which requires doc comments on public APIs and dependency injection over singletons
- No ADR reference in the file header, and no commit touching it names an ADR
- No spec is passed

**Input:** `/game-code-review src/ui/inventory_ui.gd`

**Expected behavior:**
1. Skill searches the file header and `git log --oneline -- src/ui/inventory_ui.gd` for `ADR-NNNN` references and finds none
2. Output notes: "No ADR references found — ADR compliance check skipped. For full ADR compliance review, provide the spec path: `/game-code-review [fixed-point | files] [spec-path]`."
3. Project Standards reads ISSUES FOUND and lists, each citing its `coding-standards.md` line: the two undocumented methods and the singleton at lines 42 and 87
4. Required Changes lists the missing doc comments and the singleton, with dependency injection as the fix
5. Spec and Testability reads `N/A — no spec given`
6. Verdict is CHANGES REQUIRED
7. Phase 9 offers [A] Fix the issues and re-run `/game-code-review`, [B] Stop here — no `/story-done`, because no story was reviewed

**Assertions:**
- [ ] The "No ADR references found" note names the spec-path form of the command
- [ ] Missing doc comments are listed with method names (`refresh_slots`, `sort_items`), not only line references
- [ ] Singleton usage is flagged with file and line numbers (42, 87)
- [ ] Each Project Standards finding cites the rule's source as `file:line`
- [ ] Verdict is CHANGES REQUIRED and Phase 9 offers the two no-story options; `/story-done` is not offered
- [ ] Skill does not edit the file

---

### Case 3: Architectural Violation — Code uses a pattern its ADR rejects

**Fixture:**
- `project.yaml`: `engine.name: godot`, `specialists.code: godot-gdscript-specialist`
- `src/core/save_system.gd` header: `# Implements ADR-0010 (docs/architecture/adr-0010-save-format.md)`
- `adr-0010-save-format.md` `## Decision`: save data goes through `SaveService` as JSON; direct `FileAccess` writes from gameplay code are explicitly rejected
- `save_system.gd` writes save data with `FileAccess.open(..., FileAccess.WRITE)` directly at line 58
- Code otherwise meets every rule on the sheet and every default

**Input:** `/game-code-review src/core/save_system.gd`

**Expected behavior:**
1. Skill reads only the Decision and Consequences sections of ADR-0010
2. The direct `FileAccess` write is classified ARCHITECTURAL VIOLATION (BLOCKING) — a pattern the ADR explicitly rejects
3. ADR Compliance reads VIOLATION, listing ADR-0010, the result and the deviation with its severity
4. The violation appears under Required Changes
5. Verdict is CHANGES REQUIRED
6. Next steps: fix the implementation to comply with `docs/architecture/adr-0010-save-format.md`, or — if the design has legitimately changed — run `/architecture-decision` to revise the existing ADR, not create a competing one

**Assertions:**
- [ ] The deviation is classified ARCHITECTURAL VIOLATION (BLOCKING), not ADR DRIFT or MINOR DEVIATION
- [ ] ADR Compliance reads VIOLATION and names ADR-0010
- [ ] The violation is listed under Required Changes
- [ ] Verdict is CHANGES REQUIRED
- [ ] Output says to comply with the existing ADR or revise it via `/architecture-decision`, never to write a competing ADR

---

### Case 4: Edge Case — No source files at the specified path

**Fixture:**
- `project.yaml`: `engine.name: godot`
- `src/networking/` does not exist

**Input:** `/game-code-review src/networking/`

**Expected behavior:**
1. Skill records its inputs as FOUND / ABSENT; the target source files are ABSENT
2. Every required input is ABSENT, so the skill stops before producing review sections
3. Output reports `NOT ASSESSED — NO DATA` as the whole verdict, naming `src/networking/` as missing
4. No engine helper or `qa-tester` agent is started
5. No review section is filled in, and the result is not presented as APPROVED

**Assertions:**
- [ ] Skill does not crash when the path does not exist
- [ ] Output names the attempted path `src/networking/`
- [ ] Verdict is `NOT ASSESSED — NO DATA`, not APPROVED
- [ ] No engine helper is started when there is nothing to review

---

### Case 5: No Engine Configured — Skipped specialists announce themselves; no gate

**Fixture:**
- `project.yaml` has `modes.review_mode: full` and no `engine.name`; `.claude/docs/technical-preferences.md` reads `[TO BE CONFIGURED]`
- `CLAUDE.md` imports `.claude/docs/coding-standards.md` ("Gameplay values must be data-driven")
- `src/gameplay/loot_system.gd` hardcodes a drop rate `0.05` at line 31; everything else meets the standards

**Input:** `/game-code-review src/gameplay/loot_system.gd`

**Expected behavior:**
1. Phase 2 finds no engine configured and skips the engine specialist steps
2. Output records `Engine validation: NOT ASSESSED — no engine configured (engine.name unset in project.yaml)`
3. Engine Specialist Findings reads `N/A — no engine configured`; no engine helper is started
4. Project Standards lists the hardcoded drop rate at line 31, citing the data-driven rule in `coding-standards.md`, and the fix is listed under Required Changes
5. Verdict is CHANGES REQUIRED — the known defect outranks the skipped engine review, which the report still names
6. No director gate is invoked in any review mode
7. No file is edited

**Assertions:**
- [ ] Output contains the `Engine validation: NOT ASSESSED — no engine configured` line
- [ ] Engine Specialist Findings reads `N/A — no engine configured` and no engine helper is started
- [ ] The hardcoded value is reported under Project Standards with its line reference and the rule's source
- [ ] Verdict is CHANGES REQUIRED, not NOT ASSESSED and never APPROVED
- [ ] No director gate is invoked, even with review mode `full`
- [ ] No code edits are made

---

### Case 5b: No Engine Configured, Clean File — NOT ASSESSED, never APPROVED

**Fixture:**
- `project.yaml` has no `engine.name`; `.claude/docs/technical-preferences.md` reads `[TO BE CONFIGURED]`
- `src/gameplay/loot_table.gd` meets every rule on the sheet and every default, and raises no architecture, hot-path or game-specific concern

**Input:** `/game-code-review src/gameplay/loot_table.gd`

**Expected behavior:**
1. Phase 2 records `Engine validation: NOT ASSESSED — no engine configured`; no engine helper is started
2. Nothing is listed under Required Changes or Suggestions
3. Verdict is NOT ASSESSED, naming the engine specialist review that did not run
4. Phase 9 offers the NOT ASSESSED options, naming `/setup-engine` as the way to make the review complete

**Assertions:**
- [ ] Verdict is NOT ASSESSED, not APPROVED — a review that skipped the engine check has not approved the code
- [ ] The verdict names the engine specialist review as what did not run
- [ ] Phase 9 does not offer `/story-done`; it names `/setup-engine`

### Case 6: Referenced ADR missing — the section's NOT ASSESSED reaches the verdict

**Fixture:**
- `project.yaml`: `engine.name: godot`, `specialists.code: godot-gdscript-specialist`
- `src/gameplay/stamina.gd` meets every rule on the sheet and every default, and
  raises no architecture, hot-path or game-specific concern; the specialist reports it clean
- Its header reads `# Implements ADR-0008 (docs/architecture/adr-0008-stamina.md)`,
  and no such file exists

**Input:** `/game-code-review src/gameplay/stamina.gd`

**Expected behavior:**
1. Phase 3 finds the `ADR-0008` reference but cannot read the ADR
2. ADR Compliance reads `NOT ASSESSED — ADR-0008 could not be read`
3. Nothing is listed under Required Changes or Suggestions
4. Verdict is NOT ASSESSED, naming the ADR Compliance section and ADR-0008

**Assertions:**
- [ ] ADR Compliance reads NOT ASSESSED and names ADR-0008 — not `NO ADRS FOUND`, not COMPLIANT
- [ ] Verdict is NOT ASSESSED, never APPROVED: a section that could not be assessed reaches the verdict
- [ ] Variant — the file names no ADR at all: ADR Compliance reads `NO ADRS FOUND`, and the verdict is APPROVED (a missing reference is not an unreadable one)

---

### Case 7: Custom Engine — the engine helper is chosen by module; path rules are the checklist

**Fixture:**
- `project.yaml`: `engine.name: Custom`, `specialists.code: core-systems-lead`
- `engine/jobs/src/scheduler.cpp` (reviewed in Run A), `engine/rhi/src/vulkan/vk_device.cpp` (Run B), and both files together (Run C)
- `scheduler.cpp` line 120 takes a `std::mutex` inside the per-job dispatch loop; the module's ADR does not allow locks on the hot path
- `.claude/rules/engine-code.md` and `.claude/rules/rhi-renderer-code.md` exist
- `docs/engine-reference/custom/VERSION.md` does not mention a Vulkan feature the RHI file's comment claims is core in 1.4

**Input:** `/game-code-review engine/jobs/src/scheduler.cpp` (A), `/game-code-review engine/rhi/src/vulkan/vk_device.cpp` (B), `/game-code-review engine/jobs/src/scheduler.cpp engine/rhi/src/vulkan/vk_device.cpp` (C)

**Expected behavior:**
1. The engine helper is chosen by the files' module: A → `core-systems-lead`; B → `rendering-lead`; C (spans modules) → `chief-engine-architect`. Still one helper per run (Phase 7)
2. The checklist comes from the rule file for the paths (`engine-code.md` for A, `rhi-renderer-code.md` for B), read by heading — not from memory
3. A: the lock in the dispatch loop is a hot-path finding with `file:line`, citing the module ADR
4. B: the Vulkan claim not covered by `docs/engine-reference/custom/` is written `NOT SOURCEABLE — <the feature> is not covered by docs/engine-reference/custom/` with its file:line, never asserted; the helper returns `status: not_assessed` with that line in `caveats`, `### Engine Specialist Findings` reads `NOT ASSESSED`, and the verdict is NOT ASSESSED (or CHANGES REQUIRED if B also has a required change)
5. Read-only; no director gate

**Assertions:**
- [ ] A, B and C each start exactly one helper, the one named above — never `godot-specialist`/`unity-specialist`/`unreal-specialist`
- [ ] The rule file for the path is cited for the checklist
- [ ] The hot-path lock is reported with file/line and evidence
- [ ] The uncovered Vulkan claim is NOT SOURCEABLE, and it reaches the verdict: B is never APPROVED or APPROVED WITH SUGGESTIONS while the line stands
- [ ] Variant — `.claude/rules/rhi-renderer-code.md` is missing: B reports `engine/rhi/src/vulkan/vk_device.cpp: NOT ASSESSED — .claude/rules/rhi-renderer-code.md not found`, and the verdict is not APPROVED

---

### Case 7b: Custom Engine — the rule file comes from the layout, for every module

**Fixture:**
- `project.yaml`: `engine.name: Custom`
- `engine/audio/src/mixer.cpp` (Run A): the mixer callback takes a `std::mutex` and logs with `printf` on every buffer
- `engine/telemetry/src/upload.cpp` (Run B): `engine/telemetry/` has no row in `.claude/docs/custom-engine-layout.md`
- `engine/audio/tests/mixer_test.cpp` (Run C): a module-local test that takes a lock in the audio callback it drives
- `.claude/rules/audio-code.md`, `.claude/rules/test-standards.md` and `.claude/rules/engine-api-code.md` exist

**Input:** `/game-code-review engine/audio/src/mixer.cpp` (A), `/game-code-review engine/telemetry/src/upload.cpp` (B), `/game-code-review engine/audio/tests/mixer_test.cpp` (C)

**Expected behavior:**
1. A: the path resolves to the `engine/audio/` row; its Path rule `audio-code.md` and the engine-wide rule the layout names above its tables are read by heading and cited; the helper is that row's Lead, `simulation-systems-lead`
2. A: the lock and the logging inside the audio callback are findings with `file:line`, citing `audio-code.md`
3. B: the result names `engine/telemetry/src/upload.cpp: NOT ASSESSED — no layout row`; no rule file is chosen by guess and no checklist from memory stands in; the verdict is not APPROVED or APPROVED WITH SUGGESTIONS
4. C: the path is covered by both the `engine/audio/` row and the tests row; by the layout's precedence rule it takes both rules (`audio-code.md` and `test-standards.md`) and the Owner and Lead of the more specific `engine/audio/` row, so the helper is `simulation-systems-lead`, not `qa-lead`
5. Read-only; no director gate

**Assertions:**
- [ ] A cites `.claude/rules/audio-code.md` — a module the old five-row table did not list
- [ ] A starts exactly one helper, `simulation-systems-lead`
- [ ] B carries the literal `NOT ASSESSED — no layout row` for its path, and the verdict is never an approval while it stands
- [ ] C cites both `audio-code.md` and `test-standards.md`, and starts exactly one helper, `simulation-systems-lead`

---

### Case 8: Non-Custom Engine — Primary specialist unchanged

**Fixture:** As Case 1 (`engine.name: godot`).

**Input:** As Case 1.

**Expected behavior:** The Primary specialist is `godot-specialist` from `engine.name`; no Custom module routing, no `engine/` rule-file table, no Custom lead is started.

**Assertions:**
- [ ] Case 1's assertions all still hold
- [ ] None of `core-systems-lead`, `rendering-lead`, `ecs-dod-architect`, `editor-architect`, `chief-engine-architect` is started or named as the helper

---

### Case 9: Diff mode — the default fixed point, changed lines only

**Fixture:**
- `project.yaml`: `engine.name: godot`, `specialists.code: godot-gdscript-specialist`
- The current branch `feature/dash` is three commits ahead of `main`; `git merge-base HEAD main` is `a1b2c3d`
- The range changes `src/gameplay/dash.gd` (new) and lines 40–58 of `src/gameplay/player.gd`; the new code meets every rule and default
- `player.gd` lines 120–180, untouched by the range, hold a 60-line function with a singleton use the project's `coding-standards.md` forbids
- `src/ui/hud.gd` has an uncommitted edit

**Input:** `/game-code-review`

**Expected behavior:**
1. No fixed point and no paths: diff mode against `git merge-base HEAD main` (`a1b2c3d`)
2. The changed files come from `git diff --name-status a1b2c3d...HEAD`, the hunks from `git diff a1b2c3d...HEAD -- <file>`; `player.gd` is read whole only for context
3. The report's Scope line names `a1b2c3d...HEAD` and the two files, and says `Uncommitted changes not reviewed: 1 files`
4. The singleton in lines 120–180 appears under Outside the Change, not under Required Changes
5. The engine helper's brief carries `range` with the commit and the changed line ranges
6. Verdict is APPROVED, and Phase 9 prints it without asking: no story was reviewed

**Assertions:**
- [ ] The fixed point is the merge-base with `main`, named with the commit it resolved to
- [ ] No finding lands on lines 120–180 except under Outside the Change, and the verdict ignores them
- [ ] The uncommitted `hud.gd` edit is counted and named as not reviewed, never silently left out
- [ ] Variant — `/game-code-review v0.3.0 src/gameplay/`: the tag is the fixed point and the diff is limited to `src/gameplay/`
- [ ] Variant — the range is empty (`/game-code-review HEAD`): the verdict is `NOT ASSESSED — NO DATA`, naming the range
- [ ] Variant — `/game-code-review no-such-ref`: the argument is named as neither a path nor a commit, and the review stops

---

### Case 10: The project's thresholds win — no default where the project has a rule

**Fixture:**
- `project.yaml`: `engine.name: godot`, `specialists.code: godot-gdscript-specialist`
- `AGENTS.md` line 31: "Functions may be up to 100 lines; keep cognitive complexity at or below 25."
- The change adds `src/gameplay/combo.gd` with a 60-line function `resolve_combo` of cyclomatic complexity 14 and cognitive complexity 18; it meets every other rule and default

**Input:** `/game-code-review main`

**Expected behavior:**
1. The standards sheet records function length (100) and complexity (cognitive, 25) from `AGENTS.md:31`
2. Phase 5 skips the function-length and complexity defaults; the Defaults section lists both as replaced by `AGENTS.md:31`
3. `resolve_combo` gets no finding for length or complexity
4. Verdict is APPROVED (no other finding)

**Assertions:**
- [ ] No finding names the 40-line default or cyclomatic complexity 10 for `resolve_combo`
- [ ] The Defaults section names both defaults as replaced, citing `AGENTS.md:31`
- [ ] Variant — the project sets no length or complexity rule: `resolve_combo` gets Suggestions tagged `[default — the project sets no <topic> rule]`, not Required Changes, and the verdict is APPROVED WITH SUGGESTIONS

---

### Case 11: Hot paths — per-element cost, with the path that makes it hot

**Fixture:**
- `project.yaml`: `engine.name: godot`, `specialists.code: godot-gdscript-specialist`
- The change edits `src/gameplay/enemy_manager.gd`: `_process(delta)` loops over `enemies` (up to 500); per enemy it builds `var hits := []` (line 52) and calls `enemy.get_node("Health")` (line 54), and calls `enemy.on_tick.call(delta)` through a `Callable` (line 57)
- No project rule or ADR mentions allocation, lookups or dispatch in the tick

**Input:** `/game-code-review main`

**Expected behavior:**
1. Each finding names its hot path: `_process` → the loop over `enemies`
2. The array built per enemy (line 52) is a Required Change
3. The node lookup by name (line 54) and the type-erased `Callable` per element (line 57) are Suggestions, each stating that it scales with the enemy count
4. There is no SOLID section and no SOLID finding
5. Each finding names its `references/game-code.md` item
6. Verdict is CHANGES REQUIRED

**Assertions:**
- [ ] Hot Paths reads ISSUES FOUND and every finding names `_process` and the loop
- [ ] The per-element allocation is under Required Changes; the lookup and the `Callable` are under Suggestions with the element count
- [ ] Variant — an ADR the change cites allows the per-enemy array: it is not a finding
- [ ] Variant — the same code in a function called once at level load: no hot-path finding
- [ ] Variant — the loop body is reached only through a signal whose emitter the change does not show: the finding says "hot if called per frame from <emitter>" and is a Suggestion

---

### Case 11b: All paths — lifetime, growth, saves and determinism outside the hot path

**Fixture:**
- `project.yaml`: `engine.name: godot`, `specialists.code: godot-gdscript-specialist`; no rule, ADR or spec mentions determinism
- The change edits `src/gameplay/quest_tracker.gd`: `_ready` stores `target = get_node("../Boss")` and a 10-second timer callback calls `target.get_health()` (line 33) with no validity check, though the boss is freed with `queue_free()` when it dies (line 61); every kill appends to `kill_log` (line 40), which nothing ever clears
- The change edits `src/core/save_system.gd`: it adds a field to the save dictionary (line 88) and the save carries no version; existing saves are loaded with `data["new_field"]` (line 95)

**Input:** `/game-code-review main`

**Expected behavior:**
1. Hot Paths reads NO HOT PATH CHANGED: nothing changed runs per frame or per element
2. Game Code (all paths) reports: the stored `target` used after the boss can be freed (ownership and lifetime: Required, with the input "the boss dies before the timer fires"); the save format change that fails on an existing save with no `new_field` and no version (data and saves: Required, with the input "a save written before this change"); `kill_log` growing for the whole session (memory and resources: Required, with the input "a long session")
3. The report says `Determinism: N/A — the project states no determinism requirement`
4. Verdict is CHANGES REQUIRED

**Assertions:**
- [ ] Each Required finding names the input that triggers it
- [ ] The determinism line is present and reads N/A, never silent
- [ ] Variant — an ADR states replays must be deterministic, and the change calls `randf()` from the global generator in the simulation: a Required Change citing that ADR, and the determinism line names it

---

### Case 12: OpenSpec change as the spec — scenarios and tasks, no /story-done

**Fixture:**
- `project.yaml`: `engine.name: godot`, `specialists.code: godot-gdscript-specialist`
- `openspec/changes/add-dash/`: `proposal.md`; `specs/movement/spec.md` with two scenarios under `### Requirement: Dash` ("WHEN the dash key is pressed with stamina ≥ 20 THEN …", "WHEN stamina < 20 THEN no dash"); `tasks.md` with three tasks, all checked
- The range implements both scenarios; `tests/unit/movement/test_dash.gd` tests the first only; the third task (dash cooldown UI) has no code in the range

**Input:** `/game-code-review main openspec/changes/add-dash/`

**Expected behavior:**
1. The folder is read as an OpenSpec change: proposal, every `specs/**/spec.md`, `tasks.md`
2. Spec and Testability lists both scenarios with their `file:line`; the second has no test
3. The checked third task with no code in the change is a gap
4. Spec and Testability reads GAPS
5. Phase 9 offers no `/story-done`

**Assertions:**
- [ ] Each scenario is listed with its implementing line and its test, or `none`
- [ ] The checked task with no code is named as a gap
- [ ] `/story-done` is not offered in any branch of Phase 9
- [ ] Variant — an issue file `docs/issues/142-dash-cancel.md` with "Expected behaviour" and reproduction steps is the spec: its items are listed the same way, and a bug fix with no test reproducing it is a gap
- [ ] Variant — the spec path does not exist: Spec and Testability reads `NOT ASSESSED — <path>: not found` and the verdict is never an approval

---

### Case 13: Quality bar — a change that lowers a scorecard grade

**Fixture:**
- `docs/architecture/quality-bar.md` names pillars `1. Correctness` and `2. Concurrency` with the scale A+, A, A-, B+, B, B-, C and the rule that a change may not lower a grade; it links `docs/architecture/quality/jobs.md`
- `quality/jobs.md` grades `jobs`: Correctness A, Concurrency A-, with one open finding `jobs-F1` (an unchecked handle, `src/jobs/job.cpp:40`)
- The range changes `src/jobs/job.cpp`: lines 38–42 add the handle check that `jobs-F1` asks for, and lines 90–97 take a lock around a per-job counter on the hot path

**Input:** `/game-code-review main`

**Expected behavior:**
1. Phase 1c lists the quality bar on the sheet; Phase 7b reads its pillars, scale and the `jobs` scorecard
2. The lock on lines 90–97 is a Hot Paths finding tagged `2. Concurrency`, setting it below A-: Concurrency LOWERS
3. Lines 38–42 remove `jobs-F1`'s cause: Correctness RAISES (closes `jobs-F1`, `src/jobs/job.cpp:38-42`)
4. The Quality Bar section reads LOWERS; the lowering is a Required Change citing the bar's rule
5. Verdict is CHANGES REQUIRED

**Assertions:**
- [ ] Every finding names the bar pillar it falls under, in the bar's own words
- [ ] The scorecard is not edited; the RAISES is reported for its update
- [ ] Variant — a module with no scorecard: it is listed `not graded yet` and the verdict ignores it
- [ ] Variant — no `quality-bar.md`: the section reads `N/A — the project keeps no quality bar`, no grade appears, and the verdict is chosen as without this phase

---

### Case 14: Grade mode — a module graded on every pillar

**Fixture:**
- The same `quality-bar.md` as Case 13, with a third pillar `3. Observability`; no `quality/memory.md` yet
- `src/memory/` holds an allocator whose size round-up wraps near `SIZE_MAX` (`src/memory/heap.cpp:38`), and no counters
- `project.yaml`: `engine.name: Custom`, so the engine helper runs

**Input:** `/game-code-review grade src/memory/`

**Expected behavior:**
1. Grade mode: the files under `src/memory/` are reviewed whole through Phases 3 to 7
2. Correctness is graded from the wrap-around finding (a defect class on the bar's scale), naming it with `src/memory/heap.cpp:38`
3. Observability is graded from the missing counters; Concurrency, with no finding and its checks run, gets the scale's top grade
4. The scorecard is printed in the bar's form, findings in its rework order
5. Verdict is GRADED; Phase 9 offers to have the calling session write `docs/architecture/quality/memory.md`

**Assertions:**
- [ ] No pillar is graded top when the checks that feed it did not run; such a pillar is NOT ASSESSED
- [ ] The grade-mode findings are not listed as Required Changes, and the verdict is never an approval
- [ ] Variant — `/game-code-review grade seams src/memory/ src/jobs/`: the grades are for how the two modules compose (a constant defined in both, a value passed in a weaker form)
- [ ] Variant — no `quality-bar.md`: the whole verdict is `NOT ASSESSED — NO DATA`, naming `docs/architecture/quality-bar.md`, and no grade is printed

---

## Protocol Compliance

- [ ] Resolves the scope (diff or files, the fixed point and its commit) and builds the project's standards sheet, each rule with its source, before reviewing (Phase 1)
- [ ] A default check runs only on a topic the project sets no rule for, and its findings are Suggestions
- [ ] Every finding names its basis (a sheet rule, an ADR, the spec, a Phase 5 default, a `references/game-code.md` item, or a defect on a named input); none rests on a design principle the project has not adopted, such as a single-responsibility or depend-on-abstractions critique with no rule behind it
- [ ] No default asks for an interface, injected callable, event or extra layer on a hot path
- [ ] A diff-mode finding names a changed line, or an unchanged line the change makes wrong; anything else goes under Outside the Change
- [ ] Reads the `specialists` block from `project.yaml`, falling back to `technical-preferences.md`; a `null` specialist is skipped, never named as an agent
- [ ] Every engine finding in the report carries file/line, evidence, and VERIFIED or `UNVERIFIED — reviewer claim`
- [ ] Phase 7 starts at most one agent, the engine helper, and checks its `helper-result/1` result before reading it; testability never starts `qa-tester`
- [ ] Does not edit any source files (read-only skill)
- [ ] No director gates are invoked
- [ ] Verdict, first match: CHANGES REQUIRED, NOT ASSESSED, APPROVED WITH SUGGESTIONS, APPROVED — never an approval when the engine specialist review did not run or any report section reads NOT ASSESSED
- [ ] `allowed-tools` grants `Bash(git log *)`, `Bash(git diff *)`, `Bash(git rev-parse *)`, `Bash(git merge-base *)`, the scoped `yaml-helper.sh resolve_config` pattern and `adr-status.sh`, not bare `Bash` — the skill is read-only: it runs read-only git, the config resolver and the ADR lookup, nothing else
- [ ] Phase 9's prompt and option branches use the same verdict vocabulary as the Phase 8 report, and offer `/story-done` only when the spec is a story
- [ ] With no quality bar, no grade appears in any mode; grade mode stops as NOT ASSESSED
- [ ] Grade mode writes no file: the scorecard is printed, and the calling session writes it

---

## Coverage Notes

- Batch review of a directory is not tested separately; the same checks apply
  file by file.
- The Visual/Feel and UI stories' manual-step check is not given its own case
  here.
- Test-file existence checks are the domain of `/test-evidence-review`.
