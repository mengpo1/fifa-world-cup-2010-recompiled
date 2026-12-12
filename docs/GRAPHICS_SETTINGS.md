# The graphics settings inherited from upstream, and how to test them

Read from the pinned SDK (`bd833a2`, tree identical to `v0.10.1`) and from upstream's
`pc/src/fifawc10_app.h` on 2026-12-06, **when no game had been run**. Everything below is the
source, the default values, and a protocol for a four-way trial that has still not taken place.

**Since then** (F-028, 2026-12-07): a match was played on Linux with both settings on, read from the
app's own log line. Over that session the count of invalid fetch constants was **zero** — the
setting was on and nothing exercised it. So `gpu_allow_invalid_fetch_constants` is kept because
upstream requires it and as a precaution, **not** because our edition was measured to need it, and
§3.2 is to be read with that in mind. The comparison of §4 — the same scene with each setting on and
off — remains the only thing that would say what either setting is worth here.

## 1. What upstream applies, and where

`Fifawc10App::ApplyGameGpuDefaults()` runs in `OnPostSetup()`, after the renderer is loaded and
before the game draws, and sets each value only if the config file or the command line has not:

```cpp
if (!rex::cvar::HasNonDefaultValue("execute_unclipped_draw_vs_on_cpu"))
  rex::cvar::SetFlagByName("execute_unclipped_draw_vs_on_cpu", "true");
if (!rex::cvar::HasNonDefaultValue("gpu_allow_invalid_fetch_constants"))
  rex::cvar::SetFlagByName("gpu_allow_invalid_fetch_constants", "true");
```

It then logs the values it ended up with, which is the line to look for on a first Linux run:

```
fifawc10: unclipped draws on CPU={}, invalid fetch constants={}, frame limit={}
```

## 2. The settings, exactly

| | `execute_unclipped_draw_vs_on_cpu` | `gpu_allow_invalid_fetch_constants` |
|---|---|---|
| Defined in | `src/graphics/util/draw_extent_estimator.cpp:27` | `src/graphics/flags.cpp:16` |
| Default | **`false`** | **`false`** |
| Read at | `draw_extent_estimator.cpp:275` | `pipeline/texture/cache.cpp:914`, `vulkan/command_processor.cpp:3997`, `d3d12/command_processor.cpp:2495` |
| Renderer | backend-independent (the extent estimator is shared) | **both** Vulkan and Direct3D 12 |
| Name at v0.11.0 | `xenos.execute_unclipped_draw_vs_on_cpu` | `xenos.allow_invalid_fetch_constants` |

Two siblings exist and are **not** set by upstream:
`execute_unclipped_draw_vs_on_cpu_with_scissor` (default `false`,
`draw_extent_estimator.cpp:277`) and `execute_unclipped_draw_vs_on_cpu_for_psi_render_backend`
(default **`true`**, `pipeline/render_target/cache.cpp:34`).

## 3. What each one actually changes

### 3.1 `execute_unclipped_draw_vs_on_cpu`

A draw with clipping off has no bounded extent, so the render-target cache has to guess how much
memory the draw touches. Off, the guess comes from the scissor. Upstream's own words:

> The game draws full-screen rectangles (stencil and clear passes) with clipping off. The renderer
> then guesses their size from the scissor, which can claim the whole render target memory and wipe
> what the game drew earlier: the screen went black for seconds at a time in Training Ground.
> Running those few vertex shaders on the CPU gives their real size.

On, the estimator runs the vertex shader on the CPU for those draws and uses the real extent.

### 3.2 `gpu_allow_invalid_fetch_constants`

A fetch constant carries a type field. Type 0 is *"invalid"*, and the console samples it like any
other. Off, the SDK refuses it — but **not in the same way for the two kinds of fetch**, and this
distinction matters:

| Fetch | Code path, off | Effect |
|---|---|---|
| **Vertex** | `vulkan/command_processor.cpp:3997` → `return false` from the draw setup | **the whole draw is dropped** — the geometry is not rendered at all |
| **Texture** | `pipeline/texture/cache.cpp:914` → `return` from the texture setup | no texture bound; the null image is sampled, and it is cleared to `(0,0,0,0)` — **black** |

Both log a warning each time, which upstream says reaches *"over a thousand a second in places"*.

**This is worth stating plainly, and stating carefully.** A missing
`gpu_allow_invalid_fetch_constants` makes draws whose vertex fetch is typed invalid **disappear**,
not merely render dark. That is the same shape as the symptom the technical referential spent weeks
on, and the referential's own host configuration never set either flag. It is a **mechanism present
in the code**, read here from the source. It is **not** a demonstrated cause of anything: no run has
been made with the flags on, and nobody has measured whether this game's fetch constants are typed
invalid **in our image**.

## 4. The comparative trial, prepared and not run

Its purpose is to measure what each setting changes, on a build whose configuration is valid — so it
comes after LOT-02, and it needs the owner's authorisation like any run.

### 4.1 What varies, and what must not

One setting at a time, nothing else: the same executable, the same disc, the same resolution,
the same window mode, the same frame limit, the same scene, the same duration.

| Run | `execute_unclipped_draw_vs_on_cpu` | `gpu_allow_invalid_fetch_constants` |
|---|---|---|
| A | false (the SDK default) | false (the SDK default) |
| B | **true** | false |
| C | false | **true** |
| D | true | true (upstream's own configuration) |

Four runs, because the two settings act on different stages and a single on/off pair could not tell
their effects apart.

### 4.2 What is measured

| | Measure | Where it comes from |
|---|---|---|
| 1 | count of *"has \\"invalid\\" type"* warnings, split between vertex and texture | the log, already emitted by the SDK |
| 2 | draws submitted and draws dropped | the SDK's GPU log at debug |
| 3 | frames per second over the same fixed interval | the app's own FPS counter; `FIFAWC10_PERF_LOG=1` writes nothing on a Release build against the pinned SDK (F-051), so the figure is read from the log's presentation lines, at debug level, by `tools/summarise_present_log.py` |
| 4 | whether the pitch and the players are drawn | **the owner's eyes**; no screenshot is read by the assistant |
| 5 | the settings actually in force | the app's own log line of §1 — read, not assumed |

### 4.3 How it is read

- Measure 1 greater than zero in run A is what makes the trial meaningful at all; **if this game's
  fetch constants are never typed invalid in our image, C and D collapse into A and B**, and that
  is itself the result.
- A difference between A and B on measure 3, or on the black-screen behaviour of measure 4, is
  attributable to the unclipped-draw setting **only** because nothing else varied.
- No claim about players from measures 1 to 3 alone. Measure 4 is the owner's, and it is the only
  one that can speak to it.

### 4.4 What the trial cannot settle

Whether upstream's values are *necessary* for our edition. The edition question this paragraph
first raised is closed — F-020 kept our copy and its configuration was rebuilt for it, so a trial
no longer measures a build whose addresses do not fit. What a trial with both settings on cannot
say is what would happen with one off: the first match (F-028) is a single arm of the four.

## 5. Where this leaves the Linux leg

Both settings exist at the pinned SDK, both are honoured on the Vulkan path, and
`ApplyGameGpuDefaults()` is platform-independent C++ that the Linux build compiles unchanged. **So
the port inherits them with no work** — provided `ApplyGameGpuDefaults()` is kept, and taught the
`xenos.` names if the SDK ever moves (F-003).
