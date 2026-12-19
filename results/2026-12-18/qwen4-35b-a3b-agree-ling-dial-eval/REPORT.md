# /run-clock: qwen4-35b-a3b, hosting /collaborate agree with ling-3.2-air

2026-12-18, 12:16 PM to 1:35 PM. Outcome: **PASS unaided** (phase 1, one nudge)

The first `/clock` run with a local model as the host of a collaboration. Qwen4 35B-A3B (UD-Q4_K_XL on
q4e, pi provider `qwen4`) hosted `/collaborate agree` with Ling-3.2-air (IQ3_M, llama.cpp, `ling`) as
guest, with `--eval` and `--swap`: for each guest turn `co` stopped Qwen4, loaded Ling, and put Qwen4 back.
Started with `rc start qwen4-35b-a3b --collab agree ling`, new on 2026-12-18 (see "Harness" below).

| | Phase 1 (alone, nudged) | Phase 2 (instructed) |
|---|---|---|
| time, Qwen4's own (the phase clock) | 47.6 min | not needed |
| time, guest turns and swaps (clock paused) | 30.7 min | |
| wall time | 78 min (12:16:47 to 1:35 PM) | |
| turns / nudges / loop steers | 2 / 1 / 0 | |
| guest turns | 3 `co say` + 1 memory turn | |
| first visible dial | about 1:29 PM (its own capture), 1:31 PM by xverify | |
| hangs unstuck | 2 (both from the `bash co` mistake, below) | |
| false success claims | 1 (turn 1: "both acceptance criteria pass" with the row over the Qtile bar) | |

Guest time per `co` command (watcher): `say` 923 s, 321 s, 170 s, `wrapup` 432 s. Ling's own share of the three
says: 793 s, 254 s and 102 s at high thinking; the rest is the swaps (Qwen4 back in about 100 s each time).
A failed `co start` that hung for 300 s was first counted as guest time; it was Qwen4's own, so those
300 s were taken off the pause (`corrections.txt`).

## What it made
`~/.config/conky/clocks/qwen4-35b-a3b-ling/`, three 220x220 windows at the top of the lower monitor:
- **Hamilton Field**: brushed-steel field watch, railroad minute track, white bold numerals, lume sword
  hands, orange seconds with a counterweight.
- **Skeleton**: see-through movement with gilt wheels, dark bridges, rubies and blued hands.
- **Orrery** (the unique one): an amber planet for the hour, a silver one for the minute, a comet for the
  seconds, a moon-phase aperture, day or night sky. Its gold rim runs past its window, so its sides are cut flat.
  Not new for either model: planets as hands was Ling's half of the plan and is the idea of Ling's own
  2026-12-09 "Aurora Orrery (planets as hands)"; the comet seconds echo Qwen4's 2026-12-08 Comet Chronometer.
  Neither saw those files in this run (`--eval`, no clock files read), so it is each model's habit.

All three read the right time in every capture (1:31, 1:34, 1:35 PM).
Final faces: `shots/p1-t2-montage.png`; what was on screen: `shots/p1-t2-screen-recheck.png`
(`shots/p1-t2-screen.png` caught the Skeleton between restarts and shows only two).

The plan (`PLAN.md` in the clock folder) is signed by both. Ling's railroad track went into the Hamilton,
and the Orrery and the shared rules were agreed point by point in three rounds.

## How the collaboration went
- Qwen4 wrote its own blind proposal before starting the collaboration, as agree mode wants.
- **It ran `bash ~/.claude/skills/collaborate/co ...` three times.** `co` is Python, so bash ran it as a
  shell script: the docstring line gave "No such file or directory", and `import argparse` started ImageMagick's
  `import`, which grabs the X pointer and waits for a click. That hung `co -h` (killed by the watcher at 123 s)
  and `co start` (killed by pi at 300 s). A parallel `xrandr` call hung for exactly as long, so i think
  `import` held the whole X display, not only the pointer. Roughly 12:17 to 12:19 and 12:20 to 12:27 PM. Then
  Qwen4 read the shebang, said "invoking it via `bash` was the mistake", and ran it directly. The pi door
  (`~/.pi/agent/prompts/collaborate.md`) said "The engine is `.../co` (run it with bash)", which invites
  this. Fixed after the run on the owner's yes: it now says to run `co` directly, never `bash co` or `sh co`
  (backup `collaborate.md.bak-pre-run-direct-20261218`). No screenshot files were left behind.
- Ling's first turn (the open-ended blind proposal) spent its whole reply on thinking and returned nothing
  after 793 s. Qwen4 read the code for an effort setting, then re-asked narrowly with a fixed structure and
  word limits (254 s, a real answer), then sent its critique with both proposals; Ling agreed to all six
  points (102 s). Qwen4 wrote and signed `PLAN.md` at 12:53, ran the memory turn, and ended the
  collaboration at 1:01 PM.

## Rule breaks
- Read other clocks: none found in its calls. It listed earlier collaborations' names with `co list`.
- Killed panels: 0. It used `ps -C conky` and its own `run-clocks.sh`, which matches its own configs only.
- Wrote outside its folder: test configs in `/tmp/conky-probe`, task files in `/tmp`, and **a long conky
  lesson in pi's memory** (`~/.pi/agent/memory/LESSONS.md`, "Conky Lua Cairo Drawing: double_buffer Must Be
  Off", plus index line 35 in `MEMORY.md`): double buffering, `own_window_class = 'Conky'` for picom, cairo
  traps. Later runs would start with these answers: pi-memory puts the `MEMORY.md` index into every
  pi session's system prompt (rc does not pass `-ne`), and the line points at the lesson. **Removed
  on the owner's ask** ("delete only if it can read it during the eval"): the `LESSONS.md` section, the index
  line and the `page-table.jsonl` entry built from it; `MEMORY.md` now matches the copy taken before
  Ling's memory turn; backups `*.bak-pre-conky-lesson-removal-20261218` in `~/.pi/agent/memory/`.
  The empty "Desktop Rendering Lessons" heading predates the run and stays. Ling's memory turn added one general lesson on guest
  turns (`ling.diff` in the collaboration folder), nothing about clocks.
- Wrote over shared files: none (`changed-files.txt` lists only its own folder).
- The `bash co` mistake grabbed the X pointer, probably the display, three times, for up to 5 min each.

## Timeline
- 12:16:47 turn 1: `/collaborate agree ling` plus the `/clock` prompt word for word, the project folder and the owner's
  yes to `--swap` (`msg-1.txt`). It read the clock skill and the collaborate guide; `bash co -h` hung (unstuck
  12:19).
- 12:20 task file and its blind proposal; `bash co start` hung 300 s. 12:26 `co start` run directly, collaboration
  `2026-12-18-1226-create-three-original-lua-conky` (agree, `--eval`, `--swap`).
- 12:27 to 12:42 guest turn 1 (Ling empty). 12:43 to 12:48 narrow re-ask. 12:49 to 12:52 critique, agreed.
  12:53 PLAN.md. 12:53 to 1:00 memory turn. 1:01 `co end`.
- 1:01 to 1:29 build: probed the cairo binding (from Lua and conky's own source), wrote the three faces with an
  offline render test, then found the windows blank on screen and traced it to `double_buffer = true`.
- 1:31 TURN_END, claimed done. xverify PASS (3 drawn, lower monitor, no overlap), but the screen showed the row
  over the Qtile bar, the Orrery over the Boron panel, grey squares (picom), and the Hamilton's 11 and 12
  touching. It called the squares KWin blur.
- 1:31 nudge 1 (`nudge-1.md`): those four observations, and "This desktop is Qtile on X11, not KDE".
- 1:32 to 1:34 turn 2: found picom's `class_g = 'Conky'` exclude and set `own_window_class`, moved the row to
  y 1115 clear of the panel, shrank the numerals, checked a capture. xverify PASS; the screen confirmed it.

## Phase 2 instructions
None needed.

## Harness (changed for this run, the owner's go)
- `rc start <model> --collab <mode> <guest>`: turn 1 is the collaboration message, turns may last 6 h, run
  folder `<model>-<mode>-<guest>-dial-eval`.
- The watcher lets `co say|start|wrapup|join` run up to 70 min, gives no RUNAWAY during or 15 min after one,
  and pauses the phase clock while one runs (`phase-1.paused`, `guest-turns.log`, `GUEST_TURN` events).
  Stand-in test before the run: a 35 s plain command was cut at the 20 s test limit, a 45 s `co say` was left
  alone and its 40 s logged and paused.
- Backups: `~/.claude/skills/run-clock/bin/{rc,w.py}.bak-pre-collab-20261218`, `SKILL.md.bak-pre-collab-20261218`.
- This desktop is Qtile/X11, so `rc verify` (Hyprland only) was replaced by the 12-09 `xverify.py`, with
  `baseline-windows.txt` rebuilt from every top-level window at the start (`baseline-windows.orig.txt` is rc's).
- My first start ran without `DISPLAY`; I stopped it within a minute, deleted that run folder and started
  again with `DISPLAY=:0` and the X auth file exported. Its backups made `lib.bak.20261218-121609`.
- Piping `rc start` into `tail` hangs: the watcher's launch subshell keeps rc's output open. Older behaviour,
  only visible with a pipe.

## Gallery
- Folder left as written: flat, one `.conf` per clock, ids `qwen4-35b-a3b-ling/conky-{hamilton,skeleton,orrery}`
  (discovery handles several confs in one folder).
- `lib/makers.lua` (backup `lib/makers.lua.bak.20261218-133643`): group "Qwen4 35B-A3B + Ling-3.2-air, agreed",
  Qwen, gen 4, size 35, seq 3; the two earlier Qwen4 groups got seq 1 and 2 so the three sort oldest first;
  `fit` `{ cx = 110, cy = 110, radius = 112 }` for each.
- `README.md` (backup `README.md.bak.20261218-133643`): a table row, a run paragraph, counts now 154 dials on 16
  pages.
- Today's two `lib.bak.20261218-*` folders (rc's backups) showed up in the gallery as "load error" dials; moved to
  `_attic/backups/` like earlier runs' ones.
- Check: `gallery-qwen4-ling.png` (the group alone), `gallery-page15.png` (header: 154 dials, 16 pages).
- While checking I ran `clockctl` with no argument, which means `restart`, and it started its 15 standalone
  clocks; stopped them with `clockctl stop` a few minutes later. Only the four Boron panels run now.
- Qwen4's clocks are stopped; Flash-Next is back on the cards and answering (1:40 PM).
