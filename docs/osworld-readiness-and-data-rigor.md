# OSWorld — cosa manca prima di startare, e rigore della raccolta dati

## 1. Cosa manca prima di poter startare

Riepilogo di dove siamo (venv ✅, `.env` con `DAYTONA_API_KEY` ✅, gate KVM ✅) e cosa resta, in ordine:

| # | Passo | Stato |
|---|-------|-------|
| 4 | Vendoring completo della suite (369 task, non solo `os`) | ⬜ da fare — `python -m benchmarks.osworld.data.download_data` senza `--domains` |
| 5 | Build + push dell'immagine Daytona col qcow2 ufficiale | ⬜ serve un registry a cui pushare + il `QCOW2_URL` (già individuato: `huggingface.co/datasets/xlangai/ubuntu_osworld/...`) |
| 6 | Provisioning (`env/daytona.py up`) → `OSW_SANDBOX_ID`/`OSW_SERVER_URL`/`OSW_CHROME_URL` in `.env` | ⬜ dipende dal 5 |
| 7 | **Verifica dal vivo** dei flag QEMU (`env/daytona.py`) contro il provider docker ufficiale — l'unico punto ancora marcato VERIFY rimasto (l'altro, l'hook del provider, è già stato validato) | ⬜ solo un run reale lo conferma |
| — | Un run di prova su **un solo task** prima di lanciare la suite intera | ⬜ raccomandato, non bypassabile in sicurezza |

Quindi: **non è ancora startabile**, ma il collo di bottiglia vero è il passo 5 (serve un registry + tempo di build/push di un'immagine da 25GB+), non altro codice mancante.

## 2. Rigore della raccolta dati — confronto con gli altri 3 benchmark

| Aspetto | webvoyager | browsecomp | webarena | **osworld** |
|---|---|---|---|---|
| Tipo di judge | LLM su screenshot | LLM su testo (answer vs reference) | **deterministico** (string/url/DOM) | **deterministico** (score ufficiale) |
| Cattura "mentre il mondo è vivo" | screenshot copiati dal container prima del teardown | — (solo testo) | `final_url` + contenuti `program_html` letti prima di chiudere lo stack | `desktop.evaluate()` chiamato mentre la VM è ancora viva |
| Chi calcola il punteggio | giudice LLM (`claude -p`), post-hoc | giudice LLM, post-hoc | funzioni pure in `evaluate.py`, **post-hoc, testabili senza stack/LLM** | **il metodo ufficiale `DesktopEnv.evaluate()`**, calcolato live — `evaluate.py` qui fa solo un threshold su un numero già pronto |
| Config pinnata per audit A/B | `harness.json` una volta per sistema (`WV_MODEL`, ecc.) | idem (`BC_*`) | idem (`WA_*`) | **doppia**: `harness.json` (corretto, vedi sotto) + un blocco `pinned` completo scritto in **ogni** `result.json` (SHA upstream, provider, immagine, risoluzione, action space, budget, soglia) |
| Test unitari del judge | — | — | `tests/test_evaluate.py` (matching string/url senza stack) | **assenti** |

**Il confronto rivela un contrasto di design reale, non solo una differenza cosmetica**: WebArena calcola il punteggio da segnali grezzi catturati e lo rende riproducibile offline (si può rigiocare `evaluate.py` su un `result.json` vecchio, zero VM). OSWorld invece delega il calcolo del punteggio interamente alla funzione ufficiale mentre la VM è viva — più fedele alla replica (usa letteralmente il codice del benchmark, mai reimplementato), ma il numero non è ricalcolabile a posteriori senza la VM: se `official_score` fosse sbagliato per un bug nella chiamata, non c'è modo di correggerlo retroattivamente da `result.json`, va rigiocato il task. È un trade-off consapevole (fedeltà vs. rigiocabilità offline), da esplicitare se citato nella tesi.

### Due gap concreti trovati, uno già corretto

1. **Corretto**: `core/run.py:_HARNESS_ENV_KEYS` — la tupla che `core.run` usa per scrivere `harness.json` (l'unico file che il tool generico `report.py --compare` legge per l'audit "stesso modello/budget su entrambi i sistemi") **non includeva nessuna chiave `OSW_*`**. Prima della fix, `ab_compare` avrebbe visto `env: {}` per osworld e non avrebbe mai segnalato una config disallineata tra due run — un buco silenzioso nell'unico meccanismo generico di audit del repo. Aggiunte: `OSW_MODEL`, `OSW_MAX_STEPS`, `OSW_PROVIDER`, `OSW_ACTION_SPACE`, `OSW_OBS_TYPE`, risoluzione, timeout e soglia.

2. **Non ancora chiuso**: manca una `benchmarks/osworld/tests/` analoga a quella di WebArena. Il judge qui è banale (soglia su un numero), ma proprio per questo costa pochissimo testarlo (soglia, edge case `official_score` mancante, forma di `config.pinned()`) — è lo stesso standard di rigore che il repo si è già dato altrove.
