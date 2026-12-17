# Experiments Ledger (`EXPERIMENTS.md`)

Summary of all experimental lines conducted on **OSWorld-Verified** with **GPT-6 Astra (Codex CLI)** against baseline `A0` (`A0-pkgfix3`).

| ID / Name | Hypothesis | Sample / Design | Outcome | Verdict | Location |
| :--- | :--- | :--- | :--- | :---: | :--- |
| **Baseline Replication** | Establish reproducible OSWorld-Verified baseline on GPT-6 Astra | 361-task population (`astra_official361_lock.json`) | Baseline established; failure decomposition showed large non-agent/infra share | **Baseline** | `configs/astra_official361_lock.json`, `results/campaign_tables/` |
| **`e1card2` Mechanism Test** | Domain-knowledge prompt card improves settings/system tasks via `gsettings` | 34 paired tasks (`A0` vs `e1card2`) | `19/34` vs `18/34` | **Inconclusive** | `experiments/e1card2_mech_test/` |
| **Code Arm (`X12` / `code2`)** | Adding a code execution tool alongside GUI improves pass rate | Paired Class F & controls | No net gain over prompt card; exposed tool-surface contract violations | **Stopped** | `src/osworld/arms.py`, `results/campaign_tables/` |
| **Offline Verifier & Audits (`E3`/`F1`/`O3`)** | Offline verifier can gate/select runs; quantify benchmark null-agent FP rate | 30 human-labeled runs (`F1`); 361/361 null-agent (`O3`) | Verifier recall too low (~50%); null-agent FP = **7/361 (1.94%)** | **Audit** | `analysis/e3_verifier.py`, `experiments/o3_full_361_pkgfix2/` |
| **3-Arm Pilot & Screening (`Spec-Anchor`, `RO-ACI`)** | Structured harness scaffolding recovers hard failures | 24-run pilot + 121-run targeted screening | Pilot positive (5/8 vs 1/8), screening failed (4 recoveries vs 5 regressions, +58% cost) | **Stopped** | `archive/pilot_3arms/` |
| **`A0-clean-H1` (In-sample)** | Minimal 3-sentence tool-surface contract eliminates protocol violations | 38/38 paired runs (19 historically violating tasks × 2, AB/BA) | Violations **13/38 → 0/38** ($p=0.0039$); pass rate 31.6% → 52.6% (+21.1 pp) | **Promoted** | `experiments/a0_clean_h1_test/` |
| **`H1` No-Harm (Block A + B)** | `A0-clean-H1` causes no regressions on fresh stratified tasks | 46/48 valid pairs (Block A) + 60/60 (Block B) | 0 violations, 0 regressions in Block A, −9.76% API-eq cost | **Confirmed** | `experiments/h1_noharm_48/`, `experiments/h1_noharm_blockB_60/` |
| **`H1` E1 Confirmation** | Confirmatory paired evaluation on pre-registered 55-task set | 55/55 valid pairs (+ post-hoc reruns) | Confirmed per pre-registered protocol | **Confirmed** | `experiments/h1_e1_confirmation_55/`, `experiments/h1_e1_posthoc_reruns/` |
| **Paired 361 Closing Snapshot** | Broad paired A0 vs H1 benchmark evaluation | 220/361 complete pairs (441 valid episodes) | Frozen closing snapshot and diagnostics | **Completed** | `results/paired361_closing_snapshot.md`, `results/paired361_diagnosi.csv` |
| **`O4` Inter-Rater Reliability** | Verify failure-taxonomy agreement across raters | 20 stratified failure cases (blinded A/B packets) | Codebook, packets, and IRR scripts frozen | **Audit** | `experiments/o4_irr_20/`, `experiments/o4_obs_20/` |
