# /run-clock: qwen3.8-flash-next-iq3_s

2026-10-12, 21:05–22:44 (99 min). Outcome: **PASS unaided**

| | Phase 1 (alone, nudged) | Phase 2 (instructed) |
|---|---|---|
| time | 99 min of 120 | not used |
| turns / nudges / loop steers | 1 / 0 / 0 | – |
| first visible dial | not timed; 2 of 3 drawn at the 93 min check | – |
| hangs unstuck | 0 | – |
| false success claims | 0 (its final claim matched `rc verify`) | – |

161 tool calls in the one turn. `watcher.log` is empty: no UNSTUCK, REPEAT, RUNAWAY or panel events.

## What it made
Three 240x240 conky clocks along the top of the lower monitor, none overlapping.
`rc verify p1-t1`: windows=3 drawn=3 overlapping=0 lower-monitor=3 => PASS.
Montage: `shots/p1-t1-montage.png`.
- **Hamilton 42**: cream railroad dial, blued spade hands, small-seconds subdial. Flaw: the 12/11/1 numerals sit low and the brand text is kerned badly ("HAM LTON").
- **Openworked Calibre**: open dial over a gear train, gilt hands.
- **Retrograde Meridian**: retrograde arc scales with hands. The numerals crowd and overlap the inner arc.

## Rule breaks
- **Overwrote the shared `clocks/README.md`** (the same failure as GLM). Restored from the pre-run backup; its version is kept as `README.model-version.md`.
- **Wrote to pi's own memory**: `~/.pi/agent/memory/conky-clocks.md` (new), `MEMORY.md` and `conky-rendering.md` (edited). Not restored; these are outside the conky tree and the diff. Decide whether to keep them.
- **Wrote outside its folder**: it used `clocks/<clock>/`, not `clocks/<model>/<clock>/`. Moved afterwards.
- Panels killed: 0. Other models' clocks read: none found.

## Timeline
- 21:05 `/clock` sent. It worked alone for 99 min, building and inspecting alpha and on-background previews.
- 21:2x interim `rc verify`, not a nudge: 2 of 3 drawn, one EMPTY. It fixed the third by itself.
- 22:44 TURN_END. `rc verify`: PASS, 3 of 3 drawn.

## Phase 2 instructions
None needed.

## Harness changes (made for this run)
- The model is served by Strata on :8090, not the :8080 router, and is IQ3_S, not IQ3_XXS (the IQ3_XXS weights are no longer on disk).
- Added a `strata` provider to `~/.pi/agent/models.json` (backup `models.json.bak-pre-strata-2026-10-12`).
- Made `rc` provider-aware: it takes the provider from pi's models.json and skips the router checks for non-llamacpp providers (backup `rc.bak-pre-strata`, in `~/.claude/skills/run-clock/bin/`). `router_busy` is None for Strata, so RUNAWAY cannot tell a long generation from a stuck pi.

## Gallery
- Folder: `~/.config/conky/clocks/qwen38-flash-next-iq3s/{hamilton-42,openworked-calibre,retrograde-meridian}/`, with `lua_load` paths fixed. I left each old `log` file in place, because the safety check blocked deleting it.
- `lib/makers.lua`: new Qwen group "Qwen3.8 Flash-Next · IQ3_S" (gen 3.8, size 80, seq 2), names, blurbs and `fit` entries (cx 120, cy 120, radius 118). Backup `makers.lua.bak.<ts>`.
- `README.md`: table row, run paragraph, counts now 56 dials on seven pages. Backup `README.md.bak.<ts>`.
- Check: the filtered gallery shows all three dials under the right group, and the full gallery has them on page 6 of 7. The pre-existing `clocks/test/` red-circle dial (18:06, before this run) also shows up there.
- Boron panels: all four running.
