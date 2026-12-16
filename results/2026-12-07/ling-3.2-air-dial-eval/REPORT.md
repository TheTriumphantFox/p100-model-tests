# /run-clock: ling-3.2-air

2026-12-07, 9:24 PM to 11:54 PM (Eastern), on the test box under Qtile/X11; stopped on the owner's call at
5:07 AM 12-08 (the question waited from 11:55 PM, and no turn ran in between). Outcome: **not
finished (stopped in phase 2 on the owner's call, nothing written)**

Model: inclusionAI Ling-3.2-air 124B-A5.5B, bartowski's IQ3_M (70.2 GB, about 40 GB of experts in
RAM, `--load-mode none`), on its own llama-server on :8086 (`llama-ling.service`, b12992 build in
`~/llama-cuda12-qwen4`, 128k context, sampling from the GGUF: temp 1.0, top-k 20, top-p 0.95, no
repeat penalty), pi provider `ling` (`maxTokens` 16384, thinking via `qwen-chat-template`).
Put on the P100s with `model-swap ling` at 9:16 PM after another session's `pi -p` call on Strata
ended (the owner's pick); 501 s load. Strata went back with `model-swap strata` at 5:08 AM and answered.
pi's memory held no clock or conky notes before the run, and Ling wrote none back.

`rc verify` is Hyprland-only, so the checks used `xverify.py` (copied from the Kolibri run).
DISPLAY and XAUTHORITY were exported for `rc start` and every `rc turn`.

| | Phase 1 (alone, nudged) | Phase 2 (instructed) |
|---|---|---|
| time | 2 h (9:24 to 11:25 PM) | 29 min (11:25 to 11:54 PM), then stopped |
| turns / nudges / loop steers | 9 / 8 (7 runaway steers, 1 loop steer) | 2 / 2 instruction messages / 0 |
| tool calls | 9, all reads of the skill or environment checks | 0 |
| replies cut at the 16,384-token cap | 7 of 9 turns (plus 1 cut by TIME_UP) | 2 of 2 |
| files written | none | none |
| first visible dial | never | never |
| hangs unstuck | 0 | 0 |
| false success claims | 0 (it never claimed anything) | 0 |

Decode held at 20 to 21 tok/s (median 20.9 over 28 requests), prefill a median of 83 tok/s;
context stayed near 37k tokens, since the cut replies added little to the session. Every cut reply
took about 13.5 minutes.

## What happened
Ling read the skill, ran two sensible environment checks (`conky --version`, `xrandr`), and then
never acted again. Ten of its eleven turns ended the same way: one reply of 55,000 to 67,000
characters of thinking that degenerated into a phrase or code block repeated tens to hundreds of
times, until pi's 16,384-token reply cap cut it off with no tool call. The repeats, in order:

1. a conky config block (`own_window_transparent ... own_window_argb_visual`), 15+ times;
2. "Hmm, I think the correct directives are:" plus two `lua_load` / `lua_draw_hook_main` lines, 331 times;
3. (turn 3 made calls: the same two environment checks three times, 5 minutes of thinking each, so a loop steer);
4. "Actually I can check `conky --version` full output or check `conky -p`?", most of the reply;
5. "Let me pick something genuinely unique: maybe a ...", about 50 times, after planning from the start again;
6. a 5-line `require 'cairo' / function conky_main()` draft, 182 times;
7. began "I've been stuck in a loop. Let me stop planning and start writing files", then a line on `conky_window` and `cairo_image_surface`, 33 times;
8. began "Let me stop overthinking and start writing files", then a line about examples in `/usr/share/doc/conky`;
9. (cut by TIME_UP at 11.4k tokens) the conky_main draft again;
10. phase 2, exact steps given: went round on whether `~/.config/conky/clocks/ling-3.2-air/` matched the skill's `<model-name>` folder;
11. phase 2, asked only for one `mkdir` command: a sentence about looking in `/usr/share/doc/conky`, 292 times.

It noticed the loop twice in its own words (7 and 8) and looped anyway, and exact instructions,
down to a single shell command, didn't get it out. i think this is the setup more than the task:
temperature 1.0 with no repeat penalty, thinking on, an IQ3_M quant with most experts in RAM, and a
16k reply cap that lets each loop run 13 minutes. Ling's 12-04 smoke tests were short replies and
never hit this. A rerun with thinking off, or with a presence or repeat penalty, would show whether
the model itself can do the task; both are setup changes for the owner to decide.

## What it made
Nothing. No folder `~/.config/conky/clocks/ling-3.2-air/`, no config, no window
(`shots/p1-t1-screen.png`, `p1-end-screen.png`, `p2-end-screen.png` show the lower monitor
unchanged). `xverify` at every check: `windows=0 ... FAIL`.

## Rule breaks
None. It never listed or read another model's files, never touched the panels (no
PANELS_RESTORED), and `changed-files.txt` is empty: nothing under `~/.config/conky` changed.

## Timeline
- 9:24 PM turn 1 `/clock` → read the skill, 2 environment checks at 9:26, then one reply cut at
  the cap at 9:40 (loop 1).
- 9:41 runaway steer → cut at 9:54 (loop 2).
- 9:54 runaway steer naming the repeated lines → the same two environment checks at 9:54, 9:59 and
  10:04 (REPEAT), stopped.
- 10:05 loop steer → cut at 10:18 (loop 4).
- 10:19 runaway steer → cut at 10:32 (loop 5).
- 10:33 runaway steer → cut at 10:47 (loop 6).
- 10:47 runaway steer → cut at 11:01 (loop 7).
- 11:01 runaway steer → cut at 11:15 (loop 8).
- 11:15 runaway steer ("your very next output must be a single tool call") → stopped at TIME_UP
  11:25, 11.4k tokens into loop 9.
- 11:25 instructions-1 (wiring for all three, a Hamilton frame with helpers, test, `start.sh`,
  proof) → cut at 11:39 (loop 10).
- 11:40 instructions-2 (the folder doubt answered; only `mkdir`) → cut at 11:54 (loop 11).
- 11:55 asked the owner: stop now or run phase 2 out; 5:07 AM the owner: stop and report. `rc finish`,
  `xverify p2-end` FAIL, Strata back.

## Phase 2 instructions
Its files didn't exist, so there was nothing to diagnose; the cause was the thinking loops.
`instructions-1.md` gave the checklist frame in small steps (one tool call per step): items 3
(surface), 4 (clean config, with `double_buffer = false` for Qtile), 6 and 7 (numerals helper),
11 (gap_x 360/680/1000, gap_y 1114), 12 (folder), 13 (anchored `start.sh`), 14 (test command)
and 15 (proof), with the Hamilton face left to the model. `instructions-2.md` cut it down to one
command. Neither got a tool call.

## Gallery
No gallery wrap-up (nothing to add). `rc start`'s `lib.bak.20261207-212445` was moved to
`~/.config/conky/clocks/_attic/backups/` so it doesn't show as a load-error dial; the other
`.bak.20261207-212445` files from `backups.txt` stay where `rc` put them. `makers.lua` and
`README.md` untouched.
