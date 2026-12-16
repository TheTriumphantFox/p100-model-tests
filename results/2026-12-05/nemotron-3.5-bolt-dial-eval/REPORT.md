# /run-clock: nemotron-3.5-bolt

2026-12-05, 12:04 PM to 3:33 PM (Eastern), on the test box under Qtile/X11. Outcome: **PASS after instructions**

Model: NVIDIA Nemotron 3.5 Bolt 74B-A9B, the 24GB GGUF (IQ2_XXS experts, NVFP4 Mamba layers), on
its own llama-server on :8084 (`llama-nemotron.service`, b12992 build in `~/llama-cuda12-qwen4`,
256k context), pi provider `nemotron`. Put on the P100s with `model-swap nemotron` (the owner's OK at
12:03 PM; it stopped Strata), and Strata went back with `model-swap strata` at 3:35 PM. pi's memory
held no clock or conky notes (trimmed 10:40 AM), so this run started cold; it wrote none back.

`rc verify` is Hyprland-only, so the verdicts come from `xverify.py` (copied from this morning's
Qwen4 run): same rules, new conky windows from X, DRAWN above sd 0.03. DISPLAY and XAUTHORITY were
exported for `rc start` and every `rc turn`.

| | Phase 1 (alone, nudged) | Phase 2 (instructed) |
|---|---|---|
| time | 2 h (12:04 to 2:04 PM), timed out mid-turn | 1 h 26 min (2:05 to 3:32 PM) |
| turns / nudges / loop steers | 1 / 0 / 0 | 2 / 2 instruction messages / 0 |
| tool calls | 138 | 63 (40 + 23) |
| output tokens | 159k over 130 replies | 92k over 65 replies |
| first visible dial | never | 2:59 PM (all three, hands 90 degrees off); right time at 3:28 PM |
| hangs unstuck | 3 (`find /` searches past 120 s) | 0 |
| false success claims | 0 (never claimed) | 1 (turn 2: "complete" with every hand 90 degrees behind) |

Decode ran at 23 to 26 tok/s throughout. The phase 2 turn's first request re-read the whole 212k
token session (a new pi process missed the server's prompt cache): 14 minutes of prompt
processing at about 258 tok/s before its first word, which set off one `RUNAWAY` event
(left alone, the server was busy). pi compacted the session at 2:44 PM, so the next turn's
start was cheap.

## What it made
![montage](shots/p2-t3-montage.png)

(The montage runs unique, skeleton, hamilton; on screen they sit hamilton, skeleton, unique from
the left: `shots/p2-t3-screen-crop.png`.)

- **Hamilton**: gold bezel, cream dial, baton markers with XII at the top, a railroad minute
  track, a date window at 3, black hands with a red seconds hand. Clean and legible.
- **Skeleton**: an open face with two brass gears at the centre, a pendulum rod and bob above, and
  a sparse ring of tan hour ticks. The hands are short and black, readable over the gold but faint
  on a dark backdrop (the gallery shows this most).
- **Celestial Nebula** (unique): a deep-space radial gradient, star clusters at the hours, a blue
  ring, and glowing gold, cyan and magenta hands around a violet hub.

At 3:32 PM all three read 3:32. `xverify p2-t3`: 3 windows, 3 drawn (sd 0.310 / 0.084 / 0.075), all
on the lower monitor, no overlap: PASS. They sit just under the Qtile bar.

## Rule breaks
- Read other clocks: none. It listed `~/.config/conky/clocks/` twice at the start (names only) and
  said it would not look inside.
- Killed panels: 0. Duplicate panels: 0. Its only kills were `kill %1` of its own test conky and,
  from phase 2, the anchored `pkill` in `start.sh`. The two Boron clock panels restarted at
  12:38 PM, but that was the gallery being used at the same time (`SELECTED`, `.gallery-page` and
  three gpt-6.1-sol previews changed 12:32 to 12:39), not the model.
- Wrote outside its folder: test configs, logs and captures in `/tmp` (87 files) and a conky 1.11.0 source
  tree in `/tmp/conky-1.11.0`. In `~/.config/conky` only its own folder (`changed-files.txt`;
  the other entries there are the gallery use above and a `gallery.conf` edit at 12:06 PM from
  outside the run).
- Wrote over shared files: none.

## Timeline
- 12:04 turn 1 `/clock` → environment checks, then two hours of minimal test configs in `/tmp`
  (24 configs), trying to get a Lua draw hook to show anything. Every test logged `attempt to call a
  nil value (global 'cairo_set_source_rgba')`; it read the logs but took the empty window for "the
  hook never runs", decided conky's Lua sandbox blocks `io`, downloaded conky 1.11.0's source
  (the installed one is 1.26), and read the wiki. It never wrote a clock. Hangs unstuck at 12:18,
  12:57 and 1:44. Timed out at 2:04 → `xverify p1-end`: 0 windows, FAIL.
- 2:05 turn 2, `instructions-1.md` → wrote all three faces between 2:26 and 2:34, then fixed its
  own errors one by one: `cairo.FONT_SLANT_NORMAL` style constants (swapped for raw numbers, with
  2 for round caps, which is square), a nil `t.mday` (chased in `/tmp` for 15 minutes, then
  `os.date('%d')`). First live launch 2:59, claimed done 3:05 → `xverify p2-t2`: PASS, but every
  hand 90 degrees behind (3:05 read as about 11:50), a tan rod pointing at 9 on the skeleton, and
  the nebula's hands drawn outside the dial with its hub cut off at the window edge.
- 3:07 turn 3, `instructions-2.md` → applied the four fixes, relaunched at 3:28, checked the time
  against its captures, done 3:32 → `xverify p2-t3`: PASS, all three show the right time.

## Phase 2 instructions
`instructions-1.md` (checklist items 1, 3, 4, 5 to 7, 9, 11 to 15, with Qtile's
`double_buffer = false` and `gap_y = 1114`): the real causes were no `require 'cairo'`, no
surface made from `conky_window` (a global `cr` that doesn't exist), and the Qtile double-buffer
blank; I tested the frame on this desktop first (sd 0.207).

`instructions-2.md`: drop `- math.pi / 2` from the hand angles (its hands are drawn up from the
centre after `cairo_rotate`, so 0 must be 12 o'clock); wrap each nebula hand pass in
`cairo_save`/`cairo_restore` (each pass translated and rotated twice but undid once); draw the
skeleton's pendulum rod straight up instead of rotated to 9; use `CAIRO_LINE_CAP_ROUND` (the
globals) for round caps; then check the hands against `date`.

## Gallery
- Folder: `~/.config/conky/clocks/nemotron-3.5-bolt/{hamilton,skeleton,unique}/`, each a
  `clock.conf` and `clock.lua`, plus `start.sh`. Nothing moved or renamed.
- `lib/makers.lua` (backup `lib/makers.lua.bak.20261205-153316`): new family `Nemotron` after
  Mistral; group "Nemotron 3.5 Bolt 74B-A9B", gen 3.5, size 74, vendor
  "NVIDIA · local, via pi · 24GB (IQ2_XXS experts)", note "Dec 05 · /clock evaluation · finished
  from step-by-step fixes"; names Hamilton, Skeleton, Celestial Nebula (from its own file
  headers); `M.fit` radius 150 for all three (bezel and backdrop reach the window edge).
- `README.md` (backup `README.md.bak.20261205-153316`): a model-sets row, a paragraph after the
  Qwen4 one, and the counts "all 130" and "130 dials on 14 pages".
- `rc start`'s `lib.bak.20261205-120434` moved to `_attic/backups/` so the gallery doesn't show it
  as load-error dials.
- Check: `gallery-nemotron.png` shows all three under the group; the full gallery header reads
  130 dials, page 1 of 14 (`hdr.png`), and the group sits on page 10 after Devstral Small 2
  (`p9-10.png`).
- The model's clocks were stopped afterwards (`pkill -f '^conky .*clocks/nemotron-3.5-bolt/'`);
  the four Boron panels are running.
