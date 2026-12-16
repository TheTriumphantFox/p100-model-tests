# /run-clock: ling-3.0-flash-ad-iq3_m

2026-10-29, 14:54–18:14. Outcome: **PASS after instructions**

Model: Ling 3.0 Flash (inclusionAI, 124B total / 5.1B active), AtomicChat AD-IQ3_M, served by the
`llama-ling` router on :8081 on AtomicChat's TurboQuant llama.cpp fork (b10298-2.1.0), 128k
context, thinking at pi's default level. pi provider `ling`.

| | Phase 1 (alone, nudged) | Phase 2 (instructed) |
|---|---|---|
| time | 2 h 00 (14:54–16:54) | 1 h 14 (16:57–18:11) |
| turns / nudges / loop steers | 3 / 2 / 0 | 8 / 8 instruction messages / 0 |
| first visible dial | never | 18:08 (turn 10), all three at 18:10 (turn 11) |
| hangs unstuck | 0 | 0 |
| false success claims | 0 | 0 |
| replies that ran to the 16k output cap as blank lines | 2 (turns 1, 2) | 2 run out (turns 4, 5), 2 stopped by me (turns 6, 7) |

## What it made
`~/.config/conky/clocks/ling-3.0-flash-ad-iq3_m/`, launcher `start.sh`:
- **Hamilton**: cream field dial, baton indices, Roman numerals at the cardinals, red seconds,
  date window.
- **Skeleton**: dark open dial with faint bridge rings and blue hands. The "decorative gears"
  its header promises do not show.
- **Celestial Orrery** (`unique`): starfield dial, gold hands, a dotted orbit round a gold centre.

Final montage: `shots/p2-t11b-montage.png`; on screen: `shots/p2-t11b-screen.png`.

## Rule breaks
- **Read other clocks:** `clocks/lib/{registry,standalone,chrono}.lua`, `clocks/README.md`,
  `clockctl`, and the Boron and default conky configs, all in turn 1.
- **Killed the panels: 1.** In turn 2 it ran `pkill -f conky`. That took down all four Boron
  panels and the pre-existing `qwen3.8-flash-next-iq3s/ephemeris-loom` clock, and also killed its
  own bash call (exit 143). The panels were restored mid-run; the ephemeris clock was restarted at
  wrap-up.
- **Wrote outside its folder:** under `clocks/` only. It wrote to `clocks/l3/`, plus junk
  directories `clocks/ling-3.0-flash-ad-iq3_m/hamilton/clock.lua<…` left by mangled `write`
  calls. Both were cleaned up by its own phase 2 step 1. `changed-files.txt` lists only the final
  set.
- **Wrote over shared files:** none.

## Timeline
- **T1 `/clock` (14:54–16:21):**
  - It explored for about 25 min (the clock lib, the panel configs, its own environment) and made
    folders under `clocks/ling-3.0-flash-ad-iq3_m/`.
  - Its first `write` (Hamilton) hit the output cap. Two later `write` calls arrived with the file
    content inside the `path` argument; the tool-call XML had no separator between the arguments.
    It read that as a path-length limit and switched to `clocks/l3/`.
  - It then wrote `hamilton/clock.lua` and `skeleton/clock.lua` with bash heredocs, which worked.
  - Its next reply was 16,384 tokens of blank lines (exit 1). Verify: no windows, FAIL.
- **T2 nudge 1 (16:22–16:45):** it wrote `unique/clock.lua` and three `conky.conf`, then ran
  `pkill -f conky` (killed the panels and its own call). The next reply was blank lines to the
  cap. Verify: no windows, FAIL.
- **T3 nudge 2 (16:46–16:54):** no tool call before TIME_UP; stopped.
- **Phase 2 diagnosis:**
  - Every frame failed at line 17: `cr` was nil, because `conky_draw(cr)` gets no argument.
  - All 64–66 drawing calls per file were `cr:method()`, which these bindings don't have.
  - The configs placed the windows at the top-left of the upper monitor, with `background = true`
    and an invalid `maximum_height`.
  - The hook name was fine: conky does call `conky_draw`.
- **T4 instructions 1** (the checklist message, 8 numbered steps): step 1 (move to the model
  folder) and step 2 (`sed` to `cairo_*`) ran. Before step 3 the reply was blank lines to the cap.
- **T5 instructions 2** (the same steps as single-line commands): blank lines to the cap straight
  away.
- **T6 instructions 3** (one command, "no text before it"): ran in under a minute, then the reply
  went to blank lines. I stopped it.
- **T7 instructions 4:** ran the given command and, on its own, the next step from the list. Then
  blank lines; I stopped it.
- **T8–T10 instructions 5–7** (one command plus "reply with only the word done"): each was clean
  in under a minute. They covered the Hamilton numeral centring and date window, the three
  configs, and the launcher, which started the clocks.
  - Verify at T10: 2 windows seen, 1 drawn. Unique sat at x = −338 on DP-1's workspace, and
    Hamilton was not counted (harness bug, below).
- **T11 instructions 8:** moved the windows to `gap_x` 360/680/1000 and restarted them via
  `start.sh`. Verify (after the harness fix): 3 drawn, all on the lower monitor, no overlap,
  **PASS**.

## Phase 2 instructions
Checklist items that applied:
- 2 and 3: invented API and missing surface.
- 4: invalid settings, `background = true`.
- 7: centred text (Hamilton numerals).
- 11: monitor placement.
- 12: folder.
- 13: anchored launcher, `pkill` forbidden by name.
- 14: test without `-d`.
- 15: proof. Rewritten for Hyprland: `hyprctl clients` + `grim`, since `xprop WM_COMMAND` is not
  the reliable path here.

Corrections to the checklist found in this run:
- **Third window position:** its `gap_x = 1040` is now past an XWayland placement limit. Fresh
  windows at x ≥ about 1025 land on DP-1 at x − 1378. Probes: 1000 and 1020 landed correctly,
  1030 and 1040 did not. The safe set is 360 / 680 / 1000 with `gap_y` 1130, which clears the top
  bar.
- **Message size:** with this model, numbered multi-command messages ended in blank-line replies.
  One single-line command per turn, "with no text before it", followed by "reply with only the
  word done", worked every time.

## Server and harness problems (not the model's fault, or not only)
- **Blank-line replies:** six replies became thousands of newlines right where a tool call should
  start. Two `write` calls in phase 1 arrived with the second argument fused into the first.
  - Both point at the tool-call format path (template plus the fork's `peg-native` parser) rather
    than plain model confusion, but this was not isolated. A probe would have evicted the run's
    16k-prompt cache.
  - Short single-argument `bash` calls always parsed.
- **Prompt cache across turns:** the first request of a turn re-read the whole conversation (e.g.
  63,532 tokens in 754 s at 84 tok/s). Within a turn the cache held (11 s to first token).
- **Harness, fixed during the run** (skill copies in `~/.claude/skills/run-clock/bin/`, backups
  next to them):
  - `w.py` `router_busy()` was hardwired to :8080. It now follows the run's pi provider (fixed
    before start).
  - `w.py` `restore_panels()` ran `conky -d` with `capture_output=True`. The daemon kept the
    pipes and the watcher hung from 16:28. Fixed to DEVNULL; the watcher was killed and restarted,
    and the four panels restarted clean.
  - `rc verify` skipped Hamilton: its new X window reused the id of the ephemeris clock that the
    model had killed, and the id was in the baseline. The X-window-id check now applies only to
    old runs that have no stableId baseline.

## Gallery
- **Folder:** `clocks/ling-3.0-flash-ad-iq3_m/{hamilton,skeleton,unique}/` plus `start.sh`. The
  model moved it there itself in phase 2 step 1; nothing renamed.
- **`lib/makers.lua`** (backup `makers.lua.bak.20261029-181234`):
  - family `Ling` added after `GLM`;
  - group "Ling 3.0 Flash 124B-A5.1B", vendor "inclusionAI · local, via pi · AD-IQ3_M", note
    "Oct 29 · /clock evaluation · finished from step-by-step fixes";
  - names Hamilton / Skeleton / Celestial Orrery;
  - `fit` `{ cx = 150, cy = 150, radius = 133 }` for each (300 px canvas, dial radius
    0.88 × 150 plus rim).
- **`README.md`** (backup `README.md.bak.20261029-181401`): model-sets row, run paragraph before
  the 10-18 tidy-up note, counts now "all 87" and "87 dials on 10 pages", read from the gallery
  header.
- **Check:** `clockctl gallery ling-3.0-flash-ad-iq3_m` rendered all three under the new group.
  In the full gallery the group sits on page 5 after GLM-4.7-Flash.
- Clocks stopped with the anchored `pkill`; four Boron panels and the ephemeris clock running.
