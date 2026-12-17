"""Generate a self-contained matched-task report after the collection deadline."""
import base64
import csv
import fcntl
import hashlib
import io
import json
import sys
import time
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".worktrees/aps-lite"))
from paired361_partial_analysis import analyze, frozen, ARMS

RUN = ROOT / ".worktrees/paired361-dec12/benchmarks/osworld/results/paired361"
ARCHIVE = Path("<EXTERNAL_ARCHIVE>")
HISTORY = ROOT / "docs/campaign_analysis/dossier_neon_20261124/dati/slot.csv"
STOP = datetime(2026, 12, 12, 23, tzinfo=ZoneInfo("Europe/Rome")).timestamp()
DEST = ROOT / "docs/paired361_scientific_extended.html"


def verified(name):
    data = (RUN / name).read_bytes()
    if data != (ARCHIVE / name).read_bytes():
        raise ValueError(f"Archivio discordante: {name}")
    return data


def inputs():
    # La raccolta programmata è conclusa e il coordinatore ha rilasciato il lock.
    from paired361_resources import resources
    schedule = (RUN / "schedule.csv").read_bytes()
    raw = verified("episodes.jsonl")
    lines = raw.splitlines(keepends=True)
    adjudications = {}
    for name in ["AM9_contamination_269.json", "AM10_contamination_269_A0.json"]:
        receipt = json.loads(verified(name))
        prefix = b"".join(lines[:receipt["manifest_line"]])
        if hashlib.sha256(prefix).hexdigest() != receipt["manifest_sha256"]:
            raise ValueError("Prefisso della revisione 269 alterato")
        e = json.loads(prefix.splitlines()[-1])
        if (e["pair_index"], e["task_id"], e["arm"]) != (269, receipt["task"], receipt["arm"]):
            raise ValueError("Identità della revisione discordante")
        folder = ARCHIVE / e["system_name"] / e["task_id"] / "run_1"
        for file, digest in receipt["artifact_sha256"].items():
            if hashlib.sha256((folder/file).read_bytes()).hexdigest() != digest:
                raise ValueError("Artefatto della revisione alterato")
        adjudications[269, e["arm"]] = e["task_id"]
    q = set()
    for p in RUN.glob("AM*_quarantine*.json"):
        receipt = json.loads(verified(p.name))
        if "pair" in receipt: q.add(int(receipt["pair"]))
        elif p.name == "AM15_quarantine_281_287_288.json": q.update((281,287,288))
        elif p.name == "AM16_quarantine_290.json": q.add(290)
        elif p.name == "AM17_quarantine_350.json": q.add(350)
        else: raise ValueError(f"Ricevuta non riconosciuta: {p.name}")
    if not {43, 83, 154, 157, 225, 240} <= q:
        raise ValueError("Ricevute di quarantena incomplete")
    seen = set(lines)
    for path in sorted(RUN.glob("parallel_*.jsonl")):
        data = verified(path.name)
        if data not in seen:
            raw += data
            seen.add(data)
    result = analyze(schedule, raw, q, adjudications)
    hist = pd.read_csv(HISTORY, dtype=str)
    hist = hist[hist.verdetto_ufficiale.isin(["SUCCESS", "FAILURE"])].copy()
    if len(hist) != 1788 or hist.slot_id.duplicated().any() or (hist.verdetto_ufficiale == "FAILURE").sum() != 521:
        raise ValueError("Censimento storico discordante")
    hist["storica"] = (hist.verdetto_ufficiale == "SUCCESS").astype(int)
    baseline = hist.groupby("task_id").storica.agg(["mean","size"]).rename(columns={"mean":"Storica","size":"repliche"})
    rows = list(csv.DictReader(schedule.decode().splitlines()))
    values, folders = {}, {}
    for line in raw.splitlines():
        e = json.loads(line)
        if e.get("is_valid") and e["pair_index"] not in q:
            key = e["task_id"], ARMS[e["arm"]]
            folders[key] = ARCHIVE/e["system_name"]/e["task_id"]/f'run_{e["run_slot"]}'
            values[key] = int(e["verdict"] == "SUCCESS")
    paired = pd.DataFrame([dict(task=r["task"], app=r["app"], ordine=r["first_arm"], impossibile=r["infeasible"], A0=values[r["task"],"A0"],
                                H1=values[r["task"],"H1"], fase="Parallela" if i >= 276 else "Sequenziale")
                           for i,r in enumerate(rows,1) if all((r["task"],a) in values for a in ARMS.values())])
    if len(paired) != result["paired"]["tasks"]:
        raise ValueError("Denominatori discordanti")
    common = paired.join(baseline, on="task").dropna(subset=["Storica"])
    result["extra"] = resources(common,hist,HISTORY,folders)
    return common, result


def render(frame, result, demo=False):
    if frame.empty:
        raise ValueError("Nessun task comune")
    x = frame[["Storica","A0","H1"]].to_numpy()
    n = len(x)
    rng = np.random.default_rng(20261212)
    indices = rng.integers(n, size=(10000,n))
    obs = {(r.task,a):int(getattr(r,a)) for r in frame.itertuples() for a in ("A0","H1")}
    p = frozen.paired(frame.to_dict("records"), obs)
    contrasts = []
    for i,j,label in [(0,1,"A0 − storica"),(1,2,"H1 − A0"),(0,2,"H1 − storica")]:
        delta = x[:,j]-x[:,i]
        ci = p["conservative_95ci"] if i == 1 else np.quantile(delta[indices].mean(axis=1), [.025,.975])
        contrasts.append([label,100*delta.mean(),100*ci[0],100*ci[1]])
    table = pd.DataFrame(contrasts,columns=["Confronto","Δ pp","IC 95% inf.","IC 95% sup."])
    def summary(key):
        g = frame.groupby(key)
        out = g.size().to_frame("Coppie")
        out[["Storica %","A0 %","H1 %"]] = g[["Storica","A0","H1"]].mean()*100
        out["Δ H1−A0 pp"] = out["H1 %"]-out["A0 %"]
        for title,sign in [("Recuperi",1),("Regressioni",-1)]:
            out[title] = (frame.H1-frame.A0).eq(sign).groupby(frame[key]).sum()
        return out
    def html(df):
        return df.to_html(float_format=lambda z:f"{z:.2f}",border=0)
    fig,axes = plt.subplots(1,2,figsize=(10,3.3),layout="constrained")
    a,b = axes
    bars=a.bar(["Storica","A0","H1"],100*x.mean(axis=0),color=["#8496a7","#116477","#20836a"])
    a.set(ylim=(0,110),ylabel="Successo medio (%)")
    a.bar_label(bars,fmt="%.1f")
    for k,(label,delta,low,high) in enumerate(contrasts):
        b.plot([low,high],[k,k],color="#116477",lw=3)
        b.scatter(delta,k,color="#142f45",zorder=3)
    b.axvline(0,color="grey",ls="--")
    b.set(yticks=range(3),yticklabels=table.Confronto,xlabel="Differenza in punti percentuali · IC 95%",ylim=(2.6,-.6))
    buf=io.BytesIO()
    fig.savefig(buf,format="png",dpi=150)
    plt.close(fig)
    image=base64.b64encode(buf.getvalue()).decode()
    coverage=pd.DataFrame.from_dict(result["coverage"],orient="index").reindex(
        columns=["scheduled","complete","quarantined","single_valid","no_valid"]).fillna(0).astype(int)
    coverage.columns=["Previsti","Completi","Quarantene","Singoli","Senza episodi validi"]
    coverage["Comuni"]=frame.groupby("app").size().reindex(coverage.index,fill_value=0)
    coverage["Copertura %"]=100*coverage.Completi/coverage.Previsti
    full = result["paired"]
    missing = 361-full["tasks"]
    net = full.get("rescues",0)-full.get("regressions",0)
    title="ESERCITAZIONE · DATI SINTETICI" if demo else "OSWorld · Confronto sui task comuni"
    return f"""<!doctype html><meta charset="utf-8"><title>{title}</title>
<style>body{{font:16px/1.5 system-ui;color:#183346;max-width:1050px;margin:4% auto;padding:1em}}
table{{width:100%;border-collapse:collapse;font-size:14px}}td,th{{text-align:right;padding:6px;border-bottom:1px solid #d6e0e5}}
th:first-child{{text-align:left}}h2{{margin-top:2em}}img{{width:100%}}code{{overflow-wrap:anywhere}}</style>
<h1>{title}</h1><p>{n} task comuni · {int(frame.repliche.sum())} repliche storiche · {result['paired']['tasks']} coppie contemporanee valide</p>
<p>Ogni task pesa allo stesso modo. La baseline è la media delle repliche ufficiali valide per task.
I tre confronti usano l’intersezione dei task con storico e coppia completa.</p>
<img src="data:image/png;base64,{image}" alt="Tassi di successo e intervalli delle differenze">
{html(table.set_index("Confronto"))}
<p>Entrambi superano {p['both_pass']} task, entrambi falliscono {p['both_fail']}. H1 recupera {p['rescues']} task e introduce {p['regressions']} regressioni. McNemar esatto bilaterale p = {p['mcnemar_exact']:.5g}.</p>
<p>Il confronto appaiato contemporaneo usa l’intervallo conservativo simultaneo del piano congelato. I confronti storici sono descrittivi, con bootstrap appaiato per task, 10.000 ricampionamenti e seme 20261212. Gli intervalli descrivono variabilità tra task e non correggono selezione, variazioni temporali o cambiamenti di ambiente. La copertura parziale limita la generalizzazione.</p>
<h2>Tutte le coppie contemporanee valide</h2>
<p>Su {full['tasks']} task il saldo H1−A0 è {100*net/full['tasks']:+.2f} pp. McNemar bilaterale p = {full.get('mcnemar_exact',float('nan')):.5g}. Assegnando ai {missing} task privi di coppia completa ogni differenza possibile da −1 a +1, il saldo sull’intero piano sarebbe compreso tra {100*(net-missing)/361:+.2f} e {100*(net+missing)/361:+.2f} pp. Sono limiti estremi di sensibilità, distinti dagli intervalli di confidenza.</p>
<h2>Applicazioni · analisi descrittiva</h2>{html(summary("app"))}
<h2>Fase di esecuzione</h2>{html(summary("fase"))}
<p>La fase parallela inizia dalla coppia 276. Composizione dei task e periodo cambiano tra le fasi. Il confronto non identifica un effetto causale del parallelismo.</p>
<h2>Ordine e fattibilità · analisi descrittiva</h2>
{html(summary("ordine")) if "ordine" in frame else ""}
{html(summary("impossibile")) if "impossibile" in frame else ""}
<p>La seconda tabella distingue task fattibili (0) e impossibili (1).</p>
{result.get("extra","")}
<h2>Copertura sul piano di 361 task</h2>{html(coverage)}
<h2>Quarantene escluse</h2>{html(pd.DataFrame(result["quarantines"]))}
<p>SHA-256 del registro analizzato <code>{result['manifest_sha256']}</code></p>"""


if __name__ == "__main__":
    if "--wait" in sys.argv:
        while time.time() < STOP:
            time.sleep(min(60, STOP-time.time()))
    while not ARCHIVE.parents[1].is_mount():
        time.sleep(60)
    with (RUN/"queue.lock").open("rb") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        frame, report = inputs()
        page = render(frame,report)
        with DEST.open("x") as stream:
            stream.write(page)
