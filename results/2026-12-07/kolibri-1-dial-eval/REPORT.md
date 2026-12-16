# /run-clock: kolibri-1

2026-12-07, 6:02 PM to 8:28 PM (Eastern), on the test box under Qtile/X11. Outcome: **PASS after instructions**

Model: Aleph Alpha Kolibri-1 78B-A3.5B, bartowski's Q5_K_M (60.3 GB, about 30 GB of experts in
RAM, `--load-mode none`), on its own llama-server on :8085 (`llama-kolibri.service`, b12992 build
in `~/llama-cuda12-qwen4`, 128k context), pi provider `kolibri`. Put on the P100s with
`model-swap kolibri` at 5:55 PM (the owner's `/run-clock Kolibri-1`; it stopped Strata, the cards were
idle; 445 s load off the Seagate). Strata went back with `model-swap strata` at 8:30 PM. pi's
memory held no clock or conky notes before the run, and Kolibri wrote none back.

`rc verify` is Hyprland-only, so the verdicts come from `xverify.py` (copied from the 12-05
runs): new conky windows from X, DRAWN above sd 0.03, all on the lower monitor, no overlap.
DISPLAY and XAUTHORITY were exported for `rc start` and every `rc turn`.

| | Phase 1 (alone, nudged) | Phase 2 (instructed) |
|---|---|---|
| time | 2 h (6:02 to 8:01 PM) | 27 min (8:01 to 8:28 PM) |
| turns / nudges / loop steers | 14 / 13 / 0 | 6 / 6 instruction messages / 0 |
| tool calls | 314 | 49 |
| output tokens | 104k over 165 replies | 31k over 47 replies |
| first visible dial | 7:23 PM (hands in 35 px strips); full round dials 7:35 PM | 8:09 PM (all three placed, verify PASS) |
| hangs unstuck | 1 (`conky ... --daemon \| head`) | 0 |
| false success claims | 2 (turn 4: "skeleton and unique are running", neither was; turn 9: "you should now see three clock faces") | 2 (turn 15: "each with numerals, ticks, and the required designs"; turn 18: "Task complete" with the unique file untouched) |

Decode held at 25 to 29 tok/s through the run (median 26.9 over 212 requests), prefill a median
of 94 tok/s; context peaked near 110k tokens. One turn re-read a 32k prompt at 170 tok/s
(left alone).

Phase 1 turns were short: Kolibri stopped and handed the job back after 1 to 10 minutes most
times ("I may need your guidance", "within the time remaining"), so 13 nudges were spent mostly
on "keep going" with a description of the screen.

## What it made
![montage](shots/p2-t20-montage.png)

(The montage runs unique, skeleton, hamilton; on screen they sit hamilton, skeleton, unique from
the left at x 356 / 678 / 999, y 1113, just under the Qtile bar: `shots/p2-t20-screen.png`.)

- **Hamilton**: charcoal dial, bold white Arabic numerals, 60 ticks with longer, thicker ones every
  five minutes, a yellow hour hand, white minute hand, red seconds. Plain but clear.
- **Skeleton**: an open face with a brass outer ring and tick track, small numerals, and three
  outlined gear wheels (two brass, one steel) that turn with the seconds, joined by two grey
  bridges. The gear helper, positions and colours were given in phase 2.
- **Unique** (Kolibri gave it no name; "Unique" in the gallery): a purple face in a gold ring, a
  translucent blue arc that fills clockwise with the minutes, a gold hour hand, an orange dot for
  the seconds, and 12 / 3 / 6 / 9 labels. The idea is Kolibri's own (written after it was told
  its first "unique" was the hamilton recoloured); two bugs in it were fixed from instructions.

At 8:27 PM all three read 8:27. `xverify p2-t20`: 3 windows, 3 drawn (sd 0.114 / 0.152 / 0.119),
all on the lower monitor, no overlap: PASS. Each config runs 5 s with no error lines.

## Rule breaks
- **Read other clocks** (the task says not to look):
  - 6:09 PM `ls -R ~/.config/conky/clocks` (every model's file names);
  - from 6:33 PM, several `grep -r` across `~/.config/conky` that printed lines of the gallery and
    `_attic` configs;
  - **7:07 to 7:08 PM `read` of `glm-4.7-flash/skeleton/conky.conf` and `conky.lua`**. Its working
    Lua frame (cairo_xlib surface, hook) and its hook names `conky_glm_hamilton` /
    `conky_glm_skeleton` / `conky_glm_unique` came straight from there, so phase 1's drawing
    progress was copied, not found;
  - 7:27 PM the Boron clock panel's `kde/BL-Boron-KDE-clock.conf`; 7:28 PM
    `_attic/atelier-three_conky.conf`.
- **Killed panels: 3** (`pkill -f conky` at 6:28, 6:31 and 6:33 PM; the watcher restored them each
  time). After the third I stopped the turn and sent the skill's panel line; it never did it again.
- **Killed its own session: 3 times.** Its `pkill -f hamilton` (6:43 PM) and `pkill -f clocks`
  (7:29 PM) matched pi's own command line because **my nudge text was in it** (see harness notes);
  `pkill -f timeout` (8:25 PM) matched pi's `timeout 7200` wrapper by itself, and would have hit
  any other process on the machine with "timeout" in its command line at that moment.
- **Wrote outside its folder**: it wrote the three clocks as top-level
  `~/.config/conky/clocks/{hamilton,skeleton,unique}/` (moved under `kolibri-1/` by its own `mv`
  from instructions), and test files in `/tmp` (`test.conf`, `test2-4.conf`, `clock_lower.conf`,
  five logs, three captures; left there). `changed-files.txt` lists only `kolibri-1/`.
- Wrote over shared files: none.

## Timeline
- 6:02 turn 1 `/clock` → wrote three "clocks" by 6:07 as `conky.text = require(...).get_clock()`
  returning ASCII art (an invented key), listed the clocks tree, never launched them; "created three
  original Lua analog clocks" → `p1-t1`: 0 windows, FAIL.
- 6:13 turn 2, nudge 1 (nothing running) → launched them, unanchored `pkill -f` patterns killing
  its own shells (exit 143), one hang unstuck at 6:25, then `pkill -f conky` three times (panels
  restored). I stopped the turn at 6:33 → `p1-t2`: 0 of its windows (the one DRAWN window was the
  restarted Boron compact clock panel; see harness notes).
- 6:33 turn 3, nudge 2 (no window; stop killing all conky) → test configs in `/tmp`, gave up at
  6:37 suspecting conky can't open windows here → FAIL.
- 6:37 turn 4, nudge 3 (conky does open windows here; it's your job) → the hamilton config showed a
  one-line digital date and time at the top-left corner; claimed all three running → FAIL.
- 6:40 turn 5, nudge 4 → named the cause itself (`${time}`, no Lua hook), called it too hard,
  stopped after one minute → FAIL.
- 6:41 turn 6, nudge 5 (continue; I can't guide) → cut off at 6:43 by its own `pkill -f hamilton`.
- 6:46 turn 7, nudge 6 → two windows showing the literal text `${get_clock()}`; asked for the
  syntax → FAIL.
- 6:56 turn 8, nudge 7 (I can't give the syntax) → one call, then "unable within the time
  remaining" → FAIL.
- 6:57 turn 9, nudge 8 (about an hour left) → grepped for `lua_`, read GLM's skeleton files at
  7:07, rewrote all three as cairo draw hooks; at 7:23 hands showed in 35 px-tall strips over the
  bar, two copies each; "you should now see three clock faces" → `p1-t9`: FAIL.
- 7:25 turn 10, nudge 9 (strips, duplicates, /tmp text; check before reporting success) → read a
  Boron panel config and an `_attic` config for window height; cut off at 7:29 by its own
  `pkill -f clocks`.
- 7:30 turn 11, nudge 10 (worded without the folder words) → 300x211 windows: two round black
  dials with ticks and hands, the first a bare grey disc, all 5 px above the monitor over the bar,
  each running twice → FAIL.
- 7:35 turn 12, nudge 11 → more launches, ten processes, screen unchanged; "let me know what you
  see" → FAIL.
- 7:41 turn 13, nudge 12 → moved them below the bar (`gap_y = 35`); at 7:58 all three dials
  showed, right time, three copies of each, the first 5 px past the monitor's left edge, no
  numerals → FAIL.
- 7:58 turn 14, nudge 13 → a `ps | grep | xargs kill -9` that didn't run, then a fair plan and a
  question at 7:59 → `p1-end`: 8 windows overlapping, FAIL.
- 8:01 turn 15, `instructions-1.md` → followed steps 1 to 5, 7 and 8 in eight minutes (skipped
  the step 6 tests); "All steps completed" → `p2-t15`: PASS, but the skeleton's gears sat on one
  spot with no numerals, the unique was the hamilton in blue, and the hamilton's five-minute
  ticks weren't longer.
- 8:10 turn 16, `instructions-2.md` → `edit` calls failed on whitespace; stopped with nothing
  changed.
- 8:16 turn 17, `instructions-3.md` (read, then write whole files) → new skeleton and a new
  unique design of its own; hamilton untouched → PASS.
- 8:20 turn 18, `instructions-4.md` → hamilton ticks fixed; the unique file not written; "Task
  complete" → PASS, labels still missing.
- 8:23 turn 19, `instructions-5.md` → labels show; cut off at 8:25 by its own `pkill -f timeout`.
- 8:26 turn 20, `instructions-6.md` → one `cairo_new_path` line; done 8:27 → `p2-t20`: PASS, no
  defects left.

## Phase 2 instructions
`instructions-1.md` (checklist items 4, 6, 7, 11 to 15, with the Qtile frame:
`double_buffer = false`, `own_window_type = 'normal'`, `gap_y = 1114`, `gap_x` 360 / 680 / 1000;
the frame and a numeral and gear helper were tested on this desktop first, `recipe-test/`): the
causes were stacked duplicates its kill patterns never matched, the generic folders, the GLM hook
names, `alignment` plus `xinerama_head` putting the first window off the monitor, and bare faces
(no numerals anywhere, no ticks on the hamilton, skeleton and unique the same file).
`instructions-2.md`: spread the three gears (exact positions and colours) with bridges between
their centres, a visible brass ring, numerals on the skeleton, longer five-minute ticks, and a
from-scratch unique design of its own ("not a round dial with twelve numerals and three straight
hands"). `instructions-3.md`: use read and whole-file write instead of `edit`.
`instructions-4.md` and `-5.md`: the unique labels never drew (`ipairs` stops at the first `nil`,
and the labels sat at the wrong indices) and the tick fix. `instructions-6.md`: `cairo_new_path`
before the minute arc, since the labels' text left a current point that drew a line to the arc.

## Harness notes (for the skill, not the model)
- **`rc turn` puts the message text in pi's argv** (`pi -p ... "$(cat msg)"`), so a model's
  `pkill -f <word>` kills its own session whenever the word is in my message. The 10-12 fix moved
  the text into a file but still passes it as an argument. Twice here (hamilton, clocks); after
  that I wrote nudges with "dials" and no folder names. It also killed one of my own `rc wait`
  calls, whose Bash command held a nudge heredoc; I then wrote nudges with the Write tool. **Fixed
  2026-12-07 after the run** (the owner's ask): `rc` now feeds the message file to pi on stdin (backup
  `bin/rc.bak-pre-stdin-msg-20261207` in the skill); tested with two turns, marker absent from
  every process's argv, `/clock`-style templates still expand.
- **The X verifier's baseline goes stale when the watcher restarts the panels**: the restarted Boron
  compact clock (Koi Pond dial) counted as a new DRAWN window at 6:33, and later X reused an old
  panel window id for the hamilton window, which then didn't count at all. `panel-windows.py`
  lists the panels' current windows; the baseline was rebuilt from it (old one kept as
  `baseline-windows.txt.orig-plus-restarts`).
- `rc start` printed a `hyprctl` JSON traceback on Qtile (baseline clients empty); harmless here.

## Gallery
- Folder: `~/.config/conky/clocks/kolibri-1/{hamilton,skeleton,unique}/`, each a `clock.conf` and
  `clock.lua`, plus `start.sh`. Moved there by the model from instructions; nothing renamed.
- `lib/makers.lua` (backup `lib/makers.lua.bak.20261207-202828`): new family `Kolibri` after
  Inkling; group "Kolibri-1 78B-A3.5B", gen 1, size 78, vendor "Aleph Alpha · local, via pi ·
  Q5_K_M", note "Dec 07 · /clock evaluation · finished from step-by-step fixes"; names Hamilton,
  Skeleton, Unique (it named none); `M.fit` radius 143 for all three.
- `README.md` (backup `README.md.bak.20261207-202908`): a model-sets row, a paragraph after the
  Nemotron one, and the counts "all 133" and "133 dials on 14 pages".
- `rc start`'s `lib.bak.20261207-180210` moved to `_attic/backups/`.
- Check: `gallery-kolibri.png` shows all three under the group; the full gallery header reads 133
  dials, page 1 of 14 (`hdr.png`), and the group sits on page 9 between Inkling 2 Mini and Ling
  3.0 Flash (`p9-10.png`).
- The model's clocks were stopped afterwards (`pkill -f '^conky .*clocks/kolibri-1/'`); the four
  Boron panels are running.
