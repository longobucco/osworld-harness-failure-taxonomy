"""Secondary descriptive endpoints. Only called on a closed collection."""
import json
import re
from pathlib import Path
import numpy as np
import pandas as pd

FIELDS = dict(passi="steps_used", tool_call="tool_calls", turni="num_turns",
              token_input="input_tokens", token_cached="cached_input_tokens",
              token_output="output_tokens", token_reasoning="reasoning_output_tokens",
              costo_stimato_usd="estimated_api_cost_usd")
PHASES = dict(t_agente_s="agent", t_setup_s="setup", t_provision_s="provision", t_bounce_s="bounce")
METRICS = ["durata_totale_s", *PHASES, "t_eval_s", *FIELDS]


def conversation(path):
    if not path.is_file() or not path.stat().st_size:
        return "assente"
    messages = failures = checks = 0
    last = ""
    try:
        with path.open() as stream:
            for line in stream:
                event = json.loads(line)
                if event.get("type") != "item.completed":
                    continue
                item = event.get("item") or {}
                if item.get("type") == "agent_message":
                    messages += 1
                    last = str(item.get("text") or "").strip().upper()
                    checks += int(bool(re.search(r"\b(verify|verified|check|checked|confirm|confirmed)\b",last,re.I)))
                elif item.get("type") == "mcp_tool_call":
                    failures += int(item.get("status") == "failed" or bool(item.get("error")))
    except (ValueError, AttributeError):
        return "illeggibile"
    end = last if last in ("DONE","FAIL") else "altro" if messages else "—"
    return f"{messages} msg · {checks} verifica · {failures} errori MCP · {end}"


def episode(folder, task, success):
    r, ev = [json.loads((folder/name).read_bytes()) for name in ("result.json","eval.json")]
    if r["id"] != task or ev.get("id",task) != task or ev["verdict"] != ("SUCCESS" if success else "FAILURE"):
        raise ValueError(f"Identità o esito discordante {task}")
    p = r.get("provenance") or {}
    start, end = [pd.to_datetime(p.get(k),utc=True,errors="coerce") for k in ("started_at","finished_at")]
    duration = (end-start).total_seconds() if pd.notna(start) and pd.notna(end) else None
    violation = bool(ev.get("tool_surface_violation")) or str(ev.get("reason")).lower().startswith("tool surface violation")
    answer = str(r.get("answer")).strip().upper()
    label = "successo" if success else "strumento vietato" if violation else (
        "DONE senza successo" if answer == "DONE" else "FAIL dichiarato" if answer == "FAIL" else "fallimento da verificare")
    return dict(**{k:r.get("agent_"+v) for k,v in FIELDS.items()},
                **{k:(r.get("phase_seconds") or {}).get(v) for k,v in PHASES.items()},
                t_eval_s=ev.get("eval_seconds"), durata_totale_s=duration,
                costo_base=r.get("agent_cost_basis"), classe=label,
                dialogo=conversation(folder/"conversation.jsonl"),
                limite=p.get("max_steps"), violazione=int(violation))


def resources(frame, hist, history, folders):
    old = pd.read_csv(history.with_name("tentativi.csv"),dtype=str,
                      usecols=["attempt_id","task_id","costo_base",*METRICS])
    old = hist[["attempt_ufficiale","task_id"]].merge(old,how="left",validate="1:1",
            left_on=["attempt_ufficiale","task_id"],right_on=["attempt_id","task_id"])
    if old.attempt_id.isna().any():
        raise ValueError("Replica storica senza tentativo")
    old = old[old.task_id.isin(frame.task)].set_index("task_id")
    arms = {a:pd.DataFrame.from_dict({r.task:episode(folders[r.task,a],r.task,getattr(r,a))
             for r in frame.itertuples()},orient="index") for a in ("A0","H1")}
    return sections(frame.set_index("task"),old,arms)


def sections(frame, old, arms):
    def table(df):
        return df.to_html(border=0,float_format=lambda x:f"{x:.3f}",na_rep="—")
    rng = np.random.default_rng(20261212)
    sources = {"Storica":old,**arms}
    stats, effects = [], []
    for metric in METRICS:
        values = {}
        for name,src in sources.items():
            z = pd.to_numeric(src[metric],errors="coerce")
            z = z.where(np.isfinite(z) & (z>=0))
            values[name] = z.groupby(level=0).mean().where(z.notna().groupby(level=0).all())
        data = pd.DataFrame(values).reindex(frame.index).dropna()
        stats.append([metric,len(data),len(frame)-len(data),*data.mean(),*data.median()])
        if len(data):
            for a,b in [("A0","Storica"),("H1","A0"),("H1","Storica")]:
                delta = (data[a]-data[b]).to_numpy()
                lo,hi = np.quantile(rng.choice(delta,(10000,len(data))).mean(axis=1),[.025,.975])
                effects.append([metric,a+" − "+b,len(data),delta.mean(),np.median(delta),lo,hi])
    means = pd.DataFrame(stats,columns=["Metrica","N","Esclusi",*sources,*["Med. "+a for a in sources]])
    differences = pd.DataFrame(effects,columns=["Metrica","Contrasto","N","Media Δ","Mediana Δ","IC inf.","IC sup."])
    costs = pd.concat({k:v.costo_base.fillna("ignota").astype(str).value_counts()
                       for k,v in sources.items()},axis=1).fillna(0).astype(int)
    a,h = arms["A0"],arms["H1"]
    cases = frame[["app","Storica","repliche","A0","H1"]].copy()
    cases["Direzione"] = np.where(frame.H1>frame.A0,"Recupero","Regressione")
    for name,src in arms.items():
        cases[name+" evidenza"] = src.classe
        cases[name+" traccia"] = src.dialogo
    cases = cases[frame.A0!=frame.H1].sort_values(["Direzione","app"])
    mixed = frame.Storica.between(0,1,inclusive="neither") & (frame.repliche>=2)
    transition = pd.crosstab(a.classe,h.classe,rownames=["A0"],colnames=["H1"],margins=True)
    diagnostics = []
    for name,src in arms.items():
        usable = ~src.dialogo.isin(["assente","illeggibile"])
        steps,limit = [pd.to_numeric(src[k],errors="coerce") for k in ("passi","limite")]
        known = steps.notna() & limit.gt(0)
        diagnostics.append([name,len(src),src.violazione.sum(),usable.sum(),known.sum(),(known & steps.ge(limit)).sum()])
    audit = pd.DataFrame(diagnostics,columns=["Braccio","N","Violazioni","Log leggibili","Budget noto","Limite raggiunto"])
    from matplotlib.figure import Figure
    import io, base64
    fig = Figure(figsize=(10,3),layout="constrained")
    for ax,key,title in zip(fig.subplots(1,3),["t_agente_s","passi","costo_stimato_usd"],
                            ["Tempo agente (s)","Passi","USD API stimati"]):
        row = means[means.Metrica==key].iloc[0]
        if row["N"]:
            ax.bar(list(sources),[row[k] for k in sources],color=["#8496a7","#116477","#20836a"])
        ax.set_title(f"{title} · n={row['N']}")
    buf = io.BytesIO()
    fig.savefig(buf,format="png",dpi=140)
    image = base64.b64encode(buf.getvalue()).decode()
    rescued = int(((frame.H1>frame.A0) & a.violazione.eq(1)).sum())
    lost = int(((frame.H1<frame.A0) & h.violazione.eq(1)).sum())
    return f"""
<h2>Risorse per task</h2>
<p>Medie e mediane sulle stesse triplette per ciascuna metrica. Si richiede la misura per ogni replica storica valida del task. I dati assenti restano mancanti. I tempi sono in secondi. La durata da avvio a fine episodio segue la provenienza del runner. La valutazione è riportata separatamente quando disponibile. I tentativi invalidi restano fuori dal confronto.</p>
<img src="data:image/png;base64,{image}" alt="Medie delle risorse per task">
{table(means.set_index("Metrica"))}
<p>I passi sono azioni contabilizzate dal runner. Chiamate agli strumenti e turni misurano attività diverse. Cache e ragionamento sono sottocontatori. I costi sono stime API in USD. Tariffe o basi diverse possono spiegare parte dello scarto e impediscono di interpretarlo come risparmio fatturato o quota residua.</p>
<details><summary>Basi di costo per episodio</summary>{table(costs)}</details>
<details open><summary>Differenze appaiate e IC descrittivi al 95% · bootstrap per task, 10.000 estrazioni</summary>{table(differences.set_index("Metrica"))}</details>
<h2>Meccanismo di H1 e stabilità</h2>
<p>H1 esplicita quali strumenti sono ammessi. Una violazione terminale documentata resta un fallimento nel denominatore. La matrice separa questi casi dai fallimenti dopo DONE e FAIL. FAIL può essere appropriato sui task impossibili. Raggiungere il limite non dimostra che abbia causato il fallimento.</p>
<p>In {rescued} recuperi A0 ha violato il contratto degli strumenti. In {lost} regressioni lo ha violato H1. Questi casi contribuiscono per {100*(rescued-lost)/len(frame):+.2f} punti percentuali al saldo osservato. La scomposizione è contabile e non identifica la causa del successo alternativo.</p>
{table(audit)}{table(transition)}
<p>Tra i {int((frame.repliche>=2).sum())} task ripetuti almeno due volte nello storico, {int(mixed.sum())} hanno sia successi sia fallimenti. Una singola discordanza contemporanea può riflettere variabilità di esecuzione. Le analisi secondarie sono esplorative.</p>
<h2>Recuperi e regressioni · schede per la revisione qualitativa</h2>
<p>Le tracce sintetizzano messaggi visibili completati, messaggi con lessico inglese di verifica, chiamate MCP completate con errore e ultimo messaggio esattamente DONE o FAIL. Un riferimento alla verifica non prova che sia avvenuta. I log possono omettere azioni interne. Nessun testo libero è ripubblicato.</p>
<p>Per ciascun task confrontare istruzione, conversazione, stato finale e valutazione dei due bracci. Distinguere violazione documentata, arresto prematuro, selezione errata, modifica incompleta o indesiderata, ambiente e valutatore. Lasciare incerta la causa senza evidenza diretta. La tabella automatica descrive segnali osservabili e richiede revisione umana per l’attribuzione.</p>
{table(cases)}"""
