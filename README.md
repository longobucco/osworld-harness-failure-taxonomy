# OSWorld-Verified Thesis Package (`GPT-6 Astra` Harness Interventions)

Reproducible code, pre-registered experimental protocols, aggregated results, and statistical analysis scripts for the Master's thesis on **computer-use agent evaluation and harness interventions on OSWorld-Verified** using **GPT-6 Astra (Codex CLI)**.

## Key Findings
* **Tool-Surface Contract (`A0-clean-H1`):** Adding a minimal 3-sentence tool-surface contract to the prompt (no new tools, no evaluator hints) completely eliminated tool-surface protocol violations on historically violating tasks (**13/38 → 0/38**, $p = 0.0039$), increasing pass rate from **31.6% to 52.6%** (+21.1 pp).
* **No-Harm & Confirmation (`Block A+B`, `E1`):** Validated on fresh stratified task sets (`46/48` Block A, `60/60` Block B, `55/55` E1) with **0 violations**, no systematic regressions, and **−9.76%** API-equivalent cost in Block A.
* **Measurement Rigor (`O3` Null-Agent Audit):** Full 361-task null-agent audit quantified structural benchmark false positives at **7/361 (1.94%)** with 0 sandbox leaks.
* **Negative / Stopped Results Documented:** `e1card2` mechanism test (`19/34` vs `18/34`, inconclusive), `code arm` (no net gain over prompt), and `Spec-Anchor` (stopped at screening: 4 recoveries vs 5 regressions, +58% cost).

## Repository Structure
```text
.
├── src/                # OSWorld harness, runners, gates, arms (incl. A0-clean-H1), core, tests
├── experiments/        # Pre-registered protocols, manifests, and per-experiment reports
├── archive/            # Documented stopped lines (e.g., pilot_3arms / Spec-Anchor)
├── configs/            # Frozen locks and stratified task sets
├── results/            # Aggregated CSV/JSON tables and closing snapshots
├── analysis/           # Statistical analysis and audit scripts
├── docs/               # Methodological documentation
├── CLAIMS.md           # Traceability table: thesis claim -> manifest -> script
├── EXPERIMENTS.md      # One-line-per-experiment ledger
├── DATA.md             # Data provenance, external archive notes, and privacy policy
├── ENVIRONMENT.md      # Pinned model, CLI, VM image, and Python versions
├── Makefile            # Entry points for checksum verification and tests
└── SHA256SUMS          # Integrity checksums for tracked data and configs
```

## Quickstart (Offline Reproduction)
* **Estimated time:** < 2 minutes  
* **Estimated API cost:** \$0 (all analyses run offline on frozen manifests)

```bash
# 1. Verify integrity of tracked configs, manifests, and results
make verify-checksums

# 2. Run unit tests
make test
```

See [CLAIMS.md](CLAIMS.md) for the exact script and data file behind every number in the thesis, and [EXPERIMENTS.md](EXPERIMENTS.md) for the full experimental ledger.

## License & Citation
Released under the [MIT License](LICENSE). Citation metadata is available in [CITATION.cff](CITATION.cff).
