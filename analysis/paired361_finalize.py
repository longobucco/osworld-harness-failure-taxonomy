"""Watch the existing runner and publish the partial analysis after closure."""
from datetime import datetime
import fcntl
import json
import os
from pathlib import Path
import subprocess
import sys
import time
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
APS = ROOT / ".worktrees/aps-lite"
RUN = ROOT / ".worktrees/paired361-dec12/benchmarks/osworld/results/paired361"
VOLUME = Path("<EXTERNAL_ARCHIVE>")
ARCHIVE = VOLUME / "thesis-live-backup/paired361_dec12"
OUTPUT = ROOT / "docs/paired361_partial_final.json"
NOTEBOOK = ROOT / "docs/paired361_partial_analysis.ipynb"


def closed_reason():
    if datetime.now(ZoneInfo("Europe/Rome")).strftime("%Y-%m-%d %H:%M") >= "2026-12-12 23:00":
        return "Collection deadline reached"
    with (RUN / "benchmark_live.log").open() as stream:
        entries = [json.loads(line) for line in stream if line.startswith('{"event": "quota_probe"')]
    if entries and (entries[-1].get("limit_reached") is True or entries[-1].get("active_used_pct") == 100):
        return "Provider quota exhausted"
    return None


def publish(reason):
    if not OUTPUT.exists():
        subprocess.run(
            [sys.executable, str(ROOT / "docs/paired361_partial_analysis.py"),
             str(RUN / "schedule.csv"), str(RUN / "episodes.jsonl"), str(ARCHIVE),
             str(OUTPUT), "--closed", reason],
            env={**os.environ, "PYTHONPATH": str(APS)}, check=True,
        )
    notebook = json.loads(NOTEBOOK.read_text())
    for cell in notebook["cells"]:
        if cell["cell_type"] == "code":
            cell["source"] = [line.replace("DEMO = True", "DEMO = False") for line in cell["source"]]
        elif cell["source"] and cell["source"][0].startswith("# A0/H1"):
            cell["source"] = [
                "# A0/H1 · Campione appaiato parziale\n", "\n",
                "Esegui tutte le celle per visualizzare il report finale verificato. "
                "Imposta `DEMO = True` per visualizzare l’esempio sintetico.\n",
            ]
    temporary = NOTEBOOK.with_suffix(".ipynb.tmp")
    temporary.write_text(json.dumps(notebook, ensure_ascii=False, indent=1) + "\n")
    temporary.replace(NOTEBOOK)
    print(f"Report and notebook updated: {reason}", flush=True)


def main():
    last_state = None
    while True:
        with (RUN / "queue.lock").open("rb") as lock:
            try:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                state = "Runner active"
            else:
                reason = closed_reason()
                if reason and VOLUME.is_mount():
                    publish(reason)
                    return
                state = ("Runner stopped; awaiting Toshiba" if reason
                         else "Runner stopped before closure; review benchmark_live.err")
        if state != last_state:
            print(state, flush=True)
            last_state = state
        time.sleep(30)


if __name__ == "__main__":
    main()
