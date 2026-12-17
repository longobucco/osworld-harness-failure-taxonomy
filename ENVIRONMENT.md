# Environment & Pinned Versions (`ENVIRONMENT.md`)

All confirmatory experiments in this thesis were executed with pinned runtime, model, and container configurations:

| Component | Pinned Value |
| :--- | :--- |
| **Primary Model** | `gpt-6-astra` (`reasoning_effort: max`, `model_pinned: true`) |
| **Agent Runtime** | Codex CLI `0.153.4` (`action_space: computer_20251124`) |
| **Execution Backend** | Daytona sandboxed desktop VMs (1920×1080, `max_steps: 100`, `task_timeout: 14400`) |
| **Guest Images** | Official baseline (`sha256:d44d8858…`) and fixed evaluation images (`pkgfix3`, `pkgfix3c`, `pkgfix3d`) |
| **Python** | Python 3.11+ |
| **Key Python Packages** | `pytest`, `numpy`, `scipy`, `pandas`, `matplotlib` |

## Reproducing Offline Analyses
Offline statistical analyses and verification checks require only Python 3.11+ and standard scientific libraries (`numpy`, `scipy`, `pandas`, `pytest`) — **no API keys or live VMs are needed**.
