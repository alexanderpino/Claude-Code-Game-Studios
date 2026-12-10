---
name: game-code-review
description: "Review a change since a fixed point, or named files, against the project's own standards, its ADRs, the spec it implements and game hot-path cost; where the project keeps a quality bar, grade the change's effect on its scorecards, or grade a module."
argument-hint: "[grade [seams]] [fixed-point] [path ...] [spec-path]"
user-invocable: true
allowed-tools: Read, Glob, Grep, Bash(git log *), Agent, AskUserQuestion, Bash(bash "*/.claude/skills/game-code-review/../../hooks/yaml-helper.sh" resolve_config *), Bash(bash .claude/scripts/adr-status.sh *), Bash(git diff *), Bash(git rev-parse *), Bash(git merge-base *)
---

!`bash "${CLAUDE_SKILL_DIR}/../../hooks/yaml-helper.sh" resolve_config --keys automation`

# Game Code Review



Every question follows `.claude/docs/automation-modes.md`
(collaborative asks always · guided major-only · autonomous logs and proceeds;
`automation_always_ask` categories always prompt).

## Insufficient input — check this before producing any report

**If the inputs this skill needs do not exist, the answer is "could not run" —
not a filled-in report.** Check first, and stop if the check fails.

1. List the inputs this skill reads (data files, prior reports, profiler output,
   test results, registries, source code).
2. For each, record `FOUND` or `ABSENT` — not "assumed present".
3. If any input required for a section is ABSENT, that section is
   **`NOT ASSESSED — NO DATA`**. Do not estimate it, do not infer it from an
   adjacent artifact, and do not leave a mandated cell to be filled by whoever
   reads the template next.
4. If **every** required input is ABSENT, stop and report
   **`NOT ASSESSED — NO DATA`** as the whole verdict, naming what was missing and
   which skill produces it.

**A verdict of `NOT ASSESSED` is a success.** It is the correct, useful answer to
"what does the data say?" when there is no data. The failure mode this prevents is
specific: a report whose verdict enum has no "could not run" state produces
**false clean passes** — an asset audit returning COMPLIANT on a project with no
assets and no standards, or a performance profile reporting ">99% headroom against
a 16.67ms budget" with zero profiler data and no budget ever set.

**Absence of evidence is never evidence of absence.** A scan that finds no
matches because there are no files to scan has not verified anything. Say which of
the two happened — a reader cannot tell from a green result.

For this skill the source input is the change: an empty range (no file changed
between the fixed point and `HEAD`), or paths that do not exist, is
`NOT ASSESSED — NO DATA`, naming the range or the paths. Grade mode also needs
the quality bar, `docs/architecture/quality-bar.md`: without it the whole
verdict is `NOT ASSESSED — NO DATA`, naming that file. A grade is never
estimated with no bar to grade against.

---

## Phase 1: Scope, Spec and Project Standards

### 1a. What is reviewed

Sort the arguments, in any order:

- **The spec** — a Markdown file (a story, an issue) or an OpenSpec change
  folder `openspec/changes/<name>/` (or a file inside one, which stands for its
  folder). At most one: with two, ask which one the change implements. Markdown
  files to be reviewed rather than read as the spec are reached through the diff.
- **Paths** — files or folders that exist on disk.
- **`grade`** — the literal word, first: grade the named paths against the
  quality bar (grade mode below). `grade seams` grades how the named modules
  compose instead of each module. `grade` without a path asks which module.
- **A fixed point** — any other argument that `git rev-parse --verify --quiet
  <arg>^{commit}` resolves: a commit, branch or tag. An argument that is neither
  a path nor a commit is named as not found; stop if nothing else is left to review.

Then pick the mode:

| Arguments | Mode | Reviewed |
|---|---|---|
| no fixed point, no paths | **diff** against the default fixed point: `git merge-base HEAD <base>`, `<base>` the first of `main`, `origin/main`, `master`, `origin/master` that resolves (when none does, ask for a fixed point) | `git diff <fixed-point>...HEAD` |
| a fixed point | **diff** | `git diff <fixed-point>...HEAD`, limited to the paths when some are given (`-- <paths>`) |
| paths only | **files** | the named files, whole |
| `grade` and paths | **grade** | the named files, whole, graded on every pillar of the quality bar (Phase 7b) |

In **diff** mode the review covers the changed lines. List the change with
`git diff --name-status <fixed-point>...HEAD`, read the hunks with `git diff
<fixed-point>...HEAD -- <file>`, and read whole files only for context: what a
changed line calls, what calls it, the class it sits in. A finding names a changed
line, or an unchanged line the change makes wrong (a caller of a changed signature,
a loop that now runs a changed function per element). Anything else seen in
passing goes under **Outside the Change**, never under Required Changes. Deleted
files are listed, and checked only for callers they leave behind. Binary and
generated files are listed as not reviewed.

Record the mode, the fixed point as given and the commit it resolved to, and the
changed files. `git diff --stat HEAD` shows uncommitted work: it is not in the
range, and the report says so by count (`Uncommitted changes not reviewed: N
files`), so a review of a branch is never mistaken for a review of the working tree.

### 1b. The spec

Read the spec and list what it asks for, each item with its line:

- **Story** — `## Acceptance Criteria`, `## QA Test Cases`, the story type
  (Logic, Integration, Visual/Feel, UI, Config/Data) and its ADR reference.
- **OpenSpec change** — `proposal.md` (why and what), every `specs/**/spec.md`
  (each `### Requirement:` with its `#### Scenario:` WHEN/THEN), `tasks.md` (each
  task and whether it is checked) and `design.md` when present (its decisions and
  any ADR it cites).
- **Issue** — its acceptance criteria, expected behaviour, reproduction steps or
  checklist, whatever heading it uses.

A spec path that is missing or unreadable, or a spec with no item a check could
use (no criterion, scenario, task or expected behaviour), makes Spec and
Testability `NOT ASSESSED — <path>: <reason>`. No spec given is `N/A — no spec
given`, a different result.

### 1c. The project's standards sheet

Before any check, build the sheet of the project's own rules, each with its
source as `file:line`. Read, by heading where a file is long:

- the instruction files: `CLAUDE.md` and `AGENTS.md` at the root and in every
  folder on the way to each reviewed file (a nested one applies to its subtree),
  and the files they import with `@`, such as `.claude/docs/coding-standards.md`;
- every `.claude/rules/*.md` whose `paths:` frontmatter matches a reviewed file;
- `.claude/docs/technical-preferences.md`: Naming Conventions, Performance
  Budgets, Forbidden Patterns, Allowed Libraries / Addons and Testing;
- `project.yaml`: the `naming` and `performance` blocks;
- `docs/architecture/control-manifest.md` when it exists (Required, Forbidden,
  Guardrails);
- `docs/architecture/quality-bar.md` when it exists: the project's quality bar,
  with its pillars, grade scale, weights and the scorecards it links. Phase 7b
  applies it; its rules also count on this sheet.

A value still reading `[TO BE CONFIGURED]` is not a rule. Where two sources set
the same topic differently, the more specific wins (a nested file over the root
one, a path-scoped rule over a general one), and the report names the conflict.

Write down the **topics** the sheet covers (doc comments, function length,
complexity, dependency style, configuration, module boundaries, separation of
concerns, naming, allocation, threading, determinism, ...). A topic the project
sets replaces the matching default in Phase 5, whichever way it leans and however it measures:
a project that allows 100-line functions and a cognitive complexity of 25 gets no
finding for a 60-line function, and its complexity is measured its way, not as
cyclomatic complexity under 10.

---

## Phase 2: Identify Engine Specialists

Read the `specialists` block from `project.yaml`; if it is absent, fall back to the `## Engine Specialists` section of `.claude/docs/technical-preferences.md`. Note:

- The **Primary** specialist — `<engine>-specialist` derived from `engine.name` (Godot→`godot-specialist`, Unity→`unity-specialist`, Unreal→`unreal-specialist`, Web→`lead-programmer`); used for architecture and broad engine concerns. **Custom** (a project building its own engine) → by the files under review, resolved through `.claude/docs/custom-engine-layout.md` (including `crates/<module>/`): the Lead of the file's most specific row (the layout's precedence rule), or its Owner where the Lead is `chief-engine-architect` or `none`; `chief-engine-architect` when the files resolve to different helpers; a file with no row is reported as `<path>: NOT ASSESSED — no layout row`, never routed by guess: no helper reviews it, so the review itself writes that line under Engine Specialist Findings, which then read NOT ASSESSED (whether or not a helper runs for the other files). Still one helper (Phase 7).
- The **Language/Code Specialist** — `specialists.code` — used when reviewing the project's primary language files
- The **Shader Specialist** — `specialists.shader` — used when reviewing shader files
- The **UI Specialist** — `specialists.ui` — used when reviewing UI code

**A value of `null` means UNSET — treat that key as absent and skip its
specialist. Never start it as an agent name.** The v1.0 migration writes `null`
for any specialist the legacy file did not name, and it writes the whole block
whenever *one* member is set — so a project that configured only its code
specialist carries `shader: null` and `ui: null`. The config reader returns the
four-character string `"null"` for these, which is not empty and therefore reads
as configured. `null`, empty, and missing are the same state here.

If no engine is configured (no `engine.name` in `project.yaml`, and `technical-preferences.md` reads `[TO BE CONFIGURED]` or is missing), skip engine specialist steps. **Record ``Engine validation: NOT ASSESSED — no engine configured (`engine.name` unset in `project.yaml`)`` in this run's output.** A skipped check that says nothing is indistinguishable from a check that passed; the reader cannot tell engine guidance was never sought.

"The files under review" are the reviewed files of Phase 1a: in diff mode, the
changed files.

---

## Phase 3: ADR Compliance Check

Search for ADR references in, in priority order:
1. The spec (Phase 1b): the story's ADR reference, an OpenSpec change's
   `design.md` and `proposal.md`, an issue's text
2. Header comments at the top of the reviewed files
3. Commit messages: in diff mode the range's (`git log --oneline
   <fixed-point>..HEAD`), and per file (`git log --oneline -- [file]`)

Look for patterns like `ADR-NNNN` or `docs/architecture/adr-` (either case).

If no ADR references found, note: "No ADR references found — ADR compliance check skipped. For full ADR compliance review, provide the spec path: `/game-code-review [fixed-point | files] [spec-path]`."

For each referenced ADR (`bash .claude/scripts/adr-status.sh ADR-NNNN` prints its file), load **only the sections this check needs — never an unbounded full read.** A substantial ADR exceeds the 25k-token read cap, and a capped read's only recovery is paging the remainder — the most expensive way to read a file. Use the same pattern as `/dev-story` and `/create-stories`:

1. **Map the headings** (cheap — line numbers only): grep the ADR for `^## ` with line numbers
2. **Bounded-read only `## Decision` and `## Consequences`**, using the line numbers to set offset-and-limit read spans that end where the next heading begins. If the heading map is empty (a nonstandard ADR predating the template), fall back to one full read; if that truncates at the cap, grep for the decision/consequence content directly rather than paging the remainder.

A referenced ADR whose file is missing, or that cannot be read, makes ADR
Compliance `NOT ASSESSED — [ADR] could not be read`: name it. No reference at
all is `NO ADRS FOUND`, a different result.

From those two sections, classify any deviation:

- **ARCHITECTURAL VIOLATION** (BLOCKING): Uses a pattern explicitly rejected in the ADR
- **ADR DRIFT** (WARNING): Meaningfully diverges from the chosen approach without using a forbidden pattern
- **MINOR DEVIATION** (INFO): Small difference from ADR guidance that doesn't affect overall architecture

---

## Phase 4: Project Standards

Check the reviewed code against every rule on the Phase 1c sheet that applies
to it. A broken rule is a **Required Change** citing the rule's `file:line`
(a rule the project words as advice, "prefer" or "should", is a Suggestion).
Name the method or class for a missing doc comment, and the line for everything else.

Separation of concerns is checked only as the sheet defines it (for example
"one responsibility per file"): with no such rule there is no separation-of-concerns
finding.

---

## Phase 5: Defaults Where the Project Is Silent

These checks assume one architecture style. Apply each **only when the sheet
has no rule on its topic**; when it has one, Phase 4 applied the project's rule
and the default is skipped, and the report lists it as replaced.

| Topic | Default |
|---|---|
| Doc comments | public methods and classes have doc comments |
| Function length | no function over 40 lines (data declarations excluded) |
| Complexity | cyclomatic complexity under 10 per function |
| Dependencies | injected; no static singletons for game state |
| Configuration | gameplay values loaded from data files |
| Module boundaries | systems expose interfaces, not concrete class dependencies |
| Cross-system communication | events or signals |
| Dependency direction | engine ← gameplay, never the reverse; no circular dependencies between modules |
| Layering | the UI does not own game state |
| Consistency | follows the patterns already established in the codebase |

A finding from a default is a **Suggestion** tagged `[default — the project
sets no <topic> rule]`: the project never adopted it. It is a Required Change
only when it also breaks behaviour, such as a circular dependency that stops the build.

On a hot path (Phase 6) the hot-path list wins over these defaults: no interface,
injected callable, event or extra layer is suggested where it would run per element.

**Every finding needs a basis**: a rule on the sheet, an ADR, the spec, a default
in the table above, an item of `references/game-code.md`, or a defect shown on an
input you can name. A design principle the project has not adopted, or a pattern
preferred for its own sake, is not a basis: abstraction, indirection and splitting
are not goals in themselves, and in game and engine code they often cost what the
hot-path list measures.

---

## Phase 6: Game Code — Hot Paths and All Paths

Read this skill's `references/game-code.md` and check the reviewed code against
it: its hot-path list on every reviewed hot path, its all-code list on every
reviewed line. It states what makes code hot, the evidence and scale a finding
carries, and which findings are Required Changes.

The project's sheet and ADRs win here too: what they allow is not a finding, and
what they forbid is a Required Change citing them. Separation of concerns and the
other Phase 5 topics are not re-checked here.

Your own findings meet the same bar as the engine helper's (Phase 7): `file:line`,
the quoted code, and the input, state or call chain that makes it wrong or
costly. A spot that only looks wrong is checked by enumerating its inputs before
it is called a defect.

---

## Phase 7: Engine Review and Testability

This phase starts **one** helper agent at most: the engine reviewer below.
Testability is yours; never start `qa-tester` or a second specialist.

### Engine review (one fresh-context helper)

If an engine is configured, start **one** helper agent of the Primary
specialist's type from Phase 2. It reviews in a context that did not write the
code; that is why it stays a helper. Its brief names, as fields:

- `files`: every file under review, each with its type (code, shader, UI, engine architecture)
- `range`: in diff mode, the fixed point's commit and `HEAD`, with the changed
  line ranges per file: the helper reviews the changed lines with `git diff` and
  reads whole files only for context; in files mode, `none`
- `lens`: this skill's `references/lens-engine.md` as a full path (the base
  directory this skill was started with, then that path), and the configured
  specialists whose blocks apply (`specialists.code`, `.shader`, `.ui`; a `null`
  one is left out and its files go to the Primary block). The helper reads the
  lens file: do not load it here
- `engine`: `engine.name` and `engine.version`
- `return`: `helper-result/1` — `status` (done / blocked / not_assessed),
  `conclusion`, `evidence` (one entry per finding: file:line, quoted code,
  why), `actions_taken` (empty: it writes nothing), `confidence`, `caveats`

Check the result has those fields before reading it; an empty or malformed
result means the engine review did not run.

> **Verify every engine finding before reporting it. Do not pass findings
> through unchecked.** For each finding, record in the report:
>
> - **File and line** it refers to.
> - **Evidence** — the quoted code, or the concrete input/state that triggers it.
> - **Confidence** — `VERIFIED` (you checked it yourself) or `UNVERIFIED —
>   reviewer claim` (you could not).
>
> A finding you could not verify is reported as unverified or dropped, never
> promoted to a defect on the strength of confident phrasing.
>
> **Why this is mandatory.** Reviewers are reliable when deriving and unreliable when
> diagnosing existing code: a **wrong** claim about a short function can be fluent
> enough to pass a skim, and a claimed bug can fall apart once you enumerate the
> inputs.

### Spec and testability (you do this yourself)

With a spec (Phase 1b), go through its items one by one — acceptance criteria
and QA test cases (story), scenarios and tasks (OpenSpec change), acceptance
criteria, expected behaviour and reproduction steps (issue) — and record for each:
the code that implements it (`file:line`, or **missing**) and the test that
checks it (a test in the change or already in the tree, or **none**). For an
OpenSpec change, a task checked in `tasks.md` with no code in the change is a
gap; for an issue that is a bug, a test that reproduces it is expected.

For Logic and Integration work, and for every scenario and criterion of an
OpenSpec change or issue:
- [ ] Are all test hooks and interfaces exposed (not hidden behind private/internal access)? Name the method a test would need and where it is hidden.
- [ ] Does each item (QA test case, scenario, criterion) map to a testable code path? Name any that does not.
- [ ] Is any item untestable as implemented (e.g., hardcoded values, no seam for injection)?
- [ ] Does the implementation introduce edge cases the spec's tests or scenarios do not cover?
- [ ] Are there observable side effects that should have a test but don't?

For Visual/Feel and UI stories: check that the manual verification steps in
`## QA Test Cases` are achievable with the implementation as written — for each
step, is the state the manual checker needs to reach actually reachable, and how?

---

## Phase 7b: Quality Bar

Runs only when the sheet found `docs/architecture/quality-bar.md`. Without it,
the report's Quality Bar section reads `N/A — the project keeps no quality bar`,
no grade appears anywhere in the report, and grade mode has already stopped
(Insufficient input).

Read from the bar its pillars and what each asks, its grade scale, its weights
and rework order, and where its scorecards are. Use the bar's own names
throughout: this skill sets no pillar, grade or weight of its own.

1. **Tag the findings.** Give every finding of Phases 3 to 7 the pillar or
   pillars it falls under. A finding under no pillar keeps its place in the report
   and sets no grade.
2. **Diff and files mode: the change against the scorecards.** For each module the
   reviewed files belong to, as the scorecards name them:
   - with no scorecard, the module is `not graded yet`, which does not affect the
     verdict;
   - per pillar, **LOWERS** when a finding of this change would set the pillar
     below its scorecard grade on the bar's scale; **RAISES** when the change
     removes the cause of an open scorecard finding, naming its ID and the line
     that removed it; **HOLDS** otherwise.

   A LOWERS is a Required Change citing the bar, and the sheet rule that forbids
   lowering a grade when the project has one. A RAISES is reported so the
   scorecard can be updated; this skill does not edit it. The section reads
   LOWERS when any pillar lowers, else RAISES when any raises, else HOLDS.
3. **Grade mode.** Review the named files whole, as in files mode, through Phases
   3 to 7, then grade each pillar on the bar's scale from the tagged findings
   alone.
   - Each grade names the findings that set it.
   - A pillar with no finding gets the scale's top grade only when the checks
     that feed it ran. A pillar whose checks did not run is `NOT ASSESSED`, never
     top.
   - `grade seams` grades how the named modules compose instead: a mechanism or
     constant defined in more than one module, a value passed between modules in
     a weaker form than its owner defines, a hand-off across modules (threads,
     allocators, lifetimes), conventions that differ between modules.
   - Print the scorecard in the form of the module's existing scorecard, or of
     the bar's own description when there is none. Put the findings in the bar's
     rework order, each with `file:line`, its concrete case, its fix and its
     pillars.
   - When the bar asks for a reviewer who did not write the code, the report says
     so; this skill cannot check who wrote it.

---

## Phase 8: Output Review

```
## Game Code Review: [System Name or range]

Scope: [diff <fixed-point> (<commit>)...HEAD, N files | files: <paths>]
[Uncommitted changes not reviewed: N files — diff mode, when any]
Spec: [<path> (story / OpenSpec change / issue) | none given]

### Engine Specialist Findings: [N/A — no engine configured / NOT ASSESSED / CLEAN / ISSUES FOUND]
[Findings from the engine review, or "No engine configured." if skipped]
[NOT ASSESSED: the helper's `status` was `not_assessed` — each NOT SOURCEABLE or missing-rule-file line it returned, by file]

### Spec and Testability: [N/A — no spec given / N/A — Visual/Feel or Config story / NOT ASSESSED — <path>: <reason> / TESTABLE / GAPS / BLOCKING]
[Per spec item: implemented at file:line or missing; tested by <test> or none]
[Testability findings: test hooks, coverage gaps, untestable paths, new edge cases]
[If BLOCKING: implementation must expose [X] before the spec's tests can run]

### ADR Compliance: [NOT ASSESSED / NO ADRS FOUND / COMPLIANT / DRIFT / VIOLATION]
[List each ADR checked, result, and any deviations with severity]

### Project Standards: [NONE FOUND / COMPLIANT / ISSUES FOUND]
[Sources read. Each broken rule: rule (source file:line) — code file:line — evidence]
[Conflicts between sources, and which one won]

### Defaults: [NOT APPLIED — the project sets every topic / CLEAN / SUGGESTIONS]
[Each default applied, with its findings; each default replaced, with the project rule that replaced it]

### Architecture: [NOT ASSESSED / CLEAN / MINOR ISSUES / VIOLATIONS FOUND]
[Dependency direction, cycles and layering, from the sheet or the defaults]

### Hot Paths: [NO HOT PATH CHANGED / CLEAN / ISSUES FOUND]
[Each finding: the per-frame entry and call chain, file:line, the per-element cost and what it scales with]

### Game Code (all paths): [CLEAN / ISSUES FOUND]
[Each finding: the game-code.md item, file:line, evidence]
[Determinism: checked against <source> / N/A — the project states no determinism requirement]

### Quality Bar: [N/A — the project keeps no quality bar / NOT ASSESSED / HOLDS / RAISES / LOWERS / GRADED]
[Diff and files mode: per touched module, each pillar HOLDS, RAISES (closes <finding ID>, file:line) or LOWERS (the finding, file:line, the grade it would set), or `not graded yet`]
[Grade mode: the scorecard — a table of pillar, weight and grade, each grade naming the findings that set it, then the findings in the bar's rework order]

### Positive Observations
[What is done well -- always include this section]

### Required Changes
[Must-fix items before approval — ARCHITECTURAL VIOLATIONs always appear here]

### Suggestions
[Nice-to-have improvements]

### Outside the Change
[Diff mode: problems seen in unchanged code the change does not affect; not part of the verdict]

### Verdict: [NOT ASSESSED / APPROVED / APPROVED WITH SUGGESTIONS / CHANGES REQUIRED / GRADED]
```

In grade mode the verdict is **GRADED**, or **NOT ASSESSED** when the bar is
missing or nothing could be reviewed: a grade is not an approval, and the
findings are the scorecard's open findings, not Required Changes.

In diff and files mode, choose the verdict, first match wins:
- **CHANGES REQUIRED** — anything under Required Changes
- **NOT ASSESSED** — nothing to review (the no-data path above), the engine
  specialist review did not run — no engine configured, or an engine helper
  result that was empty or malformed — or any report section reads `NOT ASSESSED` (ADR
  Compliance with a referenced ADR that could not be read, Spec and Testability
  with a spec that could not be read or has nothing to check, Architecture,
  Engine Specialist Findings — a helper `status` of `not_assessed`, such as a
  Custom `NOT SOURCEABLE` claim, a missing rule file or a file with no layout
  row, `<path>: NOT ASSESSED — no layout row`);
  name which. NOT ASSESSED ranks below CHANGES REQUIRED, because a known
  defect is more actionable than a skipped check, and above both approvals: a
  review that skipped the engine check has not approved the code. (`NO ADRS
  FOUND`, `N/A — no spec given` and Project Standards `NONE FOUND` are not NOT
  ASSESSED: with nothing to check against, they do not stop an approval.)
- **APPROVED WITH SUGGESTIONS** — only Suggestions
- **APPROVED** — no required changes and no suggestions

This skill is read-only — no files are written.

---

## Phase 9: Next Steps

Offer `/story-done` only when the spec is a story: it closes stories, and
nothing else. Ask:
- Prompt: "Game code review complete — verdict: [NOT ASSESSED / APPROVED / APPROVED WITH SUGGESTIONS / CHANGES REQUIRED / GRADED]. How would you like to proceed?" (the Phase 8 verdict, word for word)
- Options (adjust based on verdict and spec):
  - If APPROVED, with a story: `[A] Run /story-done to mark the story complete` · `[B] Stop here`.
    Without a story there is nothing to choose: print the verdict and stop, without asking.
  - If APPROVED WITH SUGGESTIONS:
    - with a story: `[A] Apply the suggestions, then run /story-done` · `[B] Run /story-done now — suggestions noted for later` · `[C] Stop here`
    - without: `[A] Apply the suggestions, then re-run /game-code-review` · `[B] Stop here — suggestions noted for later`
  - If CHANGES REQUIRED:
    - with a story: `[A] Fix the issues and re-run /game-code-review` · `[B] Run /story-done anyway with noted exceptions` · `[C] Stop here`
    - without: `[A] Fix the issues and re-run /game-code-review` · `[B] Stop here`
  - If GRADED: `[A] Write this scorecard to <the scorecard's path> (this skill is read-only: the session that called it writes the file)` · `[B] Stop here`
  - If NOT ASSESSED:
    - `[A] Fix what stopped the review (point me at the code or a fixed point, run /setup-engine, or fix the unreadable ADR or spec reference), then re-run /game-code-review`
    - `[B] Stop here`

If an ARCHITECTURAL VIOLATION is found:
- If the violation contradicts an **existing ADR**: fix the implementation to comply with that ADR's file. If the design has legitimately changed, run `/architecture-decision` to formally *revise* the existing ADR — do not create a competing one.
- If **no ADR exists** for the pattern that was violated: run `/architecture-decision` to document the correct approach before fixing the code.
