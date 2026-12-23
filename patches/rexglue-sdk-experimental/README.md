# Experimental SDK patches (LOT-05C, outside the A-candidate)

Patches here are **not** part of the A-candidate (`patches/rexglue-sdk-candidate-a/`) and are
never applied to the SDK the port builds with. They are prepared on the owner's decision of
2026-12-13 (docs/DECISIONS.md F-097) so that a later, separately authorised step can try them;
until then nothing is launched or turned on.

| Patch | What it does | Default |
|-------|--------------|---------|
| `0201-let-the-last-render-target-stop-at-the-end-of-edram.patch` | Adds the init-only GPU setting `edram_wrap_render_targets`. `true` lets the EDRAM range of a draw's last render target wrap round to the base of the first one, which is what the SDK does at the pin; `false` stops it at the end of EDRAM. | `true`: the SDK's behaviour, nothing changes |

## Where 0201 comes from

The idea is from camillerobin/wc10-recomp-android, whose vendored ReXGlue SDK has a setting of the
same name (BSD 3-Clause; the attribution is kept in the new header `edram_wrap.h`). That project
reported black half-time, replay and training-ground screens that turning the wrap off fixed. This
is an observation reported by another project, not a fact established here: nothing in this
repository links those screens to this code, and no address or patch of theirs is copied. The
change here is written against the pin, as a pure function (`LastRenderTargetEndTiles`) with a
unit test, and one call site in `src/graphics/pipeline/render_target/cache.cpp`, which both GPU
backends share (Vulkan on Linux and macOS through MoltenVK, D3D12 on Windows).

## How it is built and checked

- `nix build .#rexglue-sdk-experimental-edram`: the eleven-patch SDK, then the A-candidate's six
  patches, then 0201. Its check phase requires the A-candidate's tests and the 0201 test by name,
  and `tools/check_candidate_a.py source --expect full --experimental-edram` requires the setting
  with `true` as its default.
- The A-candidate's own builds refuse a source carrying 0201 (the same check without
  `--experimental-edram`).
- `tools/check_candidate_a.py patches --dir patches/rexglue-sdk-experimental`: it touches only
  `src/` (outside `src/codegen/`) and `tests/`, so the generated text of the game cannot change
  (whether compiled objects are the same is checked on the owner's machine, M4 step 5).
- `tools/check_sdk_variant.py --expect experimental-edram` recognises the build by its patch set.

The regeneration the owner authorised for the A-candidate's two variants does not extend to this
build: the port is not built against it, and the setting is not turned off, without a further
authorisation.
