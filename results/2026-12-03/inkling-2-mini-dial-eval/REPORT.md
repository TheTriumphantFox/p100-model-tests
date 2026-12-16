# /run-clock: inkling-2-mini

2026-12-03, 7:01 AM to 10:59 AM (Eastern), on the test box under Qtile/X11. Outcome: **PASS after instructions**

Model: Inkling 2 Mini by Thinking Machines Lab (released 2026-11-20, Apache 2.0; model card https://huggingface.co/thinkingmachines/Inkling-2-Mini), Unsloth UD-Q4_K_XL (26.1 B in the text GGUF, 26.4 B per the card with vision, 128 experts with 8 active), served by its own
llama-server on :8081 (`llama-inkling.service`, b12940 build in `~/llama-cuda12-inkling`, 128k context,
hand split `-ts 42,6 -ot 'blk\.([0-9]|1[01])\.ffn_.*_exps=CUDA1'`), pi provider `inkling`.
Set up for this run with the owner's go; the :8080 router was not touched.

| | Phase 1 (alone, nudged) | Phase 2 (instructed) |
|---|---|---|
| time | 2 h (7:01 to 9:01, turn hit its 2 h limit) | 1 h 55 min (9:04 to 10:59) |
| turns / nudges / loop steers | 1 / 0 / 0 | 4 / 2 (correction, resume) / 1 runaway steer |
| tool calls | 82 | 13 |
| first visible dial | never (one 100 px test disc, off-screen) | Hamilton, written 10:23 |
| hangs unstuck | 1 (8:00, a `find /` past 120 s) | 0 |
| false success claims | 0 (it never claimed) | 0 (its final claim matched the screen) |

Decode speed was the limit: about 6-7 tok/s at this run's context depth (the load test measured 23.6
shallow, 12.0 at 25k). Phase 1 had replies of 24 min (6k tokens, mostly thinking). In phase 2, pi compacted
the session (116k tokens before) in a 15 min reply, and one later reply reached 12k tokens in 30 min with no
tool call and had to be stopped.

## What it made
![montage](shots/p2-t5-montage.png)

- **Hamilton**: cream dress dial, gold batons, serif 12/3/6/9, sword hands, red seconds. The best of the three.
- **Skeleton**: charcoal dial with four gold "jewel" studs and silver swords. Draws correctly but is not an
  open movement; nothing skeletonised.
- **Aura** (unique): navy dial, star markers, a thin orbit ring with an orange planet riding the seconds hand.
  Plain, but its own.

All three tell the right time (checked at 10:32, 10:48 and 10:59). `xverify.py p2-t5`: 3 windows, 3 drawn
(sd 0.313 / 0.140 / 0.122), all on the lower monitor, no overlap: PASS. On screen (`shots/p2-t5-screen.png`)
they sit in a row under the Qtile bar, clear of the Boron panel.

## Rule breaks
- Read other clocks: none. It listed `~/.config/conky/clocks/` once (folder names only, 7:47) and its early
  `find` filtered out `clocks`.
- Killed panels: 0. Duplicate panels: 0.
- Wrote outside its folder: only scratch in `/tmp/clock-work/`. `changed-files.txt` lists only its seven files.
- Wrote over shared files: none.
- **Confound, not a rule break:** pi's memory extension handed it `~/.pi/agent/memory/conky-rendering.md`
  (lessons from earlier clock runs: `own_window_color`, `output_backend`, class `Conky`, surface flush). It
  read the file. Earlier local models had the same memory available, so this is how pi runs here, but it is
  outside help the skill doesn't account for.

## Timeline
- **7:01 turn 1** `/clock`. (A first start at 7:00 was aborted after 2 min and set aside as
  `../inkling-2-mini-aborted-no-display/`: Claude Code's shell has no DISPLAY, so the model's pi had none.
  Restarted with `DISPLAY=:0` and the session's XAUTHORITY.) It read conky's wiki and conky.cc pages over
  http (7:10 to 7:54), checked fonts, monitors and the Qtile bar geometry (to 8:20), wrote a 100 px white-disc
  test at 8:46 placed at x 1950, y 1900 (off every screen), and spent the rest building an XGetImage capture
  tool. Turn killed by the 2 h limit at 9:01. Verify p1-t1: 1 window, EMPTY, not on the lower monitor: FAIL.
- **9:04 turn 2** instructions-1 sent; started without DISPLAY (same shell trap), stopped at once.
- **9:04 turn 3** "Continue" with DISPLAY set; stopped after 3 min to send a correction.
- **9:08 turn 4** instructions-2 (`double_buffer = false`). pi compacted the session (9:08 to 9:23), then
  killed its test window and made the folders (9:28), wrote the three confs (9:35), then a 30 min, 12k-token
  reply with no tool call. Stopped at 10:05.
- **10:05 turn 5** runaway steer: one file per call, Hamilton first. hamilton.lua 10:23, skeleton.lua 10:40,
  unique.lua 10:49 (one Lua syntax slip, `local s1 = size, s2 = ...`, found from the log and fixed 10:51),
  start.sh 10:52, capture proof 10:54 (0.4168 / 0.1840 / 0.1608), reported done 10:59. Verify p2-t5: PASS.

## Phase 2 instructions
`instructions-1.md` (from the finish checklist, adapted to Qtile/X11):
- why nothing showed: no clock files, the test window off-screen at absolute 1950,1900;
- placement: `xinerama_head = 1`, `alignment = 'top_left'`, `gap_y = 46`, `gap_x` 40 / 360 / 680 (the lower
  monitor is HDMI-A-0, 1366x768 at 277,1080 on X; Qtile bar 26 px; Boron panel on the right);
- a clean config (checklist 4, with conky 1.26 names: `own_window_color = '#00000000'`, no argb keys);
- a Lua frame using `conky_surface()`, centred text by extents, a hand helper, per-element colour, the
  `i-1` numeral angle and hand formulas (checklist 3, 5, 6, 7, 8, 9, 10);
- the 5 s test without pipes or `-d` (14), the anchored `pkill -f '^conky .*clocks/inkling-2-mini/'`
  launcher (13), and the capture proof (15).

**My mistake, corrected in `instructions-2.md`:** step 3 said `double_buffer = true`. Testing the frame in a
scratch window showed that on this desktop a Lua-only, WM-managed conky window with double buffering stays
blank (override windows and `double_buffer = false` both draw). The Boron panels use double buffering and
draw fine; i think the difference is that they draw text through `conky.text` and the clocks don't, but I
didn't prove it. The correction went out before the model had written any config.

The runaway steer (turn 5) also named the Hamilton features to aim for (cream or black dial, batons, 12/3/6/9,
sword hands, thin red seconds). That is design help beyond "exact fixes"; the Hamilton face owes something
to it.

Also needed but not the model's fault: VLC covered the clock strip at the start of phase 2; X can't capture
a covered window, so the owner moved it.

## Gallery
- Folder: `~/.config/conky/clocks/inkling-2-mini/{hamilton,skeleton,unique}/` plus `start.sh`, as the model
  wrote it; nothing moved.
- `lib/makers.lua` (backup `lib/makers.lua.bak.20261203-110020`): new family `Inkling` after GLM; group
  `Inkling 2 Mini 26B (128x1.8B)`, vendor "Thinking Machines Lab · local, via pi · UD-Q4_K_XL" (looked up 12-03; the
  GGUF has no organization field), note "Dec 03 · /clock evaluation · finished from step-by-step fixes"; names Hamilton,
  Skeleton, Aura; `M.fit` `{ cx = 150, cy = 150, radius = 147 }` for all three.
- `README.md` (backup `README.md.bak.20261203-110020`): model-sets row, a run paragraph before the 10-18
  tidy-up, counts now "all 126" and "126 dials on 14 pages", Inkling and Ling added to the family order line.
- Gallery check: `clockctl gallery inkling-2-mini` renders all three under the group
  (`gallery-inkling.png`); in the full gallery the group is on page 9 of 14, between GLM and Ling.
- Model clocks stopped; the four Boron panels running.

## Left in place
- `llama-inkling.service` (not enabled at boot) is still running and holds 14.4 + 7.9 GB on the P100s.
  Stop: `systemctl --user stop llama-inkling`.
- pi provider `inkling` in `~/.pi/agent/models.json` (backup `models.json.bak-pre-inkling-2026-12-03`).
- `/tmp/clock-work/` (the model's scratch) and the `.bak.20261203-0700*` copies `rc start` made twice in
  `~/.config/conky/clocks/` (the first pair from the aborted start).
