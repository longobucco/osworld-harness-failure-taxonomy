# Improving gpt-6-astra on the tasks it fails by its own fault: research and implementation plan

*Written 2026-10-19. Companion to `ASTRA_ANALYSIS.md` (the task-by-task failure analysis) and to the experiments of thesis Chapter 4 (G5, G10, Verify-Replan). **The decision on what the experiment explores and what is set aside is in section 6** (2026-10-19), written after an external research report (`RESEARCH_BRIEF_FOR_LLM.md` → `RESEARCH_REPORT_FROM_LLM.md`); Appendix A keeps the first proposal for the record. Evidence tags: **[own data]** measured in this project; **[paper]** read from the source; **[abstract/secondary]** only an abstract, a summary page or a blog was read, so the number is not verified; **[inference]** my reasoning, not a finding.*

## 1. What exactly is being improved

`ASTRA_ANALYSIS.md` isolates **15 tasks** where the failure is attributable to the model (the environment, the harness and the checker work as intended). They produce **38 of the 214 failed informative runs** of astra-new (17.8%), i.e. **5.1 percentage points of its 749 informative runs**. [own data]

Consequences for what is worth doing:

- **Ceiling.** If every one of those runs became a pass, astra-new would move from 71.4% to about 76.5%. A realistic intervention recovers a fraction of that: plan for +1 to +2.5 points, not +5. [inference]
- **Order of magnitude against other levers.** Other causes of failure are larger and cheaper to remove: 22 runs (2.9 points) voided by the clock-tool rule, the desktop-tool errors, the sites that block the sandbox, and the `os` tasks where Astra gives up on a bare desktop. Fixing the harness or the guest is a larger gain than improving the model. [own data] This research is about the model-side lever only, as asked.
- **Rule of the project.** Thesis Chapter 3 admits only infrastructure fixes into the replication; agent scaffolds that add capabilities (self-verification, retries) are admitted only as a **separate declared arm**, never into the replication number. Everything below is therefore an *intervention arm*. [own data]

### 1.1 The 15 failures grouped by the mistake

| pattern | tasks | what the agent did wrong |
|---|---|---|
| **P1. Claimed done on a state it could not see** | `7b6c7e24` (Chrome cookie database still holds two Amazon cookies), `3a7c8185` (chart absent from the saved file), `6ed0a554` (VS Code folders in the wrong order), `ac9bb6cb` (slide-number colour set on slides, not on the master), `30e3e107` (pivot tables one row too low), `1de60575` (pivot layout/fields differ) | The visible result looked right; the stored state was not. All six are detectable by reading the saved artefact. |
| **P2. Added or altered more than asked, or read the request loosely** | `347ef137` (helper cells / extra sheet), `6054afcb` ("hide" done with conditional formatting), `3b27600c` (steel blue 2A6099 instead of pure blue), `af23762e` (rewrote the generated summary slide), `9cf05d24` (colour set through a mechanism that does not store a solid fill) | The goal state was approximately met with a different mechanism or a larger footprint than a canonical solution. |
| **P3. Wrong end state or wrong constraint** | `9f935cce` (ended on another page than the expected URL), `5ca86c6f` (carried out an infeasible task by installing a package), `5812b315` (secure SFTP chroot where the checker needs a writable home) | Misjudged what the final state should be. |
| **P4. Slip in a multi-step edit** | `9ec204e4` (duplicated slides in the wrong order after paste/undo) | Execution error inside a long GUI sequence. |

Roughly 11 of 15 (P1 and P2) are of the type "right-looking, wrong stored state". This matters because of what the project already learned about verification (next section).

## 2. What this project has already measured about verification [own data]

From thesis Chapter 4 (Phase 1, Claude Sonnet 5, 12 to 56 runs per arm):

| intervention | result |
|---|---|
| Self-verification, agent re-observes | 0/12 changes of the final answer |
| In-loop verifier with a real retry (screenshot + accessibility tree) | 0/25 genuine changes of the self-report |
| Verify-Replan state machine with a read-only auditor | auditor never said "not done"; 22 of 34 "verified done" were official failures: precision 35.3%, 57.1% after a prompt fix, against a pre-registered gate of 90% |
| Independent offline verifier (fresh session, instruction + final screenshot) | caught 5 of 12 false completions (41.7%) against 0 of 12 for the agent's own report |
| Verifier majority vote over flaky tasks, offline | agrees with the official majority 71.7% against 48.9% for the agent's self-report |
| Best-of-N selection, offline | 59.4% against 66.7% for random selection (worse) |
| More turns (300), forced diff loop, explicit decomposition | no effect |

The diagnosis written then: *a screenshot-only verifier cannot contradict an agent that has, and knows it has, a richer non-visual channel; criteria such as the exact hexadecimal colour of a presentation cannot be checked from a screenshot and an accessibility tree.* Giving the verifier the same tools was "not attempted" because of oracle-contamination risk.

The 15 failures above are exactly that case: 6 of them are undetectable from pixels (a cookie, a chart count in a file, a master slide field, a folder order, a cell offset). The most promising unexplored direction is therefore **verification through a non-visual channel on the saved artefact**, which Astra, unlike the Phase 1 auditor, can reach from a terminal inside the official protocol.

## 3. What the literature says

### 3.1 The same failure is the dominant one elsewhere
- **OSWorld 2.0** (long-horizon tasks, 108 tasks, 500 steps): the best agent completes 20.6% while earning a 54.8% partial score; failures "arise less from doing nothing than from losing constraints, relying on incomplete state, or failing to verify the outcome". Recovery and repair take under 7% of the action budget for every model; agents notice a problem and still submit; one case study shows a final check that validated the agent's own five-row story and not task completeness. Recommendations: verify task-critical properties before submitting, let noticed errors trigger repair, keep an explicit task state, commit to one solution style (switching between code and GUI correlated with more zero scores). [paper, partly read: first 100k of 287k characters] <https://arxiv.org/html/2606.29537v1>
- **Premature completion** is named independently by several teams; reported mitigations are reproduction-first prompting, a runtime that blocks termination until a verification step ran, and pre-completion checklists. Reported gains (Terminal Bench 2.0: 52.8% to 66.5% for a bundle of harness changes including checklists; 81.8% with enforced verification) come from secondary pages, are for terminal or code work, and are not isolated per change; the same page warns that strong models verify internally and that enforced verification without an iteration cap can cause the opposite failure. [secondary] <https://agentpatterns.ai/patterns/anti-patterns/premature-completion/>
- **Vendor guidance.** Anthropic's computer-use documentation recommends the prompt "After each step, take a screenshot and carefully evaluate if you have achieved the right outcome..." and notes that the model "sometimes assumes outcomes of its actions without explicitly checking their results". It is a screenshot loop, which is the channel our own data shows to be insufficient for P1. [paper/docs] <https://platform.claude.com/docs/en/docs/agents-and-tools/tool-use/computer-use-tool> OpenAI's Codex guidance likewise says results are better when the agent can verify its work (tests, reproduction steps). [secondary mirror] <https://developers.openai.com/codex/learn/best-practices.md>

### 3.2 Verifiers
- **The Universal Verifier** (Rosset et al., Microsoft, 2026): rubric from the goal with non-overlapping criteria, separate process and outcome scores, controllable versus uncontrollable failures, all screenshots considered, screenshot evidence over the agent's claims. Agreement with humans comparable to human-human agreement; false positives near zero against at least 45% (WebVoyager) and 22% (WebJudge). Built for evaluation and training-data filtering; use as an inference-time gate is my extrapolation, not a reported result. [abstract/secondary] <https://arxiv.org/abs/2604.06240>
- **Agentic Reward Modeling / VAGEN** (verifier that probes the live environment read-only, progressively from cheap to expensive): reported to reach 92.9% agreement with human ground truth on OSWorld-Verified against 83.7% for the best passive baseline (a related paper quotes 84.7; I could not reconcile). **Resolved (6.10):** 92.9% is against human labels, 84.7 and 83.7 are two different baselines (FullTrajEval, ZeroGUI); against the official scripts VAGEN reaches 83.1% accuracy and 79.2% precision. It also found that scripted checkers produce false negatives. It is a reward model, not an agent-improvement experiment. [abstract/secondary] <https://arxiv.org/html/2602.00575>
- **"Teach it to stop, not just to click"** (Sahu and Pandey, July 2026), on a 35B open agent in web mirrors: a stronger VLM as completion verifier works as hint, teacher, reward and gate. Findings: static instructions and exemplars in the prompt produced zero correct emissions in about 80 iterations; injecting the verifier's hint in-context repaired *semantic* failures (the over-execution after done) but not *perceptual grounding* ones; a fixed token (done) is learned reliably (0.97), open-ended corrections only partly (0.14 to 0.71); the repair reaches task success only when it is the sole remaining blocker (8/20 against 0/15). Its central warning: single-run numbers mislead (training-seed effect at most 10%, data draw up to 48% of variance, bimodal run distributions), so report k-seed results. [paper, first third read] <https://arxiv.org/pdf/2607.17136>
- **CUADebug** (204 annotated failed OSWorld trajectories): reasoning-and-control errors are the largest family (110), then perception (36), grounding/interaction (25), external (13), infeasible (20). An automated debugger raises joint step-and-type diagnosis only from 11.2% to 19.6%, so **automatic root-causing of failures is not yet reliable**; keep the human analysis of the ledger. [abstract/secondary] <https://arxiv.org/pdf/2608.02643>

### 3.3 Test-time scaling
- **Behavior Best-of-N** (Agent S3): N parallel rollouts, each condensed into a behavior narrative of per-step facts, a judge compares narratives. On OSWorld 62.6% single agent to 69.9% with N=10 (GPT-5), 60.2% for GPT-5 mini at N=10; judge accuracy 78.4% on the decisive tasks (92.8% by human review). Cost is roughly N times a single run (the page gives no figures). Our own offline best-of-N on Sonnet 5 selected worse than random (59.4% vs 66.7%), a caution that the selector, not the sampling, is the weak part. [page + own data] <https://www.simular.ai/articles/agent-s3>, <https://arxiv.org/abs/2510.02250>
- A critique notes that best-of-N inflates leaderboard numbers with an order of magnitude more compute than single shot (65.6% to 69.9% for Agent S3 with GPT-5), so it must not be compared with a pass@1 replication. [abstract/secondary] <https://arxiv.org/html/2605.20530v1> **Correction (6.10):** 2605.20530 is AgentAtlas, a diagnostic framework, not this critique; the figure is unverified.

### 3.4 Action space
- **CoAct-1**: an orchestrator routes subtasks to a GUI operator or a programmer agent that runs scripts; 60.8% on OSWorld and 10.15 average steps against 15. Whether the gain holds in office applications was not in the abstract. [abstract] <https://arxiv.org/abs/2508.03923>
- **OSWorld-MCP**: adding 158 MCP tools lifts success (for example Claude 4 Sonnet 40.1% to 43.3% at 50 steps) but even the best model invokes tools in only about 36% of the cases where it could. [abstract/secondary] <https://iclr.cc/virtual/2026/poster/10007133>
- Programmatic LibreOffice access (UNO, python-pptx, openpyxl) exists as community skills; none of the sources I found measures it on OSWorld. [secondary] <https://vibeindex.ai/skills/dfk1352/libreoffice-skills/libreoffice-impress>

### 3.5 Memory and skills
- **Online skill evolution** (Hu et al., Sep 2026): a versioned skill library updated from trajectories and evaluator feedback, frozen executor; after a five-iteration warm-up it beats an empty-library control in all four OSWorld domains tested, by 5.7 to 18.6 points, with unstable and domain-dependent gains and "revision churn" in GIMP where repeated edits did not recover the task. [paper, abstract and intro read] <https://arxiv.org/pdf/2609.04869>
- **Proced-Mem** reports a drop of 30 to 42 MAP when retrieving procedures for novel contexts (generalization cliff). [abstract/secondary] <https://iclr.cc/virtual/2026/10021288>

### 3.6 Training (not available for Astra)
EvoCUA (verifier-based synthetic tasks with executable validators, self-correction from failures) reports 56.7% on OSWorld for an open 32B model [abstract/secondary] <https://icml.cc/virtual/2026/67801>. Astra is a closed model run through the Codex CLI, so weight updates are out of scope for this project; they matter only if the startup trains its own agent.

## 4. Candidate interventions

Each is an *intervention arm*, run on top of the unchanged official protocol and reported separately. "Targets" refers to the patterns of section 1.1.

### I1. Pre-completion artefact audit in the system prompt (cheapest; recommended first)
- **Idea.** Append a short protocol to the official system prompt before the agent may answer DONE: (1) list the requirements of the instruction as a checklist; (2) save in the required format; (3) **inspect the saved artefact from a terminal with a read-only command** and compare each requirement with what is stored, not with what the screen shows; (4) state evidence for each item; (5) check the footprint: nothing added beyond the request; (6) only then answer.
- **Targets.** P1 directly (cookies: `sqlite3 Cookies "select host_key from cookies"`; pptx: unzip and grep the master; workspace file: `cat project.code-workspace`; xlsx: openpyxl; chart count), P2 partly (footprint rule).
- **Implementation here.** The Codex runner already injects the official prompt through `model_instructions_file` (`tests/test_official_codex_runner.py`), so the arm is one extra paragraph appended there, selected by a flag, with the protocol version recorded in provenance.
- **Why it might work where Phase 1 failed.** The Phase 1 verifier lacked a non-visual channel; here the agent already has a terminal and the task states are readable files. **Why it might not:** "Teach it to stop" found that static instructions are inert when a false percept outranks them, and the premature-completion page notes that strong models already verify internally. Astra's median is 7 calls per run, so it clearly does little post-hoc checking; whether the instruction changes that is an empirical question. [inference]
- **Cost.** About +3 to +8 tool calls per run; at Astra's list price roughly +$0.05 to +$0.15 per run. [inference from own cost data]
- **Risks.** Over-checking can introduce side effects (opening a second app, altering files); terminal inspection must be read-only; Chapter 3 already discusses the agent bypassing the GUI. Keep the instruction narrow: *inspect, do not repair from the terminal unless the GUI route failed.*

### I2. Runtime done-gate with an artefact-aware verifier and a single retry
- **Idea.** When Astra emits DONE, a separate read-only verifier session (fresh context) receives only the instruction, the agent's final message, a list of the files the task names or the agent saved, and a restricted tool set (read files, list processes, query SQLite, unzip; **no write, no access to the evaluator or gold**). It returns pass/fail per requirement with evidence. On fail the agent is resumed once with the findings.
- **Evidence for the shape.** Verifier-as-gate is the design of "Teach it to stop"; the read-only probing environment is VAGEN's; our own G5 showed that an in-loop retry without a non-visual channel changed nothing (0/25) and that an offline verifier caught 41.7%.
- **Hard constraint.** The oracle must not leak: derive the criteria from the instruction alone, log every verifier call, and forbid reads under the results tree and the evaluator files. State in the write-up that the verifier is part of the intervention arm, not of the replication.
- **Cost.** One more model session per run (about doubles the cost of a run); one resume at most.
- **Risks.** False "pass" (precision was 35% to 57% for screenshot auditors) and false "fail" that makes a good run worse; cap retries at one; measure regressions on controls.

### I3. Best-of-N with a behaviour-narrative judge
- **Idea.** N=3 to 5 rollouts per task; condense each into facts including *artefact evidence*; a judge picks. Published gain +7.3 points at N=10 on a different harness; our offline selector was below random.
- **Verdict.** Highest cost (N times), and it compares poorly with a pass@1 protocol. Keep for a last stage, and only with the artefact evidence of I1 in the narratives. Not recommended as the first experiment. [inference]

### I4. Code-assisted office editing through the terminal
- **Idea.** Offer short recipes (python-pptx, openpyxl, LibreOffice headless/UNO) for deterministic edits: fills, ordering, slide-master properties, cell ranges, hidden rows.
- **Targets.** P1/P2/P4 where the edit is structural (folder order, master fields, hidden rows, exact colour, no extra cells). **Not** pivot tables (`30e3e107`, `1de60575`): there is no simple scripted equivalent.
- **Caveats.** The official protocol allows the terminal, but OSWorld 2.0 found switching between code and GUI correlated with more zero scores, and agents that bypass the interface are a safety concern; a file edited behind a running LibreOffice may be overwritten at its next save. The checkers compare stored structure (for instance run splitting or fill type), so a scripted edit may match better *or* worse than a GUI one; `986fc832` (split runs) shows how fragile this is. [inference]

### I5. App-specific skill cards retrieved by application
- **Idea.** Short, curated procedures per application (Impress: slide properties background versus master; slide numbers live on the master; Calc: choose the pivot output cell; Chrome: close the site's tabs before checking cookies; VS Code: workspace folder order) loaded when the task's application is known, via a catalogue as in the skill-evolution paper.
- **Evidence.** +5.7 to +18.6 points on four OSWorld domains for an evolving library, unstable and domain dependent; retrieval degrades on novel contexts.
- **Validity warning (important).** Cards written from *these* 15 failures and then evaluated on *the same* 15 tasks measure memorisation of the test set, not a general improvement. Valid designs: cards derived from application documentation and from tasks outside the evaluation set, with a held-out split fixed before writing them; or an evolving library trained on a disjoint half of the tasks and tested on the other half. Declare the split. [inference]

### I6. Literal-compliance and minimal-footprint rule
- A general principle in the prompt: do exactly what is asked, prefer the standard application feature over an emulation (a real hide rather than a visual one; the application's own summary or master feature without rewriting its output), and do not leave helper content. It targets P2 and is part of I1; it is listed separately because it is also the riskiest in terms of "tuning to the checker". Keep it phrased as a general principle and test it on tasks whose checkers it was not derived from.

### Not recommended
Raising the turn budget (Astra never reaches the cap, and 300 turns never flipped a verdict in G5); screenshot-only self-checks or Anthropic-style "screenshot after each step" loops as the sole fix (null in our data); adding planner/auditor roles (Verify-Replan); automated failure diagnosis (CUADebug: 19.6%); fine-tuning (closed model).

## 5. Wider survey: other promising modifications

The first direction (section 4, I1/I2) addresses only the 15 "own-fault" tasks, worth 5.1 points of ceiling. Re-sizing *all* the failed astra-new runs by cause, with the same ledger, shows where a model-side change could matter:

| cause of the failed astra-new run (749 informative runs) | failed runs | share of all runs | model-side lever? |
|---|---|---|---|
| bare desktop, missing dependency, or the agent gave up (class F) | 45 | 6.0 pp | **yes**: tools and knowledge (section 5.1) |
| checker strictness or ambiguous task (G) | 41 | 5.5 pp | no (benchmark side) |
| genuine agent error (I) | 38 | 5.1 pp | yes: verification, section 4 |
| setting applied in the GUI but not registered (H) | 35 | 4.7 pp | partly: see 5.4 |
| live site blocking the sandbox (D) | 28 | 3.7 pp | no |
| clock-tool rule (E, tasks classed there) | 12 | 1.6 pp | no (harness) |
| unexplained (J) | 8 | 1.1 pp | open |
| desktop-tool errors (C) | 7 | 0.9 pp | no |

The largest model-reachable pool is not the verification pool but class F (6.0 points), where Astra opens a terminal, runs `gnome-control-center`, sees it fail, and declares [INFEASIBLE]. [own data]

### 5.1 Give the agent a command channel (and the knowledge to use it)
- **Own evidence.** In Phase 1 Sonnet 5 had a Python/command tool and solved the GNOME-settings tasks `a4d98375` and `f9be0997` 3/3 with `gsettings set ...` while the screen stayed black; it solved `94d95f96` 3/3 with `apt-get install spotify-client`, not with `gsettings`. None of Astra's 25 runs on the five tasks whose checker reads `gsettings` mentions `gsettings` or `dconf`. [own data, recounted 2026-10-19; see 6.4] This is the same task family where Astra gives up.
- **Literature.**
  - *Qwen-UI-Agent* (Jul 2026): hybrid action space with GUI primitives plus `cli_command` (bash), `api_call`, `ask_user`, `terminate`, batched actions with CLI output aggregated in one observation; 79.5% on OSWorld-Verified; CLI commands and GUI clicks are the two dominant action types. No ablation of the CLI was in the part read. [paper, 100k of 217k characters read] <https://arxiv.org/html/2607.28227v1>
  - *CUA-Universe* (Sep 2026): the same OSWorld subset (244 tasks) goes from 23.4% GUI-only to 40.2% GUI+CLI for a fine-tuned 9B model (+16.8 points), steps 39.6 to 28.6, with a bounded registry of about 404 JSON-returning commands (Writer 30, GIMP 46, VS Code 13...), the file path injected automatically, and GUI and CLI acting on the same project file with the GUI view re-synchronised. Design lessons: bounded and structured tool surface, shared state across modalities, modality-level guidance (CLI for batch or precise work, GUI for visually grounded work). Caveats: the untuned base model never used the CLI; an 8B model used it for 3% of actions; Kimi K2.5 gained only 2 tasks; exposing the tool without training on verified trajectories yields little. [paper, 100k of 131k read] <https://arxiv.org/html/2609.05374v1>
  - *OSWorld-MCP* (158 tools: Calc 30, Impress 22, VS Code 20, OS 20, Writer 15, ...): GUI+MCP versus GUI-only, Claude 4 Sonnet 30.2 to 35.3 at 15 steps and 40.1 to 43.3 at 50 steps (the gain shrinks with a larger step budget), o3 8.3 to 20.4, Gemini 2.5 Pro 7.4 to 20.5 (probably the 15-step columns; at 50 steps the external report gives o3 12.8 to 25.2 and Gemini 13.3 to 27.2, see 6.10); best tool-invocation rate only 36.3%. Removing retrieval over the tool list dropped Gemini from 20.5 to 15.5, so the tool list must be filtered per application. [paper] <https://arxiv.org/html/2510.24563v2>
  - *"Screenshots or Tools?"* (Aug 2026), 120 tools, BM25 top-18 per step: a thinking model gains +4.0 points with tools, an instruct model loses 5.9 (ignores tools, invents tool names, false-terminates more: 33.0% against 21.7%). Prompting with tool documentation tripled adoption without changing accuracy; calls execute but parameter-heavy tools are semantically wrong (0/23 find-and-replace, 0/16 format conversion) and the server returns success on zero-effect calls. Outcome-only RL did not move held-out accuracy. [paper, 100k of 103k read] <https://arxiv.org/html/2608.03327>
  - *UI-TARS-2* (GUI-SDK: terminal and file system in the sandbox), *OpenAI GPT-5.4* (reported to operate by code against libraries or by mouse and keyboard; vendor-reported 75.0% on OSWorld-Verified; harness not documented). [abstract/secondary] <https://arxiv.org/pdf/2509.02544>
- **Counter-evidence to keep in mind.** (a) The adoption gap: capable models under-use tools unless prompted or trained. (b) OSWorld 2.0 found that switching between code and GUI correlated with more zero-score runs, and that agents bypassing the interface raise safety concerns. (c) In our G5 the read-back tool was already used in 73.2% of the always-fail Phase 1 runs, and restricting `run_python` made things worse, not better: a tool helps where a capability is missing, not where the requirement is misread. [own data]
- **What to give, concretely.** (1) A `shell` tool (or an explicit allowance to use the terminal from the first step) with a short capability card for the guest: `gsettings`, `dconf`, `xdg-mime`, `timedatectl`, `git`, `unzip`, `python3 -c`. (2) Read-only **inspection helpers** that return JSON and that double as the verification channel of section 4: `inspect_office(path)` (slides, masters, backgrounds, charts, hidden rows, sheet names, runs), `inspect_chrome_cookies(domain)`, `inspect_workspace(path)`, `inspect_gsettings(schema, key)`. (3) The list filtered per application (OSWorld-MCP's lesson). Mutation helpers (write a pptx, set a cell) are riskier: they bypass the GUI, may be overwritten by a running application, and the checkers compare stored structure.
- **Feasibility check before any model run.** The settings tasks need `gsettings` to reach the right session bus in the official guest image (img3). That can be tested in minutes in a sandbox without a model; the Phase 1 image already carried a settings daemon and a keyfile backend. [inference]
- **Pool and effect.** The 11 class-F tasks hold 45 failed runs (6.0 points). If a command tool plus the card recovered two thirds, the gain would be about +4 points, larger than the verification pool. This is a ceiling-style estimate, not a measured effect. [inference]
- **Protocol status.** The official protocol exposes a single `computer` tool; a `shell` tool is a declared intervention arm (category D), not a correction.

### 5.2 Verification and termination: more evidence for the first direction
- **Evidence-Carrying Termination** (Aug 2026): COMPLETE is allowed only if a typed certificate binds each claim to in-scope trace evidence and a deterministic replay reconstructs the claimed values; on a frozen study 0/66 unsupported terminations against 40/66 for a controller, with supported completion 97/132 against 92/132. It certifies support within the trace, not external truth. For a GUI agent the certificate would cite artefact reads, not screenshots. [abstract/secondary, tool-use agents, not GUI] <https://arxiv.org/abs/2608.23623>
- **Rubrics Before Rollouts** (NeurIPS 2026 listing): a rubric agent explores the *initialised VM* and writes a task-specific checklist on five axes (requirements, system-state outcomes, visible UI evidence, non-interference, failure detection) before any rollout; Best@16 = 70.2% on OSWorld-Verified with Sonnet 4.6, at least 2.6 points above the strongest non-agentic verifier, 5.5 times cheaper and 3.4 times faster than the strongest fully agentic verifier. The "system-state outcomes" axis is the non-visual channel our own G5 lacked. [abstract/secondary] <https://neurips.cc/virtual/2026/161982> **Unverified (6.10):** the external report did not find this paper on arXiv or in NeurIPS listings; do not cite its numbers until re-read.
- **Universal Verifier** (process and outcome scored separately, screenshot evidence over claims) and **VAGEN** (read-only environment probes, 92.9% agreement with humans on OSWorld-Verified), already in section 3.2.
- **Implementation consequence:** build the audit of I1/I2 as *rubric first, then evidence per criterion*: the rubric is written before the run from the instruction and the initial state (so it cannot be tuned to the gold), the evidence comes from `inspect_*` helpers.

### 5.3 Test-time scaling with a grounded selector
Best-of-N is the only family with a published, repeatable lift (Agent S3: 62.6 to 69.9% at N=10; GTA1: step-level candidates with a judge; Rubrics Before Rollouts: Best@16 70.2%, unverified, see 6.10). Our data bound the potential: with a *perfect* selector, best-of-3 would take astra-new from 71.4% to 75.9% and best-of-5 to 77.0% (27 of 155 tasks are mixed). A real selector captures a fraction: bBoN's judge was right on 78.4% of the decisive tasks, our own offline selector was below random. So selection must use the artefact evidence of 5.2, not narratives of screenshots. Cost is N times a run, and pass@1 comparisons with a single-run protocol are invalid, so this is a declared "scaled" arm only. [own data + paper]

### 5.4 Make the final state durable (diagnostic arm for class H)
*Superseded 2026-10-19: the cause was found live and corrected in the image (6.5, `FINDINGS.md` 3.5-3.6).* Seven tasks (35 failed runs, 4.7 points) show the right GUI behaviour and a checker that reads a config file (GIMP `gimprc`, `sessionrc`, `action-history`; Impress presenter console; terminal size). Phase 1 passes the identical sequence for three of them, so the guest, not the agent, is the likely cause (post-configuration keystroke not taking effect, or no flush before the read). A cheap agent-side probe: instruct the agent to **close the application cleanly (or press the save/quit shortcut) as its last step** so that the configuration is flushed, and re-run these seven tasks. If they flip, the cause is the flush and the fix belongs in the harness; if they do not, the cause is elsewhere. Do not count a flip as a model improvement. [inference]

### 5.5 Knowledge: skills, documentation retrieval, memory
- *OS-Symphony* (Jan 2026): ablation on OSWorld with GPT-5-mini plus a small grounder at 50 steps: removing search and reflection 51.9 to full 58.05; multimodal search raised the "daily" domain from 50.65 to 61.86; reflection with long-term memory raised "workflow" from 39 to 47; reflection with a poor memory design is worse than none. No Office-specific number. [paper, 100k of 154k read] <https://arxiv.org/html/2601.07779v1>
- *VisualSkill* (Jun 2026): per-application multimodal skills loaded through a `load_topic` tool; Claude Opus 4.6 CLI agent 0.303 to 0.456 on CUA-World and OSExpert-Eval; **on OSWorld LibreOffice with a Qwen agent the gain was small** (no-skill 0.538, text skill 0.563, multimodal skill 0.529) because loading all figures bloated the context. Gains are large where the benchmark is hard and the documentation sparse (GIMP, OpenToonz), small where models already do well. [paper, tables read] <https://arxiv.org/pdf/2606.18448>
- *Online skill evolution*: +5.7 to +18.6 points on four OSWorld domains with revision churn (section 3.5).
- **Reading for this project.** Astra's failures in P1/P2 are mostly *procedure details* (use the master, set the fill type, keep generated content, pick the pivot start cell), which is what skills encode; but the evidence on OSWorld itself is weak and the validity risk (writing skills from the evaluation tasks) is high. Use only with a pre-declared held-out split.

### 5.6 Context, memory and efficiency
Astra's median run is 7 calls, so context length is not its bottleneck; context management matters for the long Sonnet runs (median 21 calls, 12.6% of failures hit the cap). Reported: keeping the last 2 screenshots cuts input by a third but costs accuracy beyond 2 SE; dropping the screenshot after a successful tool call is nearly free; Qwen-CUA keeps at most 20 active screenshots with folded prefixes; pruning history hurts much less than pruning the current frame. [paper abstracts] <https://arxiv.org/pdf/2608.03327>, <https://arxiv.org/pdf/2608.02352>, <https://arxiv.org/pdf/2603.26041>. Not a priority for Astra.

### 5.7 Perception: zoom and grounding
Anthropic's harness notes a revised zoom tool for the latest models and recommends 1280x720 to 1920x1080; a user report says the zoom crop can be upsampled from the downscaled frame, not re-captured at native resolution (unverified). A dedicated grounder (GTA1, UI-Venus, UGround) as a tool is the standard way to lift weaker planners; no source measured it for a frontier planner on OSWorld-Verified. None of Astra's 15 own-fault failures is a perception error (CUADebug: perception is 36 of 204 failures), so this is low priority here. [mixed] <https://platform.claude.com/docs/en/docs/agents-and-tools/tool-use/computer-use-tool>

### 5.8 Training (for completeness)
EvoCUA (verifier-based synthetic tasks, 56.7%), Qwen-UI-Agent (SFT + action RL + online GRPO on about 10,000 task-verifier pairs), CUA-Universe (LoRA on verified hybrid trajectories raised an out-of-domain OSWorld score from 24.2 to 27.4%) all show that *tool use and stopping behaviour are learned*: prompting alone raised tool calls but not accuracy in "Screenshots or Tools?", and "Teach it to stop" found static instructions inert while verifier-guided weight updates installed the behaviour. For a closed model used through a CLI this is out of reach; for the startup's own agent it is the long-run path, and the verifier of 5.2 is the training signal. [papers/abstracts]

### 5.9 Ranking by expected benefit on this project

*First ranking, before the decision; section 6 re-ranks with the pool split by pattern (6.2) and the quota constraint.*

| rank | modification | pool in astra-new | evidence | cost | note |
|---|---|---|---|---|---|
| 1 | command channel + guest capability card (5.1) | 45 runs, 6.0 pp | own Phase 1 data; CUA-Universe, OSWorld-MCP, Qwen-UI-Agent | low (prompt + one tool) | check `gsettings` works in img3 first; declared arm |
| 2 | evidence-based completion audit with `inspect_*` helpers (section 4, 5.2) | 38 runs, 5.1 pp | own G5 diagnosis; ECT, Rubrics Before Rollouts, VAGEN | low to medium | the first direction, kept |
| 3 | durable final state probe (5.4) | 35 runs, 4.7 pp | own Phase 1 vs official contrast | very low | diagnostic, not a model gain |
| 4 | best-of-N with the grounded selector (5.3) | upper bound +4.5 pp at N=3 | bBoN, rubric verifier | N times | declared scaled arm only |
| 5 | per-application skills (5.5) | overlaps 2 and 1 | mixed, weak on OSWorld | medium | held-out split mandatory |
| 6 | context management, zoom, grounder (5.6, 5.7) | none identified | indirect | n/a | not for Astra |
| 7 | training (5.8) | n/a | strong but out of scope | high | startup's own agent |

### 5.10 How the first direction and the tool direction fit together
They share one component: the read-only `inspect_*` helpers. As *tools* they give the agent a non-visual channel while it works (5.1); as an *audit* they give the done-gate its evidence (4, 5.2). A single arm can therefore be built incrementally: A1 = audit prompt (no tool), A2 = + command channel and card, A3 = + `inspect_*` helpers with a rubric audit, A4 = + gate with one retry. Each step is evaluated against the previous one on the same targeted sets, so the contribution of tools and of verification can be separated.

## 6. Decision for the experiment (2026-10-19)

*This section supersedes the first proposal (Appendix A, kept unchanged as the record of how the plan evolved). It was written after reading an external research report commissioned with `RESEARCH_BRIEF_FOR_LLM.md`; the report is kept verbatim in `RESEARCH_REPORT_FROM_LLM.md`. Both what the experiment explores and what is set aside are recorded here, each with its reason and the condition under which a set-aside option would be reopened.*

### 6.1 Criteria used to decide

1. **Reachable pool:** how many failed astra-new runs the change could plausibly recover. Pools are ceilings, not forecasts.
2. **Evidence:** own data first, then papers read in full text, then abstracts, vendor numbers and secondary pages.
3. **Cost in Codex quota:** the usage limit, not money, was the binding constraint of every earlier campaign.
4. **Measurability:** with 155 tasks a full-campaign effect of 5 points is underpowered at task level (the external report estimates 314 to 628 independent pairs for 80% power on a 5-point effect; with 155 pairs the detectable effect is about 7 to 10 points). An arm is worth running only if its *mechanism* can be observed directly (the agent now runs `gsettings`; the verifier flags a false completion), not only through the pass rate.
5. **Validity:** no oracle leakage, no tuning to the checkers of the evaluated tasks, no silent change of the estimand (pass@1 at a single attempt).

### 6.2 The own-fault pool by pattern

Counting the failed astra-new runs of the 15 class-I tasks (section 1.1; outcomes from `ASTRA_ANALYSIS.md` section 4.1) by pattern [own data]:

| pattern | tasks and failed runs | failed runs | share of 749 informative runs |
|---|---|---|---|
| P1 claimed done on a state it could not see | `30e3e107` 5, `3a7c8185` 1, `1de60575` 1, `ac9bb6cb` 1, `7b6c7e24` 1 (`6ed0a554` has no official run) | 9 | 1.2 pp |
| P2 more than asked, or loose reading | `347ef137` 4, `6054afcb` 5, `3b27600c` 1, `af23762e` 5, `9cf05d24` 2 | 17 | 2.3 pp |
| P3 wrong end state or constraint | `9f935cce` 5, `5ca86c6f` 1, `5812b315` 5 | 11 | 1.5 pp |
| P4 slip in a multi-step edit | `9ec204e4` 1 | 1 | 0.1 pp |
| **total** | | **38** | **5.1 pp** |

Consequence: a completion gate built for P1, the pattern it fits best, can recover at most about 1.2 points; extended to the P2 criteria that can be checked from the instruction alone (hidden rows, no extra content), perhaps 2 to 3 points. That is below what the campaign can detect. The gate stays interesting as a test of the Chapter 4 diagnosis, not as a source of measurable gain, and this shapes how it is run (6.6).

### 6.3 Preliminary checks, before any agent run

- **C0a. Does `gsettings` work in the official guest (img3)?** In a sandbox without a model: `gsettings set` and `gsettings get` on the keys the class-F tasks touch, from the terminal the agent would use, and a check that the value lands where the checker reads it. If the write does not reach the right session bus, the class-F settings tasks are an environment limit, no model-side change can recover them, and E1 below is redesigned or dropped. Cost: minutes, no quota.
- **C0b. Does the evaluation lifecycle at the pinned commit `091f5ef` close or flush applications before running the checker?** Read the code. The external report verified only the GIMP getter on `main` (it reads `gimprc`/`sessionrc` from disk after the episode); the lifecycle and the pinned commit were not inspected. The answer decides how E2 is interpreted. Cost: reading code, no quota.

### 6.4 Selected: E1, capability card with a probe-before-INFEASIBLE rule (first arm)

- **Target.** Class F: 11 tasks, 45 failed runs, 6.0 pp, the largest pool reachable from the model side.
- **Why.** The most direct own evidence of the whole study, recounted on the archived transcripts (2026-10-19): five tasks have a checker that reads `gsettings` (`a4d98375`, `f9be0997`, `bedcedc4`, `ec4e3f68`, `3ce045a0`); none of Astra's 25 official runs on them mentions `gsettings` or `dconf`; Sonnet 5 in Phase 1 solved two of them 3/3 with `gsettings set` while the screen stayed black (`a4d98375`, `f9be0997`) and none of the other three. Astra gives up on 11.8% of feasible tasks against 1.7% for Sonnet 5, yet is right 63 times out of 64 when a task really is infeasible.
- **What the recount changes.** *(Update 2026-10-19, live check: of the five `gsettings`-graded tasks, three are solvable from a terminal with the official checker (`a4d98375`, `f9be0997`, `bedcedc4`: 15 failed astra-new runs, 2.0 pp); `3ce045a0` is unsolvable (checker needs `bc`, absent) and `ec4e3f68` too (no `org.gnome.shell` schema). E1's directly evidenced base is therefore these three tasks.)* *(Update after the pkgfix3 re-run: on the corrected image `3ce045a0` is feasible and Astra still fails it 0/5 without ever trying `gsettings`, so it joins the E1 targets: four tasks, 20 failed runs, with E1 to be run on the pkgfix3 image.)* The knowledge-gap argument holds for the five `gsettings`-graded tasks (25 runs, 3.3 pp), not for the whole class F. On `94d95f96` (Spotify) and `28cc3b7e` (volume) Astra already used the command line (`apt-get`/Flatpak in 5 of 5 runs; `pactl` in 3 of 5) and failed on the environment, so a card adds little there. The directly evidenced ceiling is therefore smaller than the 45-run class-F pool: the two tasks Sonnet 5 solved through `gsettings` (10 runs, 1.3 pp) are the clear cases; the other three are uncertain, since Sonnet 5 also failed them with the command line available. The arm remains the cheapest and most diagnostic one, but its expected gain must be quoted against this smaller base.
- **Key observation (not in the external report).** Astra already has a shell: in the official protocol it opens the GUI terminal, runs `DISPLAY=:0 gnome-control-center ...`, sees it fail and declares [INFEASIBLE] (`ASTRA_ANALYSIS.md` 5.3). What is missing is *knowledge* of the fallback, not *access* to a command line. Hence the first arm is the card alone, without a new tool:
  - it costs almost nothing (one paragraph in the prompt plus one bounce);
  - it stays closest to the official protocol, since the tool surface is unchanged;
  - it isolates the scientific question: if Astra now runs `gsettings` from the GUI terminal, the failure was one of knowledge.
- **Content.**
  1. A generic paragraph appended to the official prompt through `model_instructions_file`: the desktop session is minimal (no GNOME Shell, no panel, no Settings application); GUI settings applications may be missing while the underlying settings remain readable and writable through `gsettings`/`dconf` and application config files; a feasibility conclusion requires a direct probe of the missing capability. Phrased at that level, never keyed to the 11 tasks, so that it does not encode the test set.
  2. A runtime rule: an [INFEASIBLE] final answer is returned to the agent once, with the card text, unless the transcript already contains a direct probe of the missing capability. One bounce only.
- **Evidence beyond own data.** The Pointer feasibility gate (85.7% recall on infeasible tasks, 99.4% specificity on feasible ones; author-reported blog). The tool literature (OSWorld-MCP, CUA-Universe, StructAgent, Qwen-UI-Agent) supports a command channel but not specifically a card; "Screenshots or Tools?" warns that documentation in the prompt tripled tool calls without accuracy gain. That warning is the reason the arm is staged: card first, tool only if the card does not change behaviour.
- **Escalation.** If with the card Astra still does not use the command line on class-F tasks, add the tool: A3 in the external report's ladder, a `run_command` tool returning stdout, stderr and exit code, with per-command timeout and errors returned as observations. Tool-only (A2) is not run as a separate arm (6.7).
- **Measure.** Mechanism first: the share of class-F runs that probe the capability (`gsettings`, `dconf`, config files) before a verdict. Then class-F pass rate paired by task, infeasible-task recall (the card must not turn correct refusals into false DONE), pass rate on controls, added calls and time.
- **Validity.** Declared intervention arm, never merged into the replication number. A read-back of a `gsettings` value proves the setting is stored, not that the desktop behaviour works in a session without GNOME Shell; the write-up says so.

### 6.5 Selected: E2, persistence diagnostic with a harness-side clean quit

**Superseded by the live diagnostic and the re-runs of 2026-10-19/21 (`FINDINGS.md` 3.5-3.6; Sonnet 5 confirms the defects on a second model: 34/40 and 74% on the affected tasks).** Re-run on the corrected image: five class-H tasks go from 0/5 to 5/5 with Astra (25/35 against 0/35 over the seven tasks re-run); `d52d6308` is a checker case.  The cause of 6 of the 7 class-H tasks is now known: the guest image sets `XDG_CONFIG_HOME=/opt/osw_xdg_unused` globally, so GIMP and LibreOffice write their configuration where the official getters do not look. No clean-quit experiment is needed; the remedy is an image fix (scope the override to the Chrome wrapper), followed by a re-run of the affected tasks as a fidelity correction. The text below is kept as the record of the original design.

- **Target.** Class H: 7 tasks, 35 failed runs, 4.7 pp (section 5.4).
- **Why.** It is not a model improvement; it decides whether these points belong to the harness. If a clean quit of the application after DONE and before the checker flips the verdicts, the fix goes into the infrastructure and changes the replication number, which matters more for the thesis than any intervention arm. Three of the seven tasks pass 3/3 in Phase 1 with the identical GUI sequence.
- **How.** The quit is done by the harness, not by instructing the agent, so that the agent's behaviour stays out of the measurement. About 35 runs (7 tasks × 5).
- **Interpretation caution** (from the external report). A flip is labelled "infrastructure" only if it shows a mismatch between replication and official lifecycle (C0b); if instead it shows that a completion action was omitted, it is reported as an intervention arm. The quit mutates machine state, so check that it does not break checkers reading other aspects of the same application. The terminal-size task (`13584542`) is a guest-environment case, not a flush case.

### 6.6 Selected, conditional: E3, completion verifier with a non-visual channel (offline first)

- **Target.** The P1 and P2 patterns (6.2): ceiling about 1.2 pp for P1, 2 to 3 pp with checkable P2 criteria.
- **Why it stays.** It is the most interesting option scientifically: it tests the Chapter 4 diagnosis directly. The screenshot-only verifiers produced 0/12 and 0/25 genuine changes and a precision of 35.3% to 57.1%; the diagnosis was that they lacked a non-visual channel. VAGEN, whose verifier can run shell and Python, is the best verifier design reported on OSWorld-Verified.
- **Why offline first.** The in-loop pass-rate effect is below what 155 tasks can detect (6.2), and VAGEN reaches only 79.2% precision against the official scripts, below the 90% gate pre-registered in Phase 1. So the verifier is evaluated **on runs already made**, at no agent cost: it receives only the instruction and the saved artefacts (pptx, xlsx, Chrome cookie database, VS Code workspace file; many are already in `eval_artifacts/`), never the gold or the evaluator, and its pass/fail is compared with the official verdict on *all* runs of those tasks, passes as well as failures. Limit: only tasks whose output survives the episode as a file can be judged offline; state-graded tasks (settings) cannot, because the machine is gone.
- **Design.** Criteria derived from the instruction alone, written before looking at the run; three layers of probes (cheap checks: file existence, config greps; semantic inspection of the saved OOXML/ODF: slides, masters, fills, charts, pivot position, hidden rows; nothing the instruction does not name). These are the `inspect_*` helpers of section 5.1, so the same code serves E3 and, later, a tool.
- **Gate to go in-loop.** Precision of "verified done" at least 90% against the official verdicts. Only then run A4 (gate enforced, repair budget inside the 100 steps, fail-closed: an exhausted repair ends the episode as *unverified*, not as accepted DONE), always together with the **A3.5 control** (same probes returned as passive observations, no enforcement), so that the effect of enforcement is separated from that of richer observations. Measure false-acceptance rate, tasks broken by the gate, probe side effects, added calls and time.

### 6.7 Set aside for now

| option | where discussed | why set aside | reopen if |
|---|---|---|---|
| A2, command tool without card, as a separate arm | report 2.1, 4 | Astra already has a shell through the GUI terminal, so tool-only separates little; the useful ladder is card, then card plus tool | the card arm and the card-plus-tool arm disagree in a way that needs the tool-only cell to explain |
| Static audit prompt (I1) as its own arm | 4 (I1) | own null results with static instructions (0/12, 0/25; more turns and forced diff loops without effect); "Teach it to stop" found static instructions inert; Astra's median 7 calls per run suggests it would not follow a long checklist | E3 offline shows the checks are easy and reliable; then an audit prompt becomes a cheap A3.5-like control |
| Literal-compliance / minimal-footprint rule (I6) | 4 (I6) | written from the P2 failures, it risks tuning to the checkers of the evaluated tasks | a held-out set of tasks whose checkers were not used to write it |
| Mutation helpers / code-assisted office editing (I4) | 4 (I4), 5.1 | they bypass the GUI, a running application can overwrite the file at its next save, and the checkers compare stored structure (`986fc832`: split runs), so they may hurt as much as help; OSWorld 2.0 counts UI bypass as unsafe | never for the replication; possibly a separate study on interface bypass |
| Best-of-N (I3) | 4 (I3), 5.3, report 2.5 | cost N times; our offline selector was below random (59.4% vs 66.7%); the estimand changes from single-attempt pass@1; perfect-selector ceiling only +4.5/+5.6 pp at N=3/5 | the E3 verifier beats the break-even selector accuracy (report 2.5: 60% at p = 0.8, N = 3) on a calibration split |
| Per-application skills (I5) | 4 (I5), 5.5, report 2.6 | weak evidence on OSWorld itself (VisualSkill App. F: 0.538 no skill, 0.563 text, 0.529 multimodal); skill evolution uses evaluator feedback (oracle leakage) and is unstable; high risk of writing skills from the test tasks | a pre-declared held-out split by task family and skills written only from documentation and live exploration |
| Zoom, grounder | 5.7, report 2.6 | none of the 15 own-fault failures is a perception error; zoom evidence is vendor-only and concerns Anthropic's toolset, not Codex's `computer` tool | a failure pool of legibility errors appears |
| Context management | 5.6 | Astra's runs are short (median 7 calls), so context is not its bottleneck | a longer-horizon model or task set |
| Training | 5.8 | closed model used through a CLI | the startup trains its own agent; the E3 verifier is then the training signal |
| More turns, screenshot-only self-checks, planner/auditor roles, automated failure diagnosis | 4 ("Not recommended") | null or negative in own data (300 turns never flipped a verdict; Verify-Replan precision 35.3%), CUADebug 19.6% | not foreseen |

### 6.8 Changes relative to the first proposal (Appendix A)

- The static audit prompt is no longer the first arm; the first arm is the capability card with the INFEASIBLE rule, because its pool is larger (6.0 vs 1.2 pp for P1) and its mechanism is directly observable.
- The completion gate moves from an in-loop arm to an offline evaluation with a precision gate, because its measurable pool is small (6.2).
- The command tool becomes an escalation step of E1, not a separate arm.
- The persistence probe is done by the harness, not by an instruction to the agent.
- Control sets are smaller (about 20 tasks × 3 runs instead of 40 × 5) to fit the quota; the price is less power on regressions, compensated by reporting mechanism metrics.
- Unchanged: everything is a declared intervention arm, separate from the replication; leak control; paired analysis by task; negative results are reported.

### 6.9 Resulting plan and budget

| step | content | agent runs | estimated cost |
|---|---|---|---|
| 1 | C0a `gsettings` in img3; C0b lifecycle at `091f5ef` | 0 | none |
| 2 | E2 persistence diagnostic: 7 tasks × 5 | ~35 | ~$13 |
| 3 | E1 card + INFEASIBLE rule: class F 11 × 5 = 55; ~10 infeasible-by-design × 3 = 30; ~20 controls Astra passes in ≥ 4/5 runs, spread over applications, × 3 = 60 | ~145 | ~$55 |
| 4 | E3 verifier offline on existing runs with saved artefacts | 0 agent runs (verifier calls only) | small |
| 5 | only if justified: A3 card + tool (E1 escalation); A4 gate with A3.5 control (if E3 passes 90%) | to be sized then | — |

Costs at the estimated $0.38 per astra-new run (Codex list price). Baseline A0 reuses the existing astra-new runs where image and commit match. Pre-registration before step 3: target sets, controls, metrics, and the success and no-harm thresholds (for example: no control task losing more than 1 of 3 runs; at most 1 of the ~30 infeasible runs turned into a false DONE).

Outside the intervention arms, the item of Appendix A.2 point 6 still holds: re-running the runs voided by the clock-tool rule (22 runs, 2.9 pp) and the desktop-tool error runs is worth as much as the whole verification direction.

### 6.10 Corrections to sources after the external report

- **arXiv 2605.20530** is *AgentAtlas*, a diagnostic and control-decision framework, not a critique of best-of-N leaderboards; the figure attributed to it in section 3.3 (65.6% to 69.9% for Agent S3) is unverified and must not be cited until its source is found.
- **Rubrics Before Rollouts**: the external report did not find it on arXiv or in NeurIPS 2026 listings. Our only source is the page `neurips.cc/virtual/2026/161982`, read as an abstract. Status: unverified in full text; its numbers (Best@16 70.2%) are not cited in the thesis until that page and a full text are re-read.
- **VAGEN**: the figures reconcile. 92.9% accuracy (94.0% precision) is against human labels; 84.7 (FullTrajEval) and 83.7 (ZeroGUI) are two different baselines; against the official test scripts VAGEN reaches 83.1% accuracy and 79.2% precision. Both ground truths must be reported. This resolves the doubt in section 3.2.
- **OSWorld-MCP**: the external report gives, at 50 steps, o3 12.8 to 25.2 and Gemini 2.5 Pro 13.3 to 27.2, and Claude +5.1 at 15 steps (30.2 to 35.3, as in 5.1). The o3 and Gemini figures in section 5.1 (8.3 to 20.4, 7.4 to 20.5) are probably the 15-step columns. To be checked against Table 1 before citing; the report itself first misread average-steps columns as accuracies.
- **StructAgent** (+3.7 pp, MiniMax-M3, OSWorld-Verified) is a bundled system comparison with unspecified baseline tools: it cannot be attributed to the command tool or to the verifier.
- **Own data, `gsettings` claim (recount on the archive, 2026-10-19).** The brief (`RESEARCH_BRIEF_FOR_LLM.md`, kept as sent) and therefore the external report say that Sonnet 5 solved three class-F tasks with `gsettings set`; the transcripts show two (`a4d98375`, `f9be0997`); the third, `94d95f96`, was solved with `apt-get install spotify-client`. The figure of 25 Astra runs without `gsettings` is correct for the five `gsettings`-graded tasks; `FINDINGS.md` had 30 runs on six tasks and is corrected. Consequences for E1 are in 6.4.
- **No controlled ablation of a shell tool on OSWorld-Verified for a frontier model** was found by either search. The gap stays open; it is what E1 with its escalation would measure for Astra.

## 7. Limits of this research

- Many 2026 sources were read only as abstracts or summaries (marked); several figures disagree between versions (Agent S3: 62.6% / 66% / 69.9% / 72.6%; VAGEN 83.7% / 84.7%; OSWorld-MCP numbers). None was reproduced.
- Almost none of the cited gains is for GPT-class agents run through a CLI on pass@1, and several are on other benchmarks (Terminal Bench) or web mirrors.
- Whether Astra changes behaviour when given an audit instruction is unknown; nothing in the literature measures it on this model.
- The 15-task target set is small and bimodal; expect wide intervals and treat any single-batch result as provisional.
- Neither this survey nor the external report found a controlled ablation of a shell tool on OSWorld-Verified for a frontier model; the evaluation lifecycle of the pinned commit `091f5ef` was not inspected (only the GIMP getter on `main`); with 155 tasks a 5-point effect is underpowered at task level, so mechanism metrics carry the weight (6.1).


## 8. Sources added in the wider survey
Qwen-UI-Agent <https://arxiv.org/html/2607.28227v1>; CUA-Universe <https://arxiv.org/html/2609.05374v1>; OSWorld-MCP <https://arxiv.org/html/2510.24563v2>; Screenshots or Tools? <https://arxiv.org/html/2608.03327>; OS-Symphony <https://arxiv.org/html/2601.07779v1>; VisualSkill <https://arxiv.org/pdf/2606.18448>; Evidence-Carrying Termination <https://arxiv.org/abs/2608.23623>; Rubrics Before Rollouts <https://neurips.cc/virtual/2026/161982>; OSWorld-Verified leaderboard snapshot <https://leaderboard.steel.dev/leaderboards/osworld/> (self-reported entries: Claude Fable 5 85.0%, Claude Sonnet 5 81.2%, Qwen3.8-Max 86.1%; Anthropic's runs use a revised harness with a fixed zoom tool); GUI process reward models (GUI-Shepherd, GUI-PRA; Android/AndroidControl results only) <https://arxiv.org/pdf/2509.23738>; AgentRewind / Crab (checkpoint and rollback for agent sandboxes; no OSWorld result) <https://arxiv.org/pdf/2608.14380>.

Added from the external report (`RESEARCH_REPORT_FROM_LLM.md`, section 6, with its own reading levels): StructAgent <https://arxiv.org/abs/2607.11388>; GUI vs. CLI <https://arxiv.org/abs/2606.24551>; Behavior Best-of-N / BJudge <https://arxiv.org/abs/2510.02250>; GTA1 <https://arxiv.org/abs/2507.05791>; NLAH <https://arxiv.org/abs/2603.25723>; Agentic Rubrics for SWE agents <https://arxiv.org/abs/2601.04171>; Pointer verified-harness writeup (author-reported) <https://www.pointer.ai/blog/sota>; OSWorld GIMP getter (source, `main`) <https://github.com/xlang-ai/OSWorld/blob/main/desktop_env/evaluators/getters/gimp.py>; AgentAtlas <https://arxiv.org/abs/2605.20530>.

## Appendix A. First proposal (superseded by section 6, kept for the record)

### A.1 First experiment proposal (superseded by section 6)

*Kept as the record of the first plan; section 6.8 lists what changed and why.*

Principle: a pre-registered, paired comparison on the same tasks, with controls to detect regressions, reported separately from the replication.

| item | proposal |
|---|---|
| Arms | A0 baseline (existing astra-new runs where the task and image match, plus fresh baseline runs on the new task set); A1 = I1+I6 audit prompt; A2 = A1 + command channel and guest card (5.1); A3 = A2 + `inspect_*` helpers with a rubric audit; A4 = A3 + done-gate with one retry; A5 (later) = best-of-3 with the grounded selector |
| Target sets | (a) the 14 own-fault tasks that have official-infrastructure runs (excluding `6ed0a554`); (b) the 11 class-F tasks (settings, volume, default app, Spotify, RAW conversion, Chrome auto-delete); (c) the 7 persistence tasks for the 5.4 probe; 5 runs each, about 160 runs per arm |
| Control set | about 40 tasks Astra passes in at least 4 of 5 runs, spread over the same applications, plus the 6 tasks with clear flakiness; 5 runs each = about 230 runs per arm. Purpose: show the intervention does not break passing work or inflate cost |
| Primary metric | pass rate on the target set, paired by task; secondary: regressions on controls, runs with verifier-triggered retry, steps, wall time, cost |
| Pre-registered gate | at least 3 target tasks improving by at least 2 of 5 runs each with no control task losing more than 1 of 5, and mean cost increase under 50% for A1 (the Phase 1 gate style, set before running) |
| Statistics | per-task paired bootstrap or exact test on the run counts; report mean and spread over repeated batches, not a single pass (the "single run misleads" warning; the target tasks are bimodal) |
| Leak control | verifier and prompt see only the instruction and the live machine; verify in the logs that no read touched evaluator files or gold; record prompt and verifier versions in provenance |
| Budget | about $0.40 per baseline run (Codex list price): roughly $30 for 70 target runs, $90 for 230 control runs per arm; A2 about double. The binding constraint is the Codex usage limit, which dominated the earlier campaigns, so run in batches over several windows |
| Reporting | a new section "intervention arms" in the thesis (Chapter 5 or a new chapter), clearly separated from the replication numbers; include the negative results |

Expected outcome, stated honestly: a gain of at most about 5 points on the full benchmark, more likely 1 to 2.5 points, concentrated in P1 tasks; the likeliest failure of the programme is that Astra ignores the audit instruction, in which case the artefact-aware gate (I2) is the test of whether the capability is there. [inference]

### A.2 First recommendation, in order (superseded by section 6)

1. **Keep the first direction** (evidence-based completion audit, sections 4 and 5.2) and build it on the `inspect_*` helpers, so the same code serves as verification channel and as agent tool.
2. **Add the command channel and the guest capability card** (5.1). It targets the largest model-reachable pool (45 failed runs, 6.0 points) and rests on our own Phase 1 evidence plus four independent hybrid-agent studies. Before any model run, verify in a sandbox that `gsettings` reaches the right session in image img3.
3. **Run the durable-state probe** (5.4) on the seven persistence tasks: nearly free and it tells whether 4.7 points belong to the harness.
4. **Stage the arms A1 to A4** (A.1) so tools and verification can be separated, with a pre-registered gate and controls.
5. **Defer** best-of-N (declared scaled arm, only with the grounded selector), skills (only with a held-out split), perception tools and training.
6. In parallel and outside the model: re-run the clock-rule runs and the tool-error runs, and decide a harness answer to relative dates. That is worth as much as the whole verification direction.

Realistic expectation: the two model-side levers (1 and 2) together address about 11 points of failed runs; recovering a third to a half of them gives +4 to +6 points, which would bring astra-new from 71.4% towards 75 to 77% on the covered tasks. This is an estimate from pool sizes, not a measured effect. [inference]
