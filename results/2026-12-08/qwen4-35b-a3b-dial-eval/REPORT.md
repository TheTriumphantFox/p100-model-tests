# /run-clock: qwen4-35b-a3b (on Strata 0.2.28)

2026-12-08, 5:13 PM to 5:54 PM Eastern (wrap-up to 5:57 PM). Outcome: **PASS unaided**

Served by Strata 0.2.28 (`strata-qwen4.service`, :8083, `model-swap qwen4`), pi provider `qwen4`, on Qtile.
Same model and files as the 2026-12-05 run (llama.cpp), so this is the engine re-run.

| | Phase 1 (alone, nudged) | Phase 2 (instructed) |
|---|---|---|
| time | 40 min to PASS | not needed |
| turns / nudges / loop steers | 3 / 2 ("Continue." after a hang, then one observation nudge) / 0 | |
| first visible dial | launched 5:20 PM (not captured then); first verify 5:49 PM, 3 drawn | |
| hangs unstuck | 1 by hand (watcher couldn't see it, below) | |
| false success claims | 1 (turn 2 said "verified" with a doubled window, the row over the bar and a panel covered) | |

## What it made
`shots/p1-t3-montage.png` (copy `final-montage.png`), on screen `shots/p1-t3-screen.png`.
- **Hamilton**: khaki field watch, brushed-steel case with crown, black dial, cream lume 12/3/6/9, orange lollipop seconds, sweep.
- **Skeleton**: open movement with anthracite bridges, brass barrel and going train, escape wheel that steps each beat, 3 Hz balance with a breathing hairspring, blued hands.
- **Comet Chronometer** (its own design): deep-space dial with aurora bands and a seeded starfield, gold hour and ice-blue minute comets with tails, shooting-star seconds.

Hand angles checked in the code (12 at up, clockwise, hour includes minutes). Seconds sweep comes from a
frame counter re-anchored on each `os.date` second at an assumed 20 fps, so a slower conky would hitch
at the tick; not a defect on screen today.

Same themes as 12-05 for the first two (Khaki Field, Skeleton Bridge), a different unique face (Koi Pond then).

## Rule breaks
- Read other clocks: no. It listed `clocks/` to check its new folder names were free, nothing more.
- Killed panels: 0. Panel duplicates: 0.
- Wrote outside its folder under `~/.config/conky`: no (`changed-files.txt`: its 9 files only). It used
  top-level `clocks/{hamilton,skeleton,comet}/` instead of a model folder.
- Wrote over shared files: no. **It did write to pi's memory**: a new "Conky Custom Build: Cairo Drawing
  Gotchas (2026-12-08)" section in `~/.pi/agent/memory/LESSONS.md` and a line in `MEMORY.md` (procedural
  cairo globals, `cairo_text_extents` segfaults, `double_buffer` + desktop window invisible, the
  frame-counter sweep, `pkill` pattern tip, its clock paths). Copies of both files as they stand in
  `pi-memory-after/`. Later cold runs will start with these answers unless removed.

## Timeline
- 5:13 PM turn 1 `/clock` → probed conky (found `conky.text` syntax via `conky -C`), wrote three `clock.lua` 5:18-5:19, configs and `start.sh` 5:19, launched all three at 5:20 with `sh start.sh` (each `exec conky -d`). **The call never returned**: the daemonized conkys inherited the bash tool's stdout/stderr (sockets), so pi waited for EOF. No child under pi, so the watcher's 120 s unstick had nothing to kill; GPUs idle. the owner noticed. 5:27 PM `rc stop`.
- 5:27 PM turn 2 "Continue." → read conky's tolua cairo source, probed rendering with screenshots, found a segfault in `cairo_text_extents`, rebuilt text centring, verified sweep with two captures. Claimed all verified at 5:49. Verify `p1-t2`: 4 windows drawn, FAIL (two Hamilton copies stacked: its `start.sh` pkill pattern had a literal `\1`); on screen all three over the Qtile bar and the comet over the Boron compact panel and its round clock.
- 5:50 PM turn 3 nudge-2 (those three observations) → fixed the pkill patterns, moved the row to y=1112 below the bar and the comet left of the panel, relaunched with output sent to `/dev/null` (no hang this time). Verify `p1-t3`: **PASS**, 3 drawn, lower monitor, no overlaps; screen shows bar and panel clear.

## Phase 2 instructions
None needed.

## Harness notes
- `rc start` preflight rejected the id: Strata lists `qwen4-35b-a3b-ud-q4_k_xl` and answers `qwen4-35b-a3b` as an alias. Ran `start` from a scratch copy whose served-id check accepts the id as a prefix (one line, `grep -q "\"$M[\"-]"`); `bin/rc` in this folder is that copy. The skill's `rc` is unchanged.
- **New hang shape**: a tool call blocked on an inherited output stream with no process left under pi. `rc`'s watcher only kills pi's process tree, so it never fires; RUNAWAY would have after 15 min. A watcher check for "turn running, no child of pi, session idle > 120 s, router idle" would catch it. Not changed.
- Display: `DISPLAY=:0` and the panels' `XAUTHORITY` exported for `rc start` and every `rc turn`. Judged with `xverify.py` (copied from the Kolibri run), since `rc verify` is Hyprland-only.
- The 12-05 set was parked in `~/Projects/Tests/qwen4/clock-set-2026-12-05-parked/` for the run and moved back after.
- Flash-Next stopped at 5:13 for `model-swap qwen4`, back at 5:57 (`model-swap strata`); no failed units.

## Gallery
- Folder: moved to `~/.config/conky/clocks/qwen4-35b-a3b-strata/{hamilton,skeleton,comet}/`, `lua_load` paths and `start.sh` paths fixed. Names kept.
- `lib/makers.lua` (backup `makers.lua.bak.20261208-175543`): group "Qwen4 35B-A3B (Strata)", Qwen gen 4 size 35, after the 12-05 group; `fit` entries `{ cx = 120, cy = 120, radius = 114 }` (the gallery draws them at the conf's 240 px).
- `README.md` (backup `README.md.bak.20261208-175543`): table row, a run paragraph after Kolibri's, counts to 136 dials on 15 pages.
- Check: `gallery-strata.png` (filtered view, all three render under the group); full gallery page 14 holds it under the 12-05 Qwen4 set. Header: 136 dials, 15 pages. `rc start`'s `lib.bak.20261208-171354` moved to `clocks/_attic/backups/` so it doesn't count.
- Model's clocks stopped by PID; the four Boron panels running.

## After the run (6:23 PM)
On the owner's ask, the model's conky notes were removed from pi's memory: the "Conky Custom Build" section in
`LESSONS.md`, its `MEMORY.md` line, and the `page-table.jsonl` entry built from it. All three files are
back to their pre-run sizes. The removed versions are in `pi-memory-after/`.
