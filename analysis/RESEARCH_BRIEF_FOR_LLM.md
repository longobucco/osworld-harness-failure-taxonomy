# Research brief: improving a closed computer-use agent on OSWorld-Verified through harness-side changes

*Self-contained brief for a research LLM with web access. Written 2026-10-19. Read it fully before searching. Everything under "Our data" is measured by us and can be taken as given; everything under "Already found" was read by us only partly and must be verified.*

## 1. Your task

Find, verify and rank **modifications that would give a real, measurable benefit to one specific agent on OSWorld-Verified**, with emphasis on **tools provided to the agent** (the specific tool is not important; the benefit is) and on **completion verification**. Prefer evidence from 2025-2026 papers, technical reports, system cards and open-source harnesses. Report where evidence is weak, conflicting, or only vendor-reported.

Deliver: (a) a ranked list of interventions with expected effect size, evidence quality and implementation recipe; (b) a table of sources with what you actually read (full text / abstract / secondary); (c) a list of contradictions and open questions; (d) concrete answers to the questions in section 6.

## 2. The agent and the setting (constraints that bound the answer)

- **Agent:** `gpt-6-astra` (a closed OpenAI model) driven through the **Codex CLI** (`codex exec`), reasoning effort max, one MCP tool `computer` (screenshot, click, type, key, scroll, drag, wait; actions can be batched in one call). No weight access, no fine-tuning. Only the system prompt, the tool list, the harness and the task prompt can change. The runner already injects the official OSWorld system prompt through `model_instructions_file`, so an appended paragraph is cheap.
- **Benchmark:** OSWorld-Verified (369 tasks; 361 without the 8 Google Drive tasks; Ubuntu desktop; checkers read the final machine state and compare files with gold files). Official protocol: 1080p screenshots, 100 steps, pass@1 over 5 runs, official evaluators pinned to upstream commit `091f5ef`. Our guest is a Daytona sandbox (bare Openbox session, no GNOME shell).
- **Rule of the project:** infrastructure fixes are admitted into the replication number; anything that adds agent capability (new tools, self-verification, retries, best-of-N) must be a **separate declared "intervention arm"**. So answers must be implementable as such arms and must not rely on the grader.
- **Quotas:** the CLI has usage limits that dominated past campaigns; cost per run is about $0.38 (estimated list price), median 7 tool calls and 132 s per run.
- **No oracle leakage:** any verifier or tool may see the task instruction and the live machine, never the evaluator, the gold files or the benchmark's own results.

## 3. Our data (measured)

**Result.** astra-new: 749 informative runs over 155 tasks, 71.4% pass (Claude Sonnet 5 on the same infrastructure: 71.3%; vendor-published Sonnet 5: 81.2%). 214 failed runs.

**Failed astra-new runs by cause** (each of 99 failing tasks was read: actions, transcript, final message, saved output files vs gold, final screenshots):

| cause | failed runs | pp of 749 | model-side lever? |
|---|---|---|---|
| bare desktop / missing dependency / agent gave up (class F, 11 tasks) | 45 | 6.0 | yes: tools, knowledge |
| checker strictness or ambiguous task | 41 | 5.5 | no |
| genuine agent error (15 tasks) | 38 | 5.1 | yes: verification |
| setting applied in GUI but not registered where checker reads it (GIMP gimprc/sessionrc/action-history, Impress presenter console, terminal size) | 35 | 4.7 | unclear, likely guest |
| live sites blocking the sandbox | 28 | 3.7 | no |
| scored FAILURE by a harness rule (clock tool forbidden) | 12 (22 incl. other classes) | 1.6 | no |
| unexplained | 8 | 1.1 | open |
| desktop-tool errors | 7 | 0.9 | no |

**Class F, the largest model-reachable pool.** On GNOME-settings tasks (screen lock, do-not-disturb, screen dimming, favourites, text size, volume, default player, installing Spotify) Astra opens a terminal, runs `DISPLAY=:0 gnome-control-center ...`, sees it fail and declares [INFEASIBLE]. None of its 25 runs on these tasks ever ran `gsettings`. In an earlier harness (Phase 1) Claude Sonnet 5 had a Python/command tool and solved three of these tasks 3/3 with `gsettings set ...` while the screen stayed black. Astra also gives up on 11.8% of feasible tasks (Sonnet 5: 1.7%) and is almost never wrong on infeasible-by-design tasks (63/64).

**The 15 own-fault tasks and why** (certainty: all read from saved files, screenshots or diffs unless stated):

| pattern | tasks | mistake |
|---|---|---|
| P1 claimed done on state not visible in screenshots | Chrome cookie DB still holds 2 Amazon cookies after "delete"; chart absent from saved xlsx; VS Code workspace folders in wrong order; slide-number colour set per slide but not on the master; pivot tables placed one row too low; pivot layout differs | the visible result looked right, the stored state was not; all six detectable by reading the saved artefact |
| P2 more or different than asked | helper cells/extra sheet added; "hide N/A" done with conditional formatting; steel blue 2A6099 instead of 0000FF; auto-generated Impress summary slide rewritten by hand; fill set through a mechanism that stores BACKGROUND not SOLID | approximate goal, wrong mechanism or larger footprint |
| P3 wrong end state | ended on a different URL than expected; carried out an infeasible task by installing a package; secure SFTP chroot where the checker needs a writable home | misjudged the final state |
| P4 slip in a multi-step edit | duplicated slides in the wrong order after paste/undo | execution error |

**Our own scaffold experiments (Claude Sonnet 5, Phase 1 harness, small samples):** self-verification by re-observing: 0/12 changes; in-loop screenshot+accessibility-tree verifier with real retry: 0/25 genuine changes; "Verify-Replan" state machine with read-only auditor: precision of "verified done" 35% (57% after a prompt fix) against a 90% pre-registered gate; independent offline verifier (fresh session, instruction + final screenshot) caught 41.7% of false completions vs 0% for the agent's self-report; verifier majority vote agrees with the official majority 71.7% vs 48.9% for self-report; offline best-of-N selection 59.4% vs 66.7% for random; 300-turn cap, forced diff loop, explicit decomposition: no effect; restricting the Python tool: worse. Read-back tools were already used in 73.2% of the always-fail runs that had a Python tool. Interpretation: a screenshot-only verifier cannot contradict an agent that has a richer non-visual channel; criteria like an exact hex colour cannot be checked from pixels.

**Upper bounds.** Fixing every own-fault run: 71.4% to about 76.5%. Perfect-selector best-of-3 / best-of-5 over our per-task pass rates: 75.9% / 77.0%. 27 of 155 tasks are flaky (mixed pass/fail).

## 4. Already found (verify; most read only as abstract or in part)

- **Hybrid GUI+CLI / tools:** Qwen-UI-Agent (arXiv 2607.28227; `cli_command`, `api_call`, 79.5% OSWorld-Verified); CUA-Universe (2609.05374; OSWorld subset 23.4% to 40.2% GUI+CLI for a fine-tuned 9B, bounded registry of ~404 JSON commands, base models rarely use the CLI); OSWorld-MCP (2510.24563; 158 tools; Claude 4 Sonnet 40.1 to 43.3 at 50 steps; best invocation rate 36.3%; removing tool retrieval hurts); "Screenshots or Tools?" (2608.03327; prompting triples tool calls without accuracy gain; semantic failures of parameter-heavy tools; instruct vs thinking models); UI-TARS-2 GUI-SDK (2509.02544); OSWorld 2.0 (2606.29537; switching between code and GUI correlated with zero scores; agents bypass the interface).
- **Verification and termination:** OSWorld 2.0 (agents submit without verifying; recovery+repair under 7% of budget); Evidence-Carrying Termination (2608.23623, tool-use agents, not GUI); Rubrics Before Rollouts (NeurIPS 2026 listing; rubric from the initialised VM; Best@16 70.2% with Sonnet 4.6); The Art of Building Verifiers for Computer Use Agents / Universal Verifier (2604.06240); VAGEN agentic reward modelling (2602.00575; 92.9% vs 83.7% agreement, partly conflicting figure 84.7); "Teach it to stop, not just to click" (2607.17136; static prompts inert, verifier hints fix semantic but not grounding failures, k-seed reporting); CUADebug (2608.02643; automatic root-causing only 11.2% to 19.6%).
- **Test-time scaling:** Behavior Best-of-N / Agent S3 (2510.02250; 62.6% to 69.9% at N=10; judge 78.4%); GTA1 (2507.05791); a critique of inflated best-of-N leaderboards (2605.20530).
- **Knowledge/memory:** online skill evolution (2609.04869; +5.7 to +18.6 pp, unstable); VisualSkill (2606.18448; large gains on CUA-World/OSExpert, near zero on OSWorld LibreOffice with a Qwen agent); OS-Symphony (2601.07779; search and reflection ablation); Proced-Mem.
- **Leaderboard snapshot (self-reported):** Claude Fable 5 85.0%, Claude Sonnet 5 81.2%, Qwen3.8-Max 86.1%, GPT-5.4 75.0%; Anthropic's runs use a revised harness with a fixed zoom tool.

## 5. What we could not find (please try)

- A **controlled ablation of a shell/command tool on OSWorld-Verified for a frontier model** (not a fine-tuned small one), including how the tool was presented (prompt text, capability card) and per-application effects, especially LibreOffice, GNOME settings and GIMP.
- **How the top OSWorld-Verified systems (>80%) are actually harnessed**: tools available, prompts, verification, step budgets (system cards, technical reports, open-source harnesses).
- Evidence on **post-hoc state inspection tools for office documents** (python-pptx, openpyxl, UNO) given to a GUI agent, with measured effect on false completions.
- Measured effect of an **audit-before-DONE prompt** or **runtime-enforced verification** on GUI agents (not coding agents), and any evidence for GPT-class models specifically.
- How GPT models behave with **Codex-CLI-style harnesses on desktop tasks**: known failure modes (giving up, batching, not using the terminal), documented prompting guidance from OpenAI.
- Whether **making an app flush configuration** (clean quit) before evaluation is a known OSWorld issue (GIMP gimprc, LibreOffice registrymodifications.xcu), and how other harnesses handle post-config.

## 6. Questions to answer

1. Which tool additions have the **best documented effect** on OSWorld-Verified for frontier models (not small fine-tuned ones)? Give numbers, the baseline, step budget, and whether the harness was the official one.
2. For a model that **declares infeasible when a GUI settings app is missing**, what interventions (card, hint, tool, prompt) are documented to make it fall back to the command line? Include failure modes (tool ignored, wrong parameters, success returned on zero-effect calls).
3. What is the **best design for an evidence-based completion check** for GUI agents that uses a non-visual channel on the saved state? Compare rubric-before-rollout, read-only environment probes, certificate-based termination, enforced stop hooks. Which results are for GUI agents and which are extrapolated from coding/tool agents?
4. What are the **documented risks** of each (reward hacking, bypassing the interface, side effects on application state, running applications overwriting edited files, verifier false positives)? How do others measure them?
5. Is **best-of-N with a grounded selector** worth its cost for a pass@1-style protocol? What selector accuracy is needed to beat random on tasks with 20-80% pass rates?
6. For **per-application skills or documentation retrieval**, what evidence exists on OSWorld itself (not other benchmarks), and what held-out designs avoid test contamination?
7. Which of these generalise to **GPT-class models in a CLI harness**, as opposed to Claude- or Qwen-based systems?
8. Propose a **minimal ablation ladder** (arms, controls, metrics, sample sizes, statistics) that separates the contribution of tools from verification, given about 5 runs per task and a limited quota. Use the sizes in section 3 for power estimates.

## 7. How to work

- Prefer primary sources (arXiv full text, system cards, official docs, GitHub harnesses). For every number, state the source, benchmark version, step budget, number of runs, whether it is vendor-reported, and whether you read the full text.
- Search recent work (2025-2026) first, then foundations (Agent S/S2/S3, OSWorld, OSWorld-MCP, CoAct-1, UI-TARS-2, OpenCUA, EvoCUA).
- Flag figures that disagree across versions of the same paper, and any claim that depends on a different benchmark variant (OSWorld vs OSWorld-Verified vs OSWorld 2.0).
- Do not recommend changes that read the evaluator or gold files, or that tune prompts to the specific 15 failing tasks.
- Be explicit about what is inference. Keep the final report under about 4,000 words plus tables, ordered by expected benefit on the pools in section 3.
