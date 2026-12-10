# Studio Tests

Quality assurance infrastructure for the **Claude Code Game Studios** framework.
Tests the skills and agents themselves — not any game built with them.

**This ships as part of the template, and it is meant to.** Claude Code Game Studios is a template
you are expected to customize — edit a skill, add your own, retune an agent. This
folder is how you check that what you changed still holds up: `catalog.yaml`
tracks all 81 skills and 77 agents, `quality-rubric.md` defines per-category
pass/fail metrics, and `templates/` gives you the spec format for anything new
you write. Driven by `/skill-test` and `/skill-improve`.

> **If you remove it, two of the four `/skill-test` modes stop working.**
>
> | Mode | Without this folder |
> |------|---------------------|
> | `/skill-test static` | **Works** — the 7 structural checks read only the skill's own files |
> | `/skill-test audit` | **Degrades** — reports that no catalog exists |
> | `/skill-test spec` | **Breaks** — the behavioral specs live here |
> | `/skill-test category` | **Breaks** — reads `quality-rubric.md` from here |
> | `/skill-improve` | **Degrades** — its test-fix-retest loop loses the category pass |
>
> `/skill-test` and `/skill-improve` read this folder by path, so removing it is a
> real trade, not a free cleanup — the table above states the actual cost.

---

## What's in here

```
studio-tests/
├── README.md              ← you are here
├── CLAUDE.md              ← tells Claude how to use this framework
├── catalog.yaml           ← master registry: all 81 skills + 77 agents, coverage tracking
├── quality-rubric.md      ← category-specific pass/fail metrics for /skill-test category
│
├── skills/                ← behavioral spec files for all 81 skills
│   ├── gate/              ← gate category specs
│   ├── review/            ← review category specs
│   ├── authoring/         ← authoring category specs
│   ├── readiness/         ← readiness category specs
│   ├── pipeline/          ← pipeline category specs
│   ├── analysis/          ← analysis category specs
│   ├── team/              ← team category specs
│   ├── sprint/            ← sprint category specs
│   └── utility/           ← utility category specs
│
├── agents/                ← behavioral spec files for agents (one per agent)
│   ├── directors/         ← creative-director, technical-director, producer, art-director
│   ├── leads/             ← lead-programmer, narrative-director, audio-director, game-designer, systems-designer, level-designer, qa-lead
│   ├── specialists/       ← gameplay-programmer, engine-programmer, network-programmer, ai-programmer, tools-programmer, ui-programmer, technical-artist, sound-designer, ux-designer, performance-analyst, prototyper, writer, world-builder, lighting-artist, cinematic-designer, xr-experience-designer
│   ├── engine/            ← engine-specific specialists, split per engine:
│   │   ├── godot/         ← Godot-specific specialists
│   │   ├── unity/         ← Unity-specific specialists
│   │   ├── unreal/        ← Unreal-specific specialists
│   │   └── custom/        ← Custom-engine leads and specialists
│   ├── operations/        ← devops-engineer, release-manager, live-ops-designer, community-manager, analytics-engineer, economy-designer, localization-lead
│   └── qa/                ← qa-tester, security-engineer, accessibility-specialist
│
├── templates/             ← spec file templates for writing new specs
│   ├── skill-test-spec.md ← template for skill behavioral specs
│   └── agent-test-spec.md ← template for agent behavioral specs
│
└── results/               ← test run outputs (written by /skill-test spec; not gitignored — add it to .gitignore to keep them out of commits)
```

---

## How to use it

Behavioral evaluation uses the two skills below. Executable regressions also run
directly from the repository root:

```bash
python -m unittest discover -s studio-tests -p 'test_*.py' -v
python studio-tests/check_audio_examples.py  # requires rustc; offline callback fixtures
```

The unit suite checks registry/rule/ownership contracts and generated CI with
deterministic runners. The audio check compiles the actual Rust rule example.
Neither runs Claude behavioral scenarios or verifies a real engine/device.

Several engine-support tests compare files and hook or script output with the
framework's base release (commit `abc0de7`, `BASE_RELEASE` in
`test_engine_support.py`). They are tests of this framework repository, not of
a game project built on it: in a clone without that commit they skip with a
named reason, and a skip is not a pass. In a game project where
`/setup-engine` has edited a Godot, Unity or Unreal agent or
`docs/engine-reference/<engine>/`, the comparison with the base release fails
by design.

### Shared agent and skill files: re-pinning after an edit

`test_engine_shared_guard.py` holds every agent and skill file of the base
release to "base plus the hunks pinned in `shared-file-hunks.json`", and pins
the whole text of a file added inside a base skill directory. Any edit to such a
file fails the test until the manifest is re-pinned:

```bash
python studio-tests/shared_hunks.py propose   # rewrites the manifest; lists each NEW hunk
# read each NEW hunk and type its reason id into shared-file-hunks.json by hand
python studio-tests/shared_hunks.py check     # must print "0 problem(s)"
```

`propose` never writes a reason. `custom-addition` is allowed only where its
verdict says so; anything else needs a `departure` reason whose `ref` cites an
id the fix plan defines. A hunk listed with `supersedes` replaces text that was
pinned under a departure reason, and its reason must cite a plan id that reason
did not. The full rules are in the docstring of `shared_hunks.py`.

### Check structural compliance

```
/skill-test static [skill-name]     # Check one skill (7 checks)
/skill-test static all              # Check all 81 skills
```

### Run a behavioral spec test

```
/skill-test spec gate-check         # Evaluate a skill against its written spec
/skill-test spec design-review
/skill-test spec creative-director  # Agents too: evaluates agents/directors/creative-director.md
```

### Check against category rubric

```
/skill-test category gate-check     # Evaluate one skill against its category metrics
/skill-test category art-director   # Or one agent, against its agent category
/skill-test category all            # Run rubric checks across every categorized skill and agent
```

### See full coverage picture

```
/skill-test audit                   # Skills + agents: has-spec, last tested, result
```

### Improve a failing skill

```
/skill-improve gate-check           # Test → diagnose → propose fix → retest loop
```

---

## Skill categories

| Category | Skills | Key metrics |
|----------|--------|-------------|
| `gate` | gate-check | Review mode read, full/lean/solo director panel, no auto-advance |
| `review` | design-review, architecture-review, review-all-gdds, api-review | Read-only, 8-section check, correct verdicts |
| `authoring` | design-system, quick-design, art-bible, create-architecture, … | Section-by-section May-I-write, skeleton-first |
| `readiness` | story-readiness, story-done | Blockers surfaced, director gate in full mode |
| `pipeline` | create-epics, create-stories, dev-story, map-systems, … | Upstream dependency check, handoff path clear |
| `analysis` | consistency-check, balance-check, game-code-review, tech-debt, … | Read-only report, verdict keyword, no writes |
| `team` | team-combat, team-narrative, team-audio, … | All required agents spawned, blocked surfaced |
| `sprint` | sprint-plan, sprint-status, milestone-review, … | Reads sprint data, status keywords present |
| `utility` | start, adopt, hotfix, localize, setup-engine, … | Passes static checks |

---

## Agent tiers

| Tier (directory) | Agents |
|------|--------|
| `directors` | creative-director, technical-director, producer, art-director |
| `leads` | lead-programmer, narrative-director, audio-director, game-designer, systems-designer, level-designer, qa-lead |
| `specialists` | gameplay-programmer, engine-programmer, network-programmer, ai-programmer, tools-programmer, ui-programmer, ux-designer, technical-artist, sound-designer, performance-analyst, prototyper, writer, world-builder, lighting-artist, cinematic-designer, xr-experience-designer |
| `engine/godot` | godot-specialist, godot-gdscript-specialist, godot-csharp-specialist, godot-shader-specialist, godot-gdextension-specialist |
| `engine/unity` | unity-specialist, unity-ui-specialist, unity-shader-specialist, unity-dots-specialist, unity-addressables-specialist |
| `engine/unreal` | unreal-specialist, ue-gas-specialist, ue-replication-specialist, ue-umg-specialist, ue-blueprint-specialist |
| `engine/custom` | chief-engine-architect, core-systems-lead, rendering-lead, simulation-systems-lead, editor-architect, memory-allocator-specialist, concurrency-job-system-engineer, ecs-dod-architect, platform-engineer, world-streaming-engineer, online-services-engineer, asset-build-tooling-engineer, rhi-backend-engineer, render-graph-specialist, shader-pipeline-engineer, graphics-features-engineer, vfx-runtime-engineer, physics-simulation-engineer, animation-systems-engineer, scripting-runtime-engineer, audio-engine-engineer, level-editor-engineer, editor-ui-framework-engineer, cinematics-sequencer-engineer, engine-technical-writer |
| `operations` | devops-engineer, release-manager, live-ops-designer, community-manager, analytics-engineer, economy-designer, localization-lead |
| `qa` | qa-tester, security-engineer, accessibility-specialist |

---

## Updating the catalog

`catalog.yaml` tracks test coverage for every skill and agent. After running a test:

- `/skill-test spec [name]` will offer to update `last_spec` and `last_spec_result`
- `/skill-test category [name]` will offer to update `last_category` and `last_category_result`
- `last_static` and `last_static_result` are updated manually or via `/skill-improve`

---

## Writing a new spec

1. Find the spec template at `templates/skill-test-spec.md`
2. Copy it to `skills/[category]/[skill-name].md`
3. Update the `spec:` field in `catalog.yaml` to point to the new file
4. Run `/skill-test spec [skill-name]` to validate it

For an agent, copy `templates/agent-test-spec.md` to `agents/[tier]/[agent-name].md`,
set the `spec:` field on its entry under `agents:` in `catalog.yaml`, and run
`/skill-test spec [agent-name]`.

---

## Removing this framework

No hook or import in the main project depends on this folder, but `/skill-test`
and `/skill-improve` read it by path. To remove:

```bash
rm -rf studio-tests
```

Afterwards `/skill-test static` works as before, `spec` and `category` stop
working, `audit` reports that no catalog exists, and `/skill-improve` skips its
category checks — the table at the top of this file lists the cost per mode.
