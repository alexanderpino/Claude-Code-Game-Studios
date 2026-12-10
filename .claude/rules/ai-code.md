---
paths:
  - "src/ai/**"
  - "Assets/**/{AI,Ai,ai}/**/*.cs"
  - "Source/**/{AI,Ai,ai}/**/*.{h,cpp}"
  - "engine/ai/**"
  - "game/src/ai/**"
  - "crates/ai/**"
---

# AI Code Rules

- AI update budget: a slice of `performance.frame_budget_ms` set in config — profile to
  verify; with no frame budget set, the AI cost is reported, not judged
- All AI parameters must be tunable from data files (behavior tree weights, perception ranges, timers)
- AI must be debuggable: implement visualization hooks for all AI state (paths, perception cones, decision trees)
- AI should telegraph intentions — players need time to read and react
- Prefer utility-based or behavior tree approaches over hard-coded if/else chains
- Group behaviours the design specifies (formation, flanking, role assignment) are driven
  from data
- AI state machines record their transitions for debugging, through a channel that is
  off or compiled out in shipping builds
- Never trust AI input from the network without validation

## On a Custom engine (`engine/ai/`, `game/src/ai/`)

Owned by `ai-programmer`. The budget above comes from config and is measured
against `performance.frame_budget_ms`.

- AI runs as ECS systems or jobs that declare what they read and write
  (`ecs-math-code.md`); pathfinding and perception queries run on the job
  system, batched, never as a blocking call on the game thread
- No heap allocation per frame in a decision or query (`engine-code.md`):
  open lists, path buffers and blackboards come from pools reserved at init
- AI that affects simulation state follows `simulation-code.md`: seeded
  randomness owned by the step, stable iteration order, no wall clock
- Debug visualisation draws through the engine's debug-draw passes and is
  compiled out of shipping builds

```cpp
path_requests_.push({.agent = e, .goal = goal});   // batched, solved by a job
auto path = navmesh_.find_path_now(start, goal);   // VIOLATION: blocking query on the game thread
```

```rust
let choice = self.rng.next_weighted(&weights);     // seeded, owned by the step
let choice = rand::random::<f32>();                // VIOLATION: unseeded, breaks replays
```
