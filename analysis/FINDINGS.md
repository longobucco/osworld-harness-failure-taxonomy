# OSWorld campaigns — findings

Scope: every result tree of the OSWorld-Verified replication, split into five arms (see `METHODOLOGY.md`): Claude Sonnet 5 and gpt-6-astra (closed-book, plus a small open-book arm) on the old (Phase 1) infrastructure, and Sonnet 5 and gpt-6-astra on the new (official-protocol) one. 3,770 run directories, 373 task ids. Numbers are per run unless stated; "informative" runs exclude runs the agent CLI never completed and no-op passes (definition in `METHODOLOGY.md`). Every claim carries an evidence level: **verified** = read in transcripts, screenshots, diffs or task configs; **suspected** = consistent with the data but not reproduced in the VM.

This document supersedes an earlier astra-new-only findings note (kept in the external archive, `agentic-qa-archive-20261014/analysis_astra_official361/FINDINGS.md`), which overstated the environment explanation of the `os` bucket (see 3.2). The task-by-task reading of gpt-6-astra (99 tasks with at least one FAILURE: behaviour, cause, certainty, cause class A-J) is in `ASTRA_ANALYSIS.md`; the Astra statements below are aligned with it.

## 1. Headline

| arm | tasks tried | run dirs | recorded pass% | informative runs | **informative pass%** | tasks with a verdict |
|---|---|---|---|---|---|---|
| sonnet5-old (Sonnet 5, Phase 1) | 300 | 900 | 56.8% | 833 | **56.8%** | 280 |
| astra-old (gpt-6-astra, Phase 1, closed-book) | 53 | 157 | 36.2% | 132 | **40.9%** | 46 |
| astra-old-openbook (small) | 79 | 191 | 43.9% | 45 | 60.0% | 23 |
| sonnet5-new (official protocol) | 274 | 1,370 | 70.2% | 1,288 | **71.3%** | 261 |
| astra-new (official protocol) | 169 | 845 | 71.5% | 749 | **71.4%** | 155 |

None of these is the protocol's pass@1 over 361 tasks × 5 runs: coverage is 261/361 tasks (Sonnet 5 new) and 155/361 (Astra new), and the old arms ran different subsets. On tasks both arms completed (per-task mean score):

| comparison | common tasks | A | B | A−B |
|---|---|---|---|---|
| sonnet5-old vs sonnet5-new | 195 | 65.3% | 72.1% | −6.8 pp |
| astra-old vs astra-new | 20 | 20.0% | 42.0% | −22.0 pp |
| sonnet5-new vs astra-new | 141 | 75.0% | 75.6% | −0.6 pp |
| sonnet5-old vs astra-old | 44 | 43.2% | 43.2% | 0.0 pp |

Per task, on the new infrastructure (141 tasks both models completed): solved by both 109, only Sonnet 5 5, only Astra 8, neither 19. On the old infrastructure (64 tasks): both 25, Claude only 10, Codex only 5, neither 24.

**Reading.** On the same infrastructure the two models are indistinguishable (71.3% vs 71.4%; 75.0% vs 75.6% on common tasks). The large differences are between infrastructures, and they are not only gains: 29 tasks flip from 0 to ≥66% when moving to the new infrastructure, 8 flip the other way (section 3.4). The old→new difference therefore mixes model/harness changes with environment fixes and regressions; it is not a clean model comparison.

## 2. The recorded numbers are not all agent verdicts (verified)

Reading transcripts and file timestamps showed that the harness recorded verdicts that say nothing about the agent:

1. **Transcripts overwritten (genuine verdict, behaviour lost).** 8 sonnet5-old runs have a valid `eval.json` and `final.png` (August/early September) but a transcript that is a single "You've hit your session limit" message written weeks later by a back-fill retry. Example: task 1273e544, run_1 — the final screenshot shows `Sheet2` with the copied Revenue column, verdict SUCCESS, transcript = quota message. They count as normal verdicts; the causes of those failures cannot be read from transcripts.
2. **CLI aborted but scored.** 26 sonnet5-new ("Not logged in · Please run /login" 19, session/weekly limit 7), 17 astra-old and 19 astra-old-openbook runs (Codex "You've hit your usage limit", "Selected model is at capacity") were recorded as FAILURE although the agent did not run or was killed mid-run. They are excluded from the informative numbers; this moves astra-old from 36.2% to 40.9% and the open-book arm from 43.9% to 60.0%.
3. **No-op passes.** 7 runs (5 astra-new on task 3299584d, 2 open-book) pass with zero tool calls: the checker accepts the initial state.
4. **Evaluator and setup errors (Phase 1).** sonnet5-old has 18 `EVAL_ERROR` (offline-fallback evaluator getters) and 27 `ENVIRONMENT_ERROR` (24 Google Drive "invalid client secrets"). These tasks have no verdict.
5. **Rate limits dominate the new campaigns' logs.** `infra_error.json` holds 6,998 `RATE_LIMITED` retry records for Astra new and 3,679 for Sonnet 5 new; 87 and 42 runs never produced a verdict.

## 3. Why runs fail

Failure modes (share of FAILURE verdicts; one run = one mode):

| mode | sonnet5-old | astra-old | sonnet5-new | astra-new |
|---|---|---|---|---|
| claimed done, checker 0 | 87.2% | 22.1% | 75.3% | 47.0% |
| declared FAIL / [INFEASIBLE] | 11.7% | 60.0% | 5.1% | 34.0% |
| hit step/turn cap | — | — | 12.6% | — |
| harness tool-surface rule | — | — | — | 10.2% |
| text answer / refusal, 0 actions | 1.1% | — | 1.3% | 6.1% |
| checker rejects equivalent output (case only) | — | — | 0.8% | 2.3% |
| API-aborted (infra) | — | 17.9% | — | 0.5% |
| CLI-aborted (infra) | — | — | 4.9% | — |

Environment factors present when an agent gave up or hit the cap (share of FAILURE runs): black desktop 53.7% (astra-old), 13.5% (astra-new), 5.3% (sonnet5-old), 3.1% (sonnet5-new); live site blocked 10.7% (astra-new), 1.5% (sonnet5-new); missing precondition 5.8% (sonnet5-old); desktop-tool HTTP errors 16.2% (astra-old-openbook), 4.2% (astra-new).

The dominant mode everywhere is "claimed done, checker 0". What lies behind it differs by infrastructure, as below.

### 3.1 Old infrastructure (Phase 1): defects that are not model results (verified unless noted)

- **VS Code settings path.** The checkers read `/home/user/.config/Code/User/settings.json` (task config), but in the Phase-1 guest VS Code runs with `--user-data-dir=/tmp/code-profile` (stated by sonnet5-old in task 276cc624; the string appears in 34 transcript/result files of that arm). GUI edits land elsewhere; agents that edit `~/.config/Code/User/settings.json` or `/root/.config/...` do not create the expected file either. Every settings/keybinding task is 0% in every old arm (9 tasks in the never-solved list) while the vscode bucket passes 87.5% (24 runs) for sonnet5-new.
- **Thunderbird profile.** Thunderbird checkers read `/home/user/.thunderbird/t5q2a5hp.default-release/` (profile prepared by the task setup); in the Phase-1 transcripts the running Thunderbird uses `/root/.thunderbird/<other profile>/` and the agents report "No Email Account Configured". Account-dependent tasks are unachievable (sonnet5-old declared FAIL citing a missing precondition in 21 runs, 20 of them Thunderbird tasks) and preference tasks write to the wrong profile (agents claim success, checker 0). The Thunderbird bucket passes 19.0% in sonnet5-old (63 runs) and 76.9% (26 runs) in sonnet5-new; 15 Thunderbird tasks are in the never-solved list.
- **`run_python` runs in the controller, not in the user's shell.** The agent's own output: `cwd: /app/desktop_env/server`; files saved to `/root/Desktop/...`. Tasks whose checker works on "the current directory" or `/home/user` fail although the agent reports success (5c1075ca, 6f56bf42, aad10cd7). The official protocol has no such tool.
- **Evaluator/setup errors** (section 2, item 4) remove 45 sonnet5-old runs from the denominator; 24 are Google Drive tasks that need credentials the sandbox does not have.
- **Black desktop for Astra.** Of astra-old's 95 FAILURE verdicts, 51 are give-ups on a black desktop (the agent says "desktop remains black with no accessible controls"), 17 are API-aborted runs, 1 a missing precondition; only 26 (27%) show no environment factor. The Phase-1 Astra numbers are not a statement about the model.

### 3.2 New infrastructure (official protocol)

- **The guest desktop is a bare Openbox session** (black background, no GNOME shell, panel or Settings): screenshots of both models and Sonnet's own description ("a minimal Openbox window-manager session"). It also shows in Phase-1 Sonnet passes (last screenshot 100% black). It is a **handicap, not an impossibility**, but only partly (recounted on the archived transcripts, 2026-10-19). Five tasks have a checker that reads `gsettings` (a4d98375, f9be0997, bedcedc4, ec4e3f68, 3ce045a0): sonnet5-old solved two of them 3/3 with `run_python` (`gsettings set ...`; a4d98375, f9be0997) and none of the other three (0/3 each, although it used `gsettings` on 3ce045a0). In the official protocol Astra opened a terminal but typed `gnome-control-center` and declared [INFEASIBLE]; none of its 25 runs on these five tasks mentions `gsettings` or `dconf`. Two further command-line tasks are different: on 94d95f96 (checker `which spotify`) sonnet5-old passed 3/3 with `apt-get install spotify-client`, while Astra tried `apt-get` and Flatpak in all 5 runs and gave up on a library dependency; on 28cc3b7e (volume, checker via `pactl`) sonnet5-old passed 2/3 with `pactl`, and Astra used `pactl` in 3 of its 5 runs before declaring [INFEASIBLE]. So the `os` bucket (Astra new 26.1%) mixes a real environment handicap with agent behaviour (premature give-up). Task by task this is class F in `ASTRA_ANALYSIS.md` (section 5.3; 11 tasks, 45 failed astra-new runs).
- **DISPLAY mismatch.** The guest image sets `DISPLAY=:99` (Dockerfile) while the vendored official prompt tells agents "you MUST use DISPLAY=:0". Terminal launches that follow the prompt fail with "cannot open display" (screenshots; Sonnet 5 new reports it fixed it itself in 2fe4b718 and spent its step budget). Fidelity defect of the Daytona guest, verified by file + transcripts.
- **Give-up behaviour.** Declaring FAIL on feasible tasks: Astra new 11.8% of feasible-task runs (81/685), Sonnet 5 new 1.7% (21/1,214), astra-old 58.8%. Astra is near-perfect on infeasible tasks (63/64 declared) while Sonnet 5 misses 19 of 74.
- **Harness rule penalises time lookups.** 22 astra-new runs (10.2% of its failures) are FAILURE only because the agent called Codex's clock tool (`exec.clock__curr_time`, 20 runs) or `exec.<dynamic>` (2) on tasks with relative dates ("tomorrow", "next weekend", "5th next month"); their end states are not scored.
- **Live sites block the datacenter IP.** Macy's, Kohl's, NBA Store, Drugs.com refuse access (23 Astra, 6 Sonnet failures; screenshots of all runs). Tasks 2888b4e6, 9f3f70fc, b070486d, cabb3bae and the flight/hotel scrapes (fc6d8143, b7895e80, 6c4c23a1) are unsolved by both models.
- **Step cap.** 12.6% of Sonnet 5's failures hit the 100-step cap (49 runs; final messages say "ran out of steps"); Astra batches actions and never does (median 7 calls vs 21).
- **Checkers that reject correct or equivalent output.** `DATEDIF(…,"Y")` vs `"y"` (4e6fcf72, 0/16 across arms; 28 cells differ only in case); Impress PNG export 1792×1008 vs gold 3136×1764 (455d3c66; suspected display-DPI difference); PDF export 214,951 B vs 300,158 B (4bcb1253) and 6,285,079 vs 6,285,092 B (e1e75309).
- **Genuine agent errors exist and are identifiable** from diffs. For Astra, 15 tasks are failures attributable to the agent with environment and checker working (class I in `ASTRA_ANALYSIS.md`, table in its section 4.1; 38 failed astra-new runs, 5.1 pp), for example: pivot tables placed one row too low (30e3e107), "hide N/A" done with conditional formatting instead of hiding rows (6054afcb), a chart claimed but absent from the saved file (3a7c8185), helper cells or an extra sheet rejected by a whole-table compare, with the charts present (347ef137), a secure SFTP chroot where the checker needs a user-writable home (5812b315; the literal checker weighs as much as the agent). Cases where the agent contributes but is not the dominant cause are classified elsewhere in `ASTRA_ANALYSIS.md`: magnifier not enabled on a desktop without the settings app (3ce045a0, class F), clone placed in a subfolder under an ambiguous instruction (acb0f96b, class G), a text answer to a state-graded question (59155008, class G; both models, 0 actions). Sonnet only: a refusal to rip a copyrighted song (8f080098).

### 3.3 Tasks nobody solves

83 tasks are never solved by any arm. Each has a hand-written note (task pages, `manual_notes.json`); grouped by the cause the evidence points to: old-infrastructure defects (Thunderbird profile 15, VS Code profile path 9, black desktop 4, `run_python` cwd/home 4) (32 tasks); live-site blocking, brittle live-site checkers or the clock rule (6); desktop handicap or suspected infrastructure persistence/fidelity (11); checker strictness or under-specified instructions (9); agent errors/limits/refusals (14); unverified (11). A task can be unsolved for several overlapping reasons; this is the dominant one found.

### 3.4 Old → new: tasks that flip (≥3 informative runs on each side)

8 tasks pass in the old arms (≥66%) and score 0 in the new ones; 29 do the opposite (10 Impress, 7 os, 4 GIMP, 3 Calc, 3 Writer, 1 vlc, 1 vscode; full lists in `SUMMARY.md`).

Regressions (verified difference, suspected mechanism):

- **GIMP configuration tasks** (7767eef2 theme, 7b7617bd undo levels, b148e375 layer name): old 3/3, 6/6, 3/3; new 0/10 each, for **both** models. The agents' GUI sequences are identical: sonnet5-old, task 7767eef2, performs Edit > Preferences > Theme > Light > OK (7 actions) and passes 3/3; sonnet5-new and astra-new perform the same sequence and fail 0/10; same for 7b7617bd. Hence the agents are not at fault. The checker reads `gimprc` after a `ctrl+q` postconfig; either the official postconfig does not take effect in this guest or the config lands elsewhere. **Resolved live 2026-10-19: the config lands elsewhere** (global `XDG_CONFIG_HOME` override in the guest image, section 3.5). Same family: d52d6308 (dock, `sessionrc`) and a746add2 (vignette, `action-history`), 0 passes in the new arms. These are class H in `ASTRA_ANALYSIS.md` (7 tasks, 35 failed astra-new runs).
- **Writer save** (3ef2b351 centre-align heading, b21acd93 line spacing, 6f81754e train-record dedup): old 4/4, 3/3, 3/3; new 0/5, 0/4, 0/5. The old agents press `ctrl+s` themselves (7 actions) in 3ef2b351; the new ones do 3 actions and rely on the official postconfig (`activate_window` + `ctrl+s`), which does not produce the saved file in this guest (**confirmed live 2026-10-19**: the "Confirm File Format" dialog is never answered, section 3.5). For 6f81754e and b21acd93 the save behaviour was not compared run by run.
- a4d98375 (lock screen) and 69acbb55 (project environment): solved in Phase 1 through `run_python`; the GUI-only protocol loses them.

Gains: tasks the old arms never solved (0 passes) and the new arms solve ≥66%. Their causes were not examined one by one; the likely ones are the removal of the Phase-1 `run_python`/HOME/profile defects and the larger step budget.

### 3.5 Phase 2 diagnostic checks without agent runs (2026-10-19)

*Codes in brackets refer to `BUG_REGISTER.md`, the single list of defects with their status.*

- **Evaluation lifecycle matches upstream (verified, code).** Upstream `091f5ef` (`lib_run_single.py`, `DesktopEnv.evaluate`) waits 20 s after the episode, runs the task's own `postconfig` through the SetupController, then the getters; it closes or flushes no application by itself. Our runners do the same (`protocol_wait(PRE_EVAL_WAIT_S)` = 20 s, then `osworld_eval._score` runs the postconfig with the pinned SetupController, then the pinned getters). So the class-H failures are not a harness lifecycle mismatch; the cause is in what the postconfig does inside our guest.
- **Writer save postconfig has no effect in our guest (verified, files and live; G2).** For `3ef2b351` the postconfig is `activate_window` + `ctrl+s`. In all 5 Sonnet 5 runs the `.docx` read before the postconfig and the one the checker read after it are byte-identical (same SHA, 15,990 bytes). Reproduced live on 2026-10-19: the official `ctrl+s` opens LibreOffice's "Confirm File Format" dialog ("Use Word 2007-365 Format?", with "Ask when not saving in ODF" ticked), which the postconfig never answers, so nothing is saved; a "Tip of the Day" dialog and the "first time running 7.3" bar show that LibreOffice starts on a fresh, unconfigured profile. 132 of the 369 tasks end with such a `ctrl+s` postconfig (xlsx 53, pptx 46, docx 29); it only matters in runs where the agent did not save by itself.
- **Application configuration is redirected away from where the checkers read it (verified live; G1).** The guest image sets `ENV XDG_CONFIG_HOME=/opt/osw_xdg_unused` globally (`Dockerfile.osworld`, added 2026-09-23 to stop Chrome refusing remote debugging on its default profile directory). Every application that follows the XDG convention therefore writes its configuration under `/opt/osw_xdg_unused/` (seen live: `GIMP/2.10/`, `libreoffice/4/user/`, `glib-2.0/settings/keyfile`), while the official getters read `~/.config/...` = `/home/user/.config/...`, which does not even exist for GIMP or LibreOffice. Live on `7767eef2`: GIMP launched by the task setup, the official `ctrl+q` postconfig quits it, no `gimprc` appears under `/home/user/.config`, the getter gets 404 and scores 0. Tasks unsolvable for any agent on this image: GIMP `7767eef2`, `7b7617bd`, `b148e375`, `d52d6308` (getter `gimp_config_file`) and `a746add2` (`~/.config/GIMP/2.10/action-history`); LibreOffice `0f84bef9`, `2cd43775`, `e1fc0df3`, `f178a4a9` (`registrymodifications.xcu`). All score 0 for both models on the new infrastructure; `7767eef2`, `7b7617bd`, `b148e375` passed 3/3 in Phase 1, whose image did not have the override. VS Code is not affected (its wrapper passes `--user-data-dir=/home/user/.config/Code`), nor is `gsettings` (agent and checker both go through the same keyfile).
- **Two settings tasks are unsolvable on this image (verified live; G3, G4).** `3ce045a0`: its checker compares the text-scaling factor with `bc`, which is not installed; with the right values set (1.25, magnifier on, factor 2.0) the official checker still prints "No text scaling enabled" and scores 0. `ec4e3f68`: the schema `org.gnome.shell` does not exist (no GNOME Shell), so neither the agent nor the checker can read or write the favourites. An audit of every command used by task setups and checkers against the live guest found `bc` as the only other missing binary.
- **Three settings tasks are solvable from a terminal (verified live with the official checker).** After the official setup, `a4d98375`, `f9be0997` and `bedcedc4` score 0 untouched and 1.0 after the `gsettings set` command(s) alone. These are the tasks where Astra's give-up is a genuine agent-side miss (15 failed astra-new runs).
- **`daytona_sdk` 0.196.0 works for provisioning, command execution, task setup and official scoring** (same live session); a full agent run was not part of the check.
- **DISPLAY mismatch: small measured impact (verified; G8).** The guest's X server is `:99` (`Dockerfile.osworld`, `start.sh`); the vendored official prompt says to use `DISPLAY=:0`. No task config, setup or checker references `DISPLAY`. Astra typed `DISPLAY=:0` in 56 of its 844 main-campaign runs (16 tasks, 34 failures), mostly on class-F settings tasks; on `a4d98375` the screenshot shows `gnome-control-center: command not found`, i.e. the program is absent and the display is irrelevant. Kept as a documented deviation; a fix needs a new guest image and would make later trees non-poolable with the main campaigns.
- **The settings tasks fail on a missing GNOME stack, not on the agent alone.** `gnome-control-center` is not installed in the guest (screenshot above; `apt-cache` in `bedcedc4`), while the official VM is a full Ubuntu GNOME desktop. Class F is therefore more an environment-fidelity gap than the "handicap + give-up" wording suggested; the agent-side part is limited to not trying `gsettings` on the five `gsettings`-graded tasks.

### 3.6 Fidelity correction and re-runs (summary; full records in `EXPERIMENTS.md`)

The guest defects of 3.5 that made tasks unsolvable for any agent (G1 configuration redirect, G2 LibreOffice format dialog, G3 missing `bc`; `BUG_REGISTER.md`) were corrected in a thin image layer, pkgfix3 (`EXPERIMENTS.md` X1), and the affected tasks re-run on it with both models, in separate trees never pooled with the main campaigns: gpt-6-astra 25/35 against 0/35 on 7 tasks (X2), Claude Sonnet 5 130/170 against 58/168 on 34 tasks (X3). Five Astra tasks go from 0/5 to 5/5; for Sonnet 5 the configuration-redirect tasks go from 0/40 to 34/40 and the save-dialog tasks from 45% to 74%. `d52d6308` stays 0/5 for both models (instruction/checker mismatch, class G) and `3ce045a0` becomes a genuine agent failure (Astra never tries `gsettings`). About 72 more Sonnet 5 runs pass on these tasks alone, roughly 5.6 points of its 1,288 informative runs: a large share of the gap to the published numbers came from the guest image. The main-campaign numbers are not recomputed with the re-runs.

## 4. Time, steps, tokens, cost (informative runs; medians)

| arm | wall s | agent s | calls | total input tokens | output tokens | cost per run | cost per pass |
|---|---|---|---|---|---|---|---|
| sonnet5-old | 61 | 57 | 14 | 637,168 | 2,413 | $0.24 | $0.60 |
| astra-old | 49 | — | 9 | 178,290 | 440 | $0.42 (est.) | $1.10 |
| sonnet5-new | 212 | 128 | 21 | 806,068 | 6,709 | $0.49 | $1.65 |
| astra-new | 132 | — | 7 | 109,151 | 981 | $0.38 (est.) | $0.71 |

Sonnet 5 new: passes take 194 s wall and $0.42 per run, failures 350 s and $1.09 (long failing runs hit the cap). Totals over informative runs: Sonnet 5 new $1,514 (CLI cost), Astra new $378 (estimated at the recorded list price), so cost per pass is $1.65 vs $0.71, with the caveat that the two costs are of a different kind. New-infrastructure agents work 3-4× longer per run than in Phase 1 (1080p screenshots, 100-step budget, single-tool surface).

Run-to-run consistency (tasks with ≥2 valid runs): sonnet5-new 149 all-pass / 57 mixed / 54 all-fail (22% flaky); astra-new 93 / 27 / 33 (18% flaky).

## 5. What this does and does not support

- Supported (verified): on the new infrastructure the two models are equal within noise on common tasks; the old infrastructure had defects that explain a large part of its lower scores (VS Code profile path, Thunderbird profile, `run_python` cwd, evaluator errors, black desktop for Astra); the old campaigns' recorded verdicts contain runs that are not agent verdicts; the new infrastructure also regressed on some tasks (GIMP configuration, Writer save) that the same agent procedure passes in Phase 1.
- Supported with caveats: Astra's higher give-up rate on feasible tasks and its failure to fall back to a terminal on a GUI-less desktop; Sonnet 5's step-cap exhaustion on long tasks.
- Not supported: any claim about replicating the published OSWorld-Verified numbers (coverage 43-72% of tasks, environment handicaps, the 361×5 protocol incomplete); a model ranking from the old infrastructure; the mechanisms of the GIMP/Writer regressions until reproduced in the VM (**reproduced and corrected on 2026-10-19**, sections 3.5-3.6; the claim is now supported).

## 6. Pointers

`BUG_REGISTER.md` (all defects with status), `EXPERIMENTS.md` (one record per experiment: pkgfix3 re-runs, Phase 3 arms), `ASTRA_ANALYSIS.md` (task-by-task Astra failure analysis), `ASTRA_IMPROVEMENT_RESEARCH.md` (interventions and the experiment decision, section 6), `SUMMARY.md` (all tables), `tables/` (csv: runs, task matrix, timing, by bucket, failures by checker), `tasks/<bucket>/<id>.md` (one cross-arm page per task with per-run evidence), `METHODOLOGY.md` (definitions, label verification, limits), `manual_notes.json` (105 hand-written task notes), `campaign_analysis.py` (regenerates everything).
