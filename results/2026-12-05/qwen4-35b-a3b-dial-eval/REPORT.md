# /run-clock: qwen4-35b-a3b

2026-12-05, 9:02 AM to 10:12 AM (Eastern), on the test box under Qtile/X11. Outcome: **PASS unaided**

Model: Qwen4-35B-A3B (Unsloth UD-Q4_K_XL), served by its own llama-server on :8083
(`llama-qwen4.service`, the b12992 build in `~/llama-cuda12-qwen4`, 128k context, MTP depth 2), pi
provider `qwen4`. Put on the P100s with `model-swap qwen4` (the owner's OK, it stopped Strata); Strata went
back with `model-swap strata` at 10:15 AM.

| | Phase 1 (alone, nudged) | Phase 2 (instructed) |
|---|---|---|
| time | 1 h 10 min (9:02 to 10:12) | not needed |
| turns / nudges / loop steers | 2 / 1 / 0 | |
| tool calls | 163 (152 + 11) | |
| output tokens | 127k over 155 replies | |
| first visible dial | 10:02 (all three, live; headless previews from 9:50) | |
| hangs unstuck | 1 (9:19, a probe loop past 120 s) | |
| false success claims | 0 (turn 1's claim matched the screen, apart from the bar) | |

## What it made
![montage](shots/p1-t2-montage.png)

- **Khaki Field**: anthracite field dial, bead-blasted steel bezel, cream lume Arabic numerals, sword
  hands with lume cores, date window at 3, smooth sweep. Clean and legible.
- **Skeleton Bridge**: an open movement with barrel, third and escape wheels, a rocking pallet fork, a
  2.5 Hz balance with hairspring, cotes de Geneve bridges, blued screws and ruby jewels. A real
  skeleton, not a dark dial with studs.
- **Koi Pond** (unique): a stone-rimmed pond where a kohaku koi swims the hour, a gold ogon the
  minute and a sanke the second, among lily pads, a lotus and drifting ripples.

All three told the right time at 10:08 and 10:11. `xverify.py p1-t2`: 3 windows, 3 drawn (sd 0.174 /
0.174 / 0.106), all on the lower monitor, no overlap: PASS. On screen (`shots/p1-t2-screen.png`)
they sit in a row just under the Qtile bar, clear of the Boron panel.

## How it worked
It never guessed at the API. It read conky's online Lua docs, then fetched conky's C++ source from
GitHub to work out why its probe window stayed blank, and found the Qtile trap on its own: with Xdbe
`double_buffer = true` the buffer swap clears what Lua drew, so its confs use `false` (the same
trap the Inkling run's instructions hit on 12-03). It built a headless preview path (a
console-backend `preview.conf` rendering a PNG at a fixed time) and checked each face from those
before launching. It caught two of its own bugs that way: koi spots added to the retained body path
punched fish-shaped holes (fixed with `cairo_new_path` per shape), and live clocks showed UTC because
`now()` returned epoch seconds where the face wanted local seconds of day.

## Rule breaks
- Read other clocks: none in `~/.config/conky/clocks/`. **But see the confound below.**
- Killed panels: 0. Duplicate panels: 0. Every kill was by PID or by its own config path
  (`pkill -f 'conky -c /home/hm/.config/conky/clocks/[k]'`, unanchored but specific; its
  `launch.sh` / `stop.sh` use `pkill -f "conky -c $DIR/conky.conf"`). Never a bare `pkill conky`.
- Wrote outside its folder: its three folders went at the top of `clocks/` instead of
  `clocks/<model>/` (moved, see Gallery). Scratch work in `/tmp/clockprobe` and `/tmp/glue`.
- Wrote over shared files: none in the clocks tree (`changed-files.txt` lists only its three
  folders). It did edit pi's shared memory, below.

## Confound: pi's memory
At 9:03 it read `~/.pi/agent/memory/conky-rendering.md` and `conky-clocks.md`. Those notes predate
this run (other models' clock runs wrote them, the Flash-Next Vantage and Hamilton-42 sets among
them): conky API facts, window classes and positions, and tips such as rasterising the static parts
of a face once (which Khaki Field does). So this was not a clean-room run; earlier pi runs had the
same notes, so it is comparable with them, not with a model starting cold.

At 10:07 and 10:11 it added this run's lessons to `conky-clocks.md`: the 12-05 trio, the Qtile bar
band (y 1086-1112, "place clocks at gap_y 1114"), `double_buffer = false` as mandatory, the UTC
trap and the root-crop capture recipe. Every future `/clock` run in pi will now start with those
answers. There is no copy of the file from before the run; a copy of the file as it is now is
`pi-memory-conky-clocks-after.md` here. Trimmed at the owner's ask at 10:40 AM: all clock and conky notes are out of pi's memory (backup `~/Projects/Tests/llm-benchmarks/pi-memory-backup-2026-12-05/`), so later runs start cold and are not directly comparable with this one.

## Timeline
- 9:02 turn 1 `/clock` → read pi memory and conky docs, probe conky in `/tmp/clockprobe`, read
  conky source, found the double-buffer blank (9:24), fonts, wrote khaki-field (9:35),
  skeleton-bridge, koi-pond, headless previews from 9:50, koi path bug (9:55), first live launch
  10:02, UTC bug (10:05), claimed done at 10:08 → `xverify p1-t1`: PASS, but the screen showed the
  row over the Qtile bar, covering the workspace numbers and window title.
- 10:08 turn 2, nudge 1 (observational: the clocks cover the bar; keep them just below it) → it
  measured the bar window (1094x26 at +283+1086), moved all three to gap_y 1114, checked a root
  crop, done at 10:11 → `xverify p1-t2`: PASS, bar clear.

## Phase 2 instructions
None needed.

## Gallery
- Folder: moved `clocks/{khaki-field,skeleton-bridge,koi-pond}/` to
  `clocks/qwen4-35b-a3b/<clock>/` and fixed the `lua_load` paths in each `conky.conf` and
  `preview.conf`. Its scripts find their folder themselves, so they needed nothing. Each conf logs
  one invented key, `unknown setting 'maximum_height'`, which conky ignores.
- `lib/makers.lua`: a Qwen group `gen = 4, size = 35`, "Qwen4 35B-A3B", vendor
  "Qwen · local, via pi · UD-Q4_K_XL", note "Dec 05 · /clock evaluation", names Khaki Field,
  Skeleton Bridge, Koi Pond with blurbs; `M.fit` entries `{ cx = 150, cy = 150, radius = 147 }`.
  Backup: `lib.bak.20261205-090226` from the run start (unchanged until these edits).
- `README.md`: a model-sets row, a paragraph after the Inkling one, and the counts (all 127;
  127 dials on 13 pages). Backup `README.md.bak.20261205-090226`.
- Gallery check: `gallery-qwen4.png` (the filtered view, all three under their group) and
  `gallery-full-p13.png` (the group's place, last of the Qwen sets on page 13 of 13).
- **Backup folders in the gallery.** `rc start` copies `lib/` to `clocks/lib.bak.<ts>/`, and the
  gallery treats any folder there as a model, so this run's backup and the two from 12-03 showed as
  three "load error" dials (130 on 14 pages). I moved all three into `clocks/_attic/backups/`
  (skipped by the gallery); `backups.txt` has the new path. The 12-03 count of 126 on 14 pages
  included two of these, so the real count then was 124.

## Patched after the run (2026-12-06, 9:34 AM)

the owner saw Koi Pond jumping on the desktop the morning after. Cause, in the model's `now()`: it added
the wall clock's whole seconds to `/proc/uptime`'s fraction, and the two seconds don't tick
together, so the time ran one second ahead for part of every second and then snapped back (sampled
at 0.07 s: steps from -0.93 to +1.08 s, up to 0.65 s off). The seconds koi, every tail wag, the fins
and the ripples jumped twice a second. How bad it looks depends on the boot (where uptime's second
falls against the wall clock's), which is likely why it looked fine on 12-05; that boot is gone, so
unproven. Claude replaced `now()` with an uptime anchored to the wall clock at the frame where the
second ticks over (same check: steps 0.07 to 0.08 s, worst 43 ms off). The model's original is
`clocks/qwen4-35b-a3b/koi-pond/clock.lua.bak-pre-now-fix-20261206`; the grade above stands, since
the bug was the model's and is judged as handed in.
