---
paths:
  - "src/gameplay/**"
  - "src/game/**"
  - "Assets/**/{Gameplay,gameplay}/**/*.cs"
  - "Source/**/{Gameplay,gameplay}/**/*.{h,cpp}"
  - "game/src/**"
---

# Gameplay Code Rules

- ALL gameplay values MUST come from external config/data files, NEVER hardcoded
- Frame-rate independence: scale a per-frame change by delta time, but not a value the
  engine integrates itself (a `CharacterBody` `velocity` for `move_and_slide()` is per
  second; multiplying it by delta is the mistake Godot's docs name). Smoothing toward a
  target uses `lerp(a, b, 1.0 - exp(-rate * delta))`, never `lerp(a, b, k * delta)`
- NO direct references to UI code — use events for cross-system communication
  (Godot signals, C# events, Unreal delegates)
- Every gameplay system must implement a clear interface
- State machines must have explicit transition tables with documented states
- Write unit tests for all gameplay logic — separate logic from presentation
- Document which design doc each feature implements in code comments
- Game state has one owner with an engine-managed lifetime (a Godot autoload, an Unreal
  subsystem, a Unity component or asset reached through a serialized reference) or is
  passed in; never a static field any code can write. A MonoBehaviour gets its
  references from serialized fields or in `Awake`, not a constructor

## Custom engine (`engine.name: Custom`)

For a project that builds its own engine (`engine.name: Custom`), where
`game/src/**` loads this file; on any other engine, ignore this section.

- Gameplay and domain systems publish events and expose read-only state that
  UI observes. UI code under `game/src/ui/` also matches this rule's
  `game/src/**` glob; it follows `ui-code.md`: it reads that state and sends
  commands, never the reverse
- `game/src/` uses the engine only through its public headers or crate APIs,
  never `engine/*/src/` internals; values come from `game/data/`

## Examples

**Correct** (data-driven) — Godot:

```gdscript
var damage: float = config.get_value("combat", "base_damage", 10.0)
velocity = direction * stats_resource.movement_speed  # per second: move_and_slide() applies delta
```

Unity (values from a ScriptableObject):

```csharp
float damage = combatConfig.BaseDamage;
float speed = stats.MovementSpeed * Time.deltaTime;
```

Unreal (values from a data asset):

```cpp
const float Damage = CombatConfig->BaseDamage;
const float Speed = Stats->MovementSpeed * DeltaTime;
```

**Incorrect** (hardcoded):

```gdscript
var damage: float = 25.0   # VIOLATION: hardcoded gameplay value
var speed: float = 5.0      # VIOLATION: not from config
```
