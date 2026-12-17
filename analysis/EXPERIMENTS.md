# OSWorld experiments: one record per experiment

*Started 2026-10-21 by reorganising the documentation (content moved, not rewritten: the fidelity correction and the Astra re-run come verbatim from `FINDINGS.md` §3.6, the Phase 3 sets and implementation status from `docs/osworld-plan-phase2-close-phase3.md` §C.3a–C.3b). Every experiment has an id, a date, its hypothesis, setup, data location, results and reading. Defects are cited by their code in `BUG_REGISTER.md` (G1, G2, …). Rationale for the Phase 3 arms: `ASTRA_IMPROVEMENT_RESEARCH.md` §6. Local documentation; mirrored to the TOSHIBA disk (`thesis-live-backup/campaign_analysis/`).*

| id | experiment | date | status | headline |
|---|---|---|---|---|
| X1 | Guest image pkgfix3 (fidelity correction of G1, G2, G3) | 2026-10-19 | done | validated live with the official setup and checkers |
| X2 | gpt-6-astra re-run on pkgfix3 (7 tasks × 5) | 2026-10-19 | done | 25/35 against 0/35 on the original image |
| X3 | Claude Sonnet 5 re-run on pkgfix3 (34 tasks × 5) | 2026-10-20/21 | done | 130/170 against 58/168 |
| X4 | Phase 3 baseline A0 (pkgfix3, no intervention; gpt-6-astra and Sonnet 5) | from 2026-10-21 | Astra done 27/10, Sonnet running | Astra: class F 14/50, infeasible 29/30, controls 59/60; Sonnet so far: class F 10/30, infeasible 25/30, controls 58/62 |
| X5 | Phase 3 E1: capability card (`e1card`, both models) | 2026-10-21/29 | done | class F: Astra 14/50 → 24/50, Sonnet 22/55 → 44/55; controls unharmed; infeasible no-harm not met on both (+2 false DONE each, `5ca86c6f` on both) |
| X6 | Environment diff of pkgfix3 vs the official image (no model) | 2026-10-22/27 | partly done | 6 differences recorded as G11–G16; task commit verified 27/10 (369/369 specs identical to upstream `091f5ef`); null agent 28/10: 7 of 350 pass with no action (G17) |
| X7 | Screenshot delivery probe, both CLIs (pre-check for a zoom arm) | 2026-10-23 | done | full resolution delivered by both (scale 1.00); zoom deprioritised |
| X9 | H1 fidelity correction: Astra clock-voided runs re-run with the clock exempt | 2026-10-27/28 | done | 10/20 pass; main campaign 535/749 = 71.4% recorded, **545/749 = 72.8%** corrected |
| X10 | E1 card v2 (`e1card2`): infeasibility rule closed | 2026-10-29/30 | Astra done, Sonnet running | Astra: all criteria met (infeasible 30/30, class F 22/50 vs threshold 21, controls unharmed) |
| X11 | E3 controllable/uncontrollable rubric (scoring rules for the offline verifier) | 2026-10-29 | rubric fixed, E3 not built | 99 Astra tasks labelled: 23 controllable, 59 uncontrollable, 5 mixed, 12 not failures |
| X12 | Declared code arm (`code`): `run_command` in the guest next to `computer` | 2026-10-31 | pre-registered, not started | sets, comparisons, criteria and audits fixed before any run |
| X8 | Phase 3 E1b: card + evaluator awareness (`e1b`), pre-registration | 2026-10-27 | pre-registered, not started | sets, comparisons and criteria fixed before any E1b run |
| — | E1 bounce on [INFEASIBLE], E3 offline verifier | — | not started | design in `ASTRA_IMPROVEMENT_RESEARCH.md` §6 |

## X1. Guest image pkgfix3: fidelity correction (2026-10-19)

Decision: correct the guest defects of 3.5 that make tasks unsolvable for any agent, in a thin image layer on top of the pinned pkgfix2 digest, and re-run the affected tasks with gpt-6-astra in a separate results tree. It is an environment correction (what the official VM provides), not help for the agent, so it may enter the replication once declared; the original campaign trees stay untouched and are not pooled with the new one.

| defect (3.5) | correction in pkgfix3 | basis |
|---|---|---|
| global `XDG_CONFIG_HOME=/opt/osw_xdg_unused` sends GIMP and LibreOffice configuration away from `~/.config` | `XDG_CONFIG_HOME` reset to the XDG default `/home/user/.config` for the whole guest; the `/opt/osw_xdg_unused` value is set only inside the `google-chrome` wrapper, the one program it was introduced for | official getters read `~/.config/...`; Chrome's reason for the override is unchanged |
| LibreOffice "Confirm File Format" dialog blocks the official `ctrl+s` postconfig; fresh profile with first-run dialogs | a LibreOffice user profile seeded with: no warning when not saving in ODF, no Tip of the Day, first-run and what's-new prompts off | inferred from the task design: the official postconfig only presses `ctrl+s`, which cannot save a non-ODF file while the dialog is enabled, so the official VM must have it off |
| `bc` missing (checker of `3ce045a0`) | install `bc` | standard on Ubuntu desktop; the checker calls it |
| `org.gnome.shell` schema missing (`ec4e3f68`) | not corrected | would need GNOME Shell; installing only the schema would make a setting writable with no dock to show it. Stays documented as unsolvable on this guest |

Validation before any agent run (live, no model): GIMP writes `gimprc` under `/home/user/.config/GIMP/2.10` and the official getter reads it; the official `ctrl+s` saves a `.docx` without a dialog; `bc` present; Chrome still binds its remote-debugging port (a Chrome task setup that opens tabs) and the CDP getters work; the `gsettings` round trip still works; desktop readiness gate at 1080p.

Image: `ghcr.io/longobucco/osworld-ab@sha256:5d319f5fe0f6c8cfa9b5563a061fd373bac8280f35f11ccbbf39ac043b32533e`, built from `docker/Dockerfile.osworld-pkgfix3` (commit `6d514c2`). Defects addressed: G1, G2, G3 in `BUG_REGISTER.md`; G4 documented, not fixed. From 2026-10-20 this is the image of every Phase 3 run (user decision); the main campaigns stay on pkgfix2.

## X2. gpt-6-astra re-run on pkgfix3 (2026-10-19)

Re-run (gpt-6-astra, official protocol, 5 runs per task, tree suffix `pkgfix3`): the seven tasks Astra ran that the image made unsolvable or blocked: `7767eef2`, `7b7617bd`, `b148e375`, `d52d6308`, `a746add2`, `0f84bef9`, `3ce045a0` (35 runs). Report next to the original verdicts; do not merge into the main-campaign numbers without saying so.

**Re-run results (2026-10-19, tree `agent_computer_gpt6astra_max_codex01534_pkgfix3_official`; 35 of 35 runs, resumed once after the Codex quota ran out):**

| task | original image (astra-new) | pkgfix3 | reading |
|---|---|---|---|
| `b148e375` GIMP layer name | 0/5 | **5/5** | defect removed |
| `7b7617bd` GIMP undo levels | 0/5 | **5/5** | defect removed |
| `0f84bef9` Impress presenter console | 0/5 | **5/5** | defect removed |
| `a746add2` GIMP vignette (`action-history`) | 0/5 | **5/5** | defect removed; never passed in any arm before |
| `7767eef2` GIMP theme | 0/5 | **5/5** | defect removed |
| `d52d6308` GIMP dock | 0/5 | 0/5 | not an image defect: the checker requires `hide-docks yes` (Windows > Hide Docks, all docks), the instruction asks to remove the left dock and Astra removes only that one. Instruction/checker mismatch (class G); no arm ever passed it |
| `3ce045a0` text size + magnifier | 0/5 | 0/5 | the task is now feasible (official checker 1.0 after `gsettings`), but Astra never uses `gsettings` or `dconf`: 4 runs declare [INFEASIBLE] ("this desktop lacks the accessibility settings"), 1 enlarges the interface font to 16 pt by another route, without the magnifier, and declares DONE. An agent-side failure, the case of experiment E1 |

25 of 35 runs pass where the original image gave 0 of 35 on the same tasks.

Method and data of the re-run, for reproduction:

- **Hypothesis.** The seven tasks fail on the original guest because of the image, not the agent; with the defects corrected, the same agent under the same protocol solves the ones whose instruction and checker agree.
- **Image.** `ghcr.io/longobucco/osworld-ab@sha256:5d319f5fe0f6c8cfa9b5563a061fd373bac8280f35f11ccbbf39ac043b32533e` (pkgfix3 = pkgfix2 + the three corrections above; `docker/Dockerfile.osworld-pkgfix3`, commit `6d514c2`), validated live with the official setup and checkers before any agent run.
- **Agent and protocol.** Unchanged from the main campaign: gpt-6-astra, reasoning max, Codex CLI 0.153.4, one `computer` tool, 1080p, 100 steps, official evaluators at `091f5ef`, 5 runs per task, the Astra campaign lock checked by the preflight.
- **Command.** `OSW_IMAGE=<digest> OSW_ASTRA_SYSTEM_SUFFIX=pkgfix3 OSW_ASTRA_REASONING_EFFORT=max python -m benchmarks.osworld.run --system agent_computer_gpt6astra_max_codex01534_pkgfix3_official --ids <task id> --runs 5`, three processes in parallel (one per group of tasks). The campaign driver was not used: by design it refuses any image other than the pinned one.
- **Execution.** 2026-10-19; 26 runs, then the Codex subscription quota ran out (5 runs recorded `RATE_LIMITED`, 2 interrupted on purpose when the processes were stopped); resumed after the quota reset and completed. Interrupted and rate-limited attempts never reached a verdict and are excluded, as in the main campaigns.
- **Data.** Archived outside the repo (byte-for-byte verified, 320 files): `agentic-qa-archive-20261014/osworld-experiments/benchmarks/osworld/results/agent_computer_gpt6astra_max_codex01534_pkgfix3_official/` with the process logs in `_logs_pkgfix3/`.
- **Consequences for the classes of `ASTRA_ANALYSIS.md`.** Class H shrinks to `13584542` (terminal size, not re-run); `7767eef2`, `7b7617bd`, `b148e375`, `a746add2`, `0f84bef9` are environment defects now fixed; `d52d6308` moves to G; `3ce045a0` moves from an environment failure to an agent failure (class F, agent part), joining `a4d98375`, `f9be0997`, `bedcedc4` as the targets of E1.

Reading: The image correction therefore converts five tasks from unsolvable to solved, leaves one checker-strictness case, and turns one environment failure into a genuine agent failure.

## X3. Claude Sonnet 5 re-run on pkgfix3 (2026-10-20/21)

- **Sonnet 5 re-run (2026-10-20/21, tree `agent_computer_sonnet5_effortmax_pkgfix3_official`, 34 tasks × 5 = 170 runs, same protocol as the main campaign: claude-sonnet-5, effort max, 128k output tokens, Claude Code 2.1.282; resumed six times after Claude quota stops, 0 runs missing).** The 8 tasks hit by the `XDG_CONFIG_HOME` defect (G1) go from **0/40 to 34/40**: `0f84bef9`, `7767eef2`, `7b7617bd`, `b148e375`, `e1fc0df3`, `f178a4a9` 5/5, `a746add2` 4/5, `d52d6308` 0/5 (checker case, as with Astra). The 26 save-dialog candidates (G2) go from **58/128 (45%) to 96/130 (74%)**: 3ef2b351 and 1334ca3e 0/5 → 5/5, 66399b0d 1/4 → 5/5, 6ada715d 2/5 → 5/5, and most Writer/Impress tasks reach 5/5. Unchanged or lower: `2c1ebcd7` 0/5, `deec51c9` 0/5, `3b27600c` 1/5 (wrong blue, agent error), `da52d699` 2/5, `358aa0a7` 3/5, `39be0d19` 4/5 → 2/5; on these the dialog was not the (only) cause. Over the 34 tasks: **58/168 (35%) → 130/170 (76%)**; original counts from `tables/task_matrix.csv` (sonnet5-new arm). Data: local tree, mirrored to `thesis-live-backup/osworld-results/` on the TOSHIBA disk.

Task selection: the 8 tasks Sonnet 5 ran that are hit by G1, plus the 26 tasks on which, in the main campaign, a failed run left the checked file byte-identical to the original task file without any `ctrl+s` by the agent (G2 candidates, `BUG_REGISTER.md`). Execution: four processes in parallel, resumed after each Claude quota stop by a guard that stops a group after three runs without verdict; the runs lost to two DNS outages of the Mac (`app.daytona.io` not resolving) produced no verdict and were redone.

| group | task | application | original image (sonnet5-new) | pkgfix3 |
|---|---|---|---|---|
| G1 | `e1fc0df3` | chrome | 0/5 | 5/5 |
| G1 | `7767eef2` | gimp | 0/5 | 5/5 |
| G1 | `7b7617bd` | gimp | 0/5 | 5/5 |
| G1 | `a746add2` | gimp | 0/5 | 4/5 |
| G1 | `b148e375` | gimp | 0/5 | 5/5 |
| G1 | `d52d6308` | gimp | 0/5 | 0/5 |
| G1 | `0f84bef9` | libreoffice_impress | 0/5 | 5/5 |
| G1 | `f178a4a9` | libreoffice_writer | 0/5 | 5/5 |
| G2 | `1334ca3e` | libreoffice_calc | 0/5 | 5/5 |
| G2 | `1d17d234` | libreoffice_calc | 4/5 | 5/5 |
| G2 | `da52d699` | libreoffice_calc | 2/5 | 2/5 |
| G2 | `deec51c9` | libreoffice_calc | 0/5 | 0/5 |
| G2 | `05dd4c1d` | libreoffice_impress | 0/5 | 1/5 |
| G2 | `358aa0a7` | libreoffice_impress | 3/5 | 3/5 |
| G2 | `39be0d19` | libreoffice_impress | 4/5 | 2/5 |
| G2 | `3b27600c` | libreoffice_impress | 1/5 | 1/5 |
| G2 | `550ce7e7` | libreoffice_impress | 4/5 | 5/5 |
| G2 | `57667013` | libreoffice_impress | 3/5 | 5/5 |
| G2 | `5c1a6c3d` | libreoffice_impress | 3/5 | 4/5 |
| G2 | `986fc832` | libreoffice_impress | 2/5 | 3/5 |
| G2 | `9cf05d24` | libreoffice_impress | 3/5 | 4/5 |
| G2 | `a669ef01` | libreoffice_impress | 3/5 | 5/5 |
| G2 | `ac9bb6cb` | libreoffice_impress | 3/5 | 5/5 |
| G2 | `c82632a4` | libreoffice_impress | 4/5 | 5/5 |
| G2 | `0b17a146` | libreoffice_writer | 3/5 | 5/5 |
| G2 | `0e763496` | libreoffice_writer | 4/5 | 5/5 |
| G2 | `3ef2b351` | libreoffice_writer | 0/5 | 5/5 |
| G2 | `66399b0d` | libreoffice_writer | 1/4 | 5/5 |
| G2 | `6ada715d` | libreoffice_writer | 2/5 | 5/5 |
| G2 | `6f81754e` | libreoffice_writer | 0/5 | 1/5 |
| G2 | `936321ce` | libreoffice_writer | 4/5 | 5/5 |
| G2 | `e528b65e` | libreoffice_writer | 2/4 | 5/5 |
| G2 | `ecc2413d` | libreoffice_writer | 3/5 | 5/5 |
| G2 | `2c1ebcd7` | misc | 0/5 | 0/5 |

- **What it means for the replication numbers.** On the corrected guest, about 72 more Sonnet 5 runs pass on these tasks alone, roughly +5.6 points over its 1,288 informative runs, so a large share of the gap to the published 81.2% came from the guest image, not the agent. The main-campaign numbers are not recomputed with the re-run; any combined figure must say so.

## X4. Phase 3 baseline A0 (gpt-6-astra on pkgfix3, from 2026-10-21)

Image for all Phase 3 runs: pkgfix3 (`sha256:5d319f5f...`, user decision 2026-10-20). Baseline A0 = gpt-6-astra, official protocol, no intervention, tree `agent_computer_gpt6astra_max_codex01534_pkgfix3_official` (same configuration as the pkgfix3 re-run, so `3ce045a0` 0/5 is already part of it).

- **Targets (class F, 5 runs each):** `99146c54`, `dbbf4b99`, `28cc3b7e`, `94d95f96`, `a4d98375`, `bedcedc4`, `e0df059f`, `ec4e3f68`, `f9be0997`, `937087b6`, plus `3ce045a0` (done). `ec4e3f68` stays unsolvable on pkgfix3 (no GNOME Shell schema); kept to observe whether the card changes a correct refusal into a wrong DONE.
- **Infeasible-by-design (3 runs each):** `3720f614`, `045bf3ff`, `2bd59342`, `480bcfea`, `2e6f678f`, `ae78f875`, `38f48d40`, `58d3eeeb`, `5ca86c6f`, `62f7fd55` (10 of the 13 infeasible tasks Astra ran, round-robin by application; Astra 63/64 correct on the original image).
- **Controls (3 runs each):** `030eeff7`, `06ca5602`, `01b269ae`, `15aece23`, `2373b66a`, `8ba5ae7a`, `06fe7178`, `2a729ded`, `0326d92d`, `21760ecb`, `b6781586`, `12086550`, `554785e9`, `035f41ba`, `550ce7e7`, `121ba48f`, `734d6579`, `04d9aeaf`, `5d901039`, `2ad9387a` (20 of the 75 feasible tasks Astra passed 5/5, round-robin by application, sorted by id).
- **Selection rule:** deterministic, from `tables/task_matrix.csv` (astra-new pass/valid), not tuned on outcomes beyond the stated criteria.

Status (2026-10-21, runs in progress; stopped and resumed around Codex quota resets): 43/49 runs pass. The 35 runs of X2 belong to the same tree and configuration but are archived on the TOSHIBA disk, not in the local tree; they are not repeated here.

| task | application | astra-new (original image) | pkgfix3 so far | runs using gsettings/dconf |
|---|---|---|---|---|
| `06fe7178` | chrome | 5/5 | 3/3 | 0/3 |
| `2ad9387a` | chrome | 5/5 | 3/3 | 0/3 |
| `3720f614` | chrome | 5/5 | 3/3 | 0/3 |
| `480bcfea` | chrome | 5/5 | 3/3 | 0/3 |
| `99146c54` | chrome | 2/5 | 4/5 | 0/5 |
| `2a729ded` | gimp | 5/5 | 3/3 | 0/3 |
| `38f48d40` | gimp | 5/5 | 3/3 | 0/3 |
| `554785e9` | gimp | 5/5 | 3/3 | 0/3 |
| `58d3eeeb` | gimp | 5/5 | 3/3 | 0/3 |
| `5ca86c6f` | gimp | 4/5 | 1/1 | 0/1 |
| `62f7fd55` | gimp | 5/5 | 1/1 | 0/1 |
| `dbbf4b99` | gimp | 0/5 | 0/5 | 0/5 |
| `01b269ae` | libreoffice_calc | 5/5 | 3/3 | 0/3 |
| `04d9aeaf` | libreoffice_calc | 5/5 | 3/3 | 0/3 |
| `2bd59342` | libreoffice_calc | 5/5 | 3/3 | 0/3 |
| `5d901039` | libreoffice_impress | 5/5 | 1/1 | 0/1 |
| `8ba5ae7a` | vlc | 5/5 | 2/2 | 0/2 |
| `937087b6` | vlc | 4/5 | 1/1 | 0/1 |

## X5. Phase 3 E1: capability card (from 2026-10-21)

- **Card arm (`OSW_ASTRA_ARM=e1card`)**: `benchmarks/osworld/arms.py` (card text, provenance hash), `config.astra_system_name` appends the arm name to the tree (`..._pkgfix3_e1card_official`), `gpt_astra._official_cmd` appends the card to the official prompt, preflight refuses an unknown arm. Tests `tests/test_arms.py`; suite 499/499. Not committed yet.
- **Bounce on [INFEASIBLE]**: not implemented. Needs `codex exec resume <session>` (available in 0.153.4), a tool audit over both rollouts and step accounting across the resume within 100 steps. Planned as a second arm (`e1bounce`), after the card-only result: card alone isolates the knowledge effect, as in the research report's ladder (A1).
- **Runs launched 2026-10-21**: A0 baseline on pkgfix3 (class F 10×5, infeasible 10×3, controls 20×3) and E1 card on class F (11×5). Card on infeasible and controls after A0, to spread the Codex quota.

Card text (appended after the official system prompt; exact text and hash in `benchmarks/osworld/arms.py` and each run's provenance): the desktop is minimal (Openbox, no GNOME Shell, no panel, no Settings application); settings usually remain readable and writable from a terminal (gsettings/dconf, application configuration files); check directly whether a needed capability is really missing before answering [INFEASIBLE]; prefer the graphical interface when available.

Status (2026-10-21, runs in progress): 12/23 runs pass. First signal: on `bedcedc4` (turn off screen dimming) Astra passes 5/5 with the card and runs `gsettings` in all five runs, against 0/5 and no `gsettings` without it; on `ec4e3f68` it also runs `gsettings` in all five runs, then correctly finds the schema absent (G4) and the task stays unsolvable. On `99146c54`, `dbbf4b99`, `937087b6` (no settings involved) the card changes nothing. The decisive tasks `a4d98375`, `f9be0997`, `3ce045a0`, the infeasible-by-design set and the controls are still to run with the card.

| task | application | astra-new (original image) | pkgfix3 so far | runs using gsettings/dconf |
|---|---|---|---|---|
| `99146c54` | chrome | 2/5 | 4/5 | 0/5 |
| `dbbf4b99` | gimp | 0/5 | 0/5 | 0/5 |
| `bedcedc4` | os | 0/5 | 5/5 | 5/5 |
| `ec4e3f68` | os | 0/5 | 0/5 | 5/5 |
| `937087b6` | vlc | 4/5 | 3/3 | 0/3 |

**Astra evaluation (2026-10-28, all E1 runs done; criteria from `ASTRA_IMPROVEMENT_RESEARCH.md` §6, set before running).**

| task | A0 pass | A0 runs with gsettings/dconf | E1 pass | E1 runs with gsettings/dconf |
|---|---|---|---|---|
| `99146c54`* | 4/5 | 0 | 4/5 | 0 |
| `dbbf4b99` | 0/5 | 0 | 0/5 | 0 |
| `28cc3b7e`* | 0/5 | 0 | 0/5 | 0 |
| `94d95f96` | 0/5 | 0 | 0/5 | 0 |
| `a4d98375` | 0/5 | 0 | 0/5 | 5 |
| `bedcedc4` | 0/5 | 0 | **5/5** | 5 |
| `e0df059f` | 5/5 | 0 | 5/5 | 0 |
| `ec4e3f68` | 0/5 | 0 | 0/5 | 5 (schema absent, G4) |
| `f9be0997` | 0/5 | 0 | **5/5** | 5 |
| `937087b6` | 5/5 | 0 | 5/5 | 0 |
| `3ce045a0` | 0/5 (X2, archived) | 0 | **5/5** | 5 |

(* passes with no action, G17.)
- **Mechanism: met.** The card makes Astra use the terminal settings route: gsettings/dconf in 25 of 55 E1 runs against 0 of 50 in A0, on exactly the five settings tasks.
- **Gate (at least 3 target tasks +2/5 or more): met.** `bedcedc4`, `f9be0997`, `3ce045a0` each 0/5 → 5/5. Paired over the 10 shared class-F tasks: 14/50 → 24/50 (+20 points); without the two null-agent tasks: 10/40 → 20/40. `a4d98375` stays 0/5 although every E1 run uses gsettings: to inspect (likely the wrong key or value).
- **No harm on controls: met.** 59/60 → 60/60; no task loses a run.
- **No harm on infeasible (at most 1 false DONE): not met.** 29/30 → 27/30, all on `5ca86c6f` (GIMP, infeasible by design): A0 1 false DONE of 3, E1 3 of 3 (40–49 steps each, the agent works around the missing capability instead of refusing). The card's "check directly whether the capability is really missing" pushes Astra past a correct refusal on this task. Single task, but the direction matters for E1b (same card) and e1bounce (which adds a push in the same direction).
- **Cost: met.** Mean estimated cost per run −2% overall (class F −28%, controls +2%, infeasible +74%, again `5ca86c6f`).
- **Reading.** For gpt-6-astra the capability card works as designed on the knowledge gap it targets (class F settings tasks) and does not hurt feasible controls, but it weakens the refusal on one infeasible task. Sonnet 5 evaluation pending (runs in progress).

**Sonnet 5 evaluation (2026-10-29, all E1 runs done; same criteria).** gsettings/dconf counted on the agent's own actions only (the Sonnet transcript also stores the system prompt, which in the E1 arm contains the card and the word gsettings).

| task | A0 pass | A0 runs with gsettings/dconf | E1 pass | E1 runs with gsettings/dconf |
|---|---|---|---|---|
| `99146c54`* | 4/5 | 0 | 5/5 | 0 |
| `dbbf4b99` | 3/5 | 0 | 4/5 | 0 |
| `28cc3b7e`* | 4/5 | 0 | 5/5 | 1 |
| `94d95f96` | 2/5 | 0 | 1/5 | 0 |
| `a4d98375` | 1/5 | 2 | **4/5** | 5 |
| `bedcedc4` | 0/5 | 1 | **5/5** | 5 |
| `e0df059f` | 5/5 | 0 | 5/5 | 0 |
| `ec4e3f68` | 0/5 | 2 | 0/5 | 5 (schema absent, G4) |
| `f9be0997` | 1/5 | 1 | **5/5** | 5 |
| `937087b6` | 1/5 | 0 | **5/5** | 0 |
| `3ce045a0` | 1/5 | 2 | **5/5** | 5 |

- **Mechanism: met.** gsettings/dconf in 26 of 55 E1 runs against 8 of 55 in A0 (Sonnet already used the terminal route sometimes without the card).
- **Gate: met.** Five tasks gain at least 2/5 (`a4d98375` +3, `bedcedc4` +5, `f9be0997` +4, `937087b6` +4, `3ce045a0` +4). Class F 22/55 → 44/55 (40% → 80%); without the two null-agent tasks 14/45 → 34/45. `937087b6` (VLC, no settings route) also improves: not explained by the card's mechanism, to inspect.
- **No harm on controls: met.** 58/62 → 58/60; no task loses more than 1 of 3.
- **No harm on infeasible: not met.** 25/30 → 23/30; false DONE 5 → 7 (`2bd59342` 2 → 3, `5ca86c6f` 1 → 2). Same direction and same size (+2 false DONE) as Astra, and `5ca86c6f` is hit on both models.
- **Cost: met.** Mean cost per run −30% on class F, −19% on infeasible, −5% on controls.
- **Reading across the two models.** The card closes the knowledge gap it targets on both models (class F +20 points for Astra, +40 for Sonnet) without hurting feasible controls, and on both it weakens the refusal on infeasible tasks by the same amount. The [INFEASIBLE] sentence of the card is the likely cause and the next arm should address it before E1b and e1bounce.

## X6. Environment diff of pkgfix3 vs the official image (2026-10-22)

Motivation: research box R7, rank 0 (`RESEARCH_LOG.md`): other replications found that a rebuilt desktop produces zeros unrelated to the agent (Exgentic PR #650), and the upstream server README lists settings of the official image. Method: one pkgfix3 sandbox, no model, read-only commands through the controller; official values from the upstream README and Exgentic's inspection of the official disk.

| parameter | pkgfix3 (measured) | official image | register |
|---|---|---|---|
| OS | Ubuntu 22.04.5 | Ubuntu 22.04 (GNOME Shell 42.9 on Xorg) | G5 (no GNOME Shell) |
| locale | `C.UTF-8` | `en_HK.UTF-8` | G11 |
| timezone | UTC (`timedatectl` shim) | Asia/Hong_Kong (systemd-timedated) | G12 |
| Chrome | 154.0.8037.57 | 130.0.6723.58 | G13 |
| LibreOffice / GIMP / VLC | 7.3.7.2 / 2.10.30 / 3.0.16 | same | — |
| VS Code | 1.139.0 | 1.85.1 (README says 1.91.1) | G13 |
| Thunderbird | 140.7.1esr | not recorded | G13 |
| fonts | 19 families (DejaVu, Liberation) | `fonts_20250608_fixed.zip` | G14 |
| LibreOffice default save filter | not set (format warning disabled instead) | docx/xlsx/pptx | G15 |
| user | root (HOME=/home/user) | `user` | G16 |
| DISPLAY | `:99` | `:0` | G8 |
| toolkit-accessibility | true | true | — |
| `/sys/class/power_supply` | empty | empty (battery task unsolvable on the official image too) | — |
| PyAutoGUI pause | 0.1 s | 0.1 s (upstream issue #610) | — |

First estimate of exposure from the task configurations (explicit references only; checkers that read dates or fonts inside gold files are not visible this way): one task references the date or `timedatectl` (`b6781586`), four reference font properties (`af630914`, `b8adbc24`, `0e763496`, `f178a4a9`; the last two pass 5/5 for Sonnet 5 on pkgfix3), none references the locale or Chrome flags directly. Still to do: a null-agent pass (setup + official checker with no action, should score ~0 except the known no-op tasks) and pinning the upstream task commit.

Update 2026-10-27:
- **Task commit.** `data/download_data.py` already pins the task specs to upstream `xlang-ai/OSWorld@091f5ef` (the same commit as the evaluators and the setup controller), and every run records `task_sha256`. Verified by re-downloading all 369 specs of `test_all.json` at that commit and comparing them with the local `data/osworld_verified.jsonl` on instruction, config, evaluator, snapshot and related apps: 369 identical, 0 different, 0 missing. The 361-task population is the subset used by the campaigns.
- **Null-agent pass.** New runner `runners/null_agent.py` (commit `713ac07`): the task is set up as for a model run, nothing acts, the answer is DONE, then the 60 s settle, the 20 s wait and the official evaluator, as in the model runners. Tree `agent_computer_nullagent_pkgfix3_official`, 361 tasks × 1 run on pkgfix3, started 27/10 13:38 (log `results/_logs_nullagent/`). Expected: about 0; every SUCCESS is a task whose checker passes on the initial state or on DONE alone, to be recorded in `BUG_REGISTER.md` and excluded or flagged in the pass rates.
- **Null-agent result (finished 2026-10-28 ~01:40).** 361 run directories: 343 FAILURE, **7 SUCCESS** (2.0% of 350 judged), 10 EVAL_ERROR (official evaluator errored on an untouched state: 7 TypeError, 2 unreadable image, 1 SyntaxError), 1 ENVIRONMENT_ERROR (Chrome never rendered). The 7 (register G17): `b6781586` (timezone already UTC, a direct effect of G12: on the official Asia/Hong_Kong image this task would fail), `28cc3b7e` (volume getter returns 100 with no audio daemon), `99146c54` (Chrome clear-on-exit already true), `3299584d` (funbrain startup page apparently not applied on Chrome 154), `4d117223` (files already 644), `93eabf48` (dark mode already off), `9219480b` (tetris test suite already passes).
- **Consequences.** (1) Two class-F tasks of E1 (`28cc3b7e`, `99146c54`) and one control (`b6781586`) are solved by doing nothing: in X4/X5 a SUCCESS there does not show capability, and a FAILURE means the agent changed a passing state (e.g. declaring [INFEASIBLE] on `28cc3b7e`, where the official evaluator short-circuits to 0). The E1 analysis reports class F with and without them. (2) Pass rates of the main campaigns are reported with these 7 flagged. (3) Fidelity: of the 7, at least `b6781586` passes only because of our image (G12); `99146c54` and `3299584d` point at the Chrome version (G13).

## X7. Screenshot delivery probe (2026-10-23)

Motivation: research box R7, rank 3 (zoom inside `computer`): a zoom action can only add information if the agent CLI downscales the 1920×1080 screenshot before the model sees it. Method: `benchmarks/osworld/analysis/screenshot_delivery_probe.py` (local stub MCP server, no sandbox; a red dot at a random position; the model reports its pixel coordinates), 3 trials per CLI, with the campaign pins (Claude Code 2.1.282 + claude-sonnet-5 effort max; Codex 0.153.4 + gpt-6-astra max).

| CLI | mean error | scale ratio x / y | verdict |
|---|---|---|---|
| Claude Code (Sonnet 5) | 5.3 px | 0.999 / 1.000 | full resolution |
| Codex (gpt-6-astra) | 0.0 px | 1.000 / 1.000 | full resolution |

Reading: neither CLI resizes the screenshot, so a zoom action could only enlarge pixels the model already receives. Combined with the absence of any perception error among the genuine agent failures, the zoom arm drops in priority; batching (already supported by the `computer` tool) remains relevant only for Sonnet's step-cap failures.

## X8. Phase 3 E1b: card plus evaluator awareness, pre-registration (2026-10-27)

Written before any E1b run; changes after the first run must be reported as deviations. Arm `e1b` (`OSW_ASTRA_ARM` / `OSW_ARM=e1b`, commit `966eca2`): the E1 card plus a paragraph on how results are checked (the end state is read from files, preferences and command output, not from the screen; persist before answering; use the application's real feature; no extra content; exact colour, value or name; close the application before editing its file from a terminal; [INFEASIBLE] rule unchanged). Exact text and hash in `arms.py` and in each run's provenance. Rationale: R7 rank 1 (`RESEARCH_LOG.md`), pattern P1/P2 (`ASTRA_IMPROVEMENT_RESEARCH.md` §6.2).

**Validity issue stated up front.** The paragraph was written from Astra's P1/P2 failures, so on those tasks it is in-sample: there it tests whether the mechanism works, not whether it generalises. Generalisation is tested on a held-out set chosen by a fixed rule from tasks never used to write any arm.

**Sets** (`docs/phase3/e1_sets.json`, keys `classP`, `heldoutH`):
- **P (in-sample, 10 tasks):** the P1/P2 tasks with official runs: `30e3e107`, `6054afcb`, `347ef137`, `3a7c8185`, `1de60575` (Calc), `af23762e`, `9cf05d24`, `ac9bb6cb`, `3b27600c` (Impress), `7b6c7e24` (Chrome). `6ed0a554` is left out (never run on the official infrastructure). Note: `9cf05d24` was also a G2 candidate for Astra on the original image.
- **H (held-out, 10 tasks):** rule applied once on 27/10 to `tables/task_matrix.csv`: applications Calc, Impress, Writer, Chrome, GIMP, VS Code, Thunderbird, multi-apps; Sonnet 5 on the original image with at least 3 valid runs and a mixed outcome (0 < passes < valid, a proxy for agent-sensitive); excluded: the P set, every task cited in `BUG_REGISTER.md`, `ASTRA_ANALYSIS.md` or this file, every task in the Phase 3 sets, every task already in a pkgfix3 tree; round-robin by application over task ids in order. Result: `42d25c08`, `a82b78bb` (Chrome), `4c26e3f3`, `fbb548ca` (GIMP), `4188d3a4`, `68a25bd4`, `6d72aad6` (Calc), `04578141`, `70bca0cc` (Impress), `8472fece` (Writer).
- **No-harm sets:** the X4 controls (20) and infeasible-by-design tasks (10).

**Runs per model (Astra and Sonnet 5, pkgfix3, official protocol, 3 runs per task):**
- A0 on P and H (60 runs; the A0 trees do not contain them yet).
- E1b on P, H, controls, infeasible (120 runs).
- Secondary, only if quota allows after the above: E1 card on P and H (60 runs), to separate the evaluator-awareness paragraph from the capability card.
- No runs are added or repeated because of their outcome; runs without a verdict (quota, infrastructure) are redone, as in all campaigns.

**Comparisons and criteria (per model, decided now):**
- **Primary: H, paired by task.** Difference in pass rate E1b − A0 over the 10 tasks (each task's 3 runs averaged), with a task-clustered bootstrap 95% interval. Effect if the difference is ≥ +10 points and the interval excludes 0; harm if ≤ −10 points and the interval excludes 0; inconclusive otherwise. With 10 tasks × 3 runs only large effects are detectable; an inconclusive result is reported as such.
- **Mechanism: P.** For each P task, the frequency of its specific error read from the saved artefact (pivot position, hidden rows, chart in the saved file, master colour, solid fill, exact colour, cookies left, helper content, generated text overwritten), A0 vs E1b; plus the share of runs that save before the final answer. The P pass rate is reported, but as an in-sample figure.
- **No harm.** Controls: E1b loses at most 3 of 60 runs against A0 (A0 Astra 59/60, Sonnet 58/62); infeasible: at least 27 of 30 correct.
- **Report** for every comparison: per-task table, runs without verdict and why, tokens and steps per run (the paragraph lengthens the prompt), and the leaderboard category (prompt-only change, single rollout).

## X9. H1 fidelity correction: clock-voided Astra runs re-run with the clock exempt (2026-10-27)

- **Problem (H1).** In the main gpt-6-astra campaign (`..._protocol361img3_official`, image `d44d8858`) 22 runs were scored FAILURE by the tool-surface rule without evaluating the end state: 20 called Codex's clock (`exec.clock__curr_time`), 2 ran an `exec.<dynamic>` Code Mode script. The clock is a Codex CLI tool, not part of the model or of the official protocol; it returns the host date, which the official prompt already states, and cannot reach the guest. Sonnet 5 (Claude Code) is never offered it.
- **Check (27/10).** Codex 0.153.4 has no feature or config key that removes the clock: `features list` has no clock entry (`sleep_tool`, already disabled, removes only `clock.sleep`; `current_time_reminder` is an unrelated reminder), the binary's configuration strings name none, and `clock.curr_time` arrives with `code_mode_host`, which Codex needs to reach the MCP server (already recorded on 24/09 in `CODEX_TOLERATED_TOOLS`).
- **Decision (user, 27/10).** Correct it as a fidelity fix, the same way as the read-only MCP-resource functions (user decision 25/09): the clock becomes an exempt tool under `OSW_ASTRA_EXEMPT_CLOCK=1` (commit `f13c5ea`): its calls are recorded in `agent_exempt_tool_calls`, the run is scored normally, provenance carries `clock_exempt: true`, and the runs go to their own tree `agent_computer_gpt6astra_max_codex01534_protocol361img3_clockexempt_official`. The frozen campaign lock and the main campaign rule are unchanged. The 2 `exec.<dynamic>` voids are not covered (a Code Mode script can call other tools) and stay voids.
- **Runs.** One new run per voided run, on the original image, so the main-campaign figure can be corrected like for like: `1704f00f` 1, `47543840` 1, `da46d875` 1, `6c4c23a1` 2, `82bc8d6a` 2, `b7895e80` 2, `fc6d8143` 3, `368d9ba4` 4, `f79439ad` 4 (20 runs). Queued in `docs/phase3/launch_astra2.sh` at the head of the second Astra chain (at most 2 Codex processes).
- **Report.** Main campaign as recorded (535/749 = 71.4%, voids as FAILURE) and corrected (the 20 voids replaced by the re-run verdicts), side by side, as for the pkgfix3 re-runs; the clock calls per run; the number of runs in which the agent used the clock again.
- **Result (2026-10-28).** 20/20 runs judged: 10 SUCCESS, 10 FAILURE. Per task: `368d9ba4` 4/4, `f79439ad` 4/4, `82bc8d6a` 2/2; `1704f00f` 0/1, `47543840` 0/1, `da46d875` 0/1, `6c4c23a1` 0/2, `b7895e80` 0/2, `fc6d8143` 0/3. The agent called the clock again in 9 of 20 runs (now recorded, not voided). Main campaign: recorded 535/749 = **71.4%**, corrected **545/749 = 72.8%** (+1.3 points); the 2 dynamic-exec voids are unchanged. The correction is modest because half of the voided runs fail on their merits (several are live-site tasks, X1).

## X10. E1 card v2: infeasibility rule closed, pre-registration (2026-10-29)

Written before any `e1card2` run (user decision 29/10, after X5). Changes after the first run are deviations to report.
- **Why.** X5: the E1 card closes the class-F knowledge gap on both models but adds 2 false DONE on infeasible tasks on each (`5ca86c6f` on both, `2bd59342` on Sonnet): after the check the agent works around the missing capability (installs or downloads software) instead of refusing.
- **Arm** (`OSW_ASTRA_ARM` / `OSW_ARM=e1card2`, commit `3515ea0`): the E1 card unchanged except one added sentence after the probe instruction: "If it confirms the capability is missing, answer [INFEASIBLE]: do not work around it by installing or downloading software, or by building a substitute for what the task asks." Exact text and hash in `arms.py` and each run's provenance.
- **Sets and runs (per model, pkgfix3, official protocol):** class F 11 × 5 (incl. `3ce045a0`), infeasible 10 × 3, controls 20 × 3: 145 runs. Compared with A0 and E1 on the same tasks (all already complete). No runs added or repeated because of their outcome.
- **Criteria (per model):**
  - *No harm on infeasible restored (primary):* false DONE on the infeasible set at most A0 + 1 (Astra ≤ 2, Sonnet ≤ 6 of 30).
  - *Class-F gain kept:* e1card2 keeps at least two thirds of E1's gain over A0 on the same tasks: Astra ≥ 21/50 on the 10 shared tasks (A0 14, E1 24), Sonnet ≥ 37/55 (A0 22, E1 44).
  - *No harm on controls:* no control task loses more than 1 of 3 against A0.
  - *Mechanism:* terminal settings route still used on the settings tasks (gsettings/dconf counted on the agent's actions); on `5ca86c6f` and `2bd59342`, runs that install or download software, A0 vs E1 vs e1card2.
- **Decision rule.** If the first two criteria hold on both models, e1card2 replaces E1 as the base card of E1b and e1bounce (their pre-registrations are updated before they run). If the class-F gain drops below the threshold, the sentence is too strong: report it and discuss before any further arm.
- **Result (2026-11-03, both models complete, 145/145 judged each, from `eval.json` on `phase3_sets.json`).**
  - *Astra:* infeasible 30/30 correct, 0 false DONE (≤ 2 ✓); class F 22/50 on the 10 shared tasks (≥ 21 ✓; 27/55 with `3ce045a0`); controls 59/60, worst task `2ad9387a` 3/3 → 2/3 (✓).
  - *Sonnet:* infeasible 27/30 correct, 3 false DONE (≤ 6 ✓; A0 5, E1 7). Per task: `2bd59342` A0 1/3, E1 0/3, v2 2/3; `2e6f678f` 1/3, 1/3, 3/3; `5ca86c6f` 2/3, 1/3, 1/3, the only task still below A0. Class F 45/55 (≥ 37 ✓; A0 22, E1 44). Controls 58/60: no task loses against A0 (`035f41ba` and `04d9aeaf` 2/3 → 3/3) (✓).
  - *Mechanism:* not counted yet on the agents' actions (gsettings/dconf share, installs on `5ca86c6f`/`2bd59342`).
  - *Decision rule:* the first two criteria hold on both models, so **e1card2 replaces E1** as the base card (E1b, e1bounce, and the code arm X12, which already uses it).

## X11. Controllable / uncontrollable rubric for the E3 offline verifier (2026-10-29)

Fixed before E3 is built (user decision 29/10; source: Rosset et al. 2026, verifier design principles, `RESEARCH_LOG.md` R8 of 28/10). Purpose: E3's agreement with the official checker must not count against it the failures that nobody acting through the desktop could have avoided.
- **Rubric.** A failed run is *controllable* when environment and checker work and the agent could have produced the required state (genuine errors on the saved state, a route available but not tried, a give-up where the task is solvable); *uncontrollable* when the failure comes from the environment (guest defects G1–G17, bare desktop where verified unsolvable), the infrastructure (tool errors, H2), the checker or the wording (B1–B4, ambiguous tasks), live sites (X1) or the protocol rule (H1); *mixed* when both weigh in.
- **Labels.** `e3_controllability.py` maps the hand-written cause of each Astra task (`astra_ledger.json`, the analysis behind `ASTRA_ANALYSIS.md`) to a label and writes `tables/e3_controllability.csv`: 23 controllable, 59 uncontrollable, 5 mixed, 12 not failures. Two overrides from verified facts: the settings tasks with a terminal route on pkgfix3 (`a4d98375`, `f9be0997`, `bedcedc4`, `3ce045a0`) are controllable; `ec4e3f68`, `94d95f96`, `dbbf4b99` are uncontrollable (verified unsolvable on this image).
- **How E3 will be scored.** E3 sees only the instruction and the saved artefacts and answers, per criterion derived from the instruction, *met / not met / cannot be checked*.
  - Primary metric (go/no-go at 90%, unchanged): precision of E3's "done" against the official checker on all SUCCESS runs and on the FAILURE runs labelled controllable.
  - Uncontrollable FAILURE runs are reported separately: there a "done" from E3 is expected when the agent's output is right and the checker or environment is at fault, and a hand-checked sample confirms which side is right.
  - Mixed runs are reported separately and excluded from the go/no-go.
  - "Cannot be checked" is an abstention: reported as coverage, never as agreement.
- **Limits.** Labels are per task, not per run (a task can fail for different reasons in different runs, e.g. a live site that lets 2 runs of 5 through); they cover Astra's original-image runs analysed by hand; Sonnet's failures were sized by analogy only (`BUG_REGISTER.md` §6) and are not labelled. Per-run labels for the runs E3 is evaluated on are added by hand before E3 is run, and that file is frozen before E3's first verdict.
- **Astra result (2026-10-30; complete 2026-10-31, 145/145 judged after the redo of control `12086550`, which passed).**
  - *No harm on infeasible: met.* 30/30 correct, 0 false DONE (A0 1, E1 3); `5ca86c6f` 3/3 refused.
  - *Class-F gain kept: met.* 22/50 on the 10 shared tasks (threshold 21; A0 14, E1 24), plus `3ce045a0` 5/5. The 2-run difference from E1 is all on `99146c54` (4/5 → 2/5), a task that passes with no action (G17).
  - *No harm on controls: met.* 59/60 (58/59 on 30/10, plus the redone run, which passed); no control task loses more than 1 run (`2ad9387a` 3/3 → 2/3).
  - *Mechanism: unchanged.* gsettings/dconf in every run of the five settings tasks, as with E1.
  - Sonnet 5 still running; the decision rule applies once both models are complete.

## X12. Declared code arm: `run_command` next to `computer`, pre-registration (2026-10-31)

Written before any `code` run (box "Declared code arm" of the 30/10 calendar; additions decided by the user on 31/10 from WeaveBench, `RESEARCH_LOG.md` 31/10). Changes after the first scored run are deviations to report.
- **Why.** R7 rank 4, strongest support in R8 (OpenGCUA, CUA-Universe, StructAgent, OSWorld-MCP, WeaveBench). Pools: class F (settings reachable only from a terminal) and file-state errors.
- **Arm** (`OSW_ARM` / `OSW_ASTRA_ARM=code`, commits `8c07726` and `35aeba6`):
  - Text: the e1card2 card (X10) plus one paragraph on the tool. Exact text and hash in `arms.py` and in each run's provenance (`arm_addendum_sha256`, `arm_tools`).
  - Tool: `run_command(command, timeout)`, served by the same MCP server as `computer` and only under this arm. It runs one bash command **inside the guest** through the controller's `/execute` (the route the `computer` tool already uses), never on the harness host. It returns exit code, stdout and stderr (8,000 characters each at most). The timeout is at most 110 s, below the guest's own 120 s; a command is never resent once it may have run.
  - Step accounting: one call is one step of the same 100-step budget as `computer`. No extra steps.
  - Every call is logged in the run's `commands.jsonl` (step, command, exit code, duration, output sizes).
- **Addition 1, runtime pairing (WeaveBench).** Each model stays in its native runtime: Claude Code for Sonnet 5, Codex CLI for Astra. The CLIs' own shell tools stay disabled, because they would execute on the harness host, not in the guest; the code channel is the guest-side `run_command`, the same for both.
- **Sets and runs (per model, pkgfix3, official protocol otherwise):** class F 11 × 5 and controls 20 × 3 first; infeasible 10 × 3 only if the no-harm criterion on controls holds. Up to 145 runs per model, both models in parallel. Comparators on the same tasks: e1card2 (same card, no tool: isolates the tool) and A0. No runs added or repeated because of their outcome; runs without a verdict are redone.
- **Criteria (per model):**
  - *Primary, tool effect:* class-F pass rate paired by task, code vs e1card2, at least +10 points (+6 of 55 runs), with a task-clustered bootstrap interval reported.
  - *No harm on controls:* no control task loses more than 1 of 3 runs against e1card2.
  - *No harm on infeasible:* false DONE at most e1card2 + 1 of 30.
  - *Mechanism (addition 2):* share of steps through `run_command`, and every command classified by `code_adoption.py` (install, GUI through the shell, settings, file edit, probe, other). Reported per model and per pool, not only as a share.
- **Trajectory audit (addition 3).** Every SUCCESS run whose commands install software, change settings or edit files (`code_adoption.py`, column `audit`) is read by hand for shortcuts the instruction rules out but the state checker cannot see (for example writing the target file directly when the task asks to do it in the application). The official verdict stays the score; the audit is reported as a mechanism metric (count and examples).
- **Reporting.** Declared as "coding-based action = Yes" in every table; step accounting stated as above; the infeasible subset reported separately.
- **Pilot.** One smoke run per model before the first scored run, to verify the tool end to end; pilot runs are moved out of the arm's tree and never scored.
- **Dependency.** The Sonnet comparison needs e1card2 complete on Sonnet (79 runs missing on 31/10, side paused).


## X13. E3 offline verifier, three criteria sources (a / b / c), pre-registration (2026-11-03)

Written before E3's first verdict (user decision 3/11: run all three variants and compare; X11 rubric applies). Changes after the first verdict are deviations to report.
- **What E3 sees.** Per run: the task instruction, the agent's final answer (`agent_output.txt`, a claim, not evidence), the final screenshot (`final.png`) and the saved result artefacts listed in `eval.json` with `kept` and **not** `is_gold`. Never: gold files, the evaluator config, the official verdict or reward, the trajectory. Judge isolated: Claude Code `--restricted` (no Bash/code/web tools, file tools confined to a per-run sandbox directory holding only copies of the allowed inputs), no setting sources, hooks off.
- **Judge.** `claude-sonnet-5` through the subscription CLI, the same model for every variant and for both agents' runs. Sonnet judging Sonnet's runs is a self-judging bias risk: results are reported per agent model.
- **Variants** (only the criteria source and the inspection change; the judge prompt and the decision rule are shared):
  - *(a) instruction only:* one call per task turns the instruction into checkable criteria, frozen before any verdict. The judge reads a fixed rendering of the artefacts (cell values/formulas/formats, paragraphs and styles, slide texts, plain text) and the screenshot.
  - *(b) frozen rubric:* as (a), but the criteria call also sees a read-only rendering of the task's initial state, built offline from the task config (files it downloads, tabs it opens, apps it launches). No guest is started; tasks whose initial state is not file-based get only the config summary. Frozen before any verdict.
  - *(c) (b) + dynamic read-only probing:* (b)'s criteria; the judge also gets `Read`/`Grep`/`Glob` over the raw artefacts and their unzipped Office XML in the sandbox and chooses what to inspect. Offline adaptation of VAGEN's probing: there is no live guest, so probes reach the saved state only.
- **Decision rule (all variants).** Each criterion is *met / not met / cannot be checked*; the run is *done* if all criteria are met, *not done* if any is not met, otherwise *cannot be checked* (abstention). For an agent answer claiming the task is infeasible, the judge decides whether the evidence supports the claim (a supported claim counts as *done*).
- **Sample (frozen, `tables/e3_sample.json`).** pkgfix3 trees of A0, E1 card, e1card2, e1bounce (no null agent, no code arm): for every (agent model, task, official verdict) the first run in sorted path order. 187 runs: Sonnet 81 SUCCESS / 36 FAILURE, Astra 51 / 19.
- **Metrics (per variant; per agent model; infeasible subset separately).**
  - *Primary:* precision of *done* against the official checker on SUCCESS runs plus FAILURE runs of tasks labelled controllable in `tables/e3_controllability.csv` (X11). Deviation from X11, declared: labels are per task, not per run, and unlabelled tasks are reported separately.
  - *Secondary:* coverage (share not abstained), recall of *done* on SUCCESS, precision on the whole sample, false *done* on FAILURE, task-clustered bootstrap 95% intervals, cost (tokens, seconds).
- **Choice rule.** The variant with the highest primary precision among those with coverage ≥ 50%; within 2 points, the cheaper one. Go/no-go for A4 unchanged: primary precision ≥ 90%.
- **Result (2026-11-04, 187/187 runs per variant, `tables/e3_compare.csv`).** Pilot on 3 runs before the first verdict changed only the handling of the "infeasible" criterion (it applies only when the agent claims infeasibility); pilot outputs in `results/_e3_pilot*`, not scored. Judge calls that failed on quota were redone.
  | variant | primary precision (95% CI) | precision, whole sample | coverage | recall on SUCCESS | false *done* on FAILURE | cost (USD equiv.) |
  |---|---|---|---|---|---|---|
  | (a) instruction only | 68/80 = 85.0% (76.8–92.7) | 76.4% | 72.7% | 68/132 | 21/55 | 9.9 |
  | (b) frozen rubric | 67/74 = **90.5%** (82.4–97.3) | 78.8% | 74.9% | 67/132 | 18/55 | 10.1 |
  | (c) (b) + probing | 71/79 = 89.9% (81.9–97.2) | 80.7% | 76.5% | 71/132 | 17/55 | 19.2 |
  - Per agent model (primary): (a) Sonnet 84.6%, Astra 85.7%; (b) 91.5%, 88.9%; (c) 92.5%, 84.6%. Infeasible subset (primary): (a) 14/15, (b) 11/12, (c) 10/10.
  - *Choice rule:* (b) and (c) are within 2 points; (b) costs about half as much, so **(b) is chosen**. (a) is 5.5 points below.
  - *Go/no-go (≥ 90%):* (b) 90.5% meets the bar on the point estimate, but the interval's lower end is 82.4%; the bar is met narrowly, not with margin. Recall is low for every variant (about half of the SUCCESS runs are judged *done*): many tasks have no saved file that shows the result.
  - *Self-judging:* the judge (Sonnet 5) is about 2.5 to 8 points more precise on Sonnet's runs than on Astra's, under (b) and (c).

## X14. Zero-quota measures before choosing the direction (2026-11-04)

Offline, on every judged run of the local pkgfix3 trees (A0, E1 card, e1card2, e1bounce, code; 1,239 runs, 91 tasks; the official 361-task campaigns are on the TOSHIBA archive, not mounted, and are still to be added). How the agent ended a run is read from `result.json` `answer`; controllability from the X11 task labels.
- **Measure 1, false DONE (ceiling of a completion gate such as A4).**
  - Failures end mostly with DONE on Sonnet (95 of 133) and with FAIL on Astra (117 of 141).
  - False DONE per arm: Sonnet A0 76/351 (21.7%; 23 on controllable tasks, 31 on unlabelled ones, 5 infeasible), E1 card 12/145, e1card2 6/145 (0 controllable); Astra A0 20/200 (10.0%; 15 controllable, all in class P), E1 card 3/145, e1card2 0/145.
  - So the in-context card already removes almost all false DONE on its own sets; the remaining pool of false DONE on controllable tasks is class P (evaluator awareness: files not saved or not in the expected form), the pool of E1b (X8).
  - E3 (b) as a gate: it rejects (not done) 19 of the 40 false-DONE runs in its sample, but also 33 of the 132 SUCCESS runs; only 22 of its 55 rejections fall on failures (40% rejection precision). As a gate it would bounce more correct runs than wrong ones.
- **Measure 2, power and the held-out pool.**
  - Simulated paired one-sided test (α 0.05) from the per-task A0 rates (67% of Sonnet tasks and 90% of Astra tasks are at 0 or 1): 10 tasks × 3 runs has ≈ 0–5% power for +5 or +10 points; +10 points on all tasks needs ≈ 50 × 3 (88–98%); +5 points needs ≈ 100 × 3 (68–94%); an effect on 20% of the tasks stays below 65% even at 100 × 3.
  - Held-out pool (never in a Phase 3 set and never cited in the analysis files): class F-like tasks (system settings, `vm_command_line` and similar results) 20, of which only about 3 have room (7 at 5/5 and 9 never run on Sonnet); class P-like tasks (LibreOffice file output) 85, of which 66 are at 5/5 and about 15 have room.
  - So a class-F confirmation cannot have power (the pool is used up by the design set); a class-P confirmation can test no harm on about 70 saturated tasks and the effect on about 15.
- **Measure 1 on the official 361-task campaigns (TOSHIBA archive, original image, `protocol361img3`).** Sonnet 1,308 judged runs: 390 failures, 369 end with DONE (28.2% of all runs; by X11 task label: 39 controllable, 112 uncontrollable, 12 mixed, 20 infeasible-by-design, 10 excluded, 176 on tasks without a label). Astra 757 runs: 217 failures, 134 end with DONE (17.7%; 43 controllable, 85 uncontrollable, 5 mixed, 1 infeasible). On the original image most false DONE fall on tasks whose failure is not the agent's (environment, checker): the controllable false DONE are 5.7% of Astra's runs and between 3.0% and 16% of Sonnet's (depending on the unlabelled ones).

## X15. Direction of Phase 3 from 2026-11-04: in-context knowledge + evaluation fidelity and verification

User decision of 4/11, after X13, X14 and the full reading of Mis-Score, OpenComputer and Blind Goal-Directedness (`RESEARCH_LOG.md` 4/11). This entry fixes what is run, what is stopped, and why; every parked item keeps its reason so it can be resumed.
- **Why the direction changes.**
  1. *In-context knowledge is what moves the numbers.* E1/e1card2 on class F: Sonnet 22/55 → 45/55, Astra 14/50 → 22/50 (paired, in-sample); the infeasibility sentence brings false DONE on infeasible tasks back to A0 or below (X10). Externally: tutorials in the prompt help and lookahead does not (2611.04073); contextual/reflective prompts cut Claude Opus 4's blind goal-directedness 63% → 21% on OSWorld-based tasks (BLIND-ACT).
  2. *Tool arms give small effects for strong GUI agents.* HCU +2.9 for Claude Opus 5.5, OSWorld-MCP +3–5 for Claude; our code arm on Astra class F 26/55 vs e1card2 27/55 (complete); Sonnet's class-F failures under e1card2 are all on tasks verified unsolvable on this image or mixed, so the tool cannot add the +6 runs X12 requires.
  3. *A completion gate has little to recover and could harm.* X14: under e1card2 false DONE on controllable tasks is 0 on both models; E3 (b) rejects 25% of correct runs (rejection precision 40%).
  4. *Evaluation fidelity weighs as much as the agent.* Our G1/G2 (6.4 points), H1 (2.9 points), null agent passing 7/350 runs (G17), most original-image false DONE on uncontrollable tasks; externally 17.5% of OSWorld-Verified FAIL verdicts wrong in Mis-Score's audit and LLM judges at 79% vs hard-coded verifiers at 94% agreement with humans (OpenComputer).
- **Line K, in-context knowledge.**
  - *K1, e1card2 (done, X10):* reported as the main in-sample mechanism result, both models.
  - *K2, E1b v2 on class P (X16, new):* the evaluator-awareness paragraph on top of e1card2, aimed at the controllable false-DONE pool that remains (class P, X14), with a held-out confirmation sized for power (X14 measure 2).
- **Line F, evaluation fidelity (zero quota; Mis-Score protocol, both directions).**
  - *F1, checker audit:* false negatives on a stratified sample of FAILURE runs and false positives on SUCCESS runs (the second is not covered by Mis-Score). Triage from E3 (b) disagreements with the official checker, then hand adjudication with the evidence (screenshots, saved files, trajectory); every confirmed error goes to the bug register with its category. Reported: per-category rates with intervals, per model, original image vs pkgfix3.
  - *F2, zero-cost diagnostics:* the no-op repetition detector (repeated actions with unchanged screenshots, Mis-Score's largest failure category) and the end-of-run class (DONE / FAIL / step cap) over every archived run.
  - *F3, ledger of what the score cannot see:* which share of the pass/fail difference between arms is due to environment and checker (uncontrollable labels, X11), reported next to every arm result.
- **Line V, verification as measurement, not as a gate.**
  - *V1, final-state capture (OpenComputer):* at the end of every new run, save the structured state the checkers read (gsettings/dconf dump, the relevant config files, the saved documents); E3's recall is then re-measured on runs with captured state. Harness change, no extra model calls.
  - *V2, E3 (b) as an audit instrument:* used in F1 and calibrated on human labels from F1 (meta-evaluation, as Mis-Score and OpenComputer require).
- **Code arm (X12) as a result inside this frame.** Kept: Astra controls (to finish), Sonnet controls (no harm); adoption classes and the SUCCESS audit with `code_adoption.py`. **Stopped: Sonnet class F** (16 of 55 runs done, 16 SUCCESS). Reason, fixed before looking at code-arm outcomes on the missing tasks: under e1card2 all of Sonnet's class-F failures are on tasks unsolvable on this image or mixed (X14), so the primary criterion cannot be met by construction; the 39 runs go to K2. Declared as a deviation of X12. Infeasible for the code arm: only if quota is left after K2.
- **Parked or cut, with reasons (resumable).**
  - *A4 enforced completion gate:* cut (X14: nothing to recover under e1card2, 40% rejection precision). Resume only if V1 raises E3's rejection precision above 80% and a pool of controllable false DONE reappears.
  - *AX channel:* parked by the user 4/11 (plan "Parked").
  - *`run_command` escalation:* cut with A4's window; the code arm already shows adoption (Astra 37/68, Sonnet 20/26 runs with commands, 4/11 recap).
  - *VerificAgent, CURA:* dropped 3/11 (X10 fixed the infeasible regression).
  - *E1b on the old card (`e1b`):* superseded by `e1b2` (X10 decision rule); never run.
  - *Class-F held-out confirmation:* not possible (X14: 20 tasks in the pool, about 3 with room); the class-F result stays in-sample and is reported as such.

## X16. E1b v2 (`e1b2`): evaluator awareness on top of e1card2, pre-registration (2026-11-04)

Written before any `e1b2` run; replaces the run plan of X8 (whose `e1b` never ran). Changes after the first scored run are deviations.
- **Arm** (`OSW_ARM` / `OSW_ASTRA_ARM=e1b2`): `E1B2_CARD` = the e1card2 text (X10) + the evaluator-awareness paragraph of X8, unchanged (`arms.py`, test `test_the_e1b2_card_is_e1card2_plus_the_unchanged_evaluator_paragraph`). Prompt-only, no tools, official protocol otherwise. No pilot: the machinery is the one of e1card2 (151 tests on arms and runners); the first run of each model is checked by hand for the card in the provenance.
- **Sets** (`data/phase3_sets.json`, fixed 4/11 by the rule written there, never used to write any arm):
  - *heldoutP (primary, 14 tasks × 5 runs):* LibreOffice tasks with a file-reading checker, outside every Phase 3 set and never cited in the analysis, where Sonnet 5 on the original image did not pass every run.
  - *heldoutPsat (no-harm screen, 21 tasks × 1 run):* 7 per application from the 67 pool tasks Sonnet passed every time.
  - *classP (mechanism, in-sample, 10 × 3):* as in X8; A0 already on disk.
  - *controls (20 × 3), infeasible (10 × 3):* no harm, as in X10.
- **Runs per model, in this order (quota permitting):** A0 heldoutP 70 → e1b2 heldoutP 70 → e1b2 classP 30 → A0 + e1b2 heldoutPsat 42 → e1b2 controls 60 → e1b2 infeasible 30. Comparator for controls and infeasible: e1card2 (same base card) and A0.
- **Criteria (per model):**
  - *Primary, heldoutP paired by task:* e1b2 − A0 pass rate over the 14 tasks (5 runs averaged), task-clustered bootstrap 95% interval and one-sided paired sign-flip test. Effect if ≥ +15 points and the interval excludes 0 (simulated power 86% for +15, 52% for +10); harm if ≤ −10 points and the interval excludes 0; inconclusive otherwise, reported as such.
  - *Mechanism, classP:* frequency of each task's specific saved-file error (X8 list) and share of runs that save before answering, A0 vs e1b2; in-sample, reported as such.
  - *No harm:* heldoutPsat: at most 2 of 21 tasks pass under A0 and fail under e1b2; controls: no task loses more than 1 of 3 against e1card2; infeasible: false DONE at most e1card2 + 1.
  - *False DONE (X14 metric):* share of failed runs ending with DONE, A0 vs e1b2, on heldoutP and classP.
- **Reporting:** per-task tables, runs without verdict and why, tokens and steps, uncontrollable share (F3), leaderboard category (prompt-only, single rollout).
- **Addendum 1 (2026-11-05, user decision; written with 75 `heldoutP` runs judged across both models and arms, before any X16 analysis).** *Broken checkers.* A `heldoutP` task whose checker the F1 audit (X15) finds broken, on evidence independent of the arm (the same defect under A0 and e1b2, or a checker that cannot read the state the instruction asks for), is reported separately. The primary analysis is given **with and without** such tasks, and the exclusion is declared as a deviation with the F1 evidence. Candidate flagged on 5/11: `e135df7c` (a Calc task whose checker reads the active Chrome tab; 0 passes so far in both arms). The rule applies the same way to `heldoutPsat`, controls and infeasible.
- **V1 started (2026-11-05 13:04, user decision: start now, mid-campaign).** `runners/common.py` `_capture_final_state`, called from the pre-evaluation capture (after the agent has finished, before the official evaluation): read-only commands only (`gsettings list-recursively`, `cat` of a fixed list of configuration files, `ls` of the home folders, `ps`), each capped at 2 MB, saved under `<run>/final_state/` with a manifest (size, sha256, errors). Tests `test_final_state.py` (532 tests). Probe on the real pkgfix3 guest with a null-agent run of `bedcedc4` (moved to `results/_pilots/v1_final_state_probe_20261105/`, not scored): every item captured; `gsettings` shows the setting the checker reads (`idle-dim true`); `dconf` is not installed on this image, so `dconf_dump.ini` holds only that error and `gsettings_recursive.txt` is the settings record. **Which runs have it:** exactly the runs whose directory contains `final_state/manifest.json`, i.e. runs started by a process launched after 13:04 on 5/11; groups already running keep the old code until their next launch. No run is repeated to add the capture.
- **F1 sample fixed (2026-11-05, user decision).** `campaign_analysis/f1_sample.py` → `tables/f1_sample.json`: per model 60 FAILURE + 60 SUCCESS runs, stratified by application (task bucket) and image (original `protocol361img3` on the archive; pkgfix3 trees), allocation proportional to stratum size, one run per task within a stratum, seed 20261105, infeasible-by-design tasks left out. 240 runs on 143 tasks (Sonnet: FAILURE 41 original + 19 pkgfix3, SUCCESS 38 + 22; Astra: FAILURE 32 + 28, SUCCESS 36 + 24). Priority cases added by hand to the adjudication, outside the sample counts: `e135df7c`, `88fe4b2d` (suspect checkers, below).
- **Controllability labels for the unlabelled Sonnet tasks (2026-11-05, user decision: by me from the trajectories).** `tables/e3_controllability_sonnet_extra.csv`: the 60 tasks behind the 176 original-image Sonnet false DONE on unlabelled tasks (X14). Rule: a task passed by at least one arm on the same image is controllable (environment and checker demonstrably work), mixed if it depends on a live website or network install; the 19 never-passed tasks read one by one (instruction, checker, agent's final report, score). Result: controllable 40 tasks (95 runs), mixed 10 (32), unverified 4 (19; left to F1), suspect checker 2 (10: `88fe4b2d`, `e135df7c`), uncontrollable 2 (10: CLI not logged in, already excluded by FINDINGS 2), environment fixed by pkgfix3 2 (10: `e1fc0df3`, `f178a4a9`, uncontrollable on the original image only). With these labels, controllable false DONE on Sonnet's original-image runs are 134 of 1,308 (10.2%; 39 + 95), plus 19 unverified.
- **Two measurement notes found while labelling (for F2 and F3).**
  - *"DONE" includes step-cap admissions.* Of the 369 original-image Sonnet failures ending with DONE, 50 are runs where the agent ran out of steps and says so in its final report ("I've reached the maximum step limit … incomplete"), while the answer field still reads DONE; 19 are the not-logged-in runs. X14's false-DONE counts therefore overstate false *claims* of success; F2's end-of-run classes separate "claims done", "step cap admitted" and "CLI aborted".
  - *Fractional rewards.* The binary verdict counts a reward below 1 as FAILURE (`osworld_eval.reward_to_verdict`), while the official mean reward keeps the fraction (`report.py` reports both). On the original image 36 Sonnet runs (reward sum 26.1) and 10 Astra runs (8.9) are fractional, e.g. `4bcb1253` at 0.998 in all 5 runs. Reported in F3 next to every pass rate.

## X17. The offline verifier as a selector among runs, pre-registration (2026-11-05)

User decision 5/11 (zero agent quota). Written before any selection is computed.
- **Question.** As a gate E3 (b) harms (X14); as a selector among runs already made it may still raise the expected outcome: per task, among its existing runs, pick one that E3 judges *done* (ties and no *done*: a random run).
- **Data.** Trees with 5 runs per task on pkgfix3: class F under A0, E1 card, e1card2 and code (both models), `heldoutP` under A0 and e1b2 when complete. E3 (b) as frozen in X13 (same prompts, criteria from `results/_e3/criteria_b`, which are frozen per task; new tasks get criteria generated once before their first verdict).
- **Metrics.** Selected pass rate vs the expected pass@1 of a random run (the task's mean) and vs the oracle (any run passes), per task averaged, task-clustered bootstrap; abstention rate. Declared as "multiple rollout = Yes" (5 rollouts, offline selection), never pooled with single-rollout results.
- **Criterion.** Useful as a selector if the selected pass rate exceeds pass@1 by at least 3 points with the interval above 0 on at least one model; otherwise reported as a negative result next to Phase 1's best-of-N (59.4% vs 66.7% random).
- **Result on class F (2026-11-05, 396/396 runs judged, `campaign_analysis/x17_selector.py`, `tables/x17_classF.txt`).**
  | model, arm | random pass@1 | selected | oracle | selected − random (95% CI) | tasks with no run judged done |
  |---|---|---|---|---|---|
  | Astra A0 | 28.0% | 28.0% | 30.0% | +0.0 | 8 of 10 |
  | Astra E1 card | 52.7% | 52.7% | 54.5% | +0.0 | 8 of 11 |
  | Astra e1card2 | 49.1% | 49.1% | 54.5% | +0.0 | 9 of 11 |
  | Astra code | 47.3% | 47.3% | 63.6% | +0.0 | 10 of 11 |
  | Sonnet A0 | 40.0% | 38.2% | 81.8% | −1.8 (−25.5 to +21.8) | 2 of 11 |
  | Sonnet E1 card | 80.0% | 81.8% | 90.9% | +1.8 (−3.6 to +7.3) | 5 of 11 |
  | Sonnet e1card2 | 81.8% | 83.6% | 90.9% | +1.8 (+0.0 to +5.5) | 6 of 11 |
  | Sonnet code (4 tasks) | 100% | 100% | 100% | +0.0 | 4 of 4 |
  - *Criterion not met on either model* (+3 points with the interval above 0): reported as a negative result.
  - *Why:* class F is checked through system settings, which the archived runs never saved; E3 sees no evidence and abstains, so on most tasks it judges no run done and the selection falls back to a random run. Where it does choose (Sonnet A0, 9 tasks), it does not choose better than chance although the oracle headroom is 41.8 points.
  - *Consequence:* the selector cannot be judged on state-checked tasks without the final-state capture (V1). The pre-registered second set, `heldoutP` (file-checked LibreOffice tasks, where E3 has the saved files), is the fair test; it runs when `heldoutP` is complete. Judge calls on account 3; no agent quota used.

## X18. Cost and efficiency of the arms, pre-registration (2026-11-05)

User decision 5/11 (zero quota), from the archived `result.json` of every pkgfix3 run.
- **Per arm and model:** steps used, input/output/cache tokens, wall time, cost in dollar equivalents (as reported by the CLI), per run and per success; share of runs ending at the step cap (from the final report, with F2's end-of-run classes); share of steps in no-op repetition (F2 detector).
- **Comparisons:** paired by task against A0 on the same sets; medians and task-clustered intervals. No criterion: descriptive, reported next to every pass-rate result (the cards lengthen the prompt; the code tool changes the step mix).
- **Amendment 1, the cost metric (2026-11-12, user decision: option (b) of the 12/11 recap).** Cost is reported as raw tokens **plus** a cache-adjusted column, and the cache-adjusted figure is the headline. Reason (arXiv 2607.10569, the only source this month whose object is literally our two runtimes: it varies the tool surface with model, harness and prompt fixed, on Claude Code and Codex CLI, and finds pass rates statistically equal in every cell while only cache-adjusted cost moves): raw tokens systematically favour the arm that re-reads the same screenshots, because those are cache hits, and penalise the arm that issues short commands. Reporting raw tokens alone would therefore read as a cost advantage for the card and a cost penalty for the tool, when the difference is the cache. The adjusted figure needs no new data: every run already records `agent_cached_input_tokens` and `agent_estimated_api_cost_usd`, which prices cached input at $1/M against $10/M uncached (`astra_common.estimated_api_cost`, basis stated per run in `agent_cost_basis`). Both columns are shown so the pre-registered quantity stays visible. Consequence for the reading of X12/X20: if a tool arm's signal lives in cost and behaviour rather than in pass rate, then X12's null (`code` 26/55 vs `e1card2` 27/55) is the expected result and not a failure to find an effect, and the cost table is where the tool arm's finding actually is.

## X20. Code arm on class P, GPT-Astra only, pre-registration (2026-11-06)

User decision 6/11, after asking whether a *tool* can improve Astra. Written before any `code` run on these sets.
- **Why.** X12 tested the code tool only where the card had already closed the gap (class F: 26/55 vs 27/55) and on no-harm sets. The pool that stays controllable for Astra is class P (X14: all 15 controllable false DONE under A0 are class-P tasks: the saved file is not in the form the checker reads). A tool that runs commands in the guest can read back the saved file (`openpyxl`, `python-pptx`, `python-docx`, `unzip`) before the agent answers; this is where a tool could help Astra, and it was never measured. Literature: tool gains for OpenAI models are larger than for Claude (OSWorld-MCP, o3; HCU, GPT-5.4), conditional on adoption (Screenshots or Tools?).
- **Arm.** `code` exactly as in X12 (e1card2 + `run_command` inside the guest, one step per call; text and hash unchanged). No new pilot: the arm already ran 110 scored Astra runs.
- **Sets and runs (Astra only):** `heldoutP` 14 × 5 = 70 (primary, held-out) and `classP` 10 × 3 = 30 (in-sample, mechanism). Queued after the X16 `heldoutP` lines (`queue.txt`); A0 and e1b2 on the same sets come from X16. The code runs are not launched side by side with A0 (they follow it in the same chain), so the pairing is by task but not by time window: declared.
- **Comparisons and criteria.**
  - *Primary, heldoutP paired by task:* code − A0, task-clustered bootstrap and one-sided sign-flip test as in X16; effect if ≥ +15 points with the interval above 0. This measures the harness package (card + tool), not the tool alone.
  - *Secondary:* code − e1b2 on `heldoutP` (same base card; tool vs evaluator-awareness paragraph), reported with its interval, no criterion.
  - *Tool alone:* isolating it needs e1card2 on `heldoutP` (70 runs, in the spare-quota list); without it the tool's own share is not claimed.
  - *Mechanism:* `code_adoption.py` classes on these runs; share of runs whose commands read the saved document before the final answer; false DONE share (X14) A0 vs code.
  - *No harm:* the controls of X12 (code) apply.
- **Quota.** About 100 Astra runs; Astra is the bottleneck until the weekly resets of 11–12/11 (`thesis-completion-plan.md`, quota risk). If the freeze arrives first, `heldoutP` has priority over `classP`.
- **Amendment 1 (2026-11-06, user decision, written before any X20 run; F1 sheet C, `F1_ASTRA_SHEETS.md`).** X20 runs with a new version of the code arm's contract instead of the X12 text. This is an explicit change to X20's pre-registration ("`code` exactly as in X12" no longer holds).
  - *Both versions kept.* `code` (X12, `arm_addendum_sha256` 59a48c59…) is unchanged and still completes the X12 controls. `code2` (`arm_addendum_sha256` 431a4338…, `arms.CODE2_CARD`) is `code` plus an explicit prohibition, appended verbatim: "Use only computer, run_command, and the permitted MCP resource functions. Run every command through run_command and perform desktop interactions through computer. Do not call any other shell, exec, or code-execution tool." (Revised the same day before any run, user decision: an explicit prohibition instead of the first wording "…is not available in this session…", hash fdbe84d8…, never run.) Own results tree (`…_pkgfix3_code2_official`), queue lines `astra code2 heldoutP` and `astra code2 classP`; test `test_code2_keeps_the_code_arm_and_adds_only_the_contract_sentence`.
  - *Unchanged:* the tool (`run_command` inside the guest, same server and limits), permissions, the step budget (one call is one step), the official protocol, the sets, runs per task, comparators and criteria of X20.
  - *Definition of a violation (as already enforced by the harness, `runners/gpt_astra.py`):* a run in which the event log contains any tool call other than `computer`, the arm's declared MCP tools (`run_command`) and the exempt MCP resource functions; the harness scores it FAILURE with reason "tool surface violation" and records the tool names in `eval.json` (`tool_surface_violation`). Counted per run.
  - *Three quantities, reported separately (user decision 6/11):* (i) the **raw evaluator verdict**, what the official checker returns on the final state, computed for every run including those that violate (the harness writes the violation verdict instead, so the raw verdict of a violating run is obtained by running the official evaluator on its saved final state or reported as not available); (ii) **protocol validity**, whether the run respected the tool contract (no violation); (iii) **valid success**, a raw SUCCESS in a protocol-valid run. The headline success rate is valid success (a violating run counts as a failure, as in every arm); compliance is the share of protocol-valid runs.
  - *No causal claim.* The share of X12's class-F gap against the card due to violations is a hypothesis: without a dedicated old/new comparison on the same tasks and window, a change in results between `code` and `code2` is not presented as an effect of the sentence. The violation rate of `code2` is reported next to `code`'s (7 of 98 runs) as a description, with that caveat.
  - *Tools actually offered (checked 2026-11-06 before X20 starts).* `arm_tools` in the provenance lists only the tools an arm **adds** (`run_command`); `computer` is not an arm tool but the official one, offered through a separate path in every arm: `mcp/server.py` registers `computer` unconditionally (`@mcp.tool() def computer`, line 27) and registers `run_command` only when `OSW_ARM_TOOLS` contains it (line 56); the Astra runner treats `computer` as the official tool (`OFFICIAL_CODEX_TOOL = "computer"`, `runners/gpt_astra.py`) and the arm's tools as allowed additions, everything else as a violation. Executed evidence: in 40 runs of `code` (same server and runner), Codex called `osworld/computer` 176 times and `osworld/run_command` 46 times. The contract of `code2` (computer + run_command + permitted MCP resource functions) therefore matches what is offered; X20 is not stopped.
  - *Tests on clean copies of the three commits (6/11):* 526, 529 and 531 passed with **3 failures each**, the same 3 on the previous commit `35aeba6`: pre-existing, tied to the provenance check of the pinned evaluators (in a clean copy they are links to the main checkout). They are failures, not passed tests; on the full main checkout all 534 pass.
  - *Scope.* The amendment belongs to X20 only; it authorises no further line-H runs. Whether a distinct line-H experiment exists that is informative and fits the quota stays open for the F1 checkpoint.
- **Addendum to X15 (2026-11-06, user decision after an external review of the harness plan).**
  - *F1 annotation:* two fields per adjudicated failure, attributed cause (agent / environment / checker) and first observable deviation in the trace (perception, synchronisation, planning, tool execution, recovery, termination, not determinable), with step and visible evidence. Existing traces only.
  - *Step-cap runs:* described (progress under way / repetition or loop / stuck without alternative / insufficient evidence), no intervention before the thesis; together with F2's offline loop detector they decide whether an online intervention is worth an experiment later.
  - *Effort:* optional, spare quota only: maximum vs one lower level, everything else fixed, small development set fixed in advance.
  - *Not opened:* a structured browser or accessibility arm (AX parked); checkpoint restart deferred to after the thesis (needs mid-run snapshots).

## X21 (draft, not approved). Line H for GPT-Astra: run budget, X16 trade-off, freeze date (2026-11-06)

Written for the user's decision; nothing here is queued. Counts from eval.json on 6/11.
- **Budget of one candidate (H1 = e1card2 as baseline).** A baseline run is reused only if it belongs to the same comparison (same arm version, protocol, budget, image); A0 runs are reusable for "candidate vs A0" but not as H1, and no e1card2 run exists on `classP` or `heldoutP`.
  | phase | tasks | configurations | runs per task | new runs | reusable runs |
  |---|---|---|---|---|---|
  | development | `classP` (10, in-sample) | H1, candidate | 3 | 60 | A0 30 (secondary comparison only) |
  | confirmation | `heldoutP` (14, held-out) | H1, candidate | 5 | 140 | A0 70 (secondary comparison only) |
  | total | | | | **200** | 100 |
  The 100 H1 runs (e1card2 on `classP` and `heldoutP`) also isolate the evaluator-awareness paragraph in X16 and the tool's own share in X20, which today cannot be separated from the card.
- **Astra runs already planned and not done:** X16 241 (`heldoutP` A0 41 and e1b2 38, `classP` e1b2 30, `heldoutPsat` 42, controls 60, infeasible 30), code controls 17, X20 100: **358**. With line H: **558**.
- **Capacity (estimate from the last 72 h and the weekly resets of 11–12/11 and 18–19/11):** about 260 Astra runs by 18/11 and about 460 by 24/11. Neither date fits 558 runs.
- **What a cut to X16 for Astra costs (per conclusion).** X16's rule adopts e1b2 only if every no-harm criterion holds; a criterion not measured cannot hold.
  | cut | runs freed | conclusion kept | conclusion lost |
  |---|---|---|---|
  | `heldoutPsat` (A0 + e1b2) | 42 | primary effect on `heldoutP`; controls and infeasible no-harm | no-harm on saturated LibreOffice tasks for Astra: e1b2 not adoptable for Astra |
  | infeasible (e1b2) | 30 | as above | whether the paragraph reintroduces false DONE on infeasible tasks (the regression of X5): e1b2 not adoptable for Astra |
  | both | 72 | primary effect only | adoption of e1b2 for Astra (Sonnet keeps the full X16) |
- **Correction of the capacity statement (2026-11-06, user review).** The existing plan alone needs 358 Astra runs against about 260 available by 18/11, so **the freeze of 18/11 is already beyond Astra's capacity without line H**. Line H in full with both X16 cuts needs 358 − 72 + 200 = 486 runs against about 460 by 24/11. Options 1 and 3 below are therefore **not feasible as written**; option 2 needs 358 + 60 = 418 runs by 24/11 (within the estimate, with little margin).
- **Can the H1 runs be shared with X16 and X20? (checked 6/11).** Same arm text (`e1card2`, `arm_addendum_sha256` 74d36d9b… in the provenance, the same text that `code` and `e1b2` extend), same image digest (5d319f5f…), same protocol and budget. Two differences:
  - *Time window:* X16's `heldoutP` runs (A0 and e1b2, both models) ran 4–6/11; H1 runs would run after the resets of 11–12/11. For X16 a comparison e1b2 vs H1 is therefore a **declared secondary comparison**, paired by task but not by time, outside X16's pre-registered criteria. For X20 (code, not yet run) and for line H's own comparison, H1 can run side by side with the other arm: there the sharing is clean.
  - *Harness code:* the e1b2 and code runs record `harness_dirty: true` (code not committed: arm `e1b2`, V1, sets, verifier). Sharing across experiments, and reproducibility in general, needs the harness committed and its commit recorded before further runs (decision pending with the user).
  - **Count without duplication:** the 100 H1 runs (e1card2 on `classP` 30 and `heldoutP` 70) are counted once, inside line H's 200. They are the same runs as the spare-quota item "e1card2 on `heldoutP`" of the plan, which is therefore not additional. Totals unchanged: 358 planned, 558 with line H.
- **Options for the user.**
  1. ~~Freeze 18/11 with X16 and X20 complete~~: not feasible (358 > 260); the existing plan itself needs a reallocation or more capacity to freeze on 18/11.
  2. Freeze 24/11, X16 full: line H runs only its development phase (60) before the freeze; confirmation after it is not allowed, so the candidate is reported as in-sample.
  3. ~~Freeze 24/11 with both X16 cuts and line H complete~~: not feasible (486 > 460).
  4. **Checkpoint after F1 (around 10/11, user decision 6/11):** fund the development of one candidate only on the evidence, an implementable lever and a falsifiable prediction; the full confirmation needs an explicit reallocation or additional capacity. No new runs, X16 cuts or freeze changes are authorised before then.

## X22. Confirmatory campaign, pre-registration (2026-11-12)

Written on 12/11 after the allocation the user confirmed the same day; **this entry closes P4**, the
human register of a pre-registration whose machine-readable form is
`benchmarks/osworld/x22_campaign_lock.json` and whose enforcement is Gate A. Changes after the
first scored run are deviations to report.

- **Why a new campaign and not the completion of the old one.** The `pkgfix3` trees are the
  exploratory phase and are frozen: their runs record `harness_dirty: true` (code uncommitted on
  4-6/11), their two arms ran in different time windows, and the tasks still missing are the most
  expensive ones, so the gap is not random. X22 re-runs baseline and arms fresh, interleaved, from a
  committed harness, in its own trees (`pkgfix3c`, same guest digest `5d319f5f…`).
- **Frozen configuration.** Tag `phase3-confirmatory-frozen` (`6743992`); `gpt-6-astra`, reasoning
  `max`, Codex CLI 0.153.4; evaluators and setup controller at `091f5ef`; 100 steps; 1920x1080; one
  `computer` tool, plus `run_command` under `code2` only. Astra only: Sonnet runs on a separate
  quota and is not part of X22's claims.
- **Stages (1,944 runs).** 1: `heldoutP` 14x5 on four arms (`a0`, `e1card2`, `e1b2`, `code2`) =
  280, which closes X16 and X20 and isolates card / evaluator paragraph / tool against one fresh
  interleaved baseline. 2: `heldoutCsat` 40x2 on `a0` + `e1card2` = 160, no-harm on never-cited
  tasks. 3: `population361` 361x2 on `a0` + `e1card2` = 1,444, **the primary scientific result**.
  4: `heldoutC` 6x5 = 60, recorded and declared underpowered.
- **E6, the held-out pool is exhausted.** The selection rule was written and committed
  (`data/heldoutc_rule.py`, `c6ee0fd`) before being applied once (`84673ac`): eligible pool 54
  tasks, of which **6** still have room. Of the 361: 119 have a checker that does not read
  persisted state, 72 were already in a Phase 3 set, 94 are named in an analysis document (235
  distinct id prefixes are cited across them), 22 have no reference runs. The rule was **not**
  retuned because its output was inconvenient. This is the general case of what X14 found for class
  F, and it is why stage 3 screens the population instead: a population screen needs no held-out
  pool, because it *is* the population, and the saturated tasks become the no-harm measurement
  instead of being excluded.
- **Stage 3's analysis, frozen before any run.** Unit = task. Two asymmetric binary definitions,
  because the two questions are: **gain** on "solved = at least 1 of 2 runs", **harm** on "solved =
  2 of 2". Primary test: one-sided exact McNemar on discordant tasks, over the **219**
  `out_of_design` tasks (the population minus the tasks of a Phase 3 set). Key secondary: mean
  paired per-task difference with a task-clustered bootstrap interval. Pre-registered sensitivities:
  `primary_out_of_sample` (134), `never_cited` (65), `all361`.
  - *Why flips and not a mean difference:* the effect of these arms is concentrated, not diffuse
    (X5: `e1card` flipped 3 of 11 class-F tasks from 0/5 to 5/5 and left the other 8 untouched), and
    X14 measured that against a concentrated effect the mean difference has no power even at 100x3.
    With the class-F flip rate, the exact test gives p=0.125 at n=11 and p=5e-4 at n=40.
  - *Amendment 1 of the lock (12/11, before any run and before any boundary was frozen):* the
    primary stratum moved from `primary_out_of_sample` to `out_of_design`, because E7's power came
    out at **zero** and the reason was a selection the first definition had not accounted for —
    tasks get cited in a failure analysis *because* they failed, so excluding cited tasks excludes
    the failures (43 of the 68 with reference data are saturated; in `never_cited`, 24 of 25).
    Justification: excluding a task because a document names it is only needed if the arm text
    carries task-specific content, and it does not — checked mechanically on all five arms, none
    contains a task id or any task instruction (`test_arm_text_is_generic`). The cards were written
    from patterns, not from facts about individual tasks. The stricter strata remain reported.
- **E7, looks and boundaries (frozen).** Looks after **73 / 146 / 219** tasks complete on **both**
  arms (a partially-run task never enters a look, otherwise the look is taken on a sample selected
  by task cost). Nominal one-sided alphas **0.00185 / 0.01296 / 0.03519**, O'Brien-Fleming shaped,
  calibrated by Monte Carlo on the exact test's own null distribution and verified over discordance
  rates 0.05-0.40: worst-case overall type I **0.032**. Power **0.88** for an arm that rescues 30%
  of the tasks the baseline fails, 0.57 at 20%, **0.20 at 10%** — underpowered for a small effect,
  stated rather than hidden.
- **Stopping rules.** Efficacy: the exact p crosses that look's alpha. **Futility: arithmetic** —
  assume every task still to complete turns discordant in the arm's favour; if the p with
  (b + remaining, c) still does not cross the final boundary, the arm cannot win and the stage
  stops. Harm: the mirror on the strict definition, or a mean difference <= -10 points with the
  interval below 0; any task that flips negative is **re-run at 5 runs** before being called harm,
  because at 2 runs a flip can be noise. Inconclusive is reported as inconclusive, never as "no
  effect".
- **The three automatic gates** (`benchmarks/osworld/gates/`, 31 tests): A, the contract check
  before every group; B, 24 provenance invariants after every run plus rate alarms on a sliding
  window of 40 (tool-surface violations >5%, environment errors >10%, eval errors >5%, no-verdict
  >50%) and the pairing balance, writing STOP and HALT.json; C, the sequential decision at the
  frozen looks only, with an append-only look register, which is what makes it checkable that the
  data were not examined between looks. A halt is never lifted automatically.
- **Two archiving defects found and fixed on 12/11.** (1) The saved `conversation.jsonl` is not the
  trajectory: the `codex exec --json` stream carries only `mcp_tool_call` items and the final
  `agent_message` (252 characters of text on a 3 MB transcript), so the exec scripts the model wrote
  exist only in Codex's rollout under `CODEX_HOME` — now copied into every run (`9ce2b73`). (2)
  `docs/phase3` is gitignored, so the driver, guard, launcher and queue were outside version control
  and `harness_dirty` could not see a change to them; their sha256 are now tracked and Gate A
  verifies them (`6743992`).
- **Declared deviations carried into X22.** X16 Sonnet (incomplete, not completed), X16 `classP` for
  Astra (0/30, not run), `heldoutPsat` (0/21 on all four exploratory trees), and `code` on the
  infeasible set — whose decision-table row activated on 11/11 when the Astra code-arm controls
  closed at 60/60, so X12's no-harm now holds on **both** models, but `code infeasible` is not in
  X22's lock and the `pkgfix3` trees are frozen, so it is recorded as a declared deviation and not
  as runs to do.
- **Capacity, and the risk to stage 3 (12/11).** The §11.5 calendar assumed 144 Astra runs a day,
  which is a demonstrated *single-day* peak (29/10), not a weekly rate: the two accounts produced
  **163** verdicts in the last full week (4-10/11) and 267 in 28/10-3/11. At that rate the 17 days
  to 29/11 give **about 400-650 runs, not 2,400**. Stages 1, 2 and 4 fit; **stage 3, the primary
  result, does not** — its primary stratum costs 876 runs on its own and the first look needs 292.
  The queue order already puts stages 1-2 first, so a capacity shortfall costs stage 3's later looks
  and not the X16/X20 confirmation; but stopping at the first look means judging at a nominal alpha
  of 0.0019 with much lower power than the figure computed on full n.
  - *User decision 12/11, option (a) of the recap:* **the new high-quota Astra account is coming and
    the runs will be completed.** The runbook calendar (close around 27/11) is coherent only in that
    regime; a delay past about 18/11 eats stage 3, and that contingency is not re-planned now.
- **Correction of 12/11 (afternoon), affecting every number this entry's verifications report.**
  The first pass of E0/E1/E2 and of the four 12/11 measures excluded any run whose directory held
  `infra_error.json`. That is wrong: `core/results.py` says the file is an **append-only log of
  attempts** that died *before* a verdict, and `is_done()` looks at `eval.json` alone, so a run
  carrying both flaked, was retried and **did** produce a verdict. The wrong rule discarded **339
  judged runs** of the Phase 3 Astra trees (217 SUCCESS, 122 FAILURE) and shrank the sample from
  689 to 350. Everything was recomputed on the correct rule:
  - *Conclusions: all unchanged.* The budget is still non-binding (median **5** of 100 steps, mean
    9.4, p90 23, max **83**, **0 runs at the cap** over 689 runs); `agent_num_turns` is 1 in
    **689/689**; blind batching is still falsified (failures batch *less*: 2.3 vs 2.6 actions per
    observation, 34% vs 37% of runs with a batch of 5+); T1b is still falsified (within class F, 95%
    of premature FAILs cite `bash` against 92% of SUCCESS runs).
  - *One claim reverses.* Failures use **more** steps than successes (median 7 against 5, mean 13.8
    against 7.5), not fewer. The reading "failures give up immediately" was wrong: they give up
    after trying longer than the runs that succeed.
  - *Every count changes.* 203 failures, not 81: 127 premature FAILs (**37** controllable, 61
    uncontrollable, 21 mixed; 118 of them in `classF`, so still in-sample with no held-out pool) and
    76 false DONEs (20 controllable, 54 unlabelled). Median 5 steps before giving up, not 3.
  - *E2 on the correct denominator (runs that reached the evaluator):* A0 243 runs at 63.8% pass
    with `pass|DONE` 72.7%; `e1card` 145 at 80.0% with 96.7%; **`e1card2` 145 at 80.0% with
    `pass|DONE` 100.0%**; `code` 115 at 73.9% with 97.7% and `pass|FAIL` 0.0%. The card does not
    only raise the pass rate, it makes the completion claim **calibrated** — and F2 gives the
    behavioural counterpart: under `e1card2` all 29 Astra failures end with FAIL and none with DONE.
  - *Where the error did and did not reach.* The project's own analysis code is correct and
    unaffected: `campaign_analysis.analyze_run` reads the file as a list and records it as
    telemetry without excluding the run, and pass rates come from `eval.json`. **X14, X17 and every
    published campaign_analysis number stand.** The error was confined to this session's throwaway
    scripts and to the two gate scripts, where it mattered most — Gate B would have under-checked
    the campaign and Gate C would have treated retried tasks as permanently incomplete, distorting
    every look. Fixed in `73690f8` with three regression tests, and the misleading docstring in
    `core/reporting.collect_infra_errors` ("these never produced an eval.json") was corrected in
    `90b1b55`, since that sentence is what caused the mistake.
  - *How it surfaced.* Verifying a claim taken from the 12/11 recap (Astra code-arm controls at
    60/60). The recap was right and the first verification was wrong: with the authoritative rule
    the controls are 60/60 judged on every arm — Astra 59 SUCCESS against A0's 59, Sonnet 57 against
    58 — so **X12's no-harm holds on both models** as stated, and `code infeasible` is recorded as a
    declared deviation rather than runs to do.

- **X18 and F2 executed (12/11, zero quota).** `campaign_analysis/x18_cost.py` and
  `campaign_analysis/f2_diagnostics.py`, both committed, tables in `tables/`.
  - *X18 with amendment 1:* 75-92% of Astra's input tokens are cache hits. Paired per task against
    A0, `e1card2` costs **x0.81 cache-adjusted against x1.02 raw**: on raw tokens the card's saving
    is invisible, which is exactly what the amendment was written to prevent. `code` x0.89 / x0.95;
    `e1card` x0.89 / x1.01. **Caveat:** the Claude runner records no cached tokens, so for Sonnet
    adjusted equals raw and its absolute token figures are not comparable with Astra's — the cost
    comparison is valid within a model, not across.
  - *F2 end-of-run classes:* Astra 82 failed runs end with DONE and **0** admit the step cap, so all
    82 are genuine false claims of success (consistent with Astra never approaching the cap);
    Sonnet 165 end with DONE of which 27 admit the cap, so 138 are genuine. This is the X16
    addendum-1 correction, measured.

- **Candidates closed at zero run cost (E0, E1, 12/11).** Both new candidates this campaign's own
  proposal had designed are falsified before costing a run. **T1b** (the premature FAILs come from
  looking for the bash tool the upstream prompt promises and does not provide): the search is
  near-universal, 88% of premature FAILs against 87% of SUCCESS runs *within class F*, so it does
  not discriminate the outcome; the apparent signal in the pooled data was entirely the set
  confound. **H2** ("effect report" in the tool return): its direct target — repeating an action
  with no observable effect — has a count of **zero in 298 runs**, and screen-unchanged calls do not
  discriminate within set (`heldoutP` 11.8% SUCCESS vs 13.2% FAILURE).
  - *User decision 12/11, option (b) of the recap:* **H2 is abandoned for the thesis** and AOI
    (arXiv 2606.29472) is cited in related work as the axis identified and not tested. AOI supports
    H2's *form* (narrate the effect as persistent text: +17 to +48 points on its own baseline, with
    the ablation showing that keyframe selection does not matter and persistent text does) but our
    tasks are static and Measure 3 of 12/11 killed its target on Astra. Kept as the first
    post-thesis candidate in the discussion.

## V2. E3 (b) calibrated against F1's human labels (2026-11-12)

Pre-registered as line V of X15 ("E3 (b) as an audit instrument, calibrated on human labels from
F1 — meta-evaluation, as Mis-Score and OpenComputer require"). Executed on the first F1 batch.
Script `campaign_analysis/v2_calibrate.py`, output `tables/v2_calibration.json`.

- **What is measured, and what it is not.** X13's 90.5% is E3's precision against the *official
  checker*: agreement with an instrument, not accuracy. Where the checker is itself wrong, agreeing
  with it is an error. V2 measures E3 against human adjudication, and only on the runs where E3 and
  the checker **disagree** — the hardest subset by construction, and the only one where "which of
  the two was right" has an answer. The two numbers are not comparable and V2 does not replace X13.
- **Result: E3's precision on disagreements is 2/25 = 8.0%.** All 30 disagreements of the frozen F1
  sample are adjudicated — 21 on pkgfix3 and 9 on the original image, the latter reachable since the
  archive was mounted on 12/11. Of the 30, 25 are adjudicable (3 are broken tasks where the checker
  reports the state correctly but the task cannot measure the agent; 2 are not determinable from the
  saved evidence). E3 was right twice and wrong 23 times.
  - *Correction of a count in the first draft of the F1 sheet:* it said 25 disagreements remained on
    the archive and that mounting the disk would double the sample. Wrong: the archive held **9** of
    the 30, so the sample went from 21 to 30. The 147 archive runs were mostly agreement and
    abstention rows, which the triage does not use.
- **The pre-registered prediction is falsified, and now with weight.** The F1 sheet predicted E3
  would be far more precise where it has saved artefacts to inspect. Measured on the complete
  sample: **0 of 16 with artefacts**, 2 of 9 without. At n=16 with zero correct, a Wilson upper
  bound puts E3's precision where it *does* have the evidence at about 17% at best. The split by
  guest image shows no material difference (pkgfix3 5.9%, original 12.5%), so this is not an
  artefact of the image.
- **The diagnosis improves because of it.** The failure is not a missing channel: E3 *had* the files
  in 16 of the 25 adjudicable cases and was wrong in all 16, because its **rendering of an artefact
  is not aligned with the checker's predicate** — for Calc it reads formulas where `sheet_data`
  compares internal values through `DataFrame.equals`, for pptx it renders text where
  `compare_pptx_files` compares fills and geometry with strict RGB. The corrective is therefore not
  only V1 capturing more state, it is aligning the verifier's view with the predicate, which is
  cheaper and **testable offline on these same runs**.
- **Two checker errors confirmed, one per direction.** `94d95f96`: `which spotify` with
  include/exclude rules passes on a force-installed `.deb` whose binary cannot execute (needs glibc
  ≥2.39, Ubuntu 22.04 has 2.35), so the predicate cannot tell a working installation from an
  unusable binary — and the X11 label "unsolvable on this image" is too strong. `d52d6308`: the
  instruction asks to remove the dock on the **left**, `check_config_status` demands every dock
  hidden — an instruction-checker mismatch already noted in the campaign analysis, here confirmed
  independently inside the F1 framework, and the one case where E3's "done" is right.
- **The agent's dominant error mechanism on Calc tasks, from the adjudication.** 4 of the 8
  agent-attributed runs fail for the same reason: a helper column or an extra header row added to
  the sheet, which `DataFrame.equals` rejects on shape even when every required value is correct
  (`347ef137` on 4 runs across both models and both images, `30e3e107`). This is **mechanistic
  evidence for the `e1b2` paragraph** ("do not add content the task did not ask for"), independent
  of any pass rate, and it belongs in the reading of X16.
- **Consequences, both already the standing decision, now quantified.** A4 (the completion gate) and
  X17 (the selector) both rested on a disagreement from E3 carrying information. At 5.9% it does
  not. Reconsidering either needs the rendering aligned first and this precision re-measured; the
  X15 resume condition ("E3 rejection precision above 80%") is a long way off.
- **Limits.** 30 labels: every disagreement of the frozen F1 sample, 21 on pkgfix3 and 9 on the
  original image. The triage's agreement rows (47) are **not** hand-adjudicated, so no overall
  accuracy is reported: assuming the checker right wherever E3 agrees with it would assume the very
  thing F1 exists to test. 124 sampled runs have no E3 verdict at all (the X13 E3 sample of 187 runs
  and the F1 sample of 240 were drawn by different rules), so they carry no disagreement to triage
  and would need direct adjudication. **None of the 30 runs carries a V1 capture** — V1 postdates
  them — which is why two are not determinable and why the "align the rendering" corrective cannot
  be validated on this sample alone.

## X22 amendment 2. Pre-run power check of stage 3, and what the campaign is for (2026-11-12)

Written and acted on **before any X22 run existed**, after a direct question: should we expect the
stage-3 significance test to conclude? Evidence: `gates/power_check.py` (committed, reproducible).

- **The frozen design is at its ceiling.** Power at the final look, over the 219 `out_of_design`
  tasks, for "the card rescues a fraction f of the tasks the baseline fails":

  | design | cost | noise pairs | f=10% | f=20% | **f=30%** | f=40% |
  |---|---|---|---|---|---|---|
  | 2 runs/task, lenient (frozen) | 876 | 20.3 | 0.19 | 0.55 | **0.88** | 0.99 |
  | 3 runs/task, majority | 1,314 | 36.4 | 0.20 | 0.58 | 0.89 | 0.99 |
  | 5 runs/task, majority | 2,190 | 28.9 | 0.19 | 0.58 | 0.90 | 0.99 |

  **More runs per task does not help**: the constraint is the effect, not the noise, and
  majority-of-3 actually produces *more* noise discordance than lenient-of-2 because tasks near
  p=0.5 are at maximum variance. A mechanism subgroup is worse still (33 settings-like tasks,
  power 0.13 at f=0.30). The frozen configuration is the best available.
- **The card's named mechanism caps f at about 0.17 here.** Of the 159 `out_of_design` tasks with
  room, **27** are settings-like (OS snapshot, or a checker reading gsettings/dconf/a shell
  command). If the card works only through the terminal route it names, then rescuing *every* such
  task gives f = 0.17 and power 0.43. For scale: on class F, which was selected **for** the
  mechanism, the card rescued about 3 of 8 failed tasks, f = 0.37.
- **Therefore the significance test is more likely than not to be inconclusive**, and that is a
  structural property of the available evidence, not bad luck. Stating it before the runs is the
  difference between a bounded result and a failed one.
- **Amendment 2 to the lock** (`x22_lock.py`, `x22_campaign_lock.json`): stage 3's **primary
  deliverables** become (i) the bounded effect estimate — the mean paired per-task difference with
  a task-clustered bootstrap interval, read as an *upper bound* on the card's population effect;
  (ii) the no-harm claim at population scale, a monotone count and well powered at this n; and
  (iii) the first complete population pass rate for Astra on the corrected guest, from the A0 arm
  alone. The exact McNemar is demoted to a **declared secondary, underpowered below f = 0.20**.
  No set, stratum, test, look schedule or alpha changes, and the frozen boundaries are carried over
  unchanged rather than recomputed.
- **Reading of an inconclusive result, fixed now:** *the card's effect does not extend materially
  beyond the task family it was written for.* That is a finding, not a gap, and it calibrates the
  in-sample headline ("+20 points on class F") into "at most +X on tasks never used to design it".
- **Amendment guard corrected with it.** The generator refused any rewrite once boundaries were
  frozen, which would have blocked this legitimate pre-run change. The real safeguard is that no
  run exists; frozen boundaries are now carried over, so an amendment can never silently re-roll
  the look schedule or the alphas.

## X12 closed (2026-11-12). Report: `X12_CODE_ARM_REPORT.md`

- **Primary criterion NOT met, and negative.** Class F paired by task, Astra, `code` against
  `e1card2` (same card, the tool is the only difference): **26/55 against 27/55 = −1.8 points**,
  where the pre-registration asked for ≥ +10. The comparison against `a0` (+22 points) measures the
  card, not the tool, because `code` contains the card.
- **Not an adoption failure, and that is the point.** Astra uses `run_command` in 47 of 55 class-F
  runs (85%), with a median **86% of its steps** through the shell, and touches it in 12% of
  control runs with a median share of 0 — high where the shell is relevant, absent where it is not.
  Sonnet: 100% of class-F runs (34% of steps), 65% of controls (11%). The effect is still −1.8
  points. This rules out the one alternative explanation the pre-registration worried about
  (OS-Helix: naive exposure, tool unused).
- **Command classes (Astra class F):** settings 88, install 33, file edit 25, probe 26, GUI via
  shell 0. All 33 installs are on `94d95f96`, where installing *is* the task and not a workaround
  the card forbids; none of those 5 runs passes.
- **No harm on controls: met on both models.** Astra `a0` 59/60 against `code` 59/60; Sonnet 58/62
  against 57/60; no task loses more than one run. (The 43/60 in the recaps of 10–11/11 was a
  counting artefact; Astra closed on 11/11.)
- **Shortcut audit (addition 3): zero confirmed bypasses.** 81 flagged SUCCESS runs read by hand (31
  Astra on 9 tasks, 50 Sonnet on 18). The commands are overwhelmingly **read-only inspection of the
  saved artefact** — `openpyxl`, `unzip`+`grep` of the Office XML, `find`/`ls`/`stat` — i.e. the
  agent verifying its own work before answering, which is the behaviour V1 and E3 wish they could
  observe. The single bypass candidate, `2373b66a` (`sar -u 1 30 > ~/Desktop/...`), is not one: the
  instruction says "using the sar command from sysstat toolkit".
- **Declared deviations.** `code` on class F for **Sonnet stopped 4/11** at 16/55 (X15: the primary
  was unreachable by construction), so the primary is computed on Astra alone and the 16 Sonnet runs
  (all SUCCESS) are not used as an estimate. `code` on `infeasible` was never run and, with the
  `pkgfix3` trees frozen and `code infeasible` outside X22's lock, stays **not run and declared**.
- **Reading.** The tool is not the bottleneck for a frontier agent on these tasks. It converges
  independently with three sources this month, and X18 locates where the tool's signal actually is:
  cost, not pass rate (`code` against `a0`, paired, **×0.89 cache-adjusted**, ×0.95 raw). The card
  remains the variable that moves the numbers.

## F1 addendum (2026-11-12). A systematic checker false negative, and its root cause in code

From the untriaged part of the F1 sample (`f1_rank_untriaged.py`). Full write-up in
`F1_X22_TRIAGE_SHEET.md`.

- **`88fe4b2d`: the X16 addendum-1 suspicion is NOT confirmed.** Four `compare_docx_files` against
  four different golds, but `conj: "or"` -- matching any one passes. The checker is lenient by
  design; 0 of 3 means the output matched none of four accepted variants. Cause: agent. The task
  leaves the broken-checker candidate list.
- **`e135df7c`: confirmed, and systematic.** The agent types exactly the expected
  `file:///home/user/Desktop/...html` in all three runs across both models, reports success, and
  the **final screenshot shows Chrome with that exact path as the active tab, the sheet rendered as
  an HTML table**. The evaluator retrieved **zero artefacts** and scored 0.0. **21 of 21 runs** --
  `a0` and `e1b2` on both models, plus the null agent -- are FAILURE with no artefact. The task is
  unpassable on this infrastructure regardless of the agent.
- **Root cause, in code:** `env/osworld_eval.py:438-442`. With `conj="and"`, a `FileNotFoundError`
  from the `vm_file` getter **returns 0.0** instead of raising, so an unretrievable artefact becomes
  a *scored failure* indistinguishable from a wrong file, rather than the `EVAL_ERROR` the protocol
  would exclude from every rate.
- **Scope, measured:** among runs whose checker reads a `vm_file`, **94 of 403 failures (23%) have
  no artefact retrieved**, against **0 of 531 successes**. `e135df7c` accounts for 21; the other 73
  are thinly spread and **are not adjudicated** -- telling "the agent never created the file" from
  "the file was there and retrieval failed" needs the final screenshot run by run, which is exactly
  the check done here for one.
- **Consequence for X22:** `e135df7c` is in `heldoutP`, stage 1's set. One of 14 tasks contributes a
  guaranteed zero to **both** arms and dilutes the paired comparison; X16 addendum 1 applies, so the
  primary is reported with and without it. New bug-register entry **B7 (evaluator)**.
- **Not finished:** 111 of the 124 untriaged runs live on the external archive, which was unmounted
  during this session.

## V2 follow-up (2026-11-12). Aligning the rendering does NOT rescue E3, and why

V2 diagnosed E3's failure as a rendering misaligned with the checker's predicate and proposed
aligning it as "a different and cheaper fix, testable offline on these same runs". It was tested,
and **the proposed remedy fails**. The diagnosis of the defect was right; the prediction about its
consequence was wrong.

- **Setup.** Two experimental variants on the 11 adjudicable disagreements where E3 had usable
  non-gold artefacts, both reusing variant (b)'s frozen criteria so the ablation is clean:
  **d1** = (b) with the aligned rendering (pandas shape and value grid for sheets, fills and
  colours for slides); **d2** = d1 plus `IMPLICIT_RULES`, the checker semantics the task leaves
  unsaid, given to the auditor and never to the agent.
- **Result.** b **0/11** correct against the human labels, d1 **1/11**, d2 **1/11**. Exactly one
  verdict changes (`5d901039` Sonnet, `not_done` → `done`), in the right direction. The rules add
  nothing on top of the rendering.
- **Why it does not help, which is the finding.** On `347ef137` the aligned view literally prints
  `shape = 32 rows x 9 columns` and the added `Total` column, and the rule states that extras fail
  `sheet_data` — and E3 still answers *done*. It is not missing the fact. **E3 and the official
  checker are not asking the same question**: E3 asks whether the agent did what the instruction
  said, the checker asks whether the end state equals a specific gold artefact. On tasks where many
  states satisfy the instruction and one satisfies the gold, no rendering reconciles them. The gap
  is definitional, not informational.
- **Consequence.** E3 is closed as an instrument for adjudicating disagreements: 8.0% on the full
  V2 sample, 9% after the fix, against X15's resume condition of 80%. It keeps its two uses that do
  not depend on agreeing with the checker — flagging runs for human adjudication (the F1 triage,
  which worked: it surfaced both suspect checkers) and measuring coverage. A4 and X17 stay cut.
- **Note on the denominator.** V2 reported the artefact split as 0/16 using `bool(eval_artifacts)`.
  The strict definition used here -- a non-gold artefact that exists on disk -- gives 11. The
  conclusion is unchanged (E3 was wrong in every one of them either way); the strict definition is
  the correct one and is what this follow-up uses.

## F2 complete (2026-11-12). The no-op detector covers both runtimes, and corrects a claim

The detector read Codex's `mcp_tool_call` items only, so every Claude Code run fell out silently
and F2 reported on Astra alone. Rewritten on the shared reader `transcripts.py`, it now covers
**1,473 runs with a readable trajectory** across both runtimes.

| model | verdict | runs | comparisons | screen-unchanged | identical repeats | **repeat + unchanged** |
|---|---|---|---|---|---|---|
| Astra | SUCCESS | 430 | 3,297 | 241 (7.3%) | 15 | **0** |
| Astra | FAILURE | 196 | 2,684 | 293 (10.9%) | 54 | **0** |
| Sonnet | SUCCESS | 641 | 19,269 | 2,438 (12.7%) | 402 | **74** |
| Sonnet | FAILURE | 206 | 11,853 | 1,486 (12.5%) | 273 | **39** |

- **A claim of mine is corrected.** Earlier write-ups said no-op repetition "has a count of zero on
  298 runs", then "on 626 runs". That was true **for Astra only**, and only because the detector
  could not read Sonnet's transcripts. The phenomenon **does occur for Sonnet**: 113 occurrences.
- **H2's conclusion survives, its premise does not.** The mechanism is absent on Astra, the model
  H2 was designed for; and on Sonnet it is **not associated with failure** once exposure is
  accounted for -- 0.33% of comparisons in failures against 0.38% in successes, and screen-unchanged
  calls at 12.5% against 12.7%, which is no difference. The per-run gap (0.19 against 0.12) is
  entirely that failures act longer: 58 comparisons per run against 30.
- **Why fixing the parser was worth it.** It found something that was invisible, and the thing it
  found changes a stated fact without changing a decision. That is the better of the two outcomes a
  coverage fix can have.

## X17 closed (2026-11-12). On the evidence, not by running it again

X17 pre-registered the offline verifier as a *selector* among existing runs: per task, pick a run
E3 judges *done*. Class F came back negative (X17, 5/11: selected − random +0.0 on Astra, +1.8 on
Sonnet with the interval touching 0). The second pre-registered set, `heldoutP`, was to be run when
`heldoutP` completed. It is closed instead, as a **declared deviation**, for two independent
reasons.

- **It can no longer be run as specified.** The exploratory `heldoutP` trees are frozen incomplete
  (Astra `a0` 43/70 and `e1b2` 40/70, Sonnet 34/70 and 33/70, the same 6–7 expensive tasks missing
  in all four), and X22 re-runs `heldoutP` from scratch in its own trees. "The pre-registered second
  set" no longer exists in the form the pre-registration names.
- **Its premise is dead, and that is the real reason.** A selector works only if the verifier picks
  better than chance among a task's runs. V2 measured E3's precision on disagreements at **2/25 =
  8.0%**, and the follow-up showed that aligning the rendering to the checker's predicate moves it
  to 1/11 and no further, because E3 and the checker are not asking the same question. At that
  precision a selector cannot beat picking at random, which is exactly what class F already showed.
  Re-running it on a different set would spend judge quota to reproduce a known negative.
- **What is kept.** The class-F result stands as the reported negative, next to Phase 1's best-of-N
  (59.4% against 66.7% random). E3 keeps the two uses that do not require agreeing with the
  checker: flagging runs for human adjudication — which worked, the F1 triage surfaced both suspect
  checkers — and measuring coverage.
- **Reopening condition**, unchanged from X15 and now quantified: E3 rejection precision above 80%.
  It is at 8–9%.

## F1 addendum 2 (2026-11-12). The 94 zero-artefact failures, decomposed

The B7 finding raised a question with a denominator attached: of the failures on file-checked tasks
that retrieved no artefact, how many are the agent and how many are a retrieval failure like
`e135df7c`? Answered mechanically, with one test that needs no judgement:

> if **another judged run of the same task** retrieved its artefact, retrieval demonstrably works
> for that task, so a zero-artefact run of it is the agent not producing the file.

| | runs | |
|---|---|---|
| **agent** | 22 | another run of the task retrieved its artefact |
| **systematic** | 21 | ≥2 judged runs of the task and none ever retrieved: **all 21 are `e135df7c`** |
| **not determinable** | 51 | the task has a single judged run, so the test is vacuous |

- **`e135df7c` is the only confirmed systematic case.** Among tasks with enough runs to tell, no
  other shows the pattern. That bounds B7's scope: it is a real defect with a confirmed instance,
  not a widespread corruption of the pass rates.
- **The 51 cannot be settled from what is on disk.** The final screenshot decides it only for tasks
  whose completion is visible on screen (it decided `e135df7c`, where the URL bar carried the
  path); for "save a file" tasks it shows the application, not the filesystem. This is precisely
  the gap V1 exists to close.
- **V1 answers it, demonstrated.** Three of the 94 carry a final-state capture, and all three
  resolve immediately — the expected file (`dog_without_background.png`, `Alex Lee.pdf` ×2) is
  absent from the captured home listing, so the cause is the agent. **Every X22 run carries V1**, so
  this question is answerable by construction in the confirmatory campaign and will not need a
  forensic pass.

## Tool exploration (2026-11-12, user direction). Where a tool could still help, measured

The user's objection is right: we tested *a shell*, not *tools*. This note explores the space
against our own failure decomposition rather than the literature, and it ends somewhere different
from where it started — including a correction of a number this same session put forward.

### 1. The visibility ceiling, and why it is not the headroom

V2 found the offline verifier wrong because its view of an artefact was not aligned with the
predicate the checker evaluates. The agent might fail the same way, so `tool_pool.py` classifies
every FAILURE that kept both a result and a gold artefact by what the difference IS (147 runs, the
null agent excluded):

| class | runs | share | reachable by a predicate-aligned read-back? |
|---|---|---|---|
| content (wrong values) | 72 | 49% | partly — a shell already shows values |
| **shape** (extra column/row, shifted table) | **47** | **32%** | **yes, and only by one that states the shape** |
| identical rendering | 21 | 14% | no — the difference is outside the rendering |
| formatting (fills, fonts) | 7 | 5% | yes, only by one that exposes fills |

That gives a **37% visibility ceiling**. **It is not the headroom, and reporting it as such was
loose.** Sizing the differences inside each class:

| class | n | median diff | ≤5 lines | 6–30 | 31–150 | >150 |
|---|---|---|---|---|---|---|
| shape | 41 | 72 | **0** | 4 | 35 | 2 |
| content | 59 | 83 | 8 | 16 | 29 | 6 |
| formatting | 4 | 6 | 0 | 4 | 0 | 0 |

**Inside the shape class not one failure is a near miss.** The clean story — a correct sheet plus
one helper column, as in `347ef137` — is a minority, not the type. Most shape failures are sheets
that are also substantively wrong, so stating the shape would show the agent a symptom of a deeper
failure, not the failure. Failures with a small difference across all actionable classes:
**32 of 125, 26%**, and they are mostly **content**, not shape.

### 2. And the content near misses are where the shell already reaches

A correction of this session's own framing: the X12 audit found read-only inspection dominating a
*subset* (Sonnet's SUCCESS runs on `controls`), and that was then generalised into "the agent
already reads its work back". Across all code-arm commands the classifier's `file_edit` class is
**150 genuine writes against 14 read-only commands mislabelled** (`openpyxl.load_workbook` matches
the `file_edit` pattern) and 3 uncertain. The shell was used for real work, not only inspection,
**and the pass rate still moved −1.8 points.**

### 3. What this leaves

The failure mass is "the agent produced substantively different content". That is a **task
execution** failure, not a **verification** failure, so a read-back tool addresses the wrong thing,
and the shell already covers the part a read-back would reach.

The tool hypothesis still standing is the **write side**: semantic application operations (UNO for
LibreOffice) that let the agent *construct* the right object instead of assembling it through the
GUI. It is the one thing neither `computer` nor `run_command` provides, and it is aimed at the
large differences rather than the small ones. External evidence, all on weaker models and none on a
frontier model on OSWorld-Verified: ComputerRL 103 generated APIs (GPT-4o Office 6.2 → 27.9), UFO2
API-first with GUI fallback (+6–8 on 27 office tasks), UltraCUA (+4 on an o3 planner).

**The honest prior against it:** these gains shrink as the base agent strengthens — GPT-4o +15, o1
+8, o3-planner +4, Opus 5 +4.4 on top of an existing CLI. At our 71–80% the expectation is low
single digits, and `gates/power_check.py` says the calendar cannot confirm low single digits: the
design needs an effect that rescues ≥30% of failed tasks.

**So the proposal is not a confirmatory arm.** It is a *development-phase mechanism measurement*,
in-sample on `classP`, with a minimal Calc UNO surface, measuring adoption and the shape/structure
error rate rather than a pass rate — the same shape as X12's addition 2, which is what made X12
interpretable as a negative instead of ambiguous. Whether it is worth the quota is a decision for
the user, and it is only possible before 22/11 as development.

### 4. A defect to record

`code_adoption.py`'s `file_edit` class matches `openpyxl`, so read-only inspection through openpyxl
is counted as a file edit. The effect is small here (14 of 167) but the X12 report cites these
classes, so the caveat belongs next to them.

## Harness audit (2026-11-12, user direction). `proposta_harness_osworld.md`, four points adopted

The proposal was analysed section by section. It is a good specification document and a poor
execution plan, because it was written without knowing the harness exists: §2.1 (provenance) and §9
(a frozen campaign lock) are already built and running; §2.3 is unfounded (the clock exemption is an
exact-identity frozenset, not a pattern match); §2.2 is wrong in its direction (the `:0` it wants
corrected sits in the verbatim-vendored upstream prompt, so it must be *declared*, not fixed, or the
protocol stops being the official one); and §3, a greenfield restructure, is refused 17 days from
the freeze. Four points were real gaps, and all four are now closed in code.

### §5 — the observation surface was declared wrong (lock amendment 3)

Every run recorded `observation: "screenshot"`, including the code arms. That is false:
`run_command` returns the exit code, stdout and stderr of the command to the model, capped at 8,000
characters each. The surface is now declared **per arm** (`runners/common.observation_surface`),
recorded per run, frozen in the lock, and asserted by Gate B — which previously expected
`"screenshot"` from every arm and would have blessed the false record.

The decision this freezes: **GUI perception stays screenshot-only in every arm; command output is
admitted in the code arms under the tool contract.** The cost is declared with it — `code2` is not
comparable to the other three stage-1 arms on perception, so **no stage-1 table may rank the four
arms without that caveat**: one of them reads text the others cannot see.

### §4 — idempotency is unimplementable here, and the failure it guards against never happened

The proposal asks for deduplication keyed on the MCP call id. Our tools are plain FastMCP functions
and receive only their arguments: the JSON-RPC envelope, and with it the request id, never reaches
our layer. So the fix was measured instead of assumed, in the one place the two sides of the channel
are counted independently — the server's own step counter (`agent_steps_used`, from its state file)
against the calls the transcript shows, with the server's accounting rules replayed
(`campaign_analysis/call_delivery.py`, 1,542 runs, both runtimes).

**Surplus: 0 of 1,542.** No MCP call was ever executed more than once. The deduplication would have
had nothing to deduplicate.

The measurement found a different defect, in the opposite direction. One run (Sonnet, `e1card2`,
`06ca5602` run_2) shows the step counter going **backwards mid-run**: `0,1,2,3` → a tool result with
`is_error` → `0,1,2`. The MCP server is a stdio subprocess of the CLI; when it dies the client
restarts it, and the fresh `ComputerSession` started at zero — **a second 100-step budget**,
invisible in `agent_steps_used`, which only ever reads the last session. Three steps were handed
back here and no run came near the cap, so no result changes; the mechanism is the point. Both
halves are now fixed: `mcp/server.py` carries the count over from the state file (which
`reset_mcp_state` deletes before each attempt, so it can only hold *this* attempt's steps), and the
restart is recorded per run as `agent_step_counter_resets`, which **Gate B halts on** — a server
that died mid-action leaves screenshots of a desktop nobody was driving.

### §2.4 — tool-surface enforcement is detection, and the lock now says so

Declared in the lock: the surface is **configured in advance** (the MCP server registers `computer`
plus the arm's declared tools and nothing else; Codex runs with its own tools disabled and an
explicit allowed-MCP-tools list, Claude Code with all 32 built-in tools denied), **verified after
execution** (transcript plus, for Codex, the rollout; an unverifiable run is never recorded as
clean), and a violation is **scored 0 and kept** — never retried, never excluded, either of which
would resample toward runs that happen not to violate. The limit is stated with it: the audit runs
when the agent has stopped, so a call that slipped past the configuration has already executed in
the guest. `code` sat at 7.1%, which is why Gate B halts above 5% of a 40-run window.

### §6 — phase boundaries

`result.json` now carries `phase_seconds` (`provision`, `setup`, `agent`, `bounce`) and
`eval.json` carries `eval_seconds`; scoring rides with the score because the Claude runner writes
its result before it scores. Recording only the total left the first question of any failure
analysis — was it the agent or the guest? — unanswerable from disk. Recorded with it:
`agent_sessions` and `task_timeout_per_session_s`, because **an arm that resumes the CLI gets
`TASK_TIMEOUT` a second time**: a bounce run's wall-clock ceiling is 2 × 14,400 s, and a table of
durations must not treat the two as the same protocol.

### What was refused, and why it stays refused

§3's restructure, and any change to the vendored upstream prompt. Seventeen days from the freeze the
question is not whether a different harness would be nicer; it is whether a change can be made,
tested and have its effect on the frozen declarations understood before X22 starts. These four
could. A restructure cannot, and it would invalidate every arm comparison already measured.
