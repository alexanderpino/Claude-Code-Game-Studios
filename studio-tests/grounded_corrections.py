"""Grounded corrections of base-release text (fix plan AM43).

The guards that hold Godot, Unity, Unreal and Web content to the base release
(must_not_problems in test_engine_phase9, BaseRuleScope in
test_engine_rules_scope, the always-loaded and rule checks in
test_engine_support and test_engine_phase8) compare the tree with the base
release as corrected here, and with nothing else. Each correction replaces one
exact base text, which must occur exactly once, with its corrected text, and
names the finding whose source grounds it. A finding cites an official page,
the engine's own source, or the repo's own text for a contradiction inside the
repo (owner request, 2026-12-10: "if an issue is found it must be grounded
before modified").

Default deny is kept: an edit to a guarded file that is not recorded here fails
exactly as before, and test_grounded_corrections fails a correction whose base
text is gone, whose corrected text is not in the tree, whose finding has no
source, or whose path is outside .claude/ and docs/engine-reference/.
"""

from collections import namedtuple

Correction = namedtuple("Correction", "path old new finding")

# The audit findings the corrections below rest on: a summary and the sources
# that ground it (an https URL, or a repo `path:line` for a repo-internal case).
FINDINGS = {
    "A1": ("Unity: supported APIs (Canvas and Image, Physics.RaycastAll, a direct linearVelocity "
           "write, Resources.Load, the built-in ParticleSystem) were listed as deprecated, so "
           "/create-control-manifest made them forbidden; the Web default graphics API is WebGL2, "
           "not WebGPU",
           ("https://docs.unity.com/en-us/engine/current/script-reference/unityengine/canvas",
            "https://docs.unity.com/en-us/engine/current/script-reference/unityengine/physics/raycastall",
            "https://docs.unity.com/en-us/engine/current/script-reference/unityengine/physics/raycastnonalloc",
            "https://docs.unity.com/en-us/engine/current/script-reference/unityengine/rigidbody/linearvelocity",
            "https://docs.unity.com/en-us/engine/current/script-reference/unityengine/resources/load",
            "https://docs.unity.com/en-us/engine/current/script-reference/unityengine/particlesystem",
            "https://docs.unity.com/en-us/engine/current/manual/platform-specific/webgl/develop/graphics/"
            "web-graphics-apis-intro",
            "https://docs.unity.com/en-us/engine/6000.3/manual/uitoolkits/ui-system-compare")),
    "A2": ("Unreal: forward shading, lightmaps, LoadStreamLevel and DOREPLIFETIME were listed as "
           "deprecated; Lumen does not support Forward Shading, Epic's XR guidance uses the forward "
           "renderer, LoadStreamLevel is a current function and DOREPLIFETIME is the basic pattern",
           ("https://dev.epicgames.com/documentation/unreal-engine/lumen-technical-details-in-unreal-engine",
            "https://dev.epicgames.com/documentation/en-us/unreal-engine/xr-performance-features-in-unreal-engine",
            "https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/Engine/UGameplayStatics",
            "https://dev.epicgames.com/documentation/en-us/unreal-engine/replicate-actor-properties-in-unreal-engine")),
    "A3": ("Shaders: dynamic branching skips the work it guards and was banned; the hazard is an "
           "implicit-gradient sample inside flow control that varies across neighbouring pixels",
           ("https://learn.microsoft.com/windows/win32/direct3dhlsl/dx-graphics-hlsl-optimize",
            "https://learn.microsoft.com/windows/win32/direct3dhlsl/dx9-graphics-reference-asm-ps-instructions-"
            "flow-control",
            "https://learn.microsoft.com/windows/win32/direct3dhlsl/dx-graphics-hlsl-if")),
    "A4": ("Delta time: a CharacterBody velocity for move_and_slide() is per second, and multiplying "
           "it by delta is the mistake Godot's docs name; lerp(a, b, k * delta) is not frame-rate "
           "independent",
           ("https://docs.godotengine.org/en/stable/classes/class_characterbody2d.html",
            "https://www.rorydriscoll.com/2016/03/07/frame-rate-independent-damping-using-lerp/")),
    "A5": ("Networking: server authority and client prediction were required on every model; under "
           "lockstep or rollback each peer steps the simulation from validated inputs",
           (".claude/rules/network-code.md:56",
            ".claude/agents/network-programmer.md:93")),
    "A6": ("Data location: on Unreal a loose JSON or CSV file outside Content/ is not packaged unless "
           "its folder is listed under Additional Non-Asset Directories to Package",
           ("https://dev.epicgames.com/documentation/unreal-engine/"
            "project-section-of-the-unreal-engine-project-settings",
            "https://dev.epicgames.com/documentation/en-us/unreal-engine/using-string-tables-for-text-in-unreal-engine",
            ".claude/rules/data-files.md:3")),
    "A7": ("Game state: 'no singletons, use dependency injection' forbids each engine's own "
           "mechanism for engine-lived state; a MonoBehaviour is not built by a constructor",
           ("https://docs.godotengine.org/en/stable/tutorials/scripting/singletons_autoload.html",
            "https://dev.epicgames.com/documentation/en-us/unreal-engine/programming-subsystems?"
            "application_version=4.27",
            "https://docs.unity3d.com/6000.3/Documentation/ScriptReference/MonoBehaviour.Awake.html")),
    "A8": ("Godot Array.clear() frees the buffer when the array is its only owner, so the 'reuse, "
           "don't reallocate' example reallocated",
           ("https://github.com/godotengine/godot/blob/master/core/templates/cowdata.h",)),
    "A12": ("AI: every group AI had to support formation and flanking whatever the design, and every "
            "transition was logged in every build",
            (".claude/rules/ai-code.md:34",
             ".claude/rules/network-code.md:19",
             ".claude/agents/gameplay-programmer.md:67")),
    "A13": ("UI: keyboard/mouse and gamepad were required on every project, with no touch, though the "
            "project records its input methods; colour alone must not carry information",
            (".claude/docs/technical-preferences.md:22",
             "https://www.w3.org/WAI/WCAG22/Understanding/use-of-color.html")),
    "B1": ("Lead programmer: fixed complexity and length limits and an interface per system were "
           "enforced on every project (the SOLID-style rule AM41 took out of the review)",
           ("docs/research/aaa-engine-support-2026/fix-plan.md:722",
            "https://docs.godotengine.org/en/stable/tutorials/scripting/singletons_autoload.html")),
    "B4": ("Performance report: one 'Actual' figure per category hides hitches; the same agent asks "
           "for P50/P95/P99 on Custom only",
           (".claude/agents/performance-analyst.md:155",)),
    "B5": ("DORM_DormantPartial is dormant for some connections, chosen per connection by "
           "GetNetDormancy, and Epic does not recommend it",
           ("https://dev.epicgames.com/documentation/en-us/unreal-engine/actor-network-dormancy-in-unreal-engine",
            "https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Runtime/Engine/Engine/ENetDormancy")),
    "B6": ("UMG property bindings poll every frame; Epic recommends events or a Viewmodel",
           ("https://dev.epicgames.com/documentation/en-us/unreal-engine/optimization-guidelines-for-umg-in-"
            "unreal-engine",
            "https://dev.epicgames.com/documentation/en-us/unreal-engine/umg-best-practices-in-unreal-engine")),
    "B7": ("Unity: GPU instancing works with custom shaders only when the SRP Batcher is off or the "
           "shader is incompatible with it; dynamic batching is no longer recommended for most uses",
           ("https://docs.unity.com/en-us/engine/current/manual/analysis/graphics-performance-profiling/"
            "reduce-draw-calls/gpuinstancing/gpuinstancing",
            "https://docs.unity3d.com/6000.0/Documentation/Manual/dynamic-batching.html")),
    "B8": ("Unity RaycastNonAlloc: the order of the results is undefined",
           ("https://docs.unity.com/en-us/engine/current/script-reference/unityengine/physics/raycastnonalloc",)),
    "B9": ("Godot shaders: as A3; texture reads in a loop cost linearly in the read count, not "
           "exponentially",
           ("https://learn.microsoft.com/windows/win32/direct3dhlsl/dx9-graphics-reference-asm-ps-instructions-"
            "flow-control",
            ".claude/agents/godot-shader-specialist.md:228")),
    "B10": ("Hardcoded frame budgets: the Godot slices' minimums add up to 10 ms against the 8.3 ms "
            "they are offered for, and performance.frame_budget_ms is the project's budget",
            (".claude/agents/godot-shader-specialist.md:218",
             ".claude/docs/effects-map.md:1574")),
    "B11": ("Network programmer: 'server authoritative for all state' contradicts the same list's "
            "rollback recommendation for fighting games",
            (".claude/agents/network-programmer.md:93",)),
    "B12": ("Godot: GDScript methods are called from C# through GodotObject.Call()",
            ("https://docs.godotengine.org/en/stable/tutorials/scripting/cross_language_scripting.html",)),
    "B13": ("Update and Tick: a coroutine creates an IEnumerator state machine; Unreal ticking is "
            "controlled by bCanEverTick, SetActorTickEnabled and TickInterval",
            ("https://docs.unity.com/en-us/engine/current/manual/scripting/coroutines-section/coroutines",
             "https://dev.epicgames.com/documentation/en-us/unreal-engine/actor-ticking-in-unreal-engine")),
    "B15": ("Inheritance depth: CharacterBody2D is itself 5 levels below Node and 6 below Object, so "
            "a 3-level limit counted from the engine base forbids extending it",
            ("https://docs.godotengine.org/en/stable/classes/class_characterbody2d.html",)),
}

U = "docs/engine-reference/unity/"
UE = "docs/engine-reference/unreal/"
RULES = ".claude/rules/"
AGENTS = ".claude/agents/"

CORRECTIONS = (
    # --- Rules ---------------------------------------------------------------
    Correction(
        RULES + "gameplay-code.md",
        "- Use delta time for ALL time-dependent calculations (frame-rate independence)",
        "- Frame-rate independence: scale a per-frame change by delta time, but not a value the\n"
        "  engine integrates itself (a `CharacterBody` `velocity` for `move_and_slide()` is per\n"
        "  second; multiplying it by delta is the mistake Godot's docs name). Smoothing toward a\n"
        "  target uses `lerp(a, b, 1.0 - exp(-rate * delta))`, never `lerp(a, b, k * delta)`",
        "A4"),
    Correction(
        RULES + "gameplay-code.md",
        "- No static singletons for game state — use dependency injection",
        "- Game state has one owner with an engine-managed lifetime (a Godot autoload, an Unreal\n"
        "  subsystem, a Unity component or asset reached through a serialized reference) or is\n"
        "  passed in; never a static field any code can write. A MonoBehaviour gets its\n"
        "  references from serialized fields or in `Awake`, not a constructor",
        "A7"),
    Correction(
        RULES + "gameplay-code.md",
        "var speed: float = stats_resource.movement_speed * delta",
        "velocity = direction * stats_resource.movement_speed  # per second: move_and_slide() applies delta",
        "A4"),
    Correction(
        RULES + "gameplay-code.md",
        "var speed: float = 5.0      # VIOLATION: not from config, not using delta",
        "var speed: float = 5.0      # VIOLATION: not from config",
        "A4"),
    Correction(
        RULES + "shader-code.md",
        "- Avoid dynamic branching in fragment shaders — use `step()`, `smoothstep()` and\n"
        "  `mix()` (Godot, GLSL) or `lerp()` (HLSL: Unity, Unreal)",
        "- Branch or go branchless per case, from a GPU capture: a dynamic branch skips the\n"
        "  work it guards (an unlit pixel, a zero weight), while `step()`, `smoothstep()` and\n"
        "  `mix()` (Godot, GLSL) or `lerp()` (HLSL: Unity, Unreal) compute both sides\n"
        "- Inside a branch or loop whose path can differ between neighbouring pixels, take no\n"
        "  sample that needs implicit gradients: compute the UVs and their gradients before\n"
        "  it, then sample with an explicit LOD or gradients (`textureLod()`/`textureGrad()`,\n"
        "  `SampleLevel()`/`SampleGrad()`)",
        "A3"),
    Correction(
        RULES + "shader-code.md",
        "- No texture reads inside loops",
        "- A loop that samples textures (a blur kernel, a ray march) has a fixed or capped\n"
        "  sample count; its cost grows with that count and is measured with a GPU capture",
        "A3"),
    Correction(
        RULES + "network-code.md",
        "- Server is AUTHORITATIVE for all gameplay-critical state — never trust the client",
        "- Client-server: the server is AUTHORITATIVE for all gameplay-critical state — never\n"
        "  trust the client. Under deterministic lockstep or rollback no peer is the authority:\n"
        "  each peer steps the whole simulation from inputs it validates. Which model the game\n"
        "  uses is a recorded project decision",
        "A5"),
    Correction(
        RULES + "network-code.md",
        "- Client predicts locally, reconciles with server — implement rollback for mispredictions",
        "- Client-server: the client predicts locally and reconciles with the server, re-applying\n"
        "  its unacknowledged inputs over each correction",
        "A5"),
    Correction(
        RULES + "engine-code.md",
        "# Pre-allocated array reused each frame\n"
        "var _nearby_cache: Array[Node3D] = []\n"
        "\n"
        "func _physics_process(delta: float) -> void:\n"
        "    _nearby_cache.clear()  # Reuse, don't reallocate\n"
        "    _spatial_grid.query_radius(position, radius, _nearby_cache)",
        "# Sized once and refilled in place each frame. clear() would free the buffer when\n"
        "# this array is its only owner (CowData::clear), so the next fill would reallocate.\n"
        "const MAX_NEARBY := 64\n"
        "var _nearby_cache: Array[Node3D] = []\n"
        "var _nearby_count := 0\n"
        "\n"
        "func _ready() -> void:\n"
        "    _nearby_cache.resize(MAX_NEARBY)\n"
        "\n"
        "func _physics_process(_delta: float) -> void:\n"
        "    _nearby_count = _spatial_grid.query_radius(position, radius, _nearby_cache)",
        "A8"),
    Correction(
        RULES + "ai-code.md",
        "- AI update budget: 2ms per frame maximum — profile to verify",
        "- AI update budget: a slice of `performance.frame_budget_ms` set in config — profile to\n"
        "  verify; with no frame budget set, the AI cost is reported, not judged",
        "B10"),
    Correction(
        RULES + "ai-code.md",
        "- Group AI must support formation, flanking, and role assignment from data",
        "- Group behaviours the design specifies (formation, flanking, role assignment) are driven\n"
        "  from data",
        "A12"),
    Correction(
        RULES + "ai-code.md",
        "- All AI state machines must log transitions for debugging",
        "- AI state machines record their transitions for debugging, through a channel that is\n"
        "  off or compiled out in shipping builds",
        "A12"),
    Correction(
        RULES + "ui-code.md",
        "- Support both keyboard/mouse AND gamepad input for all interactive elements",
        "- Support every input method the project targets (Input & Platform in\n"
        "  `technical-preferences.md`: keyboard/mouse, gamepad, touch) for all interactive elements",
        "A13"),
    Correction(
        RULES + "ui-code.md",
        "- Scalable text and colorblind modes are mandatory, not optional",
        "- Scalable text and colorblind modes are mandatory, not optional, and no information is\n"
        "  conveyed by color alone: pair it with a shape, an icon or text (WCAG 2.2 SC 1.4.1)",
        "A13"),
    # --- Skills and templates ------------------------------------------------
    Correction(
        ".claude/skills/quick-design/SKILL.md",
        "All values must live in `assets/data/[appropriate-file].json`, not hardcoded.",
        "All values must live in the engine's data files, not hardcoded: the location\n"
        "`.claude/rules/data-files.md` gives for the engine (`assets/data/[appropriate-file].json`\n"
        "on Godot; on Unreal a Data Asset or DataTable under `Content/`, since a loose file outside\n"
        "it is not packaged).",
        "A6"),
    Correction(
        ".claude/docs/templates/quick-design-new-system.md",
        "All values must live in `assets/data/[appropriate-file].json`, not hardcoded.",
        "All values must live in the engine's data files, not hardcoded: the location\n"
        "`.claude/rules/data-files.md` gives for the engine (`assets/data/[appropriate-file].json`\n"
        "on Godot; on Unreal a Data Asset or DataTable under `Content/`, since a loose file outside\n"
        "it is not packaged).",
        "A6"),
    # --- Generic agents ------------------------------------------------------
    Correction(
        AGENTS + "lead-programmer.md",
        "- Maximum cyclomatic complexity of 10 per method\n"
        "- No method longer than 40 lines (excluding data declarations)\n"
        "- All dependencies injected, no static singletons for game state\n"
        "- Configuration values loaded from data files, never hardcoded\n"
        "- Every system must expose a clear interface (not concrete class dependencies)",
        "- Function size and complexity limits are the project's own (its linter configuration\n"
        "  or coding standards); with none set, flag a function only with the concrete case that\n"
        "  makes it hard to follow or to test\n"
        "- Game state has one owner with a defined lifetime (a Godot autoload, an Unreal\n"
        "  subsystem, a component or asset reached through a reference) or is passed in; no\n"
        "  static field any code can write\n"
        "- Configuration values loaded from data files, never hardcoded\n"
        "- A separate interface type where there is more than one implementation or a test\n"
        "  needs a substitute, not for every system by default",
        "B1"),
    Correction(
        AGENTS + "gameplay-programmer.md",
        "- Frame-rate independent logic (delta time everywhere)",
        "- Frame-rate independent logic: delta time on a per-frame change, not on a velocity the\n"
        "  engine integrates (Godot's `move_and_slide()`); smoothing uses `1 - exp(-rate * delta)`",
        "A4"),
    Correction(
        AGENTS + "game-designer.md",
        "All tuning knobs must live in external data files (`assets/data/`), never\n"
        "hardcoded. Document the intended range and the reasoning for the current value.",
        "All tuning knobs must live in external data files, never hardcoded, in the\n"
        "engine's data location (`.claude/rules/data-files.md`; on Unreal a Data Asset\n"
        "or DataTable under `Content/`, since a loose file outside it is not packaged).\n"
        "Document the intended range and the reasoning for the current value.",
        "A6"),
    Correction(
        AGENTS + "ai-programmer.md",
        "- Performance budget: AI update must complete within 2ms per frame",
        "- Performance budget: AI update fits its slice of `performance.frame_budget_ms`, set in\n"
        "  config and measured with the profiler",
        "B10"),
    Correction(
        AGENTS + "performance-analyst.md",
        "| Category | Budget | Actual | Status |\n"
        "|----------|--------|--------|--------|\n"
        "| Gameplay Logic | Xms | Xms | OK/OVER |\n"
        "| Rendering | Xms | Xms | OK/OVER |\n"
        "| Physics | Xms | Xms | OK/OVER |\n"
        "| AI | Xms | Xms | OK/OVER |\n"
        "| Audio | Xms | Xms | OK/OVER |",
        "| Category | Budget | P50 / P95 / P99 (capture) | Status |\n"
        "|----------|--------|---------------------------|--------|\n"
        "| Gameplay Logic | Xms | X / X / Xms | OK/OVER/NOT ASSESSED |\n"
        "| Rendering | Xms | X / X / Xms | OK/OVER/NOT ASSESSED |\n"
        "| Physics | Xms | X / X / Xms | OK/OVER/NOT ASSESSED |\n"
        "| AI | Xms | X / X / Xms | OK/OVER/NOT ASSESSED |\n"
        "| Audio | Xms | X / X / Xms | OK/OVER/NOT ASSESSED |\n"
        "\n"
        "A category with no capture is NOT ASSESSED; an average alone hides hitches.",
        "B4"),
    Correction(
        AGENTS + "network-programmer.md",
        "- Server is authoritative for all gameplay state",
        "- Client-server: the server is authoritative for all gameplay state; under lockstep or\n"
        "  rollback (below) each peer steps the simulation from inputs it validates",
        "B11"),
    # --- Engine specialists --------------------------------------------------
    Correction(
        AGENTS + "ue-replication-specialist.md",
        "  - `DORM_DormantPartial`: replicate on property change only",
        "  - `DORM_DormantPartial`: dormant for some connections only, chosen per connection by\n"
        "    `GetNetDormancy()`; Epic does not recommend it",
        "B5"),
    Correction(
        AGENTS + "ue-umg-specialist.md",
        "- Use `PropertyBinding` or manual `NativeTick`-based refresh for live data",
        "- Push live data on change (delegates, Gameplay Tag events or a UMG Viewmodel), not\n"
        "  through property bindings or a `NativeTick` refresh, which poll every frame",
        "B6"),
    Correction(
        AGENTS + "unity-specialist.md",
        "- Avoid `Update()` where possible — use events, coroutines, or the Job System",
        "- Avoid `Update()` where possible — use events, coroutines, or the Job System; a coroutine\n"
        "  creates an `IEnumerator` state machine each time it starts, so do not start one per frame",
        "B13"),
    Correction(
        AGENTS + "unity-specialist.md",
        "- Use `NonAlloc` API variants: `Physics.RaycastNonAlloc`, `Physics.OverlapSphereNonAlloc`",
        "- Use `NonAlloc` API variants: `Physics.RaycastNonAlloc`, `Physics.OverlapSphereNonAlloc`.\n"
        "  Their results come back in undefined order: find the nearest hit by distance, never\n"
        "  read `results[0]` as the closest",
        "B8"),
    Correction(
        AGENTS + "unity-specialist.md",
        "- GPU instancing for repeated meshes",
        "- SRP Batcher first; GPU instancing for repeated meshes only where it applies: with custom\n"
        "  shaders it works only when the SRP Batcher is off or the shader is not SRP\n"
        "  Batcher-compatible",
        "B7"),
    Correction(
        AGENTS + "unity-specialist.md",
        "- Static batching for non-moving objects, dynamic batching for small moving meshes",
        "- Static batching for non-moving objects; not dynamic batching, which Unity 6 no longer\n"
        "  recommends for most uses (its CPU cost can exceed the draw call it saves)",
        "B7"),
    Correction(
        AGENTS + "unity-shader-specialist.md",
        "- Use GPU Instancing for repeated objects (foliage, props)\n"
        "- Static and dynamic batching as fallback for non-instanced objects",
        "- GPU Instancing for repeated objects (foliage, props) only where the SRP Batcher does not\n"
        "  apply: with custom shaders, instancing works only when the SRP Batcher is off or the\n"
        "  shader is not SRP Batcher-compatible\n"
        "- Static batching for non-moving objects; not dynamic batching, which Unity 6 no longer\n"
        "  recommends for most uses",
        "B7"),
    Correction(
        AGENTS + "unity-shader-specialist.md",
        "- Target frame budget allocation:",
        "- Target frame budget allocation, an example for a 16.6ms (60 FPS) GPU frame; the\n"
        "  project's own split of `performance.frame_budget_ms` replaces it:",
        "B10"),
    Correction(
        AGENTS + "unreal-specialist.md",
        "- Avoid Tick functions where possible — use timers, delegates, or event-driven patterns",
        "- Avoid Tick functions where possible — use timers, delegates, or event-driven patterns.\n"
        "  An actor with no per-frame work sets `PrimaryActorTick.bCanEverTick = false`; one that\n"
        "  ticks only sometimes uses `SetActorTickEnabled()` and `TickInterval`",
        "B13"),
    Correction(
        AGENTS + "godot-shader-specialist.md",
        "- Avoid dynamic branching in fragment shaders — use `mix()` and `step()` instead",
        "- Branch or use `mix()`/`step()` per case, from a GPU capture: a branch skips the work it\n"
        "  guards. Inside a branch or loop that can differ between neighbouring pixels, sample\n"
        "  with `textureLod()` or `textureGrad()`, not `texture()`",
        "B9"),
    Correction(
        AGENTS + "godot-shader-specialist.md",
        "- Total frame GPU budget: 16.6ms (60 FPS) or 8.3ms (120 FPS)\n"
        "- Allocation targets:",
        "- Total frame GPU budget: `performance.frame_budget_ms` (16.6ms at 60 FPS, 8.3ms at 120 FPS)\n"
        "- Allocation targets, an example for a 16.6ms frame (at 8.3ms their minimums alone\n"
        "  exceed the frame, so the project sets its own split):",
        "B10"),
    Correction(
        AGENTS + "godot-shader-specialist.md",
        "- Texture reads in a loop (exponential cost)",
        "- Texture reads in a loop with an uncapped or data-dependent count (cost grows linearly\n"
        "  with the count)",
        "B9"),
    Correction(
        AGENTS + "godot-shader-specialist.md",
        "- Dynamic branching on per-pixel data (unpredictable on GPUs)",
        "- `texture()` inside a branch or loop that varies per pixel (its implicit gradients are\n"
        "  undefined there; use `textureLod()` or `textureGrad()`)",
        "B9"),
    Correction(
        AGENTS + "godot-gdscript-specialist.md",
        "- Maximum inheritance depth: 3 levels (after `Node` base)",
        "- Maximum inheritance depth: 3 levels of the project's own scripts below the engine class\n"
        "  they extend (`CharacterBody2D` alone sits 5 levels below `Node`)",
        "B15"),
    Correction(
        AGENTS + "godot-gdscript-specialist.md",
        "- Profile with the built-in Profiler and Monitors — identify frames > 16ms",
        "- Profile with the built-in Profiler and Monitors — identify frames over\n"
        "  `performance.frame_budget_ms`",
        "B10"),
    Correction(
        AGENTS + "godot-csharp-specialist.md",
        "Maximum inheritance depth: 3 levels after `GodotObject`.",
        "Maximum inheritance depth: 3 levels of the project's own classes below the engine class\n"
        "they extend (`CharacterBody2D` alone sits 6 levels below `GodotObject`).",
        "B15"),
    Correction(
        AGENTS + "godot-csharp-specialist.md",
        "- Avoid `GodotObject.Call()` (string-based) — define typed interfaces instead",
        "- A GDScript method is called from C# through `GodotObject.Call()` (string-based): keep\n"
        "  each such call in one typed C# wrapper, not spread through the code",
        "B12"),
    # --- Unity engine reference ---------------------------------------------
    Correction(
        U + "deprecated-apis.md",
        "| `Canvas` (UGUI) | `UIDocument` (UI Toolkit) | UI Toolkit is now production-ready |\n",
        "",
        "A1"),
    Correction(
        U + "deprecated-apis.md",
        "| `Image` component | UI Toolkit `VisualElement` with background | More flexible styling |\n"
        "\n"
        "**Migration:** UGUI still works, but UI Toolkit is recommended for new projects.",
        "\n"
        "**Migration:** UGUI itself (`Canvas`, `Image`) is not deprecated; Unity's \"Comparison of UI\n"
        "systems\" page sets which UI system it recommends for each use.",
        "A1"),
    Correction(
        U + "deprecated-apis.md",
        "## Physics\n"
        "\n"
        "| Deprecated | Replacement | Notes |\n"
        "|------------|-------------|-------|\n"
        "| `Physics.RaycastAll()` | `Physics.RaycastNonAlloc()` | Avoid GC allocations |\n"
        "| `Rigidbody.velocity` (direct write) | `Rigidbody.AddForce()` | Better physics stability |\n"
        "\n"
        "---\n"
        "\n",
        "",
        "A1"),
    Correction(
        U + "deprecated-apis.md",
        "| `Resources.Load()` | Addressables | Better memory control, async loading |\n",
        "",
        "A1"),
    Correction(
        U + "deprecated-apis.md",
        "## Particles\n"
        "\n"
        "| Deprecated | Replacement | Notes |\n"
        "|------------|-------------|-------|\n"
        "| Legacy Particle System | Visual Effect Graph | GPU-accelerated, more performant |\n"
        "\n"
        "---\n"
        "\n",
        "",
        "A1"),
    Correction(
        U + "deprecated-apis.md",
        "| WebGL 1.0 | WebGL 2.0 or WebGPU | Unity 6+ defaults to WebGPU |\n"
        "\n"
        "---\n",
        "| WebGL 1.0 | WebGL 2.0 or WebGPU | WebGL2 is the default graphics API |\n"
        "\n"
        "---\n"
        "\n"
        "## Not deprecated\n"
        "\n"
        "Earlier versions of this file listed these as deprecated. None is marked obsolete in\n"
        "the Unity 6 script reference, so none is a forbidden API:\n"
        "\n"
        "- `Canvas` and `Image` (UGUI): Unity's \"Comparison of UI systems\" page sets which UI\n"
        "  system it recommends for each use\n"
        "- `Physics.RaycastAll()`: it returns a new array on each call; `Physics.RaycastNonAlloc()`\n"
        "  fills one you keep, and the order of its results is undefined\n"
        "- Writing `Rigidbody.linearVelocity`: the script reference documents it for an\n"
        "  immediate change in velocity, such as a jump\n"
        "- `Resources.Load()`\n"
        "- `ParticleSystem`, the built-in Particle System\n"
        "\n"
        "---\n",
        "A1"),
    Correction(
        U + "deprecated-apis.md",
        "// ❌ Deprecated\nvar prefab = Resources.Load<GameObject>(\"Enemies/Goblin\");",
        "// Synchronous load (`Resources.Load` is not deprecated)\n"
        "var prefab = Resources.Load<GameObject>(\"Enemies/Goblin\");",
        "A1"),
    Correction(
        U + "deprecated-apis.md",
        "// ❌ Deprecated (UGUI)",
        "// ❌ Deprecated (the UGUI `Text` component)",
        "A1"),
    Correction(
        U + "deprecated-apis.md",
        "- https://docs.unity3d.com/Packages/com.unity.inputsystem@1.11/manual/Migration.html",
        "- https://docs.unity3d.com/Packages/com.unity.inputsystem@1.11/manual/Migration.html\n"
        "- Not deprecated, and the WebGL default (2026-12-10):\n"
        "  https://docs.unity.com/en-us/engine/current/script-reference/unityengine/canvas,\n"
        "  https://docs.unity.com/en-us/engine/current/script-reference/unityengine/physics/raycastall,\n"
        "  https://docs.unity.com/en-us/engine/current/script-reference/unityengine/physics/raycastnonalloc,\n"
        "  https://docs.unity.com/en-us/engine/current/script-reference/unityengine/rigidbody/linearvelocity,\n"
        "  https://docs.unity.com/en-us/engine/current/script-reference/unityengine/resources/load,\n"
        "  https://docs.unity.com/en-us/engine/current/script-reference/unityengine/particlesystem,\n"
        "  https://docs.unity.com/en-us/engine/6000.3/manual/uitoolkits/ui-system-compare,\n"
        "  https://docs.unity.com/en-us/engine/current/manual/platform-specific/webgl/develop/graphics/"
        "web-graphics-apis-intro",
        "A1"),
    Correction(
        U + "VERSION.md",
        "- **UI Toolkit**: Production-ready for runtime UI (replaces UGUI for new projects)",
        "- **UI Toolkit**: Production-ready for runtime UI",
        "A1"),
    Correction(
        U + "VERSION.md",
        "- **Legacy Particle System**: Use Visual Effect Graph\n"
        "- **UGUI**: Still supported, but UI Toolkit recommended for new projects\n",
        "",
        "A1"),
    Correction(
        U + "PLUGINS.md",
        "### ❌ UGUI (Canvas UI)\n"
        "- **Deprecated:** Still supported, but UI Toolkit recommended\n"
        "- **Use Instead:** UI Toolkit\n"
        "\n"
        "---\n"
        "\n"
        "### ❌ Legacy Particle System\n"
        "- **Deprecated:** Use Visual Effect Graph (VFX Graph)\n"
        "- **Use Instead:** VFX Graph\n"
        "\n"
        "---\n"
        "\n",
        "",
        "A1"),
    Correction(
        U + "breaking-changes.md",
        "### UGUI (Legacy UI)\n"
        "**Status:** Deprecated but supported\n"
        "**Replacement:** UI Toolkit\n"
        "\n"
        "UGUI still works but UI Toolkit is recommended for new projects.\n"
        "\n"
        "---\n"
        "\n"
        "### Legacy Particle System\n"
        "**Status:** Deprecated\n"
        "**Replacement:** Visual Effect Graph (VFX Graph)\n"
        "\n"
        "---\n"
        "\n",
        "",
        "A1"),
    Correction(
        U + "modules/ui.md",
        "- **UGUI (Canvas)**: Legacy system, still supported but not recommended for new projects",
        "- **UGUI (Canvas)**: supported and not deprecated; Unity's \"Comparison of UI systems\" page\n"
        "  sets which UI system it recommends for each use",
        "A1"),
    Correction(
        U + "modules/ui.md",
        "## UGUI (Legacy Canvas UI)",
        "## UGUI (Canvas UI)",
        "A1"),
    Correction(
        U + "current-best-practices.md",
        "// ✅ UI Toolkit (replaces UGUI for new projects)",
        "// ✅ UI Toolkit",
        "A1"),
    Correction(
        U + "current-best-practices.md",
        "| **UI** | UI Toolkit | UGUI (Canvas) |",
        "| **UI** | UI Toolkit, or UGUI where Unity's UI system comparison recommends it | — |",
        "A1"),
    # --- Unreal engine reference --------------------------------------------
    Correction(
        UE + "deprecated-apis.md",
        "| Forward shading (default) | Deferred + Lumen | Lumen is default in UE5 |\n"
        "| Old lighting workflow | Lumen Global Illumination | Real-time GI |\n",
        "",
        "A2"),
    Correction(
        UE + "deprecated-apis.md",
        "| `UGameplayStatics::LoadStreamLevel()` | World Partition streaming | Use Data Layers |\n",
        "",
        "A2"),
    Correction(
        UE + "deprecated-apis.md",
        "## Networking\n"
        "\n"
        "| Deprecated | Replacement | Notes |\n"
        "|------------|-------------|-------|\n"
        "| `DOREPLIFETIME()` (basic) | `DOREPLIFETIME_CONDITION()` | Conditional replication for optimization |\n"
        "\n"
        "---\n"
        "\n",
        "",
        "A2"),
    Correction(
        UE + "deprecated-apis.md",
        "## Quick Migration Patterns",
        "## Not deprecated\n"
        "\n"
        "Earlier versions of this file listed these as deprecated:\n"
        "\n"
        "- Forward shading: Lumen does not support it, and Epic's XR performance guidance uses the\n"
        "  forward renderer\n"
        "- Static lighting and lightmaps: the lighting a project uses where Lumen does not apply,\n"
        "  as under Forward Shading\n"
        "- `UGameplayStatics::LoadStreamLevel()`: a current function of the UE 5 API\n"
        "- `DOREPLIFETIME()`: the basic pattern in Epic's \"Replicate Actor Properties\";\n"
        "  `DOREPLIFETIME_CONDITION()` adds a condition where one is needed\n"
        "\n"
        "---\n"
        "\n"
        "## Quick Migration Patterns",
        "A2"),
    Correction(
        UE + "deprecated-apis.md",
        "| **Lighting** | Lumen + MegaLights | Lightmaps + Limited Lights |\n",
        "",
        "A2"),
    Correction(
        UE + "deprecated-apis.md",
        "- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-7-release-notes",
        "- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-5-7-release-notes\n"
        "- Not deprecated (2026-12-10):\n"
        "  https://dev.epicgames.com/documentation/unreal-engine/lumen-technical-details-in-unreal-engine,\n"
        "  https://dev.epicgames.com/documentation/en-us/unreal-engine/xr-performance-features-in-unreal-engine,\n"
        "  https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/Engine/UGameplayStatics,\n"
        "  https://dev.epicgames.com/documentation/en-us/unreal-engine/replicate-actor-properties-in-unreal-engine",
        "A2"),
)

# Only these roots hold text a correction may change: the guides the agents
# follow. The guards and their tests are never corrected through this ledger.
CORRECTABLE_ROOTS = (".claude/", "docs/engine-reference/")


def corrected_base(path, text):
    """`text`, the base release's copy of `path` (the current path), with every
    correction for `path` applied in ledger order. A correction whose base text
    does not occur exactly once is skipped, so the guard that reads the result
    still fails on that edit; test_grounded_corrections names it."""
    if text is None:
        return None
    for item in CORRECTIONS:
        if item.path == path:
            folded = text.replace("\r\n", "\n")
            if folded.count(item.old) == 1:
                text = folded.replace(item.old, item.new, 1)
    return text
