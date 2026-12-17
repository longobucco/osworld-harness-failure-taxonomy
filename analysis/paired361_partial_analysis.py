"""Analyze a sealed partial collection with the frozen paired estimator."""
import csv
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path

from research.procedural_specialization import benchmark_statistics as frozen

ARMS = {"A0-pkgfix3": "A0", "A0-clean-H1": "H1"}


def analyze(schedule, manifest, quarantines, adjudications=None):
    adjudications = adjudications or {}
    if hashlib.sha256(schedule).hexdigest() != frozen.SCHEDULE_SHA256:
        raise ValueError("Schedule differs from frozen assignment")
    rows = list(csv.DictReader(schedule.decode().splitlines()))
    if len(rows) != 361 or len({row["task"] for row in rows}) != 361:
        raise ValueError("Expected 361 distinct tasks")
    observed = {}
    invalid = Counter()
    for line in manifest.splitlines():
        e = json.loads(line)
        if e.get("event") != "episode_done":
            raise ValueError("Unexpected manifest event")
        i = e["pair_index"]
        if not 1 <= i <= len(rows) or rows[i - 1]["task"] != e["task_id"]:
            raise ValueError("Misindexed task")
        if e.get("is_valid") is not True:
            invalid[i] += 1
            continue
        if i in quarantines and e.get("contamination_should_block") is True:
            continue
        key = (e["task_id"], ARMS[e["arm"]])
        adjudicated = adjudications.get((i, e["arm"])) == e["task_id"]
        if key in observed or not all(e.get(k) is True for k in ("arm_hash_ok", "image_ok")) or any(
            e.get(k) is not False for k in ("harness_dirty", "is_429")
        ) or (e.get("contamination_should_block") is not False and not adjudicated):
            raise ValueError("Invalid or duplicate accepted episode")
        if (e.get("harness_commit"), e.get("image")) != (frozen.BENCHMARK_COMMIT, frozen.IMAGE):
            raise ValueError("Unexpected harness or image")
        if (e.get("run_slot"), e.get("is_relaunch")) not in ((1, False), (2, True)):
            raise ValueError("Unexpected accepted attempt")
        if e["run_slot"] == 2 and not invalid[i]:
            raise ValueError("Retry has no preceding invalid attempt")
        if e["verdict"] not in ("SUCCESS", "FAILURE"):
            raise ValueError("Unexpected official verdict")
        observed[key] = int(e["verdict"] == "SUCCESS")

    coverage = defaultdict(Counter)
    complete = []
    quarantine_report = []
    for i, row in enumerate(rows, 1):
        app = row["app"]
        count = sum((row["task"], arm) in observed for arm in ("A0", "H1"))
        coverage[app]["scheduled"] += 1
        if i in quarantines:
            if count == 2:
                raise ValueError("Quarantine conflicts with complete pair")
            coverage[app]["quarantined"] += 1
            quarantine_report.append(dict(pair=i, app=app, task=row["task"],
                                          valid_episodes=count, invalid_attempts=invalid[i]))
        elif count == 2:
            complete.append(row)
            coverage[app]["complete"] += 1
        else:
            coverage[app]["single_valid" if count else "no_valid"] += 1
    if not complete:
        raise ValueError("No complete pairs")
    return dict(
        scope="Observed complete pairs only. Application splits are descriptive.",
        manifest_sha256=hashlib.sha256(manifest).hexdigest(),
        schedule_sha256=hashlib.sha256(schedule).hexdigest(),
        valid_episodes=len(observed),
        paired=frozen.paired(complete, observed),
        coverage={app: dict(counts, fraction=counts["complete"] / counts["scheduled"])
                  for app, counts in sorted(coverage.items())},
        by_application={app: frozen.paired(group, observed)
                        for app in sorted(coverage)
                        if (group := [r for r in complete if r["app"] == app])},
        by_infeasibility={flag: frozen.paired(group, observed)
                          for flag in ("0", "1")
                          if (group := [r for r in complete if r["infeasible"] == flag])},
        quarantines=quarantine_report,
        invalid_attempts_by_pair=dict(invalid),
    )


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("schedule", type=Path)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("archive", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--closed", required=True, help="Documented reason collection ended")
    args = parser.parse_args()
    data = args.manifest.read_bytes()
    if data != (args.archive / "episodes.jsonl").read_bytes():
        raise ValueError("Local and external manifests differ")
    quarantines = {
        int(json.loads(p.read_text())["pair"])
        for p in args.archive.glob("AM*_quarantine*.json")
    }
    receipts = []
    adjudicated = {}
    for name in ("AM9_contamination_269.json", "AM10_contamination_269_A0.json"):
        receipt_path = args.archive / name
        if receipt_path.read_bytes() != (args.manifest.parent / name).read_bytes():
            raise ValueError("Adjudication receipt mismatch")
        receipt = json.loads(receipt_path.read_text())
        prefix = b"".join(data.splitlines(keepends=True)[:receipt["manifest_line"]])
        if hashlib.sha256(prefix).hexdigest() != receipt["manifest_sha256"]:
            raise ValueError("Adjudicated manifest prefix changed")
        entry = json.loads(prefix.splitlines()[-1])
        if (entry["pair_index"], entry["task_id"], entry["arm"]) != (269, receipt["task"], receipt["arm"]):
            raise ValueError("Adjudication identity mismatch")
        folder = args.archive / entry["system_name"] / entry["task_id"] / "run_1"
        if any(hashlib.sha256((folder/name).read_bytes()).hexdigest() != digest
               for name, digest in receipt["artifact_sha256"].items()):
            raise ValueError("Adjudicated artifacts changed")
        adjudicated[269, entry["arm"]] = entry["task_id"]
        receipts.append(receipt)
    schedule = args.schedule.read_bytes()
    result = analyze(schedule, data, quarantines, adjudicated)
    result["adjudications"] = receipts
    result["closure_reason"] = args.closed
    with args.output.open("x") as stream:
        json.dump(result, stream, indent=2)
        stream.write("\n")
