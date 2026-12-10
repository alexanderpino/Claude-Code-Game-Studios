# Unity 6.3 LTS — Deprecated APIs

**Last verified:** 2026-02-13

Quick lookup table for deprecated APIs and their replacements.
Format: **Don't use X** → **Use Y instead**

---

## Input

| Deprecated | Replacement | Notes |
|------------|-------------|-------|
| `Input.GetKey()` | `Keyboard.current[Key.X].isPressed` | New Input System |
| `Input.GetKeyDown()` | `Keyboard.current[Key.X].wasPressedThisFrame` | New Input System |
| `Input.GetMouseButton()` | `Mouse.current.leftButton.isPressed` | New Input System |
| `Input.GetAxis()` | `InputAction` callbacks | New Input System |
| `Input.mousePosition` | `Mouse.current.position.ReadValue()` | New Input System |

**Migration:** Install `com.unity.inputsystem` package.

---

## UI

| Deprecated | Replacement | Notes |
|------------|-------------|-------|
| `Text` component | `TextMeshPro` or UI Toolkit `Label` | Better rendering, fewer draw calls |

**Migration:** UGUI itself (`Canvas`, `Image`) is not deprecated; Unity's "Comparison of UI
systems" page sets which UI system it recommends for each use.

---

## DOTS/Entities

| Deprecated | Replacement | Notes |
|------------|-------------|-------|
| `ComponentSystem` | `ISystem` (unmanaged) | Entities 1.0+ complete rewrite |
| `JobComponentSystem` | `ISystem` with `IJobEntity` | Burst-compatible |
| `GameObjectEntity` | Pure ECS workflow | No GameObject conversion |
| `EntityManager.CreateEntity()` (old signature) | `EntityManager.CreateEntity(EntityArchetype)` | Explicit archetype |
| `ComponentDataFromEntity<T>` | `ComponentLookup<T>` | Entities 1.0+ rename |

**Migration:** See Entities package migration guide. Major refactor required.

---

## Rendering

| Deprecated | Replacement | Notes |
|------------|-------------|-------|
| `CommandBuffer.DrawMesh()` | RenderGraph API | URP/HDRP render passes |
| `OnPreRender()` / `OnPostRender()` | `RenderPipelineManager` callbacks | SRP compatibility |
| `Camera.SetReplacementShader()` | Custom render pass | Not supported in SRP |

---

## Asset Loading

| Deprecated | Replacement | Notes |
|------------|-------------|-------|
| Synchronous asset loading | `Addressables.LoadAssetAsync()` | Non-blocking |

---

## Animation

| Deprecated | Replacement | Notes |
|------------|-------------|-------|
| Legacy Animation component | Animator Controller | Mecanim system |
| `Animation.Play()` | `Animator.Play()` | State machine control |

---

## Scripting

| Deprecated | Replacement | Notes |
|------------|-------------|-------|
| `WWW` class | `UnityWebRequest` | Modern async networking |
| `Application.LoadLevel()` | `SceneManager.LoadScene()` | Scene management |

---

## Platform-Specific

### WebGL
| Deprecated | Replacement | Notes |
|------------|-------------|-------|
| WebGL 1.0 | WebGL 2.0 or WebGPU | WebGL2 is the default graphics API |

---

## Not deprecated

Earlier versions of this file listed these as deprecated. None is marked obsolete in
the Unity 6 script reference, so none is a forbidden API:

- `Canvas` and `Image` (UGUI): Unity's "Comparison of UI systems" page sets which UI
  system it recommends for each use
- `Physics.RaycastAll()`: it returns a new array on each call; `Physics.RaycastNonAlloc()`
  fills one you keep, and the order of its results is undefined
- Writing `Rigidbody.linearVelocity`: the script reference documents it for an
  immediate change in velocity, such as a jump
- `Resources.Load()`
- `ParticleSystem`, the built-in Particle System

---

## Quick Migration Patterns

### Input Example
```csharp
// ❌ Deprecated
if (Input.GetKeyDown(KeyCode.Space)) {
    Jump();
}

// ✅ New Input System
using UnityEngine.InputSystem;
if (Keyboard.current.spaceKey.wasPressedThisFrame) {
    Jump();
}
```

### Asset Loading Example
```csharp
// Synchronous load (`Resources.Load` is not deprecated)
var prefab = Resources.Load<GameObject>("Enemies/Goblin");

// ✅ Addressables
var handle = Addressables.LoadAssetAsync<GameObject>("Enemies/Goblin");
await handle.Task;
var prefab = handle.Result;
```

### UI Example
```csharp
// ❌ Deprecated (the UGUI `Text` component)
GetComponent<Text>().text = "Score: 100";

// ✅ TextMeshPro
GetComponent<TextMeshProUGUI>().text = "Score: 100";

// ✅ UI Toolkit
rootVisualElement.Q<Label>("score-label").text = "Score: 100";
```

---

**Sources:**
- https://docs.unity3d.com/6000.0/Documentation/Manual/deprecated-features.html
- https://docs.unity3d.com/Packages/com.unity.inputsystem@1.11/manual/Migration.html
- Not deprecated, and the WebGL default (2026-12-10):
  https://docs.unity.com/en-us/engine/current/script-reference/unityengine/canvas,
  https://docs.unity.com/en-us/engine/current/script-reference/unityengine/physics/raycastall,
  https://docs.unity.com/en-us/engine/current/script-reference/unityengine/physics/raycastnonalloc,
  https://docs.unity.com/en-us/engine/current/script-reference/unityengine/rigidbody/linearvelocity,
  https://docs.unity.com/en-us/engine/current/script-reference/unityengine/resources/load,
  https://docs.unity.com/en-us/engine/current/script-reference/unityengine/particlesystem,
  https://docs.unity.com/en-us/engine/6000.3/manual/uitoolkits/ui-system-compare,
  https://docs.unity.com/en-us/engine/current/manual/platform-specific/webgl/develop/graphics/web-graphics-apis-intro
