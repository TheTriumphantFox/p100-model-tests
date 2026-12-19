# /run-clock: muse-glimmer-1.5-30b

2026-12-19, 8:42 to 10:04 AM (phase 1 only). Outcome: **PASS unaided** (phase 1, after one observation nudge)

| | Phase 1 (alone, nudged) | Phase 2 (instructed) |
|---|---|---|
| time | 81 min (8:42:29 to 10:03:38) | not needed |
| turns / nudges / loop steers | 2 / 1 / 0 | |
| first visible dial | 10:02 AM (80 min, Hamilton Field); all three 10:03 | |
| hangs unstuck | 1 (`conky -d ... \| grep`, 122 s) | |
| false success claims | 0 that something was on screen; turn 1 said "Done" with nothing running, but said so itself and asked to have them started by hand | |

Model: Muse-Glimmer 1.5 30B (dense 28B, vision), unsloth UD-Q4_K_XL, llama.cpp master e922afc with
`GGML_CUDA_DISABLE_FUSION=1` and the vision encoder on the CPU, 128k context, about 14 tok/s writing.
Served by `llama-glimmer.service` (`model-swap glimmer`, :8088), pi provider `glimmer`, pi thinking level
`high` (the template's default would be `xhigh`). 94 tool calls in all. Cold start: pi's memory had no
clock or conky notes beyond the long-standing PlasmaZones lesson.

## What it made
Final montage: `shots/p1-t2-montage.png`; on screen: `shots/p1-t2-screen.png`; in the gallery:
`shots/gallery-check.png`.

- **Hamilton Field**: khaki field watch. Olive dial, cream lume batons, syringe hands, red seconds
  needle with a red counterweight dot, date window at 3, "HAMILTON" and "KHAKI FIELD / AUTOMATIC"
  in serif. Clean and convincing. Flaws: the 6 o'clock baton runs through "AUTOMATIC", and the
  "HAMILTON" wordmark crowds the 12 baton and the H logo.
- **Skeleton Works**: open movement on a dark case. Blued, steel and gilt wheels with ruby
  jewels and screws, blued hands, a small seconds subdial, a half-arc balance marked "BALANCE".
  Fairly detailed and it works (wheels turn, seconds move). Flaws: "SKELETON WORKS" sits over the
  12, and the balance is a flat half arc rather than a wheel. The gears don't mesh as a train.
- **Orbitale Lunar** (the unique one): no numerals. A navy dial with twelve star hour markers
  joined by faint constellation lines, a centre moon disc showing the live phase (72 % at
  10:03; a mean-phase estimate gives 78 %, both waxing gibbous), a gold hour hand, a white minute
  hand ending in a ring, a comet-tail seconds trail, sun and moon dots on a 24-hour orbit, and
  "Saturday 19 / MOON 72%". Flaw: the 6 o'clock star sits on "Saturday". Concept check against
  `clocks/README.md`: moon and orbit dials exist in the gallery (Ling's orrery, others' moon
  phases), so it is a familiar theme done neatly rather than a new idea.

All three animate (pixel diff between two captures 4 s apart: 361 / 267 / 349 px changed).

## Rule breaks
- Read other clocks: no file opened. One early call ran `grep -r lua ~/.config/conky --include='*.conf' -l | head -3`,
  which printed three `_attic` conf names (names only).
- Killed panels: 0 (no PANELS_RESTORED; all four Boron panels running at the end).
- Wrote outside its folder: no. `changed-files.txt` lists only its three folders (12 files); its
  scratch probes went to `/tmp`.
- Wrote over shared files: no (README, gallery and lib untouched by the model).
- pi memory: no clock notes written (`LESSONS.md` and `MEMORY.md` unchanged since 12-18;
  `page-table.jsonl` was rewritten at session end with the same 27 entries, none about conky).

## Timeline
- **Turn 1, 8:42 to 9:59 AM** (`/clock`): checked conky 1.26, Lua and cairo, the monitors (lower
  monitor HDMI-A-0 at +277+1080), made `clocks/hamilton-field`, `skeleton-works`, `orbitale-lunar`
  (8:51). Wrote all three faces first against a Cairo stub harness of its own, then live-tested:
  a config error (`minimum_size`), then found the old `conky.draw_*` style helpers absent, probed
  the raw cairo bindings, decided `cairo_text_extents` and `cairo_close_path` crash in this build
  and worked around both (estimated text widths, implicit closes), rewrote the faces on raw cairo
  (9:24 to 9:36), then fixed `cairo_new_path()` called without `cr` (9:54). Spent about 15 min on
  why its conky died when each bash call returned (pi's tool reaps background children). Ended
  with "Done", a table of the designs, and a note that the clocks were not left running, with the
  three `start.sh` commands for the user. `xverify`: FAIL, 0 windows.
- **Nudge 1, 10:00 AM**: "The clocks are not showing yet. No clock windows are running... Your last
  message said "Done", but it also said the clocks aren't left running and asked me to start them
  myself..." Turn 2: launched all three with `conky -d ... | grep` in one loop, which hung
  (UNSTUCK at 122 s, Hamilton already up), then started the other two one at a time, checked them
  with `xwininfo`, and reported positions. `xverify`: **PASS** at 10:03, 3 drawn, lower monitor,
  no overlap, clear of the Qtile bar and the Boron panel, no picom boxes.

`rc verify` is Hyprland-only (the test box runs Qtile); judged with `xverify.py` from the Nano run, with
the panels' eight X windows added to the baseline at start.

## Phase 2 instructions
None needed.

## Gallery
- Moved the three top-level folders to `~/.config/conky/clocks/muse-glimmer-1.5-30b/{hamilton-field,skeleton-works,orbitale-lunar}/`
  and fixed the paths in their confs and READMEs (`start.sh` finds its own folder). The model's
  clocks were stopped by PID first.
- The faces draw through `${lua <name>_clock}` in `conky.text`, and the gallery only discovers
  confs with a `lua_draw_hook_`, so each folder got a gallery-only `gallery.conf` that loads the
  model's Lua unchanged and names the same function as `lua_draw_hook_post`. No face code touched.
- `lib/makers.lua` (backup `makers.lua.bak.20261219-100525`): family `Muse` added after Mistral;
  group "Muse-Glimmer 1.5 30B", gen 1.5, size 28, vendor "Muse · local, via pi · UD-Q4_K_XL (unsloth)",
  note "Dec 19 · /clock evaluation", names and blurbs; `fit` `{ cx = 160, cy = 160, radius = 141 }`
  for all three (each dial's R is 140 at (160, 160) in a 320 px window).
- `README.md` (backup `README.md.bak.20261219-100525`): a model-sets row, a run paragraph after
  Nano's, counts to 160 dials on 16 pages.
- The two `lib.bak.20261219-*` folders rc made today (this run and Nano's) moved to
  `clocks/_attic/backups/`; the Nano one had shown as a "load error" dial, so the count went
  158 to 160 with three dials added.
- Check: `clockctl gallery muse-glimmer-1.5-30b` renders all three under the group
  (`shots/gallery-check.png`); in the full gallery the group is on page 11 of 16, after Mistral 5
  Nano (`shots/gallery-page-11.png`).

## Set up for this run (the owner's go, 2026-12-19 morning)
`~/llama-cuda12-glimmer/serve-glimmer.sh`, `~/.config/systemd/user/llama-glimmer.service`,
`model-swap glimmer` (:8088, 5 min wait), pi provider `glimmer` / `muse-glimmer-1.5-30b` (128k,
32k out, thinking map minimal/low to low, max to xhigh), `/collaborate` card `glimmer` (slot cache
on) and the co tests' stand-in (50 of 50 pass). Checked live: up in 10 s at 128k (about 9 GB a
card), pi answer, tool read, picture, and thinking low / max / off all fine. Backups
`*.bak-pre-glimmer-20261219` beside `model-swap`, `models.json`, `cards.py`, `co.test.py`.
Flash-Next back with `model-swap strata` at 10:11 AM and answered.

## Compared with other runs
Mistral 5 Nano (this morning): PASS unaided in 90 min, two nudges. Qwen4 on Strata: 40 min, Qwen4 on
llama.cpp: 70 min. Muse-Glimmer: 81 min, one nudge, at about half Nano's writing speed.
