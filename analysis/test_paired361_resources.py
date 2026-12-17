import json
import tempfile
from pathlib import Path
import pandas as pd
import paired361_resources as res
import paired361_scientific as sci

def test_synthetic():
    with tempfile.TemporaryDirectory() as d:
        path = Path(d)
        frame = pd.DataFrame(dict(task=["a","b"],app=["calc"]*2,Storica=[.5,1.],repliche=[2,1],
                                  A0=[0,1],H1=[1,0],fase=["S","P"],ordre=["A","H"]))
        hist = pd.DataFrame(dict(task_id=["a","a","b"],attempt_ufficiale=["1","2","3"]))
        old = hist.rename(columns={"attempt_ufficiale":"attempt_id"}).copy()
        for k in res.METRICS:
            old[k] = [1,3,2]
        old.loc[1,"passi"] = None
        old["costo_base"] = "mock"
        old.to_csv(path/"tentativi.csv",index=False)
        folders = {}
        for r in frame.itertuples():
            for a in ["A0","H1"]:
                f = path/(r.task+a)
                f.mkdir()
                folders[r.task,a] = f
                (f/"result.json").write_text(json.dumps(dict(id=r.task,agent_steps_used=4,answer="DONE")))
                (f/"eval.json").write_text(json.dumps(dict(verdict="SUCCESS" if getattr(r,a) else "FAILURE",
                                                         tool_surface_violation=r.task=="a" and a=="A0")))
                (f/"conversation.jsonl").write_text(json.dumps(dict(type="item.completed",item=dict(type="agent_message",text="check SECRET"))))
        extra=res.resources(frame,hist,path/"slot.csv",folders)
        page=sci.render(frame,dict(extra=extra,paired=dict(tasks=2),coverage=dict(calc=dict(scheduled=2,complete=2)),
                                   quarantines=[],manifest_sha256="synthetic"),True)
        assert all(t in page for t in ["Recupero","Regressione","strumento vietato","1 verifica","DONE senza successo","image/png"])
        assert "SECRET" not in page
        assert "<td>1</td>" in page.split("<th>passi</th>")[1].split("</tr>")[0]
        if sci.time.time()<sci.STOP:
            try:
                sci.inputs()
            except RuntimeError as err:
                assert "ancora aperta" in str(err)
            else:
                raise AssertionError
if __name__=="__main__":
    test_synthetic()
    print("OK")
