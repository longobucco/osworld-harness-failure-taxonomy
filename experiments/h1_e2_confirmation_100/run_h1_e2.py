#!/usr/bin/env python3
"""Serial pair launcher for A0-clean-H1 E1 Confirmation (55 E1 tasks x 1 rep = 110 base runs).

Inherits Protocol Amendments 1 & 2 identically to Block A:
- gpt1 weekly subscription quota ONLY; STOP if active_used_pct + reserve_pct > 77.0%.
- Automatic weekly reset logging in h1_e2_quota_register.jsonl.
- Amendment 1: non-blocking prose-in-type contamination rule.
- Amendment 2: 2 consecutive 429s or >=3 in 10 episodes stop; 60/120/300s cooldown.
- Frozen E1 protocol: gpt1-only, MAX_RELAUNCHES = 12 (max 2 attempts per arm/pair, same infra invalidity and 429 stop rules).
- Blinded stdout & blinded Pair-28 checkpoint; post-run Daytona sandbox deletion verification.
"""

from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import os
import pathlib
import re
import subprocess
import sys
import time
import urllib.request
from collections import deque

REPO_ROOT = pathlib.Path(__file__).resolve().parents[4]
sys.path.insert(0, str(REPO_ROOT))

from benchmarks.osworld.arms import A0_CLEAN_H1_CARD
from benchmarks.osworld.experiments.h1_noharm_48.run_h1_noharm import adjudicate_contamination_amended
from benchmarks.osworld.experiments.pilot_3arms.focused_validity import classify_episode_validity

EXP_DIR = REPO_ROOT / "benchmarks/osworld/experiments/h1_e2_confirmation_100"
SCHEDULE_PATH = EXP_DIR / "h1_e2_schedule_100.json"
MANIFEST_PATH = EXP_DIR / "h1_e2_manifest.jsonl"
# E2-AM4: the register lives under the git-ignored runtime/ dir. The tracked
# h1_e2_quota_register.jsonl is historical and no longer written (writing it made harness_dirty true).
QUOTA_REGISTER = EXP_DIR / "runtime" / "h1_e2_quota_register.jsonl"
CODEX_HOME = pathlib.Path.home() / ".codex-gpt/chain1/.codex"
AUTH_JSON = CODEX_HOME / "auth.json"

EXPECTED_IMAGE = (
    "ghcr.io/longobucco/osworld-ab@sha256:"
    "5d319f5fe0f6c8cfa9b5563a061fd373bac8280f35f11ccbbf39ac043b32533e"
)
EXPECTED_H1_SHA256 = hashlib.sha256(A0_CLEAN_H1_CARD.encode("utf-8")).hexdigest()
ARMS_PY_SHA256 = hashlib.sha256((REPO_ROOT / "benchmarks/osworld/arms.py").read_bytes()).hexdigest()

MAX_USED_PLUS_RESERVE_PCT = 77.0
BLOCK_6_PAIRS_RESERVE_PCT = 3.0
PAIR_RESERVE_PCT = 0.5
MAX_RELAUNCHES = 12
COOLDOWN_429_STEPS_S = (60, 120, 300)
TREE_SUFFIX = "pkgfix3c"
# E2-AM4: no pair starts at or after this instant (CET = UTC+1, explicit offset).
LAST_LAUNCH_DEADLINE = datetime.datetime(2026, 12, 12, 8, 0, tzinfo=datetime.timezone(datetime.timedelta(hours=1)))

def _load_infeasible_map() -> dict[str, int]:
    import csv
    p = REPO_ROOT / "benchmarks/osworld/experiments/consolidation_20261126/exposure_registry_361.csv"
    out: dict[str, int] = {}
    with p.open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            out[r["task_id"]] = int(r["infeasible_flag"])
    return out

INFEASIBLE_MAP = _load_infeasible_map()
_LAST_RESET_AT: int | None = None
_RETRY_AFTER_RE = re.compile(r"retry-after\s*[:=]\s*([^\s,;]+)", re.IGNORECASE)


def utc_now() -> str:
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def _clock() -> datetime.datetime:
    return datetime.datetime.now(datetime.timezone.utc)


def launch_deadline_state(now: object) -> str:
    """'ok' before LAST_LAUNCH_DEADLINE, 'past' at or after it, 'error' when the time is unusable
    (not an aware datetime, or the comparison fails) -- fail-closed, the caller stops."""
    try:
        if not isinstance(now, datetime.datetime) or now.utcoffset() is None:
            return "error"
        return "past" if now >= LAST_LAUNCH_DEADLINE else "ok"
    except Exception:
        return "error"


def append_jsonl(path: pathlib.Path, obj: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(obj, ensure_ascii=False) + "\n")
    print(json.dumps(obj, ensure_ascii=False), flush=True)


def probe_gpt1_quota(context: str) -> dict:
    global _LAST_RESET_AT
    tok = json.loads(AUTH_JSON.read_text(encoding="utf-8"))["tokens"]["access_token"]
    req = urllib.request.Request(
        "https://chatgpt.com/backend-api/wham/usage",
        headers={"Authorization": f"Bearer {tok}", "User-Agent": "codex-cli/0.153.4"},
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        d = json.loads(resp.read().decode("utf-8"))
    rl = d.get("rate_limit", {})
    pw = rl.get("primary_window") or {}
    sw = rl.get("secondary_window") or {}
    pw_used = pw.get("used_percent")
    sw_used = sw.get("used_percent")
    active_used = sw_used if sw_used is not None else pw_used
    reset_at = sw.get("reset_at") if sw_used is not None else pw.get("reset_at")
    reset_iso = datetime.datetime.fromtimestamp(reset_at, tz=datetime.timezone.utc).isoformat() if reset_at else None
    if _LAST_RESET_AT is not None and reset_at is not None and abs(reset_at - _LAST_RESET_AT) > 60:
        append_jsonl(
            QUOTA_REGISTER,
            {
                "event": "quota_window_reset",
                "utc": utc_now(),
                "prev_reset_at": _LAST_RESET_AT,
                "new_reset_at": reset_at,
                "new_reset_at_utc": reset_iso,
                "new_active_used_pct": active_used,
            },
        )
    if reset_at is not None:
        _LAST_RESET_AT = reset_at

    rec = {
        "event": "quota_probe",
        "context": context,
        "utc": utc_now(),
        "account": "gpt1",
        "plan": d.get("plan_type"),
        "allowed": rl.get("allowed"),
        "limit_reached": rl.get("limit_reached"),
        "primary_used_pct": pw_used,
        "secondary_week_used_pct": sw_used,
        "active_used_pct": active_used,
        "residual_pct": (100.0 - float(active_used)) if active_used is not None else None,
        "reset_at": reset_at,
        "reset_at_utc": reset_iso,
    }
    append_jsonl(QUOTA_REGISTER, rec)
    return rec


def quota_allows(q: dict, reserve_pct: float) -> tuple[bool, str]:
    if not q.get("allowed") or q.get("limit_reached"):
        return False, "allowed=False or limit_reached=True"
    au = q.get("active_used_pct")
    if au is None:
        return False, "active_used_pct is None (never treated as unlimited)"
    if float(au) + reserve_pct > MAX_USED_PLUS_RESERVE_PCT:
        return False, f"active_used_pct ({au}%) + reserve ({reserve_pct}%) > {MAX_USED_PLUS_RESERVE_PCT}% cap"
    return True, "ok"


def extract_sandbox_id(controller_url: str | None) -> str | None:
    if not controller_url or "5000-" not in controller_url:
        return None
    return controller_url.split("5000-", 1)[1].split(".", 1)[0]


def verify_sandbox_deleted(sandbox_id: str | None) -> str:
    if not sandbox_id:
        return "NO_SANDBOX_ID"
    try:
        import warnings
        warnings.filterwarnings("ignore")
        from daytona_sdk import Daytona
        d = Daytona()
        sbs = d.list()
        for s in getattr(sbs, "items", sbs):
            if getattr(s, "id", None) == sandbox_id:
                try:
                    d.delete(s)
                    return "FORCE_DELETED"
                except Exception as exc:
                    return f"DELETE_FAILED:{exc}"
        return "ABSENT_DELETED"
    except Exception as exc:
        return f"CHECK_ERROR:{exc}"


def run_single_episode(pair_index: int, task_id: str, arm_label: str, run_slot: int, is_relaunch: bool) -> tuple[bool, dict]:
    is_h1 = arm_label == "A0-clean-H1"
    arm_env = "a0_clean_h1" if is_h1 else ""
    sys_name = (
        f"agent_computer_gpt6astra_max_codex01534_{TREE_SUFFIX}_a0cleanh1_official"
        if is_h1
        else f"agent_computer_gpt6astra_max_codex01534_{TREE_SUFFIX}_official"
    )
    env = os.environ.copy()
    env["CODEX_HOME"] = str(CODEX_HOME)
    env["OSW_ASTRA_SYSTEM_SUFFIX"] = TREE_SUFFIX
    env["OSW_ASTRA_ARM"] = arm_env

    run_dir = REPO_ROOT / "benchmarks/osworld/results" / sys_name / task_id / f"run_{run_slot}"
    res_path = run_dir / "result.json"
    eval_path = run_dir / "eval.json"

    # E2-AM4, fail-closed: run.py skips a slot that already has eval.json, so launching onto a used
    # slot would re-read an old episode (e.g. a voided one) as if it were new.
    if res_path.exists() or eval_path.exists():
        rec = {"event": "episode_error", "utc": utc_now(), "pair_index": pair_index, "run_slot": run_slot, "task_id": task_id, "arm": arm_label, "reason": "run_slot_already_used", "run_dir": str(run_dir.relative_to(REPO_ROOT))}
        append_jsonl(MANIFEST_PATH, rec)
        return False, rec
    # `--runs k` also runs every lower slot without eval.json (e.g. an attempt that left only
    # result.json), an episode the manifest would never record.
    undone = [j for j in range(1, run_slot) if not (run_dir.parent / f"run_{j}" / "eval.json").exists()]
    if undone:
        rec = {"event": "episode_error", "utc": utc_now(), "pair_index": pair_index, "run_slot": run_slot, "task_id": task_id, "arm": arm_label, "reason": "lower_run_slot_not_done", "undone_slots": undone, "run_dir": str(run_dir.relative_to(REPO_ROOT))}
        append_jsonl(MANIFEST_PATH, rec)
        return False, rec

    cmd = [str(REPO_ROOT / ".venv/bin/python"), "-m", "benchmarks.osworld.run", "--system", sys_name, "--ids", task_id, "--runs", str(run_slot)]
    t0 = time.monotonic()
    proc = subprocess.run(cmd, cwd=str(REPO_ROOT), env=env, capture_output=True, text=True)
    wall_s = round(time.monotonic() - t0, 1)

    if proc.returncode != 0 or not res_path.exists():
        rec = {"event": "episode_error", "utc": utc_now(), "pair_index": pair_index, "run_slot": run_slot, "task_id": task_id, "arm": arm_label, "rc": proc.returncode, "wall_s": wall_s, "stderr_tail": proc.stderr[-400:]}
        append_jsonl(MANIFEST_PATH, rec)
        return False, rec

    r = json.loads(res_path.read_text(encoding="utf-8"))
    e = json.loads(eval_path.read_text(encoding="utf-8")) if eval_path.exists() else {}
    prov = r.get("provenance") or {}
    ev_cls = (r.get("infra_validity") or {}).get("evidence_class")
    verdict = e.get("verdict")
    is_valid, val_reason = classify_episode_validity(ev_cls, verdict, e.get("reason"), r.get("agent_returncode"))
    contam_adj = adjudicate_contamination_amended(bool(r.get("contaminated")), r.get("contamination_evidence"))

    arm_hash_actual = prov.get("arm_addendum_sha256")
    arm_hash_ok = (arm_hash_actual == EXPECTED_H1_SHA256) if is_h1 else (not arm_hash_actual)
    image_ok = prov.get("image") == EXPECTED_IMAGE
    sb_id = extract_sandbox_id(prov.get("controller_url"))
    sb_cleanup = verify_sandbox_deleted(sb_id)
    api_err = r.get("agent_api_error_status")
    is_429 = (str(api_err) == "429") or ("429" in str(val_reason))
    retry_after = None
    stderr_p = run_dir / "codex_stderr.txt"
    if is_429 and stderr_p.exists():
        m_ra = _RETRY_AFTER_RE.search(stderr_p.read_text(encoding="utf-8", errors="ignore"))
        if m_ra:
            retry_after = m_ra.group(1)
    is_tsv = (val_reason == "tool_surface_violation_official_failure") or (int(r.get("agent_non_computer_tool_calls") or 0) > 0)

    rec = {
        "event": "episode_done",
        "utc": utc_now(),
        "pair_index": pair_index,
        "run_slot": run_slot,
        "is_relaunch": is_relaunch,
        "task_id": task_id,
        "arm": arm_label,
        "system_name": sys_name,
        "run_dir": str(run_dir.relative_to(REPO_ROOT)),
        "sandbox_id": sb_id,
        "sandbox_cleanup": sb_cleanup,
        "wall_s": wall_s,
        "steps_used": r.get("agent_steps_used"),
        "answer": r.get("answer"),
        "verdict": verdict,
        "reward": e.get("reward"),
        "evidence_class": ev_cls,
        "is_valid": is_valid,
        "validity_reason": val_reason,
        "is_tool_surface_violation": is_tsv,
        "api_error_status": api_err,
        "is_429": is_429,
        "retry_after_header": retry_after,
        "contaminated": r.get("contaminated"),
        "contamination_should_block": contam_adj["should_block"],
        "contamination_adjudication": contam_adj["adjudication"],
        "contamination_amendment_applied": contam_adj["amendment_applied"],
        "arms_py_sha256": ARMS_PY_SHA256,
        "arm_addendum_sha256": arm_hash_actual,
        "arm_hash_ok": arm_hash_ok,
        "image": prov.get("image"),
        "image_ok": image_ok,
        "harness_commit": prov.get("harness_commit"),
        "harness_dirty": prov.get("harness_dirty"),
        "api_cost_usd_ref": r.get("agent_estimated_api_cost_usd"),
    }
    with MANIFEST_PATH.open("a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")

    blinded = {
        "event": "episode_done_blinded",
        "utc": rec["utc"],
        "pair_index": pair_index,
        "run_slot": run_slot,
        "is_relaunch": is_relaunch,
        "task_id": task_id[:8],
        "arm": arm_label,
        "wall_s": wall_s,
        "is_valid": is_valid,
        "is_429": is_429,
        "arm_hash_ok": arm_hash_ok,
        "image_ok": image_ok,
        "harness_dirty": rec["harness_dirty"],
        "sandbox_cleanup": sb_cleanup,
    }
    print(json.dumps(blinded, ensure_ascii=False), flush=True)
    infra_ok = arm_hash_ok and image_ok and (not contam_adj["should_block"]) and (rec["harness_dirty"] is not True)
    return infra_ok, rec


def load_manifest_state(path: pathlib.Path) -> dict:
    """Resume state from the append-only manifest.

    E2-AM4: a PAIR_VOIDED event discards every earlier record of that pair, so the pair is re-run
    in its schedule position with both arms. Each arm's slots then start above the highest slot
    its voided episodes used (slot_floor), so no voided run dir is reused or overwritten.
    Relaunch and 429 counters keep counting voided episodes (conservative)."""
    st = {
        "done_pairs": set(),
        "done_arms": {},
        "failed_slot1": set(),
        "slot_floor": {},
        "relaunches": 0,
        "total_429": 0,
        "recent_429_win": deque(maxlen=10),
        "cum_delta_fd": 0,
    }
    if not path.exists():
        return st
    pair_delta: dict[int, int] = {}
    max_slot: dict[tuple[int, str], int] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        o = json.loads(line)
        ev = o.get("event")
        if ev == "pair_done":
            st["done_pairs"].add(int(o["pair_index"]))
            pair_delta[int(o["pair_index"])] = int(o.get("pair_delta_fd", 0))
            st["cum_delta_fd"] = int(o.get("cum_delta_fd", st["cum_delta_fd"]))
        elif ev in ("episode_done", "episode_error"):
            key = (int(o["pair_index"]), o["arm"])
            if o.get("run_slot") is not None:
                max_slot[key] = max(max_slot.get(key, 0), int(o["run_slot"]))
            if ev == "episode_error":
                continue
            if o.get("is_valid"):
                st["done_arms"][key] = o
            elif not o.get("is_relaunch"):
                st["failed_slot1"].add(key)
            if o.get("is_relaunch"):
                st["relaunches"] += 1
            if o.get("is_429"):
                st["total_429"] += 1
                st["recent_429_win"].append(1)
            else:
                st["recent_429_win"].append(0)
        elif ev == "PAIR_VOIDED":
            p = int(o["pair_index"])
            st["done_pairs"].discard(p)
            st["cum_delta_fd"] -= pair_delta.pop(p, 0)
            for key in [k for k in st["done_arms"] if k[0] == p]:
                del st["done_arms"][key]
            st["failed_slot1"] = {k for k in st["failed_slot1"] if k[0] != p}
            for key in [k for k in max_slot if k[0] == p]:
                st["slot_floor"][key] = max_slot[key]
    return st


def run_e1(start_pair: int, end_pair: int) -> int:
    sched = json.loads(SCHEDULE_PATH.read_text(encoding="utf-8"))
    pairs = sched["pairs"] if isinstance(sched, dict) else sched
    assert len(pairs) == 100

    st = load_manifest_state(MANIFEST_PATH)
    done_pairs: set[int] = st["done_pairs"]
    done_arms: dict[tuple[int, str], dict] = st["done_arms"]
    failed_slot1: set[tuple[int, str]] = st["failed_slot1"]
    slot_floor: dict[tuple[int, str], int] = st["slot_floor"]
    relaunches = st["relaunches"]
    total_429 = st["total_429"]
    consec_429 = 0
    recent_429_win: deque[int] = st["recent_429_win"]
    cum_delta_fd = st["cum_delta_fd"]

    append_jsonl(
        MANIFEST_PATH,
        {
            "event": "e2_segment_start",
            "utc": utc_now(),
            "start_pair": start_pair,
            "end_pair": end_pair,
            "already_done_pairs": len(done_pairs),
            "arms_py_sha256": ARMS_PY_SHA256,
            "expected_h1_sha256": EXPECTED_H1_SHA256,
            "expected_image": EXPECTED_IMAGE,
            "suffix": TREE_SUFFIX,
        },
    )

    last_block_probed: int | None = None

    for pair in pairs:
        pidx = int(pair["pair_index"])
        if pidx < start_pair or pidx > end_pair or pidx in done_pairs:
            continue

        try:
            now = _clock()
        except Exception:
            now = None
        dl = launch_deadline_state(now)
        if dl == "error":
            append_jsonl(MANIFEST_PATH, {"event": "STOP_INFRA_DEFECT", "utc": utc_now(), "pair_index": pidx, "reason": "launch_deadline_unreadable", "clock": repr(now)})
            return 4
        if dl == "past":
            append_jsonl(MANIFEST_PATH, {"event": "STOP_LAUNCH_DEADLINE", "utc": utc_now(), "pair_index": pidx, "deadline": LAST_LAUNCH_DEADLINE.isoformat()})
            return 5

        blk = int(pair.get("block_id", pair.get("block_index")))
        if last_block_probed != blk:
            q = probe_gpt1_quota(f"e1_blk{blk}_pre_pair{pidx}")
            last_block_probed = blk
            ok_q, reason = quota_allows(q, BLOCK_6_PAIRS_RESERVE_PCT)
            if not ok_q:
                append_jsonl(MANIFEST_PATH, {"event": "STOP_QUOTA_GATE", "utc": utc_now(), "pair_index": pidx, "block_id": blk, "reason": reason})
                return 2
        else:
            q = probe_gpt1_quota(f"e1_pair{pidx}_pre")
            ok_q, reason = quota_allows(q, PAIR_RESERVE_PCT)
            if not ok_q:
                append_jsonl(MANIFEST_PATH, {"event": "STOP_QUOTA_GATE", "utc": utc_now(), "pair_index": pidx, "block_id": blk, "reason": reason})
                return 2

        pair_recs: dict[str, dict] = {}
        pair_valid = True

        for arm_label in pair.get("arm_order", pair.get("arms")):
            if (pidx, arm_label) in done_arms:
                pair_recs[arm_label] = done_arms[(pidx, arm_label)]
                continue
            arm_ok = False
            att_list = (2,) if (pidx, arm_label) in failed_slot1 else (1, 2)
            for att in att_list:
                is_rel = att == 2
                if is_rel and relaunches >= MAX_RELAUNCHES:
                    break
                if is_rel:
                    relaunches += 1
                infra_ok, rec = run_single_episode(pidx, pair["task_id"], arm_label, slot_floor.get((pidx, arm_label), 0) + att, is_rel)
                pair_recs[arm_label] = rec

                if rec.get("is_429"):
                    total_429 += 1
                    consec_429 += 1
                    recent_429_win.append(1)
                    win_429 = sum(recent_429_win)
                    if consec_429 >= 2 or win_429 >= 3:
                        append_jsonl(MANIFEST_PATH, {"event": "STOP_429_BURST", "utc": utc_now(), "pair_index": pidx, "total_429": total_429, "consec_429": consec_429, "win10_429": win_429, "retry_after": rec.get("retry_after_header")})
                        return 9
                    cd_s = COOLDOWN_429_STEPS_S[min(total_429 - 1, len(COOLDOWN_429_STEPS_S) - 1)]
                    append_jsonl(MANIFEST_PATH, {"event": "cooldown_429", "utc": utc_now(), "pair_index": pidx, "cooldown_s": cd_s, "retry_after": rec.get("retry_after_header")})
                    time.sleep(cd_s)
                else:
                    consec_429 = 0
                    recent_429_win.append(0)

                if not infra_ok:
                    append_jsonl(MANIFEST_PATH, {"event": "STOP_INFRA_DEFECT", "utc": utc_now(), "pair_index": pidx, "arm": arm_label})
                    return 4

                if rec.get("is_valid"):
                    arm_ok = True
                    break
            if not arm_ok:
                # Per Amendment 2 Rule 2: incomplete pair excluded in full and reported, continue cleanly
                pair_valid = False
                break

        pair_delta_fd = 0
        if int(pair.get("infeasible_flag", INFEASIBLE_MAP.get(pair["task_id"], 0))) == 1 and pair_valid:
            r_a0 = pair_recs.get("A0-pkgfix3", {})
            r_h1 = pair_recs.get("A0-clean-H1", {})
            fd_a0 = 1 if (r_a0.get("verdict") == "FAILURE" and str(r_a0.get("answer", "")).upper() == "DONE") else 0
            fd_h1 = 1 if (r_h1.get("verdict") == "FAILURE" and str(r_h1.get("answer", "")).upper() == "DONE") else 0
            pair_delta_fd = fd_h1 - fd_a0
            cum_delta_fd += pair_delta_fd

        done_pairs.add(pidx)
        append_jsonl(
            MANIFEST_PATH,
            {
                "event": "pair_done",
                "utc": utc_now(),
                "pair_index": pidx,
                "block_id": blk,
                "task_id": pair["task_id"],
                "pair_valid": pair_valid,
                "infeasible_flag": int(pair.get("infeasible_flag", INFEASIBLE_MAP.get(pair["task_id"], 0))),
                "pair_delta_fd": pair_delta_fd,
                "cum_delta_fd": cum_delta_fd,
                "relaunches_used": relaunches,
                "total_429": total_429,
            },
        )

        if cum_delta_fd >= 2:
            append_jsonl(MANIFEST_PATH, {"event": "STOP_FALSE_DONE_RULE", "utc": utc_now(), "pair_index": pidx, "cum_delta_fd": cum_delta_fd})
            return 8
        if pair_delta_fd > 0 and cum_delta_fd == 1:
            append_jsonl(MANIFEST_PATH, {"event": "PAUSE_FALSE_DONE_AUDIT", "utc": utc_now(), "pair_index": pidx, "cum_delta_fd": cum_delta_fd})
            return 8

        if pidx == 28:
            q_cp = probe_gpt1_quota("e1_checkpoint_pair28")
            append_jsonl(
                MANIFEST_PATH,
                {
                    "event": "CHECKPOINT_PAIR_28_BLINDED",
                    "utc": utc_now(),
                    "pairs_completed": len(done_pairs),
                    "relaunches_used": relaunches,
                    "total_429": total_429,
                    "cum_delta_fd": cum_delta_fd,
                    "quota_used_pct": q_cp.get("active_used_pct"),
                    "quota_residual_pct": q_cp.get("residual_pct"),
                },
            )

    q_end = probe_gpt1_quota(f"e1_segment_end_{start_pair}_{end_pair}")
    append_jsonl(
        MANIFEST_PATH,
        {
            "event": "e2_segment_complete",
            "utc": utc_now(),
            "start_pair": start_pair,
            "end_pair": end_pair,
            "pairs_completed": len(done_pairs),
            "relaunches_used": relaunches,
            "total_429": total_429,
            "cum_delta_fd": cum_delta_fd,
            "end_quota_used_pct": q_end.get("active_used_pct"),
        },
    )
    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--start-pair", type=int, default=1)
    ap.add_argument("--end-pair", type=int, default=100)
    args = ap.parse_args()
    return run_e1(args.start_pair, args.end_pair)


if __name__ == "__main__":
    sys.exit(main())
