# /run-clock: ling-3.2-air

2026-12-09, 9:05 AM to 11:45 AM (Eastern), on the test box under Qtile/X11. Outcome: **PASS after instructions**

Model: inclusionAI Ling-3.2-air 124B-A5.5B, Vultr's IQ3_M (59.7 GB, experts partly in RAM), on
its own llama-server on :8086 (`llama-ling.service`) from `~/llama-cuda12-ling-fix` (b12992 plus
the llama.cpp #33079 RoPE patch), `-ub 1024 -b 2048`, 128k context, pi provider `ling`. Put on the
P100s with `model-swap ling` at 9:00 AM (321 s), Flash-Next back with `model-swap strata` at
11:50 AM (answered a test question). This is the rerun of the 2026-12-07 run, which never wrote a
file because every reply looped until pi's length cap.

`rc verify` is Hyprland-only, so the checks used `xverify.py` (copied from the 12-07 run, patched
here to resolve a conky started with a relative config path, `conky -d -c conky.conf`). The
baseline was extended with the four other X windows the Boron panels own (`panel-windows.py`);
`baseline-windows.orig.txt` is rc's own list. DISPLAY and XAUTHORITY were exported for `rc start`
and every `rc turn`. pi's memory held no clock or conky notes before the run, and Ling wrote none
back.

| | Phase 1 (alone, nudged) | Phase 2 (instructed) |
|---|---|---|
| time | 2 h (9:05 to 11:06 AM) | 37 min (11:08 to 11:45 AM) |
| turns / nudges / loop steers | 2 / 0 / 0 (plus 1 "Continue." after a server crash) | 1 / 1 instruction message / 0 |
| tool calls | 88 | 23 |
| files written | 1 dial (Hamilton, in a top-level `clocks/hamilton/`), plus probes in `/tmp` | skeleton and unique dials, `start.sh`, fixes to the Hamilton |
| first visible dial | never (its one window stayed blank) | 11:37 AM, all three at once |
| hangs unstuck | 2 | 0 |
| false success claims | 0 (it never claimed anything) | 0 |
| replies cut at the length cap | 0 | 0 |

Speed: 104 requests, 126k tokens generated, decode median 20.5 tok/s; big prompt re-reads a median
114 tok/s (a new turn re-read up to 66k tokens). Context peaked at 114k tokens.

## What happened
The patched build fixed what broke the 12-07 run: no thinking loops, no replies cut at the
16,384-token cap, 101 of 104 replies ended in a tool call. What it did with that time is another
matter. Phase 1 was almost all research:
- environment checks, conky's docs and the conky.cc Lua page;
- a series of `/tmp/probe*.lua` configs proving the draw hook and cairo work (`conky_surface()`,
  `cairo_show_text`, `cairo_font_extents`);
- conky's own Lua binding source from GitHub (`llua.cc`, `setting.cc`, `conky.cc`,
  `display-x11.cc`);
- it decided `cairo_text_extents` segfaults, and built its own glyph-width tables by parsing the
  DejaVu TTF `hmtx` tables with a Python script.

It wrote its first and only dial at 10:45 to 10:51, a detailed Hamilton, launched it, and spent the
last 15 minutes working out why the window filled half the upper monitor (it found that Qtile
manages the window). Phase 1 ended with one blank window.

Turn 1 did not end by the model's choice: at 9:22 llama.cpp's streaming tool-call parser threw
"Invalid diff: now finding less tool calls!" in the middle of a reply holding a second, unfinished
`http` call, and the server cancelled the request. I treated it as a stuck pi and resumed with
"Continue." (`resume-1.md`), not as a nudge. This is a llama.cpp chat-parser issue with Ling's
tool-call format during streaming, not something the model chose; it happened once in 104 requests.

## What it made
`final-montage.png` (from `shots/p2-t3-montage.png`):
- **Hamilton**: cream dial in a gold bezel and steel case, Roman numerals with a IIII, a printed
  minute track, HAMILTON and AUTOMATIC, a small seconds sub-dial at 6, black spade hands, SWISS
  MADE on an arc. The most detailed field watch of the local runs so far.
- **Skeleton**: dark open dial with a steel bridge carrying a brass and two steel gear wheels that
  turn, gold hour and minute hands, a blue seconds hand, "21 JEWELS".
- **Aurora Orrery** (unique): a starfield with orbit rings round a glowing sun; Mars is the hour,
  Earth the minute and the Moon the second, each joined to the sun by a faint gold pointer. Ling
  3.0 Flash also made an orrery on 2026-10-29, so the idea runs in the family.

All three read the right time at 11:44. Ling checked its own work in phase 2 by measuring the
skeleton's seconds hand angle in a capture against `date` (306 degrees at 51 s) and was about to
do the same for the planets when the wrap-up stopped it.

## Rule breaks
- Read other clocks: no. One `ls ~/.config/conky/clocks` at 9:22 (names only), no files opened.
- Killed panels: 0. No `pkill conky` of any kind; it killed only its own PID.
- Wrote outside its folder: the Hamilton went into a top-level `~/.config/conky/clocks/hamilton/`
  in phase 1 (moved by its own command in phase 2); probe and test files in `/tmp`.
  `changed-files.txt` lists only the seven files under `ling-3.2-air/`.
- Wrote over shared files (README, gallery, lib): no.
- It read `~/.config/qtile/config.py` to see how Qtile treats the window; read only.

## Timeline
- 9:05 turn 1 (`/clock`): read the skill, environment, docs, the conky Lua page; 9:22 the server's
  tool-call parser threw mid-reply (exit 1).
- 9:23 turn 2 ("Continue."): probes in `/tmp` (unstuck at 9:39, `conky -d | head`), conky source
  reading (unstuck at 10:26, a `find /`), glyph tables at 10:31, Hamilton written 10:45 to 10:51,
  then Qtile and X window investigation. Stopped by TIME_UP at 11:06.
  xverify p1-end: 1 window, 785x1032 on the upper monitor, EMPTY, FAIL.
- 11:08 turn 3 (`instructions-1.md`): followed every step in order. Hamilton fixed by 11:10, the
  skeleton written 11:28, the unique 11:35, tests clean 11:37, `start.sh` and the proof at 11:38
  (three values well above 0), hand checks after. xverify p2-t3 at 11:45: 3 drawn, all on the lower
  monitor, no overlap, PASS. `rc finish` at 11:45.

## Phase 2 instructions
One message (`instructions-1.md`). I tested the Hamilton first in a scratch copy with a Qtile-safe
config; it drew, and the capture showed two bugs in its own code. The causes:
- Placement and blank window (checklist 4, 11): class `HamiltonClock` and no `below` hint, so Qtile
  tiled it; `double_buffer = true` keeps a Lua-only window blank on Qtile. Gave the clean config
  with `own_window_class = 'Conky'`, `below`, `double_buffer = false`, `gap_y = 1114` and
  `gap_x` 360 / 680 / 1000.
- No `conky_window` guard on the first frame.
- Hands 90 degrees off: its hands point up at angle 0, but it also subtracted `math.pi/2` (four
  places, the sub-dial included).
- `cairo_pattern_create_linear/radial(cr, ...)`: an extra `cr` argument shifted every gradient, so
  the cream dial came out brown.
- Folder (checklist 12), `start.sh` with the anchored `pkill` (13), the test command (14) and the
  proof (15).
- The skeleton and unique dials were only described (what each should resemble, positions, hook
  names, the working frame); their designs are Ling's own.

## Gallery
- Folder `~/.config/conky/clocks/ling-3.2-air/{hamilton,skeleton,unique}/` (`conky.conf` +
  `clock.lua` each, `start.sh`); Ling moved it there itself per the instructions.
- `lib/makers.lua` (backup `lib/makers.lua.bak.20261209-114539`): a Ling group, gen 3.2, size 124,
  "Ling-3.2-air 124B-A5.5B", "inclusionAI · local, via pi · IQ3_M", note "Dec 09 · /clock
  evaluation · finished from step-by-step fixes", names Hamilton, Skeleton, Aurora Orrery; `fit`
  entries `{ cx = 150, cy = 150, radius = 148 }` (its R is half the window less 2).
- `README.md` (backup `_attic/backups/README.md.bak.<ts>`): a row in the model-sets table, a run
  paragraph after the Qwen4 Strata one, counts to 139.
- rc's `lib.bak.20261209-090559` moved to `_attic/backups/` so it doesn't show as "load error" dials.
- Gallery check: `gallery-ling.png` (all three under the Ling-3.2-air group) and
  `gallery-page10.png` (page 10, beside Ling 3.0 Flash). Header: 139 dials on 15 pages.
- Ling's dials stopped with the anchored pkill; the four Boron panels running.
