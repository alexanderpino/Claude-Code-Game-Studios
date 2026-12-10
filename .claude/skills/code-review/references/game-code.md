# Game and engine code checks (Phase 6)

The skill reads this file itself in Phase 6; the engine helper does not (its
checklist is `lens-engine.md`). Two lists: one for hot paths, one for all code.
Every item names what to look for, with examples from the engines this framework
supports (C++ and Rust engine code, C# in Unity, GDScript in Godot, C++ and
Blueprint in Unreal, TypeScript on the web). An example is a pointer, not the
whole test: the item is the test.

These lists follow established game and engine practice; the claims that rest
on a source name it under **Sources** at the end. Nothing here is a
version-specific API claim: those come from `docs/engine-reference/` through the
engine helper, and an engine rule this file does not source is checked there,
never asserted from memory.

## How to report

- **The project wins.** A rule on the Phase 1c sheet or in an ADR that allows a
  pattern makes it no finding; one that forbids it makes it a Required Change
  citing the rule. A topic the project leaves open is checked as written here.
- **Evidence.** Each finding names `file:line`, quotes the code, and gives the
  input, state or call chain that makes it wrong or costly. A spot that only looks
  wrong (a deliberate pattern, a guarded case) is checked by enumerating its
  inputs before it is called a defect. A hot-path finding names its path (below).
- **Scale.** A cost finding states what it scales with (entities, particles,
  draw items, bytes) and the count the code or its data implies; when the count is
  unknown, say so instead of guessing.
- **Severity.** Required Change: a defect shown on an input you can name, and the
  hot-path costs marked **R** below. Suggestion: every other item, unless the
  project's rules make it required.

## Hot paths

A hot path is code that runs per frame or per element: a per-frame callback
(`_process`, `_physics_process`, `Update`, `FixedUpdate`, `Tick`, the frame's
update), a job or system body run per entity, a render, audio, physics or
network-tick callback, a loop over entities, components, particles or draw
items, and every function those call. Name the per-frame entry and the call chain
to the line. When you cannot tell whether code is hot (it is reached through a
virtual call, an event or a script), say "hot if called per frame from <X>" and
report it as a Suggestion.

Check each changed hot path, per element:

1. **Dispatch.** A virtual call or type-erased callable where the type is known
   or the set of types is small: `virtual` dispatch, `std::function`, `dyn Trait`,
   delegates and events, Godot `Callable`, closures, interface dispatch,
   `dynamic_cast` or other RTTI, reflection or calls by name (`call("method")`,
   `SendMessage`, `ProcessEvent`), a Blueprint event per element. Prefer grouping
   elements by type and running one tight loop per type.
2. **Allocation, locks and waits — R.** A heap allocation (`new`, `make_shared`,
   a container growing without a reserve, string building, boxing [S1], a closure
   that captures [S1], `instantiate()`, a `Vec` or `Array` built per element); a lock or
   critical section; a blocking wait (a condition variable, a job `Complete()`
   or `wait`, a fence); synchronous file or network I/O; a synchronous GPU
   readback or buffer map that stalls the CPU. In managed runtimes, anything that
   allocates per frame feeds the garbage collector and returns later as a hitch
   [S1].
3. **Shared state across threads.** An atomic read-modify-write per element on a
   shared counter, `shared_ptr` copies (each one a reference-count change,
   typically atomic [S2]), or threads writing neighbouring data in one cache line
   (false sharing). Prefer per-thread results merged once.
4. **Data layout.** Pointer-chasing (an array of object pointers, linked lists,
   node-based maps such as `std::map` or `std::unordered_map`, scene nodes walked
   per frame), or array-of-structs data where the loop reads a few fields and
   contiguous structure-of-arrays storage serves. Hot and cold fields mixed in one
   struct, so each cache line carries data the loop never reads. A loop whose
   order does not follow memory order.
5. **Batch, not per element.** One call per element where a batch or span
   belongs: per-object draw calls where instancing serves, one physics query per
   element where a batch query exists, setting transforms one by one, and every
   per-element crossing of a boundary that costs per call (script to engine,
   managed to native, FFI, a system call) where the engine reference or a
   profile shows the cost.
6. **Strings and names.** String compares, formatting or concatenation, keys
   built per iteration, `get_node("...")`/`$Path`, `GetComponent`, `Find*`,
   `FName` or other names built from strings, dictionary lookups by string key,
   and logging whose arguments are formatted even when the log level is off.
   Resolve names once, outside the loop, to a handle, index or cached reference.
7. **Redundant work.** Work that does not change per element computed per element
   (hoist it); a square root, trigonometric call or division where squared
   distances, a precomputed reciprocal or a table serves; sorting every frame
   what barely changes; an all-pairs loop over a set with no bound where a
   broad phase or spatial partition belongs — **R** when the set is unbounded.
8. **Branches and exceptions.** A branch on per-element data that mixes element
   types the loop could have partitioned or sorted by; exceptions thrown as
   control flow.
9. **Hitches.** One-frame spikes on a gameplay path: lazy initialisation on first
   use, a shader or pipeline compiled on first draw [S3], an asset loaded on first use,
   a cache rebuilt whole when one entry changes, a garbage collection a per-frame
   allocation triggers. Prefer warming up at load and spreading work over frames.
10. **Parallelism.** Jobs so fine-grained (one per element) that scheduling costs
    more than the work; independent per-element work run serially on the main
    thread where the project has a job system.

## All code

These apply to every changed line, hot or not.

1. **Ownership and lifetime.** Every resource has one owner that frees it (RAII,
   `Drop`, `using`/`Dispose`, the engine's own lifetime), including on error
   paths. Raw pointers do not own. A reference to an entity, node, actor or
   object kept past the frame it was fetched in is a handle (a generational ID, a
   weak pointer such as `TWeakObjectPtr`) or is checked before use
   (`is_instance_valid`, `IsValid`, a null check). Callbacks, signals and
   subscriptions are removed when their listener goes first. Initialisation and
   shutdown order is explicit: no work in global constructors, no dependence on
   static initialisation order.
2. **Time and the simulation step.** Rates are scaled by the frame's delta.
   Simulation that must be stable (physics, gameplay that resolves collisions or
   integrates forces) runs on a fixed step with an accumulator, and rendering
   interpolates between steps; the delta or the steps per frame are clamped, so a
   breakpoint, a load or a resume cannot cause a spiral of catch-up steps [S4]. Game
   time does not read the wall clock; pause and time scale are respected. A time
   accumulated in a 32-bit float over a long session loses precision: use double
   or integer ticks.
3. **Determinism** — only when the project requires it (replays, lockstep or
   rollback netcode, deterministic tests: the sheet, an ADR or the spec says so).
   Then: random numbers come from an owned, seeded generator, never a global one;
   no iteration order of a hash container or a pointer value decides a simulation
   result; no uninitialised memory; floating-point results do not depend on the
   build or the platform (fast-math, fused multiply-add contraction [S5], a
   different math library) unless the project accepts that. Without the requirement, the
   report says `Determinism: N/A — the project states no determinism
   requirement`.
4. **Numerics.** No exact equality on computed floats; a tolerance that fits the
   magnitude [S6]. Division by a value that can reach zero, normalising a zero-length
   vector, `acos`/`asin` of a value just outside [-1, 1], and NaN or infinity
   spreading from one bad input are guarded where input enters (player input,
   physics results, loaded data). Large worlds keep precision (origin rebasing,
   double-precision positions) when the world's size calls for it. Counters, IDs
   and frame numbers cannot overflow within a session's lifetime. Units and spaces
   are explicit where values cross an API: degrees or radians, metres or
   centimetres, local or world, left- or right-handed.
5. **Memory and resources.** Nothing grows without bound: a container appended to
   per event or per frame has a cap or a clear point where it empties; a cache has
   an eviction rule. GPU buffers, textures, sounds, physics bodies and file handles
   are released or pooled by their owner. Where the project has frame, level or
   pool allocators, short-lived data uses them.
6. **Loading and I/O.** No synchronous disk or network I/O and no blocking asset
   load on the main or game thread during play: load asynchronously or stream,
   and show progress. A missing or corrupt asset or file is handled with a message
   that names it and a fallback where one exists, never a crash or a silent
   default. A load in flight is cancelled or ignored when the level or scene that
   asked for it goes away. Paths do not hard-code a separator or rely on a file
   system's case rules.
7. **Threads.** Data shared between threads has one writer or the
   synchronisation that orders it, and job dependencies are declared rather than
   assumed. An engine API the engine's documentation restricts to the main
   thread is called only there (Godot: interacting with the active scene tree is
   not thread-safe [S7]); for any other engine, check the restriction in its
   reference, never from memory. Locks are taken in one order. The main thread does not wait on work it
   could have started earlier in the frame.
8. **Errors and diagnostics.** Asserts catch programmer errors; data, user and
   platform errors get runtime handling that survives a shipping build. No error
   is swallowed without a log or a result. Logs are actionable and not emitted per
   frame. Debug-only code, cheats and developer shortcuts cannot reach a shipping
   build.
9. **Data, saves and content.** Data is validated when it loads (ranges,
   references to other assets) with an error that names the asset and field. Save
   data and network messages carry a version, and a format change keeps existing
   saves loading or migrates them; serialised types have an explicit size and byte
   order. Data that can be hot-reloaded is not held through pointers that the
   reload leaves dangling.
10. **State and flow.** Game state is owned by the simulation and read by
    presentation (UI, audio, VFX), never the reverse. A state machine is explicit
    rather than a set of booleans whose combinations nobody has listed; every
    state handles every event it can receive, including the ones that arrive
    late (a callback after the object's state moved on).
11. **Platform lifecycle**, when the code touches it: suspend and resume, focus
    loss, a controller disconnected mid-play, display, resolution or DPI changes,
    and storage that is full or unavailable.
12. **Networking**, when the code touches it: the authority over each piece of
    state is stated; client input and client-reported values (positions, times,
    hits) are validated by the authority; messages send changes, quantised where
    precision allows, rather than whole state each tick.
13. **API design**, for engine code and shared systems: APIs take spans or ranges
    for bulk work; ownership and lifetime show in the signature (an owning type, a
    borrowed reference, a handle); functions callers use per frame do not
    allocate behind their back; errors are returned in a form the caller must
    handle; thread-safety is stated. On a Custom engine, a public API change also
    goes through `/api-review`.

## Sources

Checked 2026-12-10. Further reading behind the lists, not cited per item: Jason
Gregory, *Game Engine Architecture* (https://www.gameenginebook.com/); Robert
Nystrom, *Game Programming Patterns*, chapter "Data Locality"
(https://gameprogrammingpatterns.com/data-locality.html); the C++ Core
Guidelines (https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines).

- **[S1]** Unity Manual, managed memory, reference types: "Boxing is one of the
  most common sources of unintended temporary memory allocations found in Unity
  projects"; executing a capturing closure "requires allocation of an object on
  the managed heap".
  https://docs.unity.com/en-us/engine/current/manual/analysis/performance-memory/managed-memory/optimizing-code-managed-memory/reference-types
- **[S2]** cppreference, `std::shared_ptr`: "the reference counters are typically
  incremented using an equivalent of std::atomic::fetch_add".
  https://en.cppreference.com/w/cpp/memory/shared_ptr
- **[S3]** Unreal Engine, PSO precaching: "Certain Global Shader PSOs are
  precached because these can introduce runtime hitches on first usage."
  https://dev.epicgames.com/documentation/en-us/unreal-engine/pso-precaching-for-unreal-engine
- **[S4]** Glenn Fiedler, "Fix Your Timestep!": fixed steps from an accumulator,
  interpolation between the previous and current physics state, and a clamp
  against "the spiral of death". https://gafferongames.com/post/fix_your_timestep/
- **[S5]** GCC manual, optimize options: `-ffp-contract=fast` "enables
  floating-point expression contraction such as forming of fused multiply-add
  operations"; `-Ofast` "turns on -ffast-math".
  https://gcc.gnu.org/onlinedocs/gcc/Optimize-Options.html
- **[S6]** Bruce Dawson, "Comparing Floating Point Numbers, 2012 Edition":
  "comparing two floats to see if they are equal is usually not what you want".
  https://randomascii.wordpress.com/2012/02/25/comparing-floating-point-numbers-2012-edition/
- **[S7]** Godot Docs, thread-safe APIs: "Interacting with the active scene tree
  is **not** thread-safe."
  https://docs.godotengine.org/en/stable/tutorials/performance/thread_safe_apis.html
