# Data Provenance and Access (`DATA.md`)

## 1. Benchmark Data
* **Source:** OSWorld / OSWorld-Verified desktop agent benchmark (361-task evaluation suite).
* **Usage:** Task IDs, stratified schedules, and aggregated evaluation outcomes are included in `configs/`, `experiments/`, and `results/`.

## 2. Included vs. External Artifacts
To keep this public repository lightweight (< 10 MB) and free of raw VM screenshots or personal/local metadata:
* **Included in Git:**
  * Frozen experimental protocols, schedules, and `SHA256SUMS` manifests
  * Episode-level JSONL manifests and aggregated CSV/JSON result tables (`results/`, `experiments/`)
  * All harness code, analysis scripts, and unit tests (`src/`, `analysis/`)
* **Stored Externally (not in Git):**
  * Full raw trajectory logs, desktop screenshots, and guest VM disk artifacts (archived offline with SHA-256 verification).
  * Legacy non-thesis benchmark runs (`webvoyager`, `computeruse`).

## 3. Privacy & Sanitization
* All local filesystem paths (`/Users/...`) and external volume references have been normalized to relative paths or placeholders.
* Email addresses present in `results/campaign_tables/` (e.g., `james.smith@gmail.com`, `Test@gmail.com`) are synthetic Thunderbird task fixtures from the OSWorld benchmark, not personal data.
* No API keys, `.env` files, or credentials are present in this repository.
