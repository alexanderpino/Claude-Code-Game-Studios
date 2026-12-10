# Available Skills (Slash Commands)

81 slash commands organized by phase. Type `/` in Claude Code to access any of them.

> **Renamed in 1.3.0:** `/help` is now `/next-step`, `/settings` is now
> `/project-settings` and `/changelog` is now `/write-changelog`, because other
> AI tools keep those three names for commands of their own. The old names still
> work: each prints one line naming the new name, then runs it.

## Onboarding & Navigation

| Command | Purpose |
|---------|---------|
| `/start` | First-time onboarding — asks where you are, then guides you to the right workflow |
| `/next-step` | Context-aware "what do I do next?" — reads current stage and surfaces the required next step |
| `/project-stage-detect` | Full project audit — detect phase, identify existence gaps, recommend next steps |
| `/setup-engine` | Configure engine + version, detect knowledge gaps, populate version-aware reference docs |
| `/adopt` | Brownfield format audit — checks internal structure of existing GDDs/ADRs/stories, produces migration plan |
| `/project-settings` | View or change project config — the effective merged values, or a local override in `project.local.yaml` |

## Game Design

| Command | Purpose |
|---------|---------|
| `/brainstorm` | Guided ideation using professional studio methods (MDA, SDT, Bartle, verb-first) |
| `/map-systems` | Decompose game concept into systems, map dependencies, prioritize design order |
| `/design-system` | Guided, section-by-section GDD authoring for a single game system |
| `/quick-design` | Lightweight design spec for small changes — tuning, tweaks, minor additions |
| `/review-all-gdds` | Cross-GDD consistency and game design holism review across all design docs |
| `/propagate-design-change` | When a GDD is revised, find affected ADRs and produce an impact report |

## Art & Assets

| Command | Purpose |
|---------|---------|
| `/art-bible` | Guided, section-by-section Art Bible authoring — creates visual identity spec before asset production begins |
| `/asset-spec` | Generate per-asset visual specifications and AI generation prompts from GDDs, level docs, or character profiles |
| `/asset-audit` | Audit assets for naming conventions, file size budgets, and pipeline compliance |

## UX & Interface Design

| Command | Purpose |
|---------|---------|
| `/ux-design` | Guided section-by-section UX spec authoring (screen/flow, HUD, or pattern library) |
| `/ux-review` | Validate UX specs for GDD alignment, accessibility, and pattern compliance |

## Architecture

| Command | Purpose |
|---------|---------|
| `/create-architecture` | Guided authoring of the master architecture document |
| `/architecture-decision` | Create an Architecture Decision Record (ADR); on a Custom engine, an engine mode adds memory, threading, latency and ABI trade-off sections |
| `/architecture-review` | Validate all ADRs for completeness, dependency ordering, and GDD coverage |
| `/create-control-manifest` | Generate flat programmer rules sheet from accepted ADRs |

## Stories & Sprints

| Command | Purpose |
|---------|---------|
| `/create-epics` | Translate GDDs + ADRs into epics — one per architectural module |
| `/create-stories` | Break a single epic into implementable story files |
| `/dev-story` | Read a story and implement it — routes to the correct programmer agent |
| `/sprint-plan` | Generate or update a sprint plan; initializes sprint-status.yaml |
| `/sprint-status` | Fast 30-line sprint snapshot (reads sprint-status.yaml) |
| `/story-readiness` | Validate a story is implementation-ready before pickup (READY/NEEDS WORK/BLOCKED) |
| `/story-done` | 8-phase completion review after implementation; updates story file, surfaces next story |
| `/estimate` | Structured effort estimate with complexity, dependencies, and risk breakdown |

## Reviews & Analysis

| Command | Purpose |
|---------|---------|
| `/design-review` | Review a game design document for completeness and consistency |
| `/game-code-review` | Review the change since a fixed point (default: the merge-base with `main`), or named files, against the project's own standards, its ADRs, the spec it implements and hot-path cost |
| `/balance-check` | Analyze game balance data, formulas, and config — flag outliers |
| `/content-audit` | Audit GDD-specified content counts against implemented content |
| `/scope-check` | Analyze feature or sprint scope against original plan, flag scope creep |
| `/perf-profile` | Structured performance profiling with bottleneck identification |
| `/benchmark-report` | Any engine (Custom-oriented): frame-time P50/P95/P99, CPU vs GPU bound and cache-miss telemetry from Tracy, PIX, RenderDoc, Nsight, perf, VTune or Superluminal captures or benchmark output; NOT ASSESSED with no capture |
| `/memory-audit` | Any engine (Custom-oriented): allocator arenas, alignment padding, leaks and use-after-free risks from ASan/LSan/UBSan/TSan, Miri or Valgrind output; NOT ASSESSED with no sanitizer run |
| `/perf-regression-triage` | Any engine (Custom-oriented): triage a `/benchmark-report` regression — confirm with a re-run, plan a bisect over builds and commits, attribute it to a subsystem and owner, open a bug in `/bug-report` format, track it to a measured fix |
| `/api-review` | Custom engine: review a change to the engine's public surface — C++ headers, Rust `pub` API, C ABI; classifies breaking, additive and deprecation, and checks the deprecation window, migration note and sign-off |
| `/tech-debt` | Scan, track, prioritize, and report on technical debt |
| `/gate-check` | Validate readiness to advance between development phases (PASS/CONCERNS/NOT ASSESSED/FAIL) |
| `/consistency-check` | Scan all GDDs against the entity registry to detect cross-document inconsistencies (stats, names, rules that contradict each other) |
| `/security-audit` | Audit the game for security vulnerabilities: save tampering, cheat vectors, network exploits, data exposure, and input validation gaps |

## QA & Testing

| Command | Purpose |
|---------|---------|
| `/qa-plan` | Generate a QA test plan for a sprint or feature |
| `/smoke-check` | Run critical path smoke test gate before QA hand-off |
| `/soak-test` | Generate a soak test protocol for extended play sessions |
| `/regression-suite` | Map test coverage to GDD critical paths, identify fixed bugs without regression tests |
| `/test-setup` | Scaffold the test framework and CI/CD pipeline for the project's engine |
| `/test-helpers` | Generate engine-specific test helper libraries for the test suite |
| `/test-evidence-review` | Quality review of test files and manual evidence documents |
| `/test-flakiness` | Detect non-deterministic (flaky) tests from CI run logs |
| `/skill-test` | Validate skill files for structural compliance and behavioral correctness |
| `/skill-improve` | Improve a skill using a test-fix-retest loop — diagnose, propose fix, rewrite, verify |

## Production

| Command | Purpose |
|---------|---------|
| `/milestone-review` | Review milestone progress and generate status report |
| `/retrospective` | Run a structured sprint or milestone retrospective |
| `/bug-report` | Create a structured bug report |
| `/bug-triage` | Read all open bugs, re-evaluate priority vs. severity, assign owner and label |
| `/reverse-document` | Generate design or architecture docs from existing implementation |
| `/playtest-report` | Generate a structured playtest report or analyze existing playtest notes |
| `/cut` | Finish the game: proposes cuts from the brief and what is built (you pick each), keeps a polish list, and for a game to sell records a release date and a feature freeze |

## Release

| Command | Purpose |
|---------|---------|
| `/release-checklist` | Generate and validate a pre-release checklist for the current build |
| `/launch-checklist` | Complete launch readiness validation across all departments |
| `/write-changelog` | Auto-generate changelog from git commits and sprint data |
| `/patch-notes` | Generate player-facing patch notes from git history and internal data |
| `/hotfix` | Emergency fix workflow with audit trail, bypassing normal sprint process |
| `/day-one-patch` | Prepare a focused day-one patch for known issues discovered after gold master but before or at public launch |
| `/engine-release` | Custom engine: cut an engine version for the game teams — semver plan from ADRs and API reviews, changelog, migration guide, integration test of `game/`, game-team sign-off, tag and LTS/hotfix branch plan as text |

## Creative & Content

| Command | Purpose |
|---------|---------|
| `/prototype` | A few questions, a one-page brief, then a playable browser game built from it at the session's effort and given a short scripted check before handover; with an engine set, a throwaway engine or paper prototype (Phase 1) |
| `/vertical-slice` | Pre-Production validation — production-quality end-to-end build before committing to Production (Phase 4) |
| `/onboard` | Generate contextual onboarding document for a new contributor or agent |
| `/localize` | Localization workflow: string extraction, validation, translation readiness |

## Team Orchestration

Coordinate multiple agents on a single feature area:

| Command | Coordinates |
|---------|-------------|
| `/team-combat` | game-designer + gameplay-programmer + ai-programmer + technical-artist + sound-designer + qa-tester |
| `/team-narrative` | narrative-director + writer + world-builder + level-designer |
| `/team-ui` | ux-designer + ui-programmer + art-director + accessibility-specialist |
| `/team-release` | release-manager + qa-lead + devops-engineer + producer |
| `/team-polish` | performance-analyst + technical-artist + sound-designer + qa-tester |
| `/team-audio` | audio-director + sound-designer + technical-artist + gameplay-programmer |
| `/team-level` | level-designer + narrative-director + world-builder + art-director + systems-designer + qa-tester |
| `/team-live-ops` | live-ops-designer + economy-designer + community-manager + analytics-engineer |
| `/team-qa` | qa-lead + qa-tester + gameplay-programmer + producer |
| `/team-frame-pipeline` | Custom engine: chief-engine-architect over core-systems-lead + ecs-dod-architect + simulation-systems-lead + rendering-lead, for a change to the main tick or frame graph |

## Overlap with Claude Code's bundled skills

No Claude Code Game Studios skill shares a name with a Claude Code skill. The
review is named `/game-code-review` for that reason: a personal skill of the
same name (in `~/.claude/skills/`) takes precedence over a project skill, so a
project skill called `/code-review` cannot be reached on a machine that has one.

| You type | You get | Use it for |
|---------|---------|-----------|
| `/game-code-review` | **Claude Code Game Studios'** review | Review of a diff or files against this project's own standards (instruction files, path rules, technical preferences, the control manifest), its ADRs, the spec it implements (a story, an OpenSpec change or an issue) and per-element hot-path cost. Knows about ADRs, stories and `docs/architecture/`. |
| `/review` or `/code-review` | **Claude Code's bundled** review (`/review` is the alias of its `/code-review`), or your own personal skill called `code-review` | Reviewing a pull request or a plain diff for correctness bugs, with no knowledge of Claude Code Game Studios' design documents or gates. |

Both are useful; they answer different questions. Reach for the Claude Code Game Studios one during
`/dev-story` and before `/story-done`, because it checks the things the gates
later check. Reach for the bundled one when you want a general review of a diff
that has nothing to do with a story.

Claude Code Game Studios does **not** turn the bundled skills off. `disableBundledSkills` would
remove all of them, including `/debug`, `/security-review` and `/simplify`,
which are worth keeping. If you want a bundled skill hidden, use
`skillOverrides` in your own `.claude/settings.local.json` rather than disabling
the whole set.
