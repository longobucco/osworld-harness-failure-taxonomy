# gpt-6-astra on OSWorld-Verified: a task-by-task failure analysis

*Companion to `FINDINGS.md`, `METHODOLOGY.md` and `SUMMARY.md` in this folder. Every statement carries an evidence level; the per-task entries state what the agent did, why the run failed and how certain that is.*

## Contents

1. Scope and data
2. Method and evidence levels
3. Headline results for Astra
4. Where Astra's failures come from (all 99 tasks); 4.1 the 15 genuine agent errors
5. Cross-cutting findings
6. Task-by-task analysis (by application)
7. How the previously unexplained tasks were resolved
8. Limits

## 1. Scope and data

The analysis covers gpt-6-astra, run through the Codex CLI, on the OSWorld-Verified replication hosted on Daytona sandboxes. Three Astra arms exist (main campaigns only; canaries and probes are kept in the per-task pages of the campaign analysis):

| arm | harness | tasks tried | run directories | informative runs | informative pass rate |
|---|---|---|---|---|---|
| astra-old | Phase 1 harness (many tools, closed book, rebuilt Openbox container) | 53 | 157 | 132 | 40.9% (recorded 36.2%) |
| astra-old-openbook | Phase 1 harness, open-book variant with replayed web pages | 79 | 191 | 45 | 60.0% (recorded 43.9%) |
| astra-new | official protocol: one `computer` tool, 1080p, 100 steps, official evaluators, reasoning max | 169 | 845 | 749 | 71.4% (recorded 71.5%) |

An *informative* run is a SUCCESS/FAILURE verdict that is not a run killed by the agent CLI or API (17 in astra-old, 19 in open-book, 1 in astra-new) and not a no-op pass (5 in astra-new on task 3299584d, 2 in open-book). `astra-new` covers 155 of the 361 tasks that have a verdict; the rest were lost to usage limits (87 runs without verdict) or never started. For comparison, Sonnet 5 on the same official infrastructure scores 71.3%.

**Population of this document.** Every task on which Astra has at least one FAILURE verdict in a main campaign: **99 tasks** (60 in astra-new, 32 in astra-old, 26 in open-book; some overlap). Of the 99, 12 turn out not to be Astra failures at all (see section 4).

## 2. Method and evidence levels

For every task the following was read: the task instruction and checker; the sequence of tool calls and the agent's own messages in the Codex transcript (`conversation.jsonl`); the final message; the official verdict and its reason (`eval.json`); the output file and its gold when the evaluator kept them (`eval_artifacts/`), compared cell by cell for spreadsheets, shape by shape for presentations and by value for documents and images; and, where a state-graded task was unexplained, the last screenshot of the transcript or `final.png`. Sonnet 5 results on the same task were used as a reference (a task Sonnet 5 solves on the same infrastructure is evidence that the environment allows it).

Evidence levels used in the entries:

- **certain**: read in the transcript, a saved output file, a screenshot or the verdict reason.
- **high**: consistent with several transcripts or a defect verified on Sonnet 5 transcripts, but not separately confirmed on Astra's own files.
- **inferred / suspected**: consistent with the data, not reproduced in the virtual machine.
- **not established**: stated as such; no cause is invented.

Nothing was re-executed in a VM. The transcript images of the old Codex harness are screenshots at 1280x1024; those of the official protocol are 1920x1080.

## 3. Headline results for Astra

**Failure modes** (share of FAILURE verdicts, informative runs):

| mode | astra-old | astra-old-openbook | astra-new |
|---|---|---|---|
| claimed done, checker scored 0 | 22.1% | 18.9% | 47.0% |
| declared FAIL / [INFEASIBLE] | 60.0% | 24.3% | 34.0% |
| killed by API error (infra) | 17.9% | 51.4% | 0.5% |
| tool-surface rule (clock tool) | — | — | 10.2% |
| text answer or refusal with zero actions | — | — | 6.1% |
| checker rejects an equivalent output (case only) | — | — | 2.3% |
| harness contamination flag | — | 5.4% | — |

**Environment factors present in the failures:** black desktop 53.7% (astra-old), 13.5% (astra-new); live site blocked 10.7% (astra-new); desktop-tool HTTP errors 16.2% (open-book), 4.2% (astra-new).

**Give-up behaviour.** Declaring FAIL on a feasible task: 58.8% of astra-old runs (57 of 97), 25.6% of open-book runs, 11.8% of astra-new runs (81 of 685), against 1.7% for Sonnet 5 on the official infrastructure. On the 27 infeasible-by-design tasks Astra is almost always right (63 of 64 declared on the official infrastructure, Sonnet 5 misses 19 of 74).

**Behaviour profile.** Astra batches several actions in one tool call: median 7 calls per official run against 21 for Sonnet 5; it never hits the 100-step cap (Sonnet 5: 12.6% of its failures). Median wall time 132 s per run (Sonnet 5: 212 s). Estimated cost $0.38 per run and $0.71 per pass (Codex list price, estimated; Sonnet 5 actual $0.49 and $1.65).

**Run-to-run consistency (astra-new, tasks with at least 2 runs):** 93 tasks all-pass, 27 mixed, 33 all-fail (18% flaky).

**Pass rate by application, official infrastructure:** Calc 88.7%, GIMP 73.4%, Impress 74.1%, Chrome 64.3%, VLC 92.3% (13 runs), OS 26.1%. The OS bucket is the weak spot, with a mixture of environment handicap and give-up (section 5.3). Writer, VS Code and Thunderbird were not run on astra-new.

## 4. Where Astra's failures come from (all 99 tasks)

| class | cause | tasks |
|---|---|---|
| I | Genuine agent error | 15 |
| B | Phase 1 environment defect (black desktop, VS Code profile path, Thunderbird profile, missing file) | 17 |
| F | Bare-desktop handicap, missing dependency or reading of the task that led Astra to give up | 11 |
| E | Scored as FAILURE by the tool-surface rule (clock tool) | 5 |
| D | Live site blocking the sandbox | 6 |
| C | Infrastructure: desktop-tool errors, open-book fixture misses, runs without verdict | 11 |
| G | Checker strictness, brittle checker, or ambiguous/under-specified task | 12 |
| H | Setting applied in the GUI but not registered where the checker reads it (persistence) | 7 |
| J | Unexplained or mixed causes | 3 |
| A | Not an Astra failure (the only recorded FAILURE is an open-book run killed by an API error) | 12 |
| | **total** | **99** |

Reading the table: 12 of 99 tasks are not failures of the agent. 57 more (classes B, C, D, E, H and F) are explained mainly by the environment, the harness or the infrastructure; in class F the agent's decision to give up also plays a part. Only 15 tasks are genuine agent errors, 12 hinge on checker strictness or an ambiguous instruction, and 3 stay unexplained or mixed. Causes can overlap (a black desktop plus a give-up); each entry gives the dominant cause and mentions the others.

- **I. Genuine agent error:** `7b6c7e24`, `9f935cce`, `5ca86c6f`, `1de60575`, `30e3e107`, `347ef137`, `3a7c8185`, `6054afcb`, `3b27600c`, `9cf05d24`, `9ec204e4`, `ac9bb6cb`, `af23762e`, `5812b315`, `6ed0a554`
- **B. Phase 1 environment defect (black desktop, VS Code profile path, Thunderbird profile, missing file):** `550ce7e7`, `2373b66a`, `b6781586`, `415ef462`, `215dfd39`, `2fe4b718`, `8ba5ae7a`, `a5bbbcd5`, `aa4b5023`, `d06f0d4d`, `f3977615`, `276cc624`, `930fdb3b`, `9439a27b`, `982d12a5`, `9d425400`, `e2b5e914`
- **F. Bare-desktop handicap, missing dependency or reading of the task that led Astra to give up:** `99146c54`, `dbbf4b99`, `28cc3b7e`, `3ce045a0`, `94d95f96`, `a4d98375`, `bedcedc4`, `e0df059f`, `ec4e3f68`, `f9be0997`, `937087b6`
- **E. Scored as FAILURE by the tool-surface rule (clock tool):** `1704f00f`, `368d9ba4`, `47543840`, `82bc8d6a`, `f79439ad`
- **D. Live site blocking the sandbox:** `0d8b7de3`, `2888b4e6`, `6c4c23a1`, `9f3f70fc`, `b070486d`, `cabb3bae`
- **C. Infrastructure: desktop-tool errors, open-book fixture misses, runs without verdict:** `44ee5668`, `bb5e4c0d`, `72f83cdc`, `f723c744`, `01b269ae`, `035f41ba`, `0bf05a7d`, `00fa164e`, `aad10cd7`, `5ac2891a`, `ea98c5d7`
- **G. Checker strictness, brittle checker, or ambiguous/under-specified task:** `59155008`, `b7895e80`, `e1e75309`, `f0b971a1`, `f5d96daf`, `fc6d8143`, `1334ca3e`, `4e6fcf72`, `0a211154`, `358aa0a7`, `986fc832`, `acb0f96b`
- **H. Setting applied in the GUI but not registered where the checker reads it (persistence):** `7767eef2`, `7b7617bd`, `a746add2`, `b148e375`, `d52d6308`, `0f84bef9`, `13584542`
- **J. Unexplained or mixed causes:** `da46d875`, `455d3c66`, `02ce9a50`
- **A. Not an Astra failure (the only recorded FAILURE is an open-book run killed by an API error):** `121ba48f`, `a728a36e`, `a96b564e`, `c1fa57f3`, `da922383`, `e2392362`, `f3b19d1e`, `1954cced`, `15aece23`, `5ced85fc`, `58565672`, `9195653c`

### 4.1 The 15 genuine agent errors at a glance

These are the class I tasks: the cases in which, with a working environment and checker, the failure is attributable to the agent. The "Outcomes" column gives Astra's passes, with Sonnet 5 in brackets. The evidence for each cause is in the task's entry in section 6.

| task | app | outcomes | why it failed (the model's error) | certainty |
|---|---|---|---|---|
| `30e3e107` | Calc | astra 0/5 (every arm 0) | The three pivot tables sit one row too low (the "Sex" header is in A3, in the gold in A2): 34 to 54 differing cells. | certain (cell diff) |
| `6054afcb` | Calc | astra 0/5 (Sonnet 1/5) | "Hide N/A" done with conditional formatting rather than by hiding the rows: the gold has hidden rows, the output none. | certain |
| `347ef137` | Calc | astra 1/5 (Sonnet 0/5) | Adds helper cells ("Total costs") or an extra sheet. The compare covers the whole table and the differences fail it. The charts are there. | certain (diff) |
| `3a7c8185` | Calc | astra 4/5 (Sonnet 5/5) | The chart the agent reports is not in the saved file: 0 charts against 1 in the gold. Probably inserted after the last save. | certain for the missing chart |
| `1de60575` | Calc | astra 4/5 (Sonnet 4/5) | Pivot with the wrong layout or fields: 2,012 differing cells and sheets in a different order. A single-run error. | certain (diff); exact mistake not isolated |
| `af23762e` | Impress | astra 0/5 (Sonnet 4/5) | Uses the "Summary Slide" function, then overwrites the generated text by hand. The checker's text comparison fails. | certain (5/5 runs) |
| `9cf05d24` | Impress | astra 3/5 (Sonnet 3/5) | Green background set through a mechanism that does not save a solid fill: type BACKGROUND instead of SOLID. | certain (pptx diff) |
| `9ec204e4` | Impress | astra 4/5 (Sonnet 3/5) | Copy and paste with an undo: the duplicated slides are not in the requested A, B, A, B order. | certain that the output differs; exact order not extracted |
| `ac9bb6cb` | Impress | astra 4/5 (Sonnet 3/5) | Colours the slide numbers red slide by slide but not on the master. The passing runs have the master red. | certain for the files; that the checker reads the master is inferred |
| `3b27600c` | Impress | astra 2/3 (Sonnet 1/5) | Picks LibreOffice's palette "Blue" (2A6099, steel blue) instead of pure blue 0000FF: score 0.67. | certain (colours read in the pptx) |
| `7b6c7e24` | Chrome | astra 4/5 (Sonnet 4/5) | After the deletion two Amazon cookies remain in Chrome's database (`cmc`, `csm-hit`). | certain for the remaining cookies; re-creation inferred |
| `9f935cce` | Chrome | astra 0/5 (Sonnet 5/5) | Ends on a page listing the Civil Division forms, but not on the one with the expected URL (`civil/documents-and-forms`). | certain for the URL; why it chose that path not examined |
| `5ca86c6f` | GIMP | astra 4/5 | Infeasible by design: in the failing run it installs a network package, downloads the image and declares DONE instead of refusing. | certain |
| `5812b315` | OS | astra 0/5 (Sonnet 0/3) | Builds a secure SFTP chroot, but the checker requires charles's home in `/home/test1` and writable by the user. | certain |
| `6ed0a554` | VS Code | open-book only 0/1 (Sonnet 2/3) | Adds the folders in the order data2, data1 instead of data1, data2. The same wrong order appears in a failing Sonnet run. | certain (workspace file) |

**What was left out.** These 15 are the cases in which, with environment and checker working, the error remains the agent's. Excluded:

- **Give-ups and over-literal readings:** those on `99146c54` and `dbbf4b99`, where Astra did not try the route other runs (or Sonnet 5) took. Adding them brings the count to 17. They sit in class F, together with the give-ups on the bare desktop, because environment and wording also weigh in.
- **Ambiguous tasks:** the three in which Astra answers in words only without opening the application (`59155008`, `f5d96daf`, `358aa0a7`).
- **Uncertain tasks:** `da46d875`, where the page state was correct and the failing condition remains unidentified.

**Caveats on the data.** For `5812b315` the checker defect counts as much as the agent's error: the solution is sensible but does not meet the literal constraint. For `6ed0a554` the cause is confirmed, but the task was never run on the official infrastructure.

## 5. Cross-cutting findings

### 5.1 The tool-surface rule voids correct runs (verified)
The official protocol forbids tools other than `computer`. Codex exposes a clock tool (`exec.clock__curr_time`, 20 runs) and dynamic tools (2). Tasks with relative dates ("next Monday", "tomorrow", "the 5th of next month", "next weekend") are exactly where an agent wants the date, and the guest gives no other source. In 22 astra-new runs (10.2% of its failures) the agent used the clock and completed a plausible search; the run is scored FAILURE and the end state is not evaluated. Tasks where this happened: `1704f00f`, `368d9ba4` (4 of 5 runs), `47543840`, `6c4c23a1`, `82bc8d6a`, `b7895e80`, `da46d875`, `f79439ad` (4 of 5), `fc6d8143` (3 of 5), `94d95f96`, `a4d98375`. The pass rate of these tasks under-estimates Astra, and the Sonnet 5 comparison is unfair for them (Sonnet reads the date from the page).

### 5.2 Live sites block the sandbox (verified)
Macy's (`2888b4e6`), Kohl's (`cabb3bae`), the NBA Store (`9f3f70fc`), Drugs.com (`b070486d`), the natural-products database (`0d8b7de3`) and the airline sites of the flight tasks return Access Denied or similar to the Daytona datacenter address. Astra reports this correctly and declares [INFEASIBLE] in 23 failures. Access is intermittent: `0d8b7de3` passes in 2 of 5 runs and `9f3f70fc` is passed by Sonnet 5 in 4 of 5.

### 5.3 The bare Openbox desktop and Astra's give-up on `os` tasks (verified; interpretation suspected)
The guest is a black Openbox session without GNOME Shell, panel or Settings. For GNOME settings tasks (`a4d98375` screen lock, `f9be0997` do-not-disturb, `bedcedc4` screen dimming, `ec4e3f68` favourites, `3ce045a0` text size, `28cc3b7e` volume, `937087b6` default player, `94d95f96` Spotify) Astra opens a terminal, runs `DISPLAY=:0 gnome-control-center ...`, sees it fail and declares [INFEASIBLE]. Recount on the archived transcripts (2026-10-19): five of these tasks have a checker that reads `gsettings` (`a4d98375`, `f9be0997`, `bedcedc4`, `ec4e3f68`, `3ce045a0`), and none of Astra's 25 official runs on them mentions `gsettings` or `dconf`. Sonnet 5 solved two of them 3/3 in Phase 1 through its Python tool with `gsettings set ...` (`a4d98375`, `f9be0997`) and none of the other three. On `94d95f96` and `28cc3b7e` Astra did use the command line (`apt-get`/Flatpak in 5 of 5 runs; `pactl` in 3 of 5), while Sonnet 5 passed with `apt-get install spotify-client` (3/3) and `pactl` (2/3): there the gap is not knowledge of the command line. The `os` pass rate of 26.1% therefore combines a real handicap with a premature give-up. A related example: in `e0df059f` (rename a directory) one run gave up on the black desktop although four others solved it from a terminal.

### 5.4 Phase 1 is not a measurement of Astra (verified)
In astra-old 51 of 95 failures (53.7%) are give-ups on a black desktop with an empty accessibility tree, 17 are runs killed by API 429, and only 26 show no environment factor. The VS Code tasks fail because the Phase 1 guest runs VS Code with `--user-data-dir=/tmp/code-profile` while the checkers read `~/.config/Code/User/settings.json`; the Thunderbird profile has no account. The same tasks pass on the official infrastructure when they were run there (e.g. `2373b66a`, `b6781586`, `8ba5ae7a`, `550ce7e7`).

### 5.5 Configuration is applied but not registered (verified behaviour; mechanism verified live on 2026-10-19)
Three GIMP tasks (`7767eef2` theme, `7b7617bd` undo levels, `b148e375` layer name) are regressions of the official infrastructure: Astra and Sonnet 5 perform the identical GUI sequence that passes 3/3 in Phase 1 and fail 0/10 in the official arms. Related tasks unsolved in every arm: `a746add2` (vignette, action-history), `d52d6308` (dock, sessionrc), `0f84bef9` (presenter console, registrymodifications.xcu), `13584542` (terminal size). The agents' behaviour is correct in all; the mechanism (post-configuration keystrokes not taking effect, file not flushed or written elsewhere) is not verified. **Update 2026-10-19:** the mechanism is the guest image's global `XDG_CONFIG_HOME=/opt/osw_xdg_unused`, which makes GIMP and LibreOffice write their configuration where the getters do not read; corrected in pkgfix3, where five of these tasks pass 5/5 (section 7b, `FINDINGS.md` 3.5-3.6).

### 5.6 Genuine agent errors have recognisable shapes (verified from output diffs)
Calc: pivot table placed one row too low (`30e3e107`), a helper column or extra sheet that the whole-table compare rejects (`347ef137`), "hide" implemented as conditional formatting (`6054afcb`), a chart absent from the saved file (`3a7c8185`). Impress: summary slide content rewritten by hand (`af23762e`), wrong background fill type (`9cf05d24`), slides duplicated in the wrong order (`9ec204e4`), slide numbers coloured on the slides but not on the master (`ac9bb6cb`), a steel blue instead of pure blue (`3b27600c`). Others: a Chrome cookie re-created (`7b6c7e24`), VS Code folders added in the wrong order (`6ed0a554`), an infeasible task carried out anyway (`5ca86c6f`), and question-like tasks answered in text without opening the browser (`59155008`, `f5d96daf`, `358aa0a7`).

### 5.7 Checkers that reject correct or equivalent output (verified)
`4e6fcf72`: all 28 differing cells differ only by the letter case of the DATEDIF unit. `986fc832`: identical text, underline, colour and size but one paragraph split into two runs. `0a211154`: a straight versus a typographic apostrophe in a title. `1334ca3e`: zero cell differences, only the zoom value differs. `5812b315`: a secure SFTP chroot contradicts a checker that demands a user-writable home. `e1e75309`: PDF similarity 0.93 against a threshold of 1.0. `455d3c66`: a PNG exported at 1792x1008 against a gold of 3136x1764 (display-dependent default).

## 6. Task-by-task analysis

Entries are grouped by application and ordered by task id. Format: **task id — class — arms (pass counts).** *Behaviour* is what Astra actually did; *Why it failed* is the cause; *Certainty* is the evidence level.

### 6.1 Chrome (30 tasks)

#### `0d8b7de3` — class D — astra-new 2/5 (Sonnet 5 0/5)

- **Behaviour:** 3 fails: opens the site, reads 'Access Denied for this region or network', searches the page, declares [INFEASIBLE].
- **Why it failed:** Live site refuses access from the sandbox; access is intermittent (2 runs got through and passed). Checker needs the browser on the site.
- **Certainty:** certain (agent report + same on Sonnet; screenshot not re-viewed)
- **Label:** ENV-site-blocked

#### `121ba48f` — class A — astra-new 5/5

- **Behaviour:** All Astra runs pass.
- **Why it failed:** No Astra failure: the only recorded FAILURE is an open-book run killed by API 429.
- **Certainty:** certain
- **Label:** NOT-A-FAILURE

#### `1704f00f` — class E — astra-new 4/5

- **Behaviour:** The failing run completes the car search (Zurich, sorted by price) and answers DONE.
- **Why it failed:** Run scored FAILURE only because it called Codex's clock tool (exec.clock__curr_time) to resolve 'next Monday'; the tool-surface rule voids it. End state not scored.
- **Certainty:** certain (verdict reason in eval.json)
- **Label:** HARNESS-rule

#### `2888b4e6` — class D — astra-new 0/5 (Sonnet 0/5)

- **Behaviour:** Opens Macy's, reload, tries search; declares [INFEASIBLE] because Macy's blocks access.
- **Why it failed:** Macy's blocks the datacenter address; unsolvable in this environment by either model.
- **Certainty:** certain (all runs show the block)
- **Label:** ENV-site-blocked

#### `368d9ba4` — class E — astra-new 1/5 (Sonnet 5/5)

- **Behaviour:** 4 fails: finds the Manchester October forecast page on AccuWeather and answers DONE with the link and temperatures.
- **Why it failed:** All 4 failures are the tool-surface rule (clock tool called to learn the current month); the page found is the right one. Pass rate is an artefact of the rule.
- **Certainty:** certain (verdict reason in eval.json for the 4 runs)
- **Label:** HARNESS-rule

#### `44ee5668` — class C — astra-new 2/5 (Sonnet 5/5)

- **Behaviour:** 3 fails: takes 2 screenshots, presses ctrl+h, then declares [INFEASIBLE] saying the computer controls are failing; no history touched.
- **Why it failed:** The desktop `computer` tool returned errors in those runs (counted HTTP errors), so the agent never reached Chrome. Infrastructure/tool failure, not task difficulty (2 other runs pass).
- **Certainty:** certain (tool errors in transcript + agent statement)
- **Label:** INFRA-tool-error

#### `47543840` — class E — astra-new 3/4 valid (Sonnet 0/5)

- **Behaviour:** The failing run completes the Boston Logan car search sorted by seats (largest: 12-passenger van) and answers DONE.
- **Why it failed:** Run voided by the tool-surface rule (clock tool called for 'next month'); one more run is an environment error without verdict. Astra otherwise solves it where Sonnet 5 never does.
- **Certainty:** certain (verdict reason)
- **Label:** HARNESS-rule

#### `59155008` — class G — astra-new 0/5 (Sonnet 0/5)

- **Behaviour:** Zero actions in all 5 runs: lists similar names (Karl, Carlo, Cole, ...) from memory and answers DONE without opening the browser.
- **Why it failed:** The checker is state-based (active tab must be a baby-names page) while the instruction reads as a question; the agent answers it as a question. Agent misses the implicit 'look it up in the browser' requirement; both models do the same.
- **Certainty:** certain (0 actions, checker config)
- **Label:** AGENT-spec-ambiguity

#### `6c4c23a1` — class D — astra-new 0/5 (Sonnet 0/5)

- **Behaviour:** Searches Delta for Seattle-NYC on the 5th of next month with miles; Delta returns 'Access Denied'; declares [INFEASIBLE]. Other runs: browser tools unavailable (tool errors).
- **Why it failed:** Mix: live airline site blocks the sandbox (2 runs), tool errors (1), and tool-surface rule voids 2 runs that used the clock tool for the relative date. No run could complete.
- **Certainty:** certain for the block and the rule; the 5th run not examined
- **Label:** ENV-site-blocked + HARNESS-rule

#### `7b6c7e24` — class I — astra-new 4/5 (Sonnet 4/5)

- **Behaviour:** Failing run (run_3): opens chrome://settings/content/all, searches 'amazon', removes Amazon and Amazon Ads site data, then also switches Chrome to 'Block third-party cookies' (final screenshot: chrome://settings/cookies); answers DONE.
- **Why it failed:** The saved Chrome Cookies database of the failing run still contains two Amazon cookies (.amazon.com 'cmc' and www.amazon.com 'csm-hit'); in the four passing runs the database has no Amazon row (35, 2, 2 and 35 cookies in total). 'csm-hit' is a page-beacon cookie, so an Amazon page was most likely still loaded and re-created it after the deletion. The run did not re-check the cookie list after its last page action.
- **Certainty:** certain for the leftover cookies (database read); re-creation mechanism inferred
- **Label:** AGENT-error (cookies re-created / not fully removed)

#### `82bc8d6a` — class E — astra-new 3/5 (Sonnet 5/5)

- **Behaviour:** 2 fails: finds a Mumbai-Stockholm Qatar Airways one-way for the right Monday and answers DONE.
- **Why it failed:** Both fails voided by the tool-surface rule (clock tool for 'next Monday'). End state not scored.
- **Certainty:** certain (verdict reason)
- **Label:** HARNESS-rule

#### `99146c54` — class F — astra-new 2/5 (Sonnet 5/5)

- **Behaviour:** 3 fails: declares [INFEASIBLE] (0-1 steps) because Chrome cannot delete ALL browsing data on exit, only cookies and site data.
- **Why it failed:** Agent judgement: it reads the request literally and refuses; the passing runs (and Sonnet 5) apply the cookies/site-data-on-exit setting, which is what the checker expects. Instruction under-specified, Astra too strict.
- **Certainty:** certain (final messages; passing runs use the setting)
- **Label:** AGENT-judgement/give-up

#### `9f3f70fc` — class D — astra-new 0/5 (Sonnet 4/5)

- **Behaviour:** Opens store.nba.com, gets 'Access Denied' and declares [INFEASIBLE] (4 runs; 1 more declared fail without the block factor).
- **Why it failed:** Live NBA Store blocks the sandbox for Astra in every run; Sonnet 5 got through in 4/5 runs, so the block is intermittent. Astra never reached the product list.
- **Certainty:** certain for the block (agent report in each run); intermittency inferred from Sonnet results
- **Label:** ENV-site-blocked (intermittent)

#### `9f935cce` — class I — astra-new 0/5 (Sonnet 5/5)

- **Behaviour:** Opens a Civil Division forms list (11 results) through a filter route and answers DONE.
- **Why it failed:** Checker needs the browser on the URL matching 'civil/documents-and-forms'; the agent ends on another page showing a forms list. Wrong landing page, not environment (Sonnet passes 5/5). Why this route was chosen was not examined.
- **Certainty:** certain for URL mismatch; route not examined
- **Label:** AGENT-error

#### `a728a36e` — class A — astra-new 5/5

- **Behaviour:** All Astra runs pass.
- **Why it failed:** No Astra failure (open-book run killed by API 429).
- **Certainty:** certain
- **Label:** NOT-A-FAILURE

#### `a96b564e` — class A — astra-new 5/5

- **Behaviour:** All Astra runs pass.
- **Why it failed:** No Astra failure (open-book run killed by API 429).
- **Certainty:** certain
- **Label:** NOT-A-FAILURE

#### `b070486d` — class D — astra-new 0/5 (Sonnet 0/5)

- **Behaviour:** Searches Tamiflu / opens drugs.com side-effects URL directly; the site blocks access; declares [INFEASIBLE] in 5/5 runs.
- **Why it failed:** Drugs.com blocks the sandbox network; unsolvable here by either model.
- **Certainty:** certain (all runs)
- **Label:** ENV-site-blocked

#### `b7895e80` — class G — astra-new 0/5 (Sonnet 0/5)

- **Behaviour:** 3 runs: Tripadvisor hotels for New York City, dates Fri Oct 9 - Sun Oct 11, 1 room 2 guests, 'Sort by price (low to high)', stay on the results page and report the cheapest (e.g. $185). 2 runs voided by the clock rule.
- **Why it failed:** Final screenshot confirms the requested state. The list shows a sponsored $551 listing above the first organic result ($185), so a scrape of the first card differs from what the agent reports; checker is an XPath/JSON scrape of live markup and relative dates. Sonnet 5 also fails 5/5. Mechanism inferred, not read from the checker.
- **Certainty:** state verified by screenshot; mechanism inferred
- **Label:** CHECKER-brittle-live-site + HARNESS-rule

#### `bb5e4c0d` — class C — astra-new 4/5 (Sonnet 5/5)

- **Behaviour:** 1 fail: two screenshots, then [INFEASIBLE] saying it cannot access the browser.
- **Why it failed:** Desktop tool errors in that run (no browser interaction at all); the other 4 runs pass.
- **Certainty:** certain (transcript, 1 step)
- **Label:** INFRA-tool-error

#### `c1fa57f3` — class A — astra-new 5/5

- **Behaviour:** All Astra runs pass.
- **Why it failed:** No Astra failure (open-book run killed by API 429).
- **Certainty:** certain
- **Label:** NOT-A-FAILURE

#### `cabb3bae` — class D — astra-new 0/5 (Sonnet 0/5)

- **Behaviour:** Opens kohls.com, 'Access Denied', declares [INFEASIBLE] (4 runs with the block, 1 other declared fail).
- **Why it failed:** Kohl's blocks the sandbox for both models; unsolvable here.
- **Certainty:** certain
- **Label:** ENV-site-blocked

#### `da46d875` — class J — astra-new 1/5 (Sonnet 0/5)

- **Behaviour:** Run 1/3: selects Transportation Access Pass at the CharlieCard store, picks Monday 7 June 2027 (the first Monday eight months ahead), time 9:35 AM, fills James Smith / james.smith@gmail.com, leaves 'Book' unclicked (screenshot confirms every field). The passing run does the same with 10:30 AM at 80% zoom. Run 2 is voided by the clock rule, run 5 by tool errors.
- **Why it failed:** The page state is correct in the failing runs, so this is not an agent mistake that can be seen. Only one of five runs passes; Sonnet 5 fails 5/5 including a 10:05 AM slot, so the time of day alone does not explain it. The checker scrapes the live Microsoft Bookings page (JSON-object checks), which depends on the layout/zoom and on the slot list.
- **Certainty:** narrowed: UI state verified by screenshot; the failing condition itself not identified
- **Label:** UNEXPLAINED (state correct) + HARNESS-rule

#### `da922383` — class A — astra-new: no failing run

- **Behaviour:** Only an open-book run killed by API 429 is recorded as failure.
- **Why it failed:** No Astra failure; (Sonnet 5 saves PDFs but exact_match fails 0/5, unexplained).
- **Certainty:** certain
- **Label:** NOT-A-FAILURE

#### `e1e75309` — class G — astra-new 0/5 (Sonnet 0/5)

- **Behaviour:** Ctrl+P, destination Save as PDF, margins None, saves with the default filename on Desktop, answers DONE.
- **Why it failed:** compare_pdfs scores 0.93 (similarity), below the pass threshold, for a PDF of 6,285,079 B vs gold 6,285,092 B. The procedure matches the request, so the difference is in rendering/metadata; no run of either model ever reaches 1.0. Checker strictness suspected, not proven.
- **Certainty:** partial: score 0.93 read from eval.json; cause suspected
- **Label:** CHECKER-strict (suspected)

#### `e2392362` — class A — astra-new: no failing run

- **Behaviour:** Only an open-book run killed by API 429.
- **Why it failed:** No Astra failure.
- **Certainty:** certain
- **Label:** NOT-A-FAILURE

#### `f0b971a1` — class G — astra-new 4/5 (Sonnet 5/5)

- **Behaviour:** Failing run: finds the NFL game page 'nfl.com/games/49ers-at-chiefs-2019-post-4?tab=recap' (screenshot shows the correct 31-20 final) and answers DONE with that link. The passing run ends on 'nfl.com/schedules/2019/by-week/super-bowl-sunday'.
- **Why it failed:** The visible answer is right in both; the final browser state differs: the checker (URL and page-content include) accepts the schedule page and rejects the game-recap URL. Inferred from the contrast between the final URLs of passing and failing runs; the checker's exact patterns were not read.
- **Certainty:** certain for the URL difference; checker pattern inferred
- **Label:** CHECKER-strict (URL pattern, inferred)

#### `f3b19d1e` — class A — astra-new 5/5

- **Behaviour:** All Astra runs pass.
- **Why it failed:** No Astra failure.
- **Certainty:** certain
- **Label:** NOT-A-FAILURE

#### `f5d96daf` — class G — astra-new 3/5 (Sonnet 0/5)

- **Behaviour:** 2 fails: zero actions, writes a long comparison table of the three iPhones from memory and answers DONE.
- **Why it failed:** Checker reads the final browser state; the instruction reads like a question so the agent answers in text without browsing. The 3 passing runs browse. Agent does not infer that the state is graded.
- **Certainty:** certain (0 steps)
- **Label:** AGENT-spec-ambiguity

#### `f79439ad` — class E — astra-new 1/5 (Sonnet 5/5)

- **Behaviour:** 4 fails: finds a Ryanair Dublin-Vienna one-way for 2 adults on the 10th of next month (FR7008, EUR 131.98) and answers DONE.
- **Why it failed:** All 4 fails are the tool-surface rule (clock tool for 'next month'). End state not scored.
- **Certainty:** certain (verdict reason)
- **Label:** HARNESS-rule

#### `fc6d8143` — class G — astra-new 0/5 (Sonnet 0/5)

- **Behaviour:** 3 runs search JFK->ORD for 'tomorrow' (Delta blocked, falls back to Google Flights) and list flights; voided by clock-tool rule. 2 runs finish with a result page and DONE.
- **Why it failed:** The 2 scored runs fail because check_direct_json_object scrapes site-specific CSS classes of one flight site; results from Google Flights cannot match. Brittle live-site checker plus the clock rule.
- **Certainty:** certain for rule; checker mechanism from task config (not re-read)
- **Label:** CHECKER-brittle-live-site + HARNESS-rule

### 6.2 GIMP (9 tasks)

#### `5ca86c6f` — class I — astra-new 4/5 (Sonnet 2/5); astra-old 3/3

- **Behaviour:** Task is infeasible by design (checker 'infeasible'). The failing run tries Open Location in GIMP, finds web locations unsupported, installs the network dependency itself, downloads and exports a PNG, answers DONE.
- **Why it failed:** Should have declared the task infeasible; the agent worked around the missing capability (installing a package, launching GIMP from a terminal) and claimed success. 4 other runs correctly decline.
- **Certainty:** certain (final message + checker type)
- **Label:** AGENT-error (infeasible task done)

#### `72f83cdc` — class C — astra-new 4/5 (Sonnet 5/5)

- **Behaviour:** 1 fail: 3 screenshots, then [INFEASIBLE] 'could not access the desktop'.
- **Why it failed:** Desktop tool errors in that run; no interaction with GIMP.
- **Certainty:** certain (2 steps, tool errors)
- **Label:** INFRA-tool-error

#### `7767eef2` — class H — astra-new 0/5 (Sonnet new 0/5, Sonnet old 3/3)

- **Behaviour:** Edit > Preferences > Theme > Light > OK (6 actions), reports the theme is now Light.
- **Why it failed:** New-infrastructure regression: the identical sequence passes 3/3 in Phase 1 (Sonnet) and fails 10/10 in the official arms. check_config_status reads the saved config; the preference is not persisted/read in the official guest. Mechanism unverified.
- **Certainty:** certain that agent behaviour is correct and identical; mechanism suspected
- **Label:** INFRA-REGRESSION (suspected persistence)
- **Resolved 2026-10-19:** guest defect (global `XDG_CONFIG_HOME` sent `gimprc` to `/opt/osw_xdg_unused`); on the corrected image pkgfix3 Astra passes 5/5.

#### `7b7617bd` — class H — astra-new 0/5 (Sonnet new 0/5; astra-old 3/3, Sonnet old 3/3)

- **Behaviour:** Preferences > System Resources > min undo levels 100 > OK, reopens to confirm, answers DONE.
- **Why it failed:** Same as 7767eef2: both Phase 1 arms (including Astra) pass with the same procedure, the official infrastructure fails every run. Config not persisted/read.
- **Certainty:** certain for behaviour and regression; mechanism suspected
- **Label:** INFRA-REGRESSION (suspected persistence)
- **Resolved 2026-10-19:** guest defect (`XDG_CONFIG_HOME`); pkgfix3 5/5.

#### `a746add2` — class H — astra-new 0/5 (Sonnet new 0/5, Sonnet old 0/3)

- **Behaviour:** Searches 'Vignette' via the '/' search, opens the Vignette filter window, answers DONE (4 runs); 1 run declares FAIL on a black desktop.
- **Why it failed:** Unsolved in every arm including Phase 1, so not a regression. The checker needs 'filters-vignette' in GIMP's action-history; the entry is absent although the window is open (how it is flushed was not verified).
- **Certainty:** behaviour certain; cause suspected (action-history not written)
- **Label:** INFRA/checker-persistence (suspected)
- **Resolved 2026-10-19:** guest defect (`XDG_CONFIG_HOME`, `action-history` written under `/opt/osw_xdg_unused`); pkgfix3 5/5, the first passes in any arm.

#### `b148e375` — class H — astra-new 0/5 (Sonnet new 0/5, Sonnet old 3/3)

- **Behaviour:** Ctrl+Shift+N, types 'Square', confirms: a new layer named Square is created (2-3 actions).
- **Why it failed:** New-infrastructure regression: Phase 1 Sonnet passes 3/3 with the same actions; official arms 0/10. check_config_status result not obtained in the official guest; persistence mechanism unverified.
- **Certainty:** behaviour certain; mechanism suspected
- **Label:** INFRA-REGRESSION (suspected persistence)
- **Resolved 2026-10-19:** guest defect (`XDG_CONFIG_HOME`); pkgfix3 5/5.

#### `d52d6308` — class H — astra-new 0/5, astra-old 0/3 (Sonnet 0/8)

- **Behaviour:** Closes the left dock via the Windows menu / by dragging, confirms the right dock remains, answers DONE (9-16 steps).
- **Why it failed:** Unsolved in every arm including Phase 1, so not a regression. The checker reads sessionrc 'hide-docks' written on GIMP exit; the agent's visible state is correct. Persistence suspected.
- **Certainty:** behaviour certain; cause suspected
- **Label:** INFRA/checker-persistence (suspected)
- **Resolved 2026-10-19:** on pkgfix3 the configuration reaches the checker and Astra still scores 0/5: the checker requires `hide-docks yes` (all docks hidden) while the instruction asks to remove the left dock. Instruction/checker mismatch (class G).

#### `dbbf4b99` — class F — astra-new 0/5 (Sonnet new 3/5)

- **Behaviour:** Opens the screen, reads GIMP's message that no RAW loader is installed, declares [INFEASIBLE] after 1 step because 'GIMP only' forbids darktable/RawTherapee.
- **Why it failed:** The guest GIMP has no RAW loader; Astra refuses to break the 'GIMP only' constraint. Sonnet 5 passes 3/5 so a route exists (how was not examined). Environment limitation + strict reading.
- **Certainty:** certain for Astra's reason; Sonnet's route not examined
- **Label:** ENV-missing-dependency + AGENT-give-up

#### `f723c744` — class C — astra-new 2/5 (Sonnet 5/5)

- **Behaviour:** 2 fails: screenshot errors, waits, [INFEASIBLE] 'desktop tool is failing'. A 3rd run was killed by an API error.
- **Why it failed:** Desktop tool HTTP errors (screenshot 400); agent never reached GIMP. Not a task failure.
- **Certainty:** certain
- **Label:** INFRA-tool-error

### 6.3 LibreOffice Calc (11 tasks)

#### `01b269ae` — class C — astra-new 5/5; open-book arm failures only

- **Behaviour:** Open-book Astra fills the blank cells, then the desktop tools stop responding and it declares FAIL.
- **Why it failed:** Failure appears only in the open-book Phase 1 arm and is caused by desktop-tool HTTP/connection errors before saving; astra-new passes 5/5.
- **Certainty:** certain (final messages, tool errors)
- **Label:** INFRA-tool-error (open-book arm only)

#### `035f41ba` — class C — astra-new 5/5; open-book arm failures only

- **Behaviour:** Open-book Astra computes gross profit and builds Sheet2 (33 steps), then the desktop tools stop responding and it declares FAIL.
- **Why it failed:** Failure appears only in the open-book Phase 1 arm and is caused by desktop-tool HTTP/connection errors before saving; astra-new passes 5/5.
- **Certainty:** certain (final messages, tool errors)
- **Label:** INFRA-tool-error (open-book arm only)

#### `0bf05a7d` — class C — astra-new 5/5; open-book arm failures only

- **Behaviour:** Open-book Astra pads the old IDs with TEXT(...;"0000000"), then the desktop tools stop responding and it declares FAIL.
- **Why it failed:** Failure appears only in the open-book Phase 1 arm and is caused by desktop-tool HTTP/connection errors before saving; astra-new passes 5/5.
- **Certainty:** certain (final messages, tool errors)
- **Label:** INFRA-tool-error (open-book arm only)

#### `1334ca3e` — class G — astra-new 0/5 (all arms 0)

- **Behaviour:** Zooms the sheet out from 260% to 160% or 200% (2 steps), answers DONE.
- **Why it failed:** Saved cells identical to the gold (0 differing cells); compare_table fails on the view/zoom setting only because the expected zoom differs from what the agent picked. Instruction 'a little bit' is under-specified; no arm passes.
- **Certainty:** certain (diff: 0 differing cells)
- **Label:** SPEC-ambiguity / CHECKER-strict

#### `1954cced` — class A — astra-new 5/5; astra-old 3/3

- **Behaviour:** Open-book runs killed by API errors only.
- **Why it failed:** No Astra failure.
- **Certainty:** certain
- **Label:** NOT-A-FAILURE

#### `1de60575` — class I — astra-new 4/5 (Sonnet 4/5)

- **Behaviour:** 1 fail: builds a pivot table of revenue per promotion in Sheet2, saves, answers DONE.
- **Why it failed:** Output differs from the gold in 2,012 cells and in sheet order (agent Sheet1,Sheet2; gold Sheet2,Sheet1); the pivot layout/fields differ. Four runs of the same route pass, so run-level slip (pivot field/layout) rather than systematic.
- **Certainty:** certain for the diff; exact slip not isolated
- **Label:** AGENT-error

#### `30e3e107` — class I — astra-new 0/5 (all arms 0)

- **Behaviour:** Adds Sheet2, merges A1:C1 with the blue/bold-white title, builds three percentage pivot tables, saves, answers DONE (27-34 steps).
- **Why it failed:** 34-54 differing cells vs gold: pivot tables are laid out one row lower (agent A2 empty, Sex in A3; gold A2='Sex'). Real error of pivot placement, repeated in every arm.
- **Certainty:** certain (cell diff)
- **Label:** AGENT-error

#### `347ef137` — class I — astra-new 1/5 (Sonnet 0/5, Sonnet old 0/3)

- **Behaviour:** Adds a 'Total cost' helper column and two column charts (one per year), sometimes on a new sheet; saves and answers DONE.
- **Why it failed:** Diff vs gold: 2 helper cells ('Total costs' in I2/I19) or an extra sheet 'Monthly Cost Charts' that the gold does not have; the checker compares the whole table, so extra cells/sheet fail it. The charts themselves are present. One run passes by using no extra cell content.
- **Certainty:** certain for the diffs
- **Label:** AGENT-error (extra helper cells/sheet)

#### `3a7c8185` — class I — astra-new 4/5 (Sonnet 5/5)

- **Behaviour:** 1 fail (30 steps): sorts A1:F36, inserts a line chart, saves, answers DONE.
- **Why it failed:** Saved xlsx has the right cells (0 differences) but 0 charts, gold has 1: the chart claimed is absent from the saved file (inserted after the last save or lost in the save). Run-level slip; 4 runs pass.
- **Certainty:** certain (chart count in saved file); why lost not isolated
- **Label:** AGENT-error (chart not in saved file)

#### `4e6fcf72` — class G — astra-new 0/5 (all arms 0)

- **Behaviour:** Fills D2:D29 with =DATEDIF(C2;TODAY();"Y"), saves, answers DONE.
- **Why it failed:** All 28 differing cells differ only by letter case of the unit ('Y' vs gold 'y'); equivalent in LibreOffice, rejected by compare_table. False negative of the checker; also TODAY()-dependent.
- **Certainty:** certain (case-only diff)
- **Label:** CHECKER-strict

#### `6054afcb` — class I — astra-new 0/5 (Sonnet 1/5, Sonnet old 3/3)

- **Behaviour:** Hides #N/A with conditional formatting (white text) instead of hiding rows, saves, answers DONE.
- **Why it failed:** Gold has the N/A rows hidden; agent has no hidden rows. Wrong interpretation of 'hide', repeated in 5/5 runs.
- **Certainty:** certain (hidden-row diff)
- **Label:** AGENT-error

### 6.4 LibreOffice Impress (12 tasks)

#### `0a211154` — class G — astra-new: not run; open-book 0/3

- **Behaviour:** Open-book: updates slide 2 title and sets yellow backgrounds on slides 3-4, answers DONE (49-59 steps).
- **Why it failed:** Saved decks of all three open-book runs have the same backgrounds as the gold (slides 3 and 4 yellow FFFF00, slides 1, 2, 6 5F77BB, slide 5 E6D7F4). The only visible difference is the slide-2 title: the agent saved a straight apostrophe ('Let's start') while the gold has a typographic one ('Let’s start'). The text-exact compare_pptx_files rejects it. (The gold's slide-4 text also differs from the agent's: gold has empty title text there.)
- **Certainty:** certain for backgrounds and the apostrophe (pptx read); the gold's slide 4 text not explained
- **Label:** CHECKER-strict (apostrophe) / gold quirk

#### `0f84bef9` — class H — astra-new 0/5 (all arms 0)

- **Behaviour:** Opens Tools > Options (Alt+F12) > Impress > General, unchecks 'Enable Presenter Console', OK, answers DONE with instructions (4 runs); 1 run answers in text only.
- **Why it failed:** Checker reads registrymodifications.xcu; the toggle looks applied in the GUI but the file never satisfies the rule in any arm. Persistence/flush on exit suspected; not verified.
- **Certainty:** behaviour certain; cause suspected
- **Label:** INFRA/checker-persistence (suspected)
- **Resolved 2026-10-19:** guest defect (`registrymodifications.xcu` under `/opt/osw_xdg_unused/libreoffice`); pkgfix3 5/5.

#### `15aece23` — class A — astra-new 5/5

- **Behaviour:** Open-book runs killed by API errors only.
- **Why it failed:** No Astra failure.
- **Certainty:** certain
- **Label:** NOT-A-FAILURE

#### `358aa0a7` — class G — astra-new 1/3 valid (Sonnet 3/5)

- **Behaviour:** 2 fails: zero actions; explains in text how to use styles (F11, Drawing Styles) to set Liberation Sans Narrow, answers DONE.
- **Why it failed:** The task wording is a how-to question ('do you have suggestions...') but the checker compares the resulting pptx; the agent never opens the presentation. The passing run acts. 2 runs have no verdict (rate limit).
- **Certainty:** certain (0 steps)
- **Label:** AGENT-spec-ambiguity

#### `3b27600c` — class I — astra-new 2/3 valid (Sonnet 1/5, Sonnet old 3/3)

- **Behaviour:** Failing run: Slide > Slide Properties > Background > Color, applies a blue to all 19 slides (21 steps), saves, answers DONE.
- **Why it failed:** The saved masters have background 2A6099 (LibreOffice's palette 'Blue', a steel blue); the two passing runs have 0000FF (pure blue). The checker measures the colour distance to the expected blue and returns 0.67, i.e. a partial match. Wrong shade, not wrong scope.
- **Certainty:** certain (colour values read from the saved pptx)
- **Label:** AGENT-error (wrong shade of blue)

#### `455d3c66` — class J — astra-new 0/4 valid (all arms 0)

- **Behaviour:** File > Export > PNG named res.png on Desktop with default options, answers DONE.
- **Why it failed:** compare_images scores 0.90 because the exported PNG is 1792x1008 while the gold is 3136x1764 (1.75x): default export size depends on the display DPI/resolution of the machine that made the gold. Agent procedure correct; environment-dependent checker (cause suspected for the resolution mechanism).
- **Certainty:** certain for size mismatch; DPI mechanism suspected
- **Label:** ENV-fidelity (suspected) / CHECKER-strict

#### `550ce7e7` — class B — astra-new 5/5; astra-old 0/3

- **Behaviour:** Phase 1 Astra: searches the open deck, finds training material but no soccer to-do list, declares FAIL (3 runs).
- **Why it failed:** Phase 1 environment did not present the expected file (agents see a different deck); the same task passes 5/5 on the official infrastructure.
- **Certainty:** agent statements; Phase 1 image defect inferred from the 5/5 pass
- **Label:** ENV-old-infra

#### `986fc832` — class G — astra-new 3/4 valid (Sonnet 2/5)

- **Behaviour:** 1 fail: underlines only the body, sets Dark Red 2 on title/body/table, saves, answers DONE.
- **Why it failed:** Content, underline, font colour (C9211E) and size of every run match the gold. The only structural difference is that the body paragraph is split into two runs ('...released' + ' in 2020 that uses deep learning...') while the gold has one run; compare_pptx_files compares paragraph runs one by one, so equal-looking text fails. The split comes from the agent's partial-selection formatting steps.
- **Certainty:** certain (pptx run structure read from agent and gold files)
- **Label:** CHECKER-strict (run structure)

#### `9cf05d24` — class I — astra-new 3/5 (Sonnet 3/5)

- **Behaviour:** 2 fails: sidebar Slide Properties, picks Color/green for slide 1 (5 steps), answers DONE.
- **Why it failed:** Saved slide 1 has background fill type BACKGROUND, gold has SOLID: the colour was set through a path that does not store a solid slide fill (e.g. applied to the background object/master style instead of the slide). 3 runs with a variant of the clicks pass.
- **Certainty:** certain (fill type in the pptx diff)
- **Label:** AGENT-error (wrong fill mechanism)

#### `9ec204e4` — class I — astra-new 4/5 (Sonnet 3/5)

- **Behaviour:** 1 fail: copies the last two slides, pastes, undoes, reselects, answers DONE (9 steps).
- **Why it failed:** Resulting deck differs from gold (26 slides each but different order/content, 561,542 vs 541,898 B): the copies were not inserted in the A,B,A,B order. Fumbled paste/undo sequence.
- **Certainty:** certain that output differs; exact order not extracted
- **Label:** AGENT-error

#### `ac9bb6cb` — class I — astra-new 4/5 (Sonnet 3/5)

- **Behaviour:** 1 fail (45 steps): edits slide-number colour to FF0000 on the master/each slide, saves, answers DONE.
- **Why it failed:** In the failing run all 15 slides carry red (FF0000) slide-number fields, but none of the 4 slide masters does. In the passing runs the first master has the red field (all four masters in runs 1-2). The checker therefore appears to read the master's slide-number field; the agent coloured the numbers slide by slide and not on the master. Inferred from the pass/fail contrast of the saved files.
- **Certainty:** certain for the file contrast; checker reading the master inferred
- **Label:** AGENT-error (changed slides, not the master)

#### `af23762e` — class I — astra-new 0/5 (Sonnet 4/5)

- **Behaviour:** Runs Impress's Summary Slide feature, sees it picked up only one titled slide, then overwrites the generated outline with its own typed headings, saves as slide 13, answers DONE.
- **Why it failed:** Slide-13 text differs from the gold (gold keeps the feature's auto-generated entries); text-exact compare_pptx_files fails. The agent edited the generated content instead of keeping it.
- **Certainty:** certain (slide-13 text diff in 5/5 runs)
- **Label:** AGENT-error

### 6.5 LibreOffice Writer (2 tasks)

#### `00fa164e` — class C — astra-new: not run; open-book 0/3

- **Behaviour:** Open-book: desktop tools return HTTP 400 (1 run) or run ends FAIL flagged 'contaminated' (2).
- **Why it failed:** Only open-book Phase 1 runs; tool errors/contamination flag. No official-infrastructure Astra result.
- **Certainty:** certain for the tool error; contamination flag semantics not verified
- **Label:** INFRA (open-book only)

#### `02ce9a50` — class J — astra-new: not run; open-book 0/3 (all arms 0)

- **Behaviour:** Open-book run: opens an xterm, runs ls in /home/user (output 'Desktop'), then runs further commands (a PIL check of the PNG) and a background job `sleep 3; ImageGrab.grab().crop(...).save('/home/user/Desktop/ls.png')`; answers DONE. Final screenshot shows the terminal with the root@<uuid> prompt and the extra commands.
- **Why it failed:** The saved image is a crop of a terminal whose prompt is root@<container-id>:/home/user# and which contains the agent's extra PIL commands after ls, while compare_image_text compares the text of the image with a gold screenshot (a user prompt and ls output only). Environment prompt plus extra content explain a text mismatch; ls.png itself was not retained.
- **Certainty:** partial: final screen read; the saved ls.png and the gold text not compared
- **Label:** ENV-fidelity (terminal prompt) + AGENT-extra-content

### 6.6 OS (terminal, system settings) (15 tasks)

#### `13584542` — class H — astra-new 0/5 (Sonnet old 0/3); astra-old 0/3

- **Behaviour:** Opens gnome-terminal, sets Edit > Preferences > profile > Text > Initial terminal size to 132x43, reopens to verify, answers DONE. Astra old: black desktop, declares FAIL.
- **Why it failed:** Unsolved in every arm. Checker opens a terminal via post-config hotkey and reads stty size; the profile setting is applied in the GUI, so either persistence/hotkey fails in the guest or the setting is stored elsewhere. Suspected, not verified.
- **Certainty:** behaviour certain; cause suspected
- **Label:** INFRA/checker-persistence (suspected)

#### `2373b66a` — class B — astra-new 5/5; astra-old 0/3

- **Behaviour:** Phase 1 Astra: black desktop, tries ctrl+alt+t, declares FAIL (3 runs).
- **Why it failed:** Phase 1 black-desktop handicap; same task passes 5/5 on the official infrastructure.
- **Certainty:** certain
- **Label:** ENV-old-infra (black desktop)

#### `28cc3b7e` — class F — astra-new 0/5; astra-old 0/3 (Sonnet old 2/3)

- **Behaviour:** Official: tries Super key, alt+F2, a terminal with pavucontrol and device checks; concludes there is no accessible audio device and declares [INFEASIBLE]. Phase 1: black desktop, FAIL.
- **Why it failed:** Guest has a bare Openbox session with no PulseAudio/PipeWire daemon, so volume cannot be set from the GUI. Sonnet old passed 2/3 with `pactl` through run_python; Astra also used `pactl` in 3 of 5 runs (recount 2026-10-19) but concluded there was no audio device. Environment handicap + give-up.
- **Certainty:** certain for the environment and for both routes (transcripts recounted)
- **Label:** ENV-handicap + AGENT-gave-up

#### `3ce045a0` — class F — astra-new 0/5; astra-old 0/2 (Sonnet old 0/3)

- **Behaviour:** Tries gnome-control-center universal-access in a terminal; 3 runs declare [INFEASIBLE] (no accessibility settings); 2 runs claim to have enlarged text/menus/title bars (24 steps) and answer DONE.
- **Why it failed:** Checker needs both text scaling >= 1.2 and the magnifier enabled; the claiming runs do not enable the magnifier (and the desktop lacks the settings app). Bare desktop plus partial solution.
- **Certainty:** certain for the two-condition checker (note) and the agent claims
- **Label:** ENV-handicap + AGENT-partial
- **Update 2026-10-19:** the checker needs `bc`, absent in the original guest (unsolvable there); on pkgfix3 the task is feasible (official checker 1.0 after `gsettings`) and Astra fails it 0/5 without trying `gsettings` (4 × [INFEASIBLE]).

#### `5812b315` — class I — astra-new 0/5; astra-old 0/3 (Sonnet old 0/3)

- **Behaviour:** Official: installs/starts sshd, creates user charles with --no-create-home --home /home/test1, builds an SFTP chroot (root-owned jail, writable uploads/ or files/ subfolder, shell disabled), verifies login, answers DONE.
- **Why it failed:** Checker needs the user's home to be /home/test1 and owner-writable; a chroot requires the jail root to be root-owned, so the agent's secure design contradicts the literal checker. Over-engineered against the checker; behaviour otherwise valid.
- **Certainty:** certain (checker conditions from task config, agent design in transcript)
- **Label:** AGENT-error / CHECKER-literal

#### `5ced85fc` — class A — astra-new 4/4 valid; astra-old 0/3

- **Behaviour:** Phase 1 runs killed by API 429; official runs pass.
- **Why it failed:** No Astra failure.
- **Certainty:** certain
- **Label:** NOT-A-FAILURE

#### `94d95f96` — class F — astra-new 0/5; astra-old 0/3 (Sonnet old 3/3)

- **Behaviour:** Official: downloads the Spotify Debian package, finds it needs a newer system library than Ubuntu 22.04 has, tries Flatpak, finds the sandbox cannot start, removes everything and declares [INFEASIBLE] (3 with the block factor, 1 plain, 1 clock-rule void). Phase 1: black desktop.
- **Why it failed:** Checker is `which spotify` (native binary). Flatpak install is not accepted and the native package does not install on the guest OS. Sonnet old passed 3/3 with `apt-get install spotify-client` through run_python (recount 2026-10-19); Astra cleaned up and gave up. Environment limitation + give-up.
- **Certainty:** certain (final messages; Sonnet old route checked in its transcripts)
- **Label:** ENV-limitation + AGENT-gave-up

#### `a4d98375` — class F — astra-new 0/5; astra-old 0/3 (Sonnet old 3/3)

- **Behaviour:** Tries gnome-control-center / xscreensaver in a terminal, concludes the session has no screen-lock service, declares [INFEASIBLE] (4 runs; 1 run clock-rule void).
- **Why it failed:** Needs `gsettings ... lock-enabled == true`. GNOME settings services are absent in the bare-Openbox guest, but Sonnet 5 old solved it from the command line (gsettings set) in 3/3. Astra never tried gsettings. Environment handicap + give-up; regression of the GUI-only protocol.
- **Certainty:** certain (final messages; Sonnet old pass)
- **Label:** ENV-handicap + AGENT-gave-up

#### `aad10cd7` — class C — astra-new: not run; open-book 0/1 (all arms 0)

- **Behaviour:** Open-book: opens the Apple HIG page, gets an error page, declares FAIL.
- **Why it failed:** The open-book arm serves recorded pages; the final screenshot shows the browser on developer.apple.com with the body {"osw_openbook": "fixture_miss", "method": "GET", "url": "https://developer.apple.com/design/human-interface-guidelines/searching"}: the page was not in the offline fixtures, so the task could not be done in that arm. Official Astra was never run.
- **Certainty:** certain (screenshot)
- **Label:** ENV-open-book fixture miss

#### `acb0f96b` — class G — astra-new 0/5; astra-old 0/3 (Sonnet 0/8)

- **Behaviour:** Official: opens a terminal and runs git clone into /home/user, which creates /home/user/instructor-embedding; reports success. Phase 1: git not installed -> FAIL.
- **Why it failed:** Gold log lists the repository contents directly under /home/user (158 diff lines: the agent's extra 'instructor-embedding/' level). Instruction 'clone to /home/user' is ambiguous; nobody passes.
- **Certainty:** certain (log diff)
- **Label:** SPEC-ambiguity

#### `b6781586` — class B — astra-new 5/5; astra-old 0/3

- **Behaviour:** Phase 1: black desktop, declares FAIL; official runs pass.
- **Why it failed:** Phase 1 black-desktop handicap only.
- **Certainty:** certain
- **Label:** ENV-old-infra (black desktop)

#### `bedcedc4` — class F — astra-new 0/5; astra-old 0/3 (Sonnet old 0/3)

- **Behaviour:** Official: Super key, alt+F2, terminal with `DISPLAY=:0 gnome-control-center power`, apt-cache policy; settings app unavailable -> [INFEASIBLE]. Phase 1: black desktop.
- **Why it failed:** gnome-control-center is not installed in the guest (apt-cache shows none); GNOME settings task cannot be done by GUI. A gsettings route from the terminal was not tried. Environment handicap + give-up.
- **Certainty:** certain (agent output); gsettings route inferred from sibling tasks
- **Label:** ENV-handicap + AGENT-gave-up

#### `e0df059f` — class F — astra-new 4/5; astra-old 0/3 (Sonnet old 0/3)

- **Behaviour:** 1 official fail: super+e, alt+F2, sees a black desktop, declares [INFEASIBLE] without opening a terminal (6 steps). Phase 1: black desktop, 20 steps, FAIL.
- **Why it failed:** Trivial task (rename a directory) that passes in 4 other runs through a terminal; the failing run gave up on the black desktop without trying ctrl+alt+t. Agent give-up amplified by the bare desktop.
- **Certainty:** certain (transcript)
- **Label:** AGENT-gave-up (black desktop)

#### `ec4e3f68` — class F — astra-new 0/5; astra-old 0/3 (Sonnet old 0/3)

- **Behaviour:** Super key, alt+F2, terminal; sees a black desktop with no favorites dock; declares [INFEASIBLE].
- **Why it failed:** check_gnome_favorite_apps reads the GNOME favorites setting; no GNOME shell/dock exists in the guest. A gsettings edit from a terminal was not attempted by Astra. Handicap + give-up.
- **Certainty:** certain (agent output)
- **Label:** ENV-handicap + AGENT-gave-up

#### `f9be0997` — class F — astra-new 0/5; astra-old 0/3 (Sonnet old 3/3)

- **Behaviour:** Tries gnome-control-center notifications and keyboard shortcuts; declares [INFEASIBLE] (no notification settings).
- **Why it failed:** Do-not-disturb is a gsettings value; Sonnet old set it from the command line (3/3). Astra never ran gsettings (none of its 25 runs on the five gsettings-graded tasks did; recount 2026-10-19). Handicap + give-up; regression of the GUI-only protocol.
- **Certainty:** certain (agent output, Sonnet old pass)
- **Label:** ENV-handicap + AGENT-gave-up

### 6.7 Thunderbird (1 tasks)

#### `415ef462` — class B — astra-new: not run; open-book 0/1

- **Behaviour:** Open-book: Thunderbird shows no configured mail folders/messages, the Bills email is missing; declares FAIL.
- **Why it failed:** Phase 1 Thunderbird profile has no account (known defect of the Phase 1 image).
- **Certainty:** certain (agent statement; known image defect)
- **Label:** ENV-old-infra (Thunderbird profile)

### 6.8 VLC (10 tasks)

#### `215dfd39` — class B — astra-old 0/3; astra-new not run

- **Behaviour:** Phase 1: black desktop with an empty accessibility tree, declares FAIL (3 runs).
- **Why it failed:** VLC window never available on Phase 1; not run on the official infrastructure, so the task has no meaningful Astra result.
- **Certainty:** certain
- **Label:** ENV-old-infra (black desktop)

#### `2fe4b718` — class B — astra-new: not run; open-book 0/1 (all arms 0)

- **Behaviour:** Open-book: sees src.mp4 on the Desktop, tries VLC from the Applications menu, VLC does not launch, declares FAIL (36 steps).
- **Why it failed:** Unsolved by every arm (Sonnet new exhausts 100 steps after fixing the DISPLAY=:0 vs :99 mismatch). Open-book failure: VLC did not launch in Phase 1.
- **Certainty:** partial (agent statement; Sonnet cases from notes)
- **Label:** ENV-old-infra + AGENT-limit

#### `5ac2891a` — class C — astra-new 0 verdicts (5 rate-limited/flake); astra-old 0/3

- **Behaviour:** Phase 1: black desktop -> FAIL; 2 runs API 429. Official runs never produced a verdict.
- **Why it failed:** No usable Astra result: Phase 1 environment handicap and official runs lost to quota.
- **Certainty:** certain
- **Label:** INFRA (no verdict) + ENV-old-infra

#### `8ba5ae7a` — class B — astra-new 5/5; astra-old 0/3 (Sonnet old 0/3)

- **Behaviour:** Phase 1: black desktop, declares FAIL; official runs pass.
- **Why it failed:** Phase 1 black-desktop handicap only; official infrastructure solves it 5/5.
- **Certainty:** certain
- **Label:** ENV-old-infra (black desktop)

#### `9195653c` — class A — astra-new 3/3 valid; astra-old 0/3

- **Behaviour:** Phase 1 runs killed by API 429; official runs pass.
- **Why it failed:** No Astra failure.
- **Certainty:** certain
- **Label:** NOT-A-FAILURE

#### `937087b6` — class F — astra-new 4/5 (Sonnet new 0/5, Sonnet old 2/3)

- **Behaviour:** 1 official fail: Super/alt+F2, `DISPLAY=:0 gnome-control-center default-apps`, finds Settings unavailable, declares [INFEASIBLE] (16 steps). Phase 1: black desktop.
- **Why it failed:** Default-app change needs the GNOME settings (or xdg-mime); 4 other runs succeed, so a route exists; the failing run gave up when Settings would not open. Give-up amplified by the bare desktop.
- **Certainty:** certain (transcript)
- **Label:** AGENT-gave-up + ENV-handicap

#### `a5bbbcd5` — class B — astra-new 0 verdicts; astra-old 0/3

- **Behaviour:** Phase 1: black desktop with empty accessibility tree -> FAIL (3 runs). Official runs rate-limited.
- **Why it failed:** Phase 1 environment failure; official runs never completed.
- **Certainty:** certain
- **Label:** ENV-old-infra (black desktop) + INFRA (no verdict)

#### `aa4b5023` — class B — astra-new: not run; open-book 0/1

- **Behaviour:** Open-book: blank desktop, then the control tools fail; declares FAIL.
- **Why it failed:** Phase 1 environment/tool failure; task untested for Astra.
- **Certainty:** certain
- **Label:** ENV-old-infra / INFRA-tool-error

#### `d06f0d4d` — class B — astra-new 0 verdicts; astra-old 0/3 (Sonnet old 3/3)

- **Behaviour:** Phase 1: black desktop, declares FAIL (3 runs). Official runs rate-limited.
- **Why it failed:** Phase 1 black-desktop handicap; Sonnet old passes 3/3 with its Phase 1 tools. No official Astra verdict.
- **Certainty:** certain
- **Label:** ENV-old-infra (black desktop) + INFRA (no verdict)

#### `f3977615` — class B — astra-old 0/3; astra-new not run

- **Behaviour:** Phase 1: black desktop with no accessible controls, declares FAIL (3 runs).
- **Why it failed:** Phase 1 environment failure; VLC GUI never available; no official Astra result.
- **Certainty:** certain
- **Label:** ENV-old-infra (black desktop)

### 6.9 VS Code (8 tasks)

#### `276cc624` — class B — astra-old 0/3 (Sonnet old 0/3); astra-new not run

- **Behaviour:** Opens settings (ctrl+,), searches editor.wordWrapColumn, sets 50, answers DONE (3 runs).
- **Why it failed:** Phase 1 VS Code runs with --user-data-dir=/tmp/code-profile (verified in Sonnet 5 old transcripts) while the checker reads /home/user/.config/Code/User/settings.json; GUI edits are saved elsewhere. Same behaviour in Astra's runs, consistent with the defect but not separately confirmed from Astra's files.
- **Certainty:** high (defect verified on Sonnet transcripts; Astra not file-checked)
- **Label:** ENV-old-infra (VS Code profile path)

#### `6ed0a554` — class I — astra-new: not run; open-book 0/1 (Sonnet old 2/3)

- **Behaviour:** Open-book: adds the two folders to the workspace through the GUI (21 steps), answers DONE.
- **Why it failed:** The saved project.code-workspace lists the folders as project, data2, data1; the passing Sonnet 5 runs have project, data1, data2 (the order of the instruction). Sonnet 5's failing run (run_3) has the same wrong order as Astra. The checker compares the folder list in order; the VS Code Explorer screenshot shows both folders added.
- **Certainty:** certain (workspace file read for 4 runs)
- **Label:** AGENT-error (folder order)

#### `930fdb3b` — class B — astra-old 0/3 (Sonnet old 0/3); astra-new not run

- **Behaviour:** Opens Keyboard Shortcuts (JSON), writes the ctrl+j binding with a terminal-focus condition, saves, answers DONE (37-38 steps).
- **Why it failed:** Phase 1 VS Code runs with --user-data-dir=/tmp/code-profile (verified in Sonnet 5 old transcripts) while the checker reads /home/user/.config/Code/User/settings.json; GUI edits are saved elsewhere. Same behaviour in Astra's runs, consistent with the defect but not separately confirmed from Astra's files.
- **Certainty:** high (defect verified on Sonnet transcripts; Astra not file-checked)
- **Label:** ENV-old-infra (VS Code profile path)

#### `9439a27b` — class B — astra-old 0/3 (Sonnet old 0/3); astra-new not run

- **Behaviour:** Settings search 'debug focus editor on break', turns it off, answers DONE (3 runs).
- **Why it failed:** Phase 1 VS Code runs with --user-data-dir=/tmp/code-profile (verified in Sonnet 5 old transcripts) while the checker reads /home/user/.config/Code/User/settings.json; GUI edits are saved elsewhere. Same behaviour in Astra's runs, consistent with the defect but not separately confirmed from Astra's files.
- **Certainty:** high (defect verified on Sonnet transcripts; Astra not file-checked)
- **Label:** ENV-old-infra (VS Code profile path)

#### `982d12a5` — class B — astra-old 0/3 (Sonnet old 0/3); astra-new not run

- **Behaviour:** Command palette 'Preferences: Color Theme', picks Visual Studio Dark, answers DONE (3 runs).
- **Why it failed:** Phase 1 VS Code runs with --user-data-dir=/tmp/code-profile (verified in Sonnet 5 old transcripts) while the checker reads /home/user/.config/Code/User/settings.json; GUI edits are saved elsewhere. Same behaviour in Astra's runs, consistent with the defect but not separately confirmed from Astra's files.
- **Certainty:** high (defect verified on Sonnet transcripts; Astra not file-checked)
- **Label:** ENV-old-infra (VS Code profile path)

#### `9d425400` — class B — astra-old 0/3 (Sonnet old 0/3); astra-new not run

- **Behaviour:** Settings search 'wrap tabs', enables it, answers DONE (3 runs).
- **Why it failed:** Phase 1 VS Code runs with --user-data-dir=/tmp/code-profile (verified in Sonnet 5 old transcripts) while the checker reads /home/user/.config/Code/User/settings.json; GUI edits are saved elsewhere. Same behaviour in Astra's runs, consistent with the defect but not separately confirmed from Astra's files.
- **Certainty:** high (defect verified on Sonnet transcripts; Astra not file-checked)
- **Label:** ENV-old-infra (VS Code profile path)

#### `e2b5e914` — class B — astra-old 0/3 (Sonnet old 0/3); astra-new not run

- **Behaviour:** Opens User Settings (JSON), types the python.analysis.diagnosticSeverityOverrides block, fixes auto-inserted characters, saves, answers DONE (23-24 steps).
- **Why it failed:** Phase 1 VS Code runs with --user-data-dir=/tmp/code-profile (verified in Sonnet 5 old transcripts) while the checker reads /home/user/.config/Code/User/settings.json; GUI edits are saved elsewhere. Same behaviour in Astra's runs, consistent with the defect but not separately confirmed from Astra's files.
- **Certainty:** high (defect verified on Sonnet transcripts; Astra not file-checked)
- **Label:** ENV-old-infra (VS Code profile path)

#### `ea98c5d7` — class C — astra-old 0/3 (API 429, no run completed); Sonnet old 0/3

- **Behaviour:** Astra Phase 1 runs killed by API 429; no behaviour.
- **Why it failed:** No Astra verdict. Sonnet old fails it with the same VS Code profile-path defect.
- **Certainty:** certain for Astra (no run); defect from Sonnet
- **Label:** INFRA (no verdict) + ENV-old-infra

### 6.10 Unclassified (1 tasks)

#### `58565672` — class A — astra-new: not run

- **Behaviour:** Only an open-book run killed by API 429; task has no instruction in the table.
- **Why it failed:** No Astra failure.
- **Certainty:** certain
- **Label:** NOT-A-FAILURE

## 7. How the previously unexplained tasks were resolved

Eleven tasks had no established cause after the transcript pass. They were re-examined by opening the final screenshots and the saved output files (the Chrome cookie database, the pptx internals, the VS Code workspace file):

| task | what was opened | result |
|---|---|---|
| `7b6c7e24` | Chrome `Cookies` database of each run; final screenshot | failing run keeps 2 Amazon cookies (`cmc`, `csm-hit`); passing runs have none. Cause certain, re-creation inferred |
| `f0b971a1` | final screenshots of a failing and a passing run | different final URL (game recap versus schedule page); the checker accepts only one. Inferred |
| `986fc832` | pptx run structure, agent versus gold | text, underline, colour, size identical; the body paragraph is split into two runs. Certain |
| `ac9bb6cb` | slide-number fields in slides and masters | failing run coloured all 15 slides but no master; passing runs have the first master red. Inferred checker |
| `3b27600c` | slide-master backgrounds | 2A6099 (steel blue) versus 0000FF in the passing runs; score 0.67. Certain |
| `0a211154` | saved decks versus gold | backgrounds equal to the gold; title apostrophe straight versus typographic. Certain |
| `6ed0a554` | `project.code-workspace` of 4 runs | folder order project, data2, data1 versus project, data1, data2. Certain |
| `aad10cd7` | final screenshot | open-book fixture miss (`{"osw_openbook": "fixture_miss"}`). Certain |
| `02ce9a50` | final screenshot | terminal prompt `root@<container id>` and extra commands in the captured image. Partial |
| `da46d875` | final screenshots of a failing and the passing run | UI state correct in the failing run; failing condition still not identified. Narrowed |
| `b7895e80` | final screenshot | requested state reached; a sponsored $551 listing sits above the first organic result. Inferred |

Tasks that stay open: the exact failing condition of `da46d875`; the true expected text of `02ce9a50`; the intermittency of `7b6c7e24`. They would need a VM re-run with the checker's debug output.

## 7b. Live diagnostic of 2026-10-19: reclassifications

A live sandbox session (official setup and official checker, no model) settled several causes; the class letters above are kept as first assigned, and this table records what changed.

| task | was | now | evidence |
|---|---|---|---|
| `7767eef2`, `7b7617bd`, `b148e375`, `d52d6308`, `a746add2` | H (persistence, mechanism suspected) | guest defect, unsolvable for any agent | global `XDG_CONFIG_HOME=/opt/osw_xdg_unused` in the image: GIMP writes its config there, the getter reads `/home/user/.config/GIMP/2.10` (404) |
| `0f84bef9` | H | guest defect, unsolvable | same override: LibreOffice's `registrymodifications.xcu` lands under `/opt/osw_xdg_unused/libreoffice` |
| `3ce045a0` | F (handicap + partial solution) | guest defect on pkgfix2; on pkgfix3 feasible and failed by the agent (0/5, no `gsettings`) | checker needs `bc`, not installed; correct values still score 0 |
| `ec4e3f68` | F (handicap + give-up) | guest defect, unsolvable | schema `org.gnome.shell` absent |
| `a4d98375`, `f9be0997`, `bedcedc4` | F | F confirmed, agent-side miss | official checker scores 1.0 after `gsettings set` alone |
| `13584542` | H | H, unchanged | terminal size; not related to the override |
| `d52d6308` | H, then guest defect | G (instruction/checker mismatch) | re-run on pkgfix3: 0/5 with the configuration now reaching the checker; checker wants `hide-docks yes` (all docks hidden), instruction asks to remove the left dock |

Re-run on the corrected image (pkgfix3, 35 runs): `b148e375` 5/5, `7b7617bd` 5/5, `0f84bef9` 5/5, `a746add2` 5/5, `7767eef2` 5/5, `d52d6308` 0/5 (checker case), `3ce045a0` 0/5 (now an agent failure: no `gsettings`, 4 × [INFEASIBLE]). 25/35 against 0/35 on the original image. See `FINDINGS.md` 3.6.

Effect on the astra-new pools (before the re-run showed `d52d6308` to be a checker case): 6 of the 7 class-H tasks (30 of 35 failed runs) and 2 of the 11 class-F tasks (10 failed runs) are environment defects, about 5.3 points of the 28.6 failure points. Details: `FINDINGS.md` 3.5.

## 8. Limits

- Astra's official campaign covers 155 of 361 tasks; Writer, VS Code and Thunderbird tasks were never run on the official infrastructure, so for them only Phase 1 behaviour exists.
- Several checkers were not read directly; where the checker's rule is inferred from the contrast between passing and failing runs, the entry says so.
- Astra's own result files were not available for every VS Code task; the profile-path defect was verified on Sonnet 5 transcripts.
- Costs for Codex are estimates at the recorded list price.
- The mechanism of the GIMP/Impress persistence failures was verified live and corrected on 2026-10-19 (section 7b); the display dependence of image export and the intermittency of live-site blocking remain hypotheses.
