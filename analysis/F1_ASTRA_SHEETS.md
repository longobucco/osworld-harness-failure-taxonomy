# F1, GPT-Astra: failure families and missing-capability sheets (2026-11-06)

Line H, zero quota (`thesis-completion-plan.md`, line H; `EXPERIMENTS.md` X15 addendum, X21). Material: 36 failed Astra runs on the corrected image (pkgfix3), one per task and arm, on the 22 tasks not labelled uncontrollable; dossiers in `results/_f1/dossiers_astra/` (`f1_dossier.py`: instruction, checker, numbered actions, agent messages, result vs gold). Counts over all Astra pkgfix3 runs where stated. Each failure has two fields: **cause** (agent / environment / checker / harness) and **first observable deviation** (perception, synchronisation, planning, tool execution, recovery, termination, not determinable). "Wrong final file" is treated as an outcome to explain, not as a missing capability.

## Per-run adjudication (first pass)

| task | arm(s) | cause | first deviation (step) | evidence |
|---|---|---|---|---|
| `6054afcb` | A0 | agent | planning (2) | announces "hide visually", uses conditional formatting; values identical to gold, `row_props hidden` differ |
| `ac9bb6cb` | A0 | agent | planning (start) | colours the slide number on each slide (Page_Down loop), not on the master the checker reads |
| `3b27600c` | A0 | agent | planning | per-slide background; reward 0.67 (fractional) |
| `af23762e` | A0 | agent | planning (7) | uses Summary Slide, then "supplements" it with other topics; gold is the feature's own output |
| `30e3e107` | A0 | agent (instruction under-specified) | planning | pivot tables placed with extra "Data" header rows; gold A1:C17 vs result A1:C21 |
| `347ef137` | A0 | agent | planning | adds "Total Cost" helper columns (I2, I19) not in the gold; charts present |
| `8e116af7` | A0, e1b2 | agent | planning (2, 17) | restructures the sheet and books a $3,670 transfer separately; same pattern under e1b2 |
| `bb83cab4` | e1b2 | agent | planning / execution | puts text and speaker notes into a flat docx, drops content (reward 0.21) |
| `a4d98375` | A0, card, card v2, code | agent (feasibility misjudged) | planning (probe) | probes, finds no lock service, answers [INFEASIBLE]; the checker reads only the setting, which is writable |
| `99146c54` | A0, card, card v2, code | checker / environment, to adjudicate | termination | agent refuses (Chrome cannot clear all data on exit); the null agent **passes** this task with no action (G17), agents fail: state interaction to check live |
| `eb303e01` | A0 | agent / environment | recovery (15) | after window-manager hotkeys (ctrl+alt+d, super+Tab) reports "desktop inaccessible" and gives up |
| `f9be0997` | A0 | environment (A0 only) | perception | "desktop black and unresponsive"; 5/5 under the card |
| `bedcedc4` | A0 | agent (class F, fixed by the card) | planning | tries `gnome-control-center`, refuses |
| `3ce045a0` | code | **harness** | tool execution | tool-surface violation `exec.<dynamic>`: Codex used its own exec tool; scored FAILURE although the agent reports done |
| `2ad9387a` | card v2 | **harness** | tool execution (0) | 0 steps: "no browser controls available"; Codex did not discover the `computer` tool |
| `42d25c08` | A0 | not determinable | perception? | "novel folders are empty"; source files not found (to check the setup live) |
| `88fe4b2d` | A0, e1b2 | agent in this run (checker still to audit) | execution | retypes sentences and drops an apostrophe ("cant"); 0/20 for both models: other runs to read |
| `e135df7c` | A0, e1b2 | not determinable | — | no result file saved; needs a live re-check (setup + manual export, no model) |
| `28cc3b7e`, `68a25bd4`, `d1acdb87`, `937087b6` | various | mixed (live sites, environment) | — | not read in this pass; labelled mixed |

## Sheets

### A. Representation chosen for appearance, not for how the result is read
- **Evidence:** 6054afcb, ac9bb6cb, 3b27600c, af23762e, 30e3e107 (5 tasks, all class P, A0).
- **Hypothesised mechanism:** the agent optimises what the screen shows (looks hidden, looks red, looks summarised); it does not know the checker reads the document's structure (row property, master, feature output).
- **Available lever:** instructions. This is exactly X16's evaluator-awareness paragraph (`e1b2`), already queued on `classP` for Astra (0 of 30 runs so far).
- **Prediction:** under e1b2 these specific errors (conditional formatting for hiding, per-slide edits instead of the master, supplemented feature output) become rarer on `classP`.
- **Exclusion criterion:** X16's mechanism count on `classP` shows the same error in at least as many runs as A0.
- **Verdict:** covered by X16; no new candidate.

### B. Content added beyond the request
- **Evidence:** 347ef137 (helper columns), 8e116af7 (restructured sheet, also under e1b2), bb83cab4 (speaker notes added), af23762e.
- **Hypothesised mechanism:** the agent "helps" by adding structure or explanation; the checker compares the whole sheet or document.
- **Available lever:** instructions (e1b2 already says "do not add content the task did not ask for", and 8e116af7 still fails under it); or tool behaviour: a read-back of the saved file against the original, listing every changed cell or paragraph outside the requested range, before the agent answers. The second needs a tool that can read the file (the code arm can).
- **Prediction:** with a read-back step, unrequested edits drop on `classP`.
- **Exclusion criterion:** X20's code runs on `classP`/`heldoutP` show no read-back commands, or read-backs that do not prevent the extra content.
- **Verdict:** partly covered by X16 and X20; a dedicated candidate only if both leave this error in place.

### C. Tool contract in the code arm: Codex reaches for its own exec tool
- **Evidence (all Astra pkgfix3 runs):** tool-surface violations (`exec.<dynamic>`) in **7 of 98 code-arm runs (7.1%)**, against 3 of 229 under A0 (1.3%), 4 of 145 under the card (2.8%), 1 of 145 under card v2 (0.7%). Each is scored FAILURE by the harness rule. Three are on class-F tasks (`3ce045a0`, `937087b6`, `28cc3b7e`).
- **Hypothesised mechanism:** the code-arm text invites terminal work ("use it where a terminal is the better route") without saying that Codex's own shell is not available; Codex sometimes calls its built-in exec instead of `run_command`.
- **Available lever:** the arm text (one sentence: the built-in shell is disabled; every command goes through `run_command`). Access and budget unchanged.
- **Prediction:** the violation rate of the code arm falls to the level of the other arms (≈ 1%); class-F code runs lose fewer runs to the rule.
- **Exclusion criterion:** the violation rate of the revised arm stays above 4% on the same tasks.
- **Verdict:** **strongest candidate** (clear evidence, one implementable lever, falsifiable). It also qualifies X12's class-F result: part of the code arm's shortfall against the card is a harness-contract loss, not a lack of benefit from the tool. Timing matters: X20 is queued with the current code arm, so a fix before X20 starts would change X20's arm (a deviation of X20, to be decided).

### D. Feasibility misjudged: a writable setting declared impossible
- **Evidence:** a4d98375 under every arm (A0, card, card v2, code): the agent finds no screen-lock service and refuses, while the checker reads the setting only.
- **Hypothesised mechanism:** the agent equates "the effect cannot happen in this session" with "the task cannot be done"; card v2's rule (refuse if the capability is missing) may reinforce it.
- **Available lever:** instructions (the outcome is read from settings: the e1b2 paragraph says so, but e1b2 is not run on class F).
- **Prediction:** under e1b2 the agent sets the lock setting instead of refusing.
- **Exclusion criterion:** it still refuses.
- **Verdict:** one task; recorded, no candidate.

### E. Lost window or desktop, no recovery
- **Evidence:** eb303e01 (window-manager hotkeys, then "desktop inaccessible"), f9be0997 under A0 (black desktop).
- **Lever:** card text on recovering a window on a minimal Openbox desktop (reopen the file from a terminal, raise the window).
- **Verdict:** small pool (2 runs); recorded, no candidate.

### F. Harness defects, not agent failures
- **Tool discovery:** 2 runs with 0 steps where Codex did not find `computer` (2ad9387a under card v2, 550ce7e7 under code). Lever: the harness (preflight that the tool is listed to the model). These runs should be classed as infrastructure, not scored as agent failures: to add to the bug register and to F3.
- **Tool-surface rule:** sheet C.

### G. To the checker audit (F1 adjudication)
- `99146c54`: passes with no agent, fails with every agent: state interaction to reproduce live.
- `e135df7c`: no result file kept; reproduce the export live (setup and manual steps, no model).
- `88fe4b2d`: this run is an agent error; read the other 19 runs before calling the checker broken.
- `42d25c08`: source files reported missing: check the setup live.

## Checkpoint input (for the decision around 10/11)
- Sheets A, B and D are already covered by experiments in the queue (X16, X20); they need no new arm, and their exclusion criteria are checked from those runs.
- Sheet C is the one candidate with evidence, an implementable lever and a falsifiable prediction. It is small in effect on success (a few runs per 100) but it is a **harness fix**, and it bears on X12's reading and on X20's design.
- Sheet F is a harness defect for the bug register, not a candidate.
