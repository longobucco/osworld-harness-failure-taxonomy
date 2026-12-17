# Claims-to-Artifacts Traceability (`CLAIMS.md`)

Every quantitative claim reported in the thesis maps to a frozen protocol, manifest/data file, and analysis script in this repository.

| Thesis Claim / Metric | Experiment | Primary Data / Manifest | Analysis Script / Report |
| :--- | :--- | :--- | :--- |
| **Tool-surface violations eliminated:** `13/38 (34.21%) → 0/38 (0.00%)`, $p = 0.0039$ | `A0-clean-H1` (in-sample crossover) | `experiments/a0_clean_h1_test/` | `experiments/a0_clean_h1_test/` |
| **In-sample pass rate:** `12/38 (31.58%) → 20/38 (52.63%)` (+21.05 pp, $p = 0.0625$) | `A0-clean-H1` (in-sample crossover) | `experiments/a0_clean_h1_test/` | `experiments/a0_clean_h1_test/` |
| **No-harm Block A:** `46/48` valid pairs, `0` regressions (+1/46), `0` violations, `-9.76%` API-eq cost | `H1 no-harm Block A` | `experiments/h1_noharm_48/h1_noharm_manifest.jsonl` | `experiments/h1_noharm_48/H1_NOHARM_REPORT.md` |
| **No-harm Block B & pooled A+B:** `60/60` valid pairs, non-inferiority confirmed | `H1 no-harm Block B` | `experiments/h1_noharm_blockB_60/` | `experiments/h1_noharm_blockB_60/` |
| **E1 confirmation:** `55/55` valid pairs | `H1 E1 confirmation` | `experiments/h1_e1_confirmation_55/` | `experiments/h1_e1_confirmation_55/analyze_h1_e1.py` |
| **Extended paired benchmark A0 vs H1:** `220/361` complete pairs (`441` valid episodes) | `Paired 361` | `results/paired361_diagnosi.csv` | `analysis/paired361_scientific.py`, `results/paired361_closing_snapshot.md` |
| **Null-agent structural false positives:** `7/361 (1.94%)` null-SUCCESS, `0` sandbox leaks | `O3 full 361 audit` | `experiments/o3_full_361_pkgfix2/` | `experiments/o3_full_361_pkgfix2/` |
| **`e1card2` mechanism test:** `34/34` pairs (`19/34` vs `18/34`, INCONCLUSIVE) | `e1card2_mech_test` | `experiments/e1card2_mech_test/` | `experiments/e1card2_mech_test/` |
| **`Spec-Anchor` screening stop:** `4` recoveries vs `5` regressions, `+58%` cost (STOP) | `Pilot 3-arms / Screening` | `archive/pilot_3arms/` | `archive/pilot_3arms/` |
| **Inter-rater reliability (`O4`):** `20` stratified failure cases | `O4 IRR` | `experiments/o4_irr_20/` | `experiments/o4_irr_20/` |
