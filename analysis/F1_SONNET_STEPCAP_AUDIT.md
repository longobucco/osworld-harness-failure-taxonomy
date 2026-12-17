# Line S, phase A: offline audit of Sonnet's step-cap failures (2026-11-06)

Zero quota; no new runs. Material: the 15 Sonnet step-cap failures on the 7 feasible tasks left once the card is taken as the baseline (first pass of phase A, `thesis-completion-plan.md` line S). Compact traces in `results/_f1/stepcap_sonnet/` (numbered `computer` calls, agent messages, final report). "Saved" = a `ctrl+s` in the trace; reward from `eval.json`. Savings are conservative estimates of calls avoidable by batching **only** sequences whose outcome the agent did not need to see before the next action; screenshots, zooms, repeats, moves and waits are not counted as removable unless the trace shows they were not needed. Compressing a trace is diagnostic: it is not what a new run with batching would do.

| task / run (config) | main obstacle | batchable sequences (steps) | observations needed | plausible saving | residual obstacles | audit outcome |
|---|---|---|---|---|---|---|
| `05dd4c1d` run 1 (A0) | target ambiguity: which is the "first textbox"; object search with Tab/Escape cycles (4, 9, 8 Tabs) | click slide → click box → ctrl+a → ctrl+r/e/l → Esc (74–77, 79–82, 83–87, 89–93) | after each Tab, to see which object is selected | ≈ 10–12 calls | never saved (cap reached first), but runs 2, 4, 5 saved and still score 0: the textbox chosen is wrong | not pertinent |
| `05dd4c1d` run 2 (A0) | same ambiguity | as above | as above | ≈ 10 | saved at step 96, reward 0: wrong target | not pertinent |
| `05dd4c1d` run 4 (A0) | same | as above | as above | ≈ 10 | saved at 94, reward 0 | not pertinent |
| `05dd4c1d` run 5 (A0) | same | as above | as above | ≈ 10 | saved at 95, reward 0 | not pertinent |
| `2c1ebcd7` run 2 (A0) | black screen at start (18 waits in the first 30 calls); online verification of each reference | terminal `type` + `Return` pairs; search-box click → ctrl+a → type → Return | results page of each search; the document before editing | ≈ 10–15 | saved, reward 0.34: the rewritten references are partly wrong; environment glitch | uncertain |
| `2c1ebcd7` run 4 (A0) | black screen (20 waits in the first 30 calls); "a technical error interrupted my work" | as above | as above | ≈ 10–15 | saved, reward 0: edit interrupted, content not correct | uncertain |
| `2c1ebcd7` run 5 (A0) | black screen, then online verification of every reference (steps 31–100) | terminal pairs (18–28); search sequences (46–47, 58–60, 65–66, 72–73, 81–83) | results pages | ≈ 15 | never saved; reward 0.31 on partial content; correctness of the APA rewrite unknown | uncertain |
| `30e3e107` run 1 (e1b2) | layout of the pivot tables | few (menu sequences of the pivot dialog) | dialog states | ≈ 5 | saved at 87 and 97, reward 0: layout differs from the gold (same error as Astra) | not pertinent |
| `30e3e107` run 2 (e1b2) | same | few | dialog states | ≈ 5 | saved at 83, 86, 96, reward 0 | not pertinent |
| `358aa0a7` run 5 (A0) | long mechanical sequence: the same 5-call pattern for every placeholder of 4 slide masters (click placeholder → Esc → triple-click font box → type "Liberation Sans Narrow" → Return), 17 times | the 17 repetitions of the pattern (7–97) | one per master switch and per placeholder selection (to confirm what is selected) | ≈ 30 (2 of 5 calls per repetition) | never saved (cap reached on master 3 of 4); unknown whether master-level changes satisfy the checker for every text box | **candidate** |
| `3b27600c` run 2 (e1b2) | per-slide background on 19 slides | per-slide sequences | the colour dialog | ≈ 5–10 | saved at 86 and 89, reward 0.67: colour or slide coverage, not budget | not pertinent |
| `5c1a6c3d` run 4 (A0) | object search inside groups (Tab cycles, Enter/Exit Group) | small ones (ctrl+a → ctrl+b) | after each Tab and each group change | ≈ 5 | locating the text inside groups; batched only at steps 101–102 | not pertinent |
| `da52d699` run 1 (A0) | black screen for ≈ 28 steps (9–36); then a live-site lookup per book (≈ 4 calls each) | search-box click → ctrl+a → type → Return per book (54–93); terminal pairs (33–51) | the result page of each book | ≈ 20–25 | live website (`howlongtoread.com`, mixed label); environment glitch; still at the 9th of ≈ 12 books at step 93; never reached the docx | uncertain |
| `da52d699` run 3 (A0) | early waits (5), live-site lookups | as above | as above | ≈ 20 | live website; never reached the docx | uncertain |
| `da52d699` run 5 (A0) | early waits (8), live-site lookups | as above | as above | ≈ 20 | live website; never reached the docx | uncertain |

## Margin

| audit outcome | runs | distinct tasks |
|---|---|---|
| candidate for the micro-test | 1 | 1 (`358aa0a7`) |
| uncertain | 6 | 2 (`2c1ebcd7`, `da52d699`) |
| not pertinent to batching | 8 | 4 (`05dd4c1d`, `30e3e107`, `3b27600c`, `5c1a6c3d`) |

Not projected onto the benchmark.

## Other findings

- **In 9 of the 15 runs a save was present before the cap, but the result was still wrong or incomplete** (wrong target, layout, colour). Reaching the cap therefore does not, by itself, allow the failure to be attributed to the budget. The audit does not establish whether additional steps would have allowed a correction: a run can save a wrong result and run out of budget before verifying or fixing it. The 30% "step-cap" share in the failure table does not measure directly the failures caused by the budget; how far it differs from them is not established.
- **Sonnet can batch**: it does so in 2 runs, only at the very end when steps run out (`2c1ebcd7` run 2, steps 92–99; `5c1a6c3d` run 4, steps 101–102). The behaviour is observed; the benefit of triggering it earlier is not verified.
- **A black or blank screen at the start consumes steps** in 4 of the 15 runs (`2c1ebcd7` runs 2 and 4, `da52d699` run 1, and the `30e3e107` runs mention it): an anomaly to record separately in the bug register; its attribution to the environment is still to be confirmed by a check independent of these traces.
- The uncertain tasks depend on live websites (`da52d699`) or on content correctness that a saving of steps does not fix (`2c1ebcd7`); this cannot be settled without new runs.

## Decision of phase A (wording revised 2026-11-06 after review)

**Phase A closed; phase B not started. No additional run, micro-test or commit.**

The audit of the 15 runs finds a single case clearly compatible with a batching intervention (`358aa0a7`), without showing that the intervention would be enough to complete the task correctly; the ≈ 30 avoidable calls estimated there are an estimate of the operational margin, not of an improvement in the outcome. Six runs remain uncertain and eight show obstacles that batching does not address directly. A plausible case exists, but the observed coverage and the residual obstacles do not justify starting the micro-test at this stage. The decision is therefore not to proceed, **for insufficient evidence of usefulness and coverage**, without projecting the result onto the whole benchmark. It is a priority decision under uncertainty, not a conclusion that batching cannot help.

Kept separate:
- **Batching:** behaviour already observed (only when steps run out); the benefit of triggering it earlier is not verified.
- **Black screen:** anomaly observed in 4 runs, recorded separately; attribution to the environment to be confirmed.
- **Metrics:** reaching the cap, a save before the cap and final correctness are different pieces of information, not interchangeable causal explanations; report them side by side.

Not ruled out: if a later audit finds several long mechanical tasks like `358aa0a7`, the micro-test can be reconsidered with this file as its starting point.
