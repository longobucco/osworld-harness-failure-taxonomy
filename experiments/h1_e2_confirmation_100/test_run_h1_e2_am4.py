"""E2-AM4: quota register under git-ignored runtime/, PAIR_VOIDED resume, used-slot guard."""

import json
import subprocess

import pytest

from benchmarks.osworld.experiments.h1_e2_confirmation_100 import run_h1_e2 as e2

A0, H1 = "A0-pkgfix3", "A0-clean-H1"


def _manifest(tmp_path, *events):
    p = tmp_path / "m.jsonl"
    p.write_text("".join(json.dumps(e) + "\n" for e in events))
    return p


def _ep(pair, arm, slot, valid=True, relaunch=False):
    return {"event": "episode_done", "pair_index": pair, "arm": arm, "run_slot": slot,
            "is_relaunch": relaunch, "is_valid": valid, "is_429": False}


def test_quota_register_is_git_ignored_and_not_the_tracked_one():
    assert e2.QUOTA_REGISTER.parent.name == "runtime"
    rel = e2.QUOTA_REGISTER.relative_to(e2.REPO_ROOT)
    assert subprocess.run(["git", "-C", str(e2.REPO_ROOT), "check-ignore", "-q", str(rel)]).returncode == 0
    tracked = subprocess.run(["git", "-C", str(e2.REPO_ROOT), "ls-files", "--error-unmatch", str(rel)],
                             capture_output=True).returncode == 0
    assert not tracked


def test_without_void_a_valid_arm_is_reused(tmp_path):
    st = e2.load_manifest_state(_manifest(tmp_path, _ep(1, A0, 1),
                                          {"event": "STOP_INFRA_DEFECT", "pair_index": 1, "arm": A0}))
    assert (1, A0) in st["done_arms"]


def test_voided_pair_reruns_both_arms_above_used_slots(tmp_path):
    st = e2.load_manifest_state(_manifest(tmp_path, _ep(1, A0, 1),
                                          {"event": "STOP_INFRA_DEFECT", "pair_index": 1, "arm": A0},
                                          {"event": "PAIR_VOIDED", "pair_index": 1, "amendment": "E2-AM4"}))
    assert 1 not in st["done_pairs"]
    assert not st["done_arms"] and not st["failed_slot1"]
    assert st["slot_floor"] == {(1, A0): 1}   # A0 restarts at slot 2; H1 never ran -> slot 1


def test_records_after_the_void_count(tmp_path):
    st = e2.load_manifest_state(_manifest(tmp_path, _ep(1, A0, 1),
                                          {"event": "PAIR_VOIDED", "pair_index": 1},
                                          _ep(1, A0, 2), _ep(1, H1, 1, valid=False)))
    assert (1, A0) in st["done_arms"] and st["done_arms"][(1, A0)]["run_slot"] == 2
    assert (1, H1) in st["failed_slot1"]


def test_void_removes_pair_done_and_its_false_done_delta(tmp_path):
    st = e2.load_manifest_state(_manifest(
        tmp_path, _ep(1, A0, 1), _ep(1, H1, 1),
        {"event": "pair_done", "pair_index": 1, "pair_delta_fd": 1, "cum_delta_fd": 1},
        {"event": "PAIR_VOIDED", "pair_index": 1}))
    assert 1 not in st["done_pairs"] and st["cum_delta_fd"] == 0
    assert st["slot_floor"] == {(1, A0): 1, (1, H1): 1}


def test_episode_error_slot_raises_the_floor(tmp_path):
    st = e2.load_manifest_state(_manifest(
        tmp_path, {"event": "episode_error", "pair_index": 1, "arm": H1, "run_slot": 1},
        {"event": "PAIR_VOIDED", "pair_index": 1}))
    assert st["slot_floor"] == {(1, H1): 1}


@pytest.mark.parametrize("fname", ["result.json", "eval.json"])
def test_used_slot_is_refused_without_launching(tmp_path, monkeypatch, fname):
    monkeypatch.setattr(e2, "REPO_ROOT", tmp_path)
    monkeypatch.setattr(e2, "MANIFEST_PATH", tmp_path / "m.jsonl")
    monkeypatch.setattr(e2.subprocess, "run", lambda *a, **k: pytest.fail("episode launched"))
    slot = (tmp_path / "benchmarks/osworld/results/agent_computer_gpt6astra_max_codex01534_pkgfix3c_official"
            / "t1" / "run_1")
    slot.mkdir(parents=True)
    (slot / fname).write_text("{}")
    ok, rec = e2.run_single_episode(1, "t1", A0, 1, False)
    assert ok is False and rec["reason"] == "run_slot_already_used"
    assert json.loads((tmp_path / "m.jsonl").read_text())["event"] == "episode_error"


def _slot_dir(root, slot):
    return (root / "benchmarks/osworld/results/agent_computer_gpt6astra_max_codex01534_pkgfix3c_official"
            / "t1" / f"run_{slot}")


def _launch_recorder(monkeypatch, tmp_path):
    calls = []
    monkeypatch.setattr(e2, "REPO_ROOT", tmp_path)
    monkeypatch.setattr(e2, "MANIFEST_PATH", tmp_path / "m.jsonl")
    monkeypatch.setattr(e2.subprocess, "run",
                        lambda cmd, **k: calls.append(cmd) or subprocess.CompletedProcess(cmd, 1, "", "stub"))
    return calls


def test_lower_slot_with_result_but_no_eval_is_refused(tmp_path, monkeypatch):
    calls = _launch_recorder(monkeypatch, tmp_path)
    _slot_dir(tmp_path, 1).mkdir(parents=True)
    (_slot_dir(tmp_path, 1) / "result.json").write_text("{}")
    ok, rec = e2.run_single_episode(1, "t1", A0, 2, True)
    assert ok is False and rec["reason"] == "lower_run_slot_not_done" and rec["undone_slots"] == [1]
    assert calls == []


def test_missing_lower_slot_is_refused(tmp_path, monkeypatch):
    calls = _launch_recorder(monkeypatch, tmp_path)
    ok, rec = e2.run_single_episode(1, "t1", A0, 3, True)
    assert rec["reason"] == "lower_run_slot_not_done" and rec["undone_slots"] == [1, 2] and calls == []


def test_launch_proceeds_when_lower_slots_are_scored(tmp_path, monkeypatch):
    calls = _launch_recorder(monkeypatch, tmp_path)
    _slot_dir(tmp_path, 1).mkdir(parents=True)
    (_slot_dir(tmp_path, 1) / "eval.json").write_text("{}")
    e2.run_single_episode(1, "t1", A0, 2, True)
    assert len(calls) == 1 and calls[0][-1] == "2"


def test_first_slot_launches(tmp_path, monkeypatch):
    calls = _launch_recorder(monkeypatch, tmp_path)
    e2.run_single_episode(1, "t1", H1, 1, False)
    assert len(calls) == 1


CET = e2.datetime.timezone(e2.datetime.timedelta(hours=1))
UTC = e2.datetime.timezone.utc


@pytest.mark.parametrize("now,expected", [
    (e2.datetime.datetime(2026, 12, 12, 7, 59, 59, tzinfo=CET), "ok"),
    (e2.datetime.datetime(2026, 12, 12, 6, 59, 59, tzinfo=UTC), "ok"),
    (e2.datetime.datetime(2026, 12, 12, 8, 0, 0, tzinfo=CET), "past"),
    (e2.datetime.datetime(2026, 12, 12, 7, 0, 0, tzinfo=UTC), "past"),
    (e2.datetime.datetime(2026, 12, 13, 0, 0, 0, tzinfo=UTC), "past"),
    (e2.datetime.datetime(2026, 12, 12, 7, 0, 0), "error"),      # naive: offset unknown
    (None, "error"),
    ("2026-12-12T07:00:00+01:00", "error"),
])
def test_launch_deadline_state(now, expected):
    assert e2.launch_deadline_state(now) == expected


def test_deadline_is_0800_cet_explicit_offset():
    assert e2.LAST_LAUNCH_DEADLINE.isoformat() == "2026-12-12T08:00:00+01:00"


def _run_with_clock(tmp_path, monkeypatch, clock):
    monkeypatch.setattr(e2, "MANIFEST_PATH", tmp_path / "m.jsonl")
    monkeypatch.setattr(e2, "_clock", clock)
    monkeypatch.setattr(e2, "probe_gpt1_quota", lambda *a: pytest.fail("quota probed"))
    monkeypatch.setattr(e2, "run_single_episode", lambda *a: pytest.fail("episode launched"))
    rc = e2.run_e1(1, 100)
    return rc, [json.loads(l) for l in (tmp_path / "m.jsonl").read_text().splitlines()][-1]


def test_run_stops_before_any_pair_after_deadline(tmp_path, monkeypatch):
    rc, last = _run_with_clock(tmp_path, monkeypatch,
                               lambda: e2.datetime.datetime(2026, 12, 12, 7, 0, 1, tzinfo=UTC))
    assert rc == 5 and last["event"] == "STOP_LAUNCH_DEADLINE" and last["pair_index"] == 1


@pytest.mark.parametrize("clock", [lambda: None, lambda: e2.datetime.datetime(2026, 12, 4),
                                   lambda: (_ for _ in ()).throw(OSError("clock"))])
def test_run_stops_as_infra_defect_on_unreadable_time(tmp_path, monkeypatch, clock):
    rc, last = _run_with_clock(tmp_path, monkeypatch, clock)
    assert rc == 4 and last["event"] == "STOP_INFRA_DEFECT" and last["reason"] == "launch_deadline_unreadable"


def test_run_passes_the_deadline_check_before_deadline(tmp_path, monkeypatch):
    class Probed(Exception):
        pass

    def probe(ctx):
        raise Probed(ctx)

    monkeypatch.setattr(e2, "MANIFEST_PATH", tmp_path / "m.jsonl")
    monkeypatch.setattr(e2, "_clock", lambda: e2.datetime.datetime(2026, 12, 12, 6, 59, 59, tzinfo=UTC))
    monkeypatch.setattr(e2, "probe_gpt1_quota", probe)
    with pytest.raises(Probed, match="pre_pair1"):
        e2.run_e1(1, 100)
