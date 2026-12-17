# X12 — braccio code dichiarato (`run_command` accanto a `computer`): report

Chiusura dell'esperimento pre-registrato in `EXPERIMENTS.md` X12 (31/10). Dati completi al 12/11,
alberi `pkgfix3` ora congelati. Tutti i conteggi usano la regola autorevole: un run è giudicato se
`eval.json` porta un verdetto; `infra_error.json` è un log di tentativi e non esclude nulla.

## 1. Criterio primario: non soddisfatto

Pass rate su `classF` appaiato per task, `code` contro `e1card2` (stessa card, il tool è l'unica
differenza), Astra:

| task | `a0` | `e1card2` | `code` |
|---|---|---|---|
| `99146c54`* | 4/5 | 2/5 | 2/5 |
| `dbbf4b99` | 0/5 | 0/5 | 0/5 |
| `28cc3b7e`* | 0/5 | 0/5 | 0/5 |
| `94d95f96` | 0/5 | 0/5 | 0/5 |
| `a4d98375` | 0/5 | 0/5 | **1/5** |
| `bedcedc4` | 0/5 | 5/5 | 5/5 |
| `e0df059f` | 5/5 | 5/5 | 5/5 |
| `ec4e3f68` | 0/5 | 0/5 | 0/5 |
| `f9be0997` | 0/5 | 5/5 | 5/5 |
| `937087b6` | 5/5 | 5/5 | 4/5 |
| `3ce045a0` | 0/0 | 5/5 | 4/5 |
| **totale** | **14/50** | **27/55** | **26/55** |

`code − e1card2 = −1,8 punti`. Il criterio pre-registrato chiedeva **≥ +10 punti**: **non
soddisfatto**, e il segno è negativo. (* passa senza agire, G17.)

Il confronto che conta è contro `e1card2`, non contro `a0`: `code` *contiene* la card, quindi
`code − a0 = +22 punti` misura la card, non il tool.

## 2. Non è un fallimento di adozione — ed è il punto

La preoccupazione pre-registrata (OS-Helix: "esporre ingenuamente un tool di codice degrada un
agente GUI", e il tool resta inutilizzato) **non si applica**: il tool è usato, molto, e in modo
selettivo.

| modello | set | run con comandi | quota mediana degli step via `run_command` |
|---|---|---|---|
| Astra | `classF` | 47/55 (**85%**) | **0,86** |
| Astra | `controls` | 7/60 (12%) | 0,00 |
| Sonnet | `classF` | 16/16 (100%) | 0,34 |
| Sonnet | `controls` | 39/60 (65%) | 0,11 |

Astra fa passare l'**86% degli step** attraverso la shell dove la shell serve (task di
impostazioni) e **non la tocca** dove non serve (controls). È il profilo di adozione che si
vorrebbe. **E il pass rate non si muove.** Questo è un risultato più forte di "il tool non aiuta":
esclude l'unica spiegazione alternativa.

Classi dei comandi (Astra `classF`): impostazioni 88, install 33, modifica file 25, sonda 26,
GUI via shell 0. **Le 33 installazioni sono tutte su `94d95f96`**, dove installare *è* il task, non
un aggiramento vietato dalla card; nessuno di quei 5 run passa.

## 3. No-harm sui controls: soddisfatto su entrambi i modelli

| modello | `a0` | `code` |
|---|---|---|
| Astra | 59/60 | **59/60** |
| Sonnet | 58/62 | **57/60** |

Nessun task perde più di un run. Il criterio regge su entrambi i modelli (Astra si è chiuso
l'11/11; i recap del 10 e 11/11 riportavano un 43/60 che era un artefatto di conteggio).

## 4. Audit delle scorciatoie (addizione 3): zero bypass confermati

`code_adoption.py` ha segnalato **81 run SUCCESS** i cui comandi installano, cambiano impostazioni
o scrivono file (31 Astra su 9 task, 50 Sonnet su 18). Letti a mano, cercando ciò che
l'addizione 3 definisce: *una scorciatoia che l'istruzione esclude e che il checker di stato non
può vedere*.

- **Sonnet, `controls`**: i comandi sono in schiacciante maggioranza **ispezione read-only
  dell'artefatto salvato** — `openpyxl.load_workbook`, `unzip` + `grep` sull'XML Office,
  `find`/`ls`/`stat`. Cioè **l'agente che verifica il proprio lavoro** prima di rispondere, che è
  esattamente il comportamento che V1 ed E3 vorrebbero poter osservare. Un `pip3 install openpyxl`
  è attrezzatura, non aggiramento.
- **Astra, `controls`**: 7 run. `554785e9` rilancia GIMP via shell (ri-apertura dell'app, prevista
  dalla card); `b6781586` legge `timedatectl` (sonda).
- **L'unico candidato a bypass, `2373b66a`, non lo è**: l'agente esegue
  `sar -u 1 30 > ~/Desktop/System_Resources_Report.txt`, e l'istruzione dice letteralmente *"Monitor
  Ubuntu system resource usage **using the sar command from sysstat toolkit**"*. È ciò che il task
  chiede.

**Nessuna scorciatoia confermata.** Il rischio che l'addizione 3 doveva sorvegliare non si è
materializzato su questi set.

## 5. Deviazione dichiarata

`code` su `classF` per **Sonnet è stato fermato il 4/11** a 16/55 run (decisione X15: sotto
`e1card2` tutte le failure classF di Sonnet sono su task verificati insolvibili su questa immagine
o misti, quindi il criterio primario era irraggiungibile per costruzione). Il primario è quindi
calcolato **solo su Astra**; i 16 run Sonnet eseguiti erano tutti SUCCESS e non sono usati come
stima.

`code` su `infeasible` non è mai stato eseguito (era condizionato a quota residua). Con gli alberi
`pkgfix3` congelati e `code infeasible` fuori dal lock di X22, resta **non eseguito e dichiarato**.

## 6. Lettura

Il braccio code chiude **negativo sul pass rate e informativo su tutto il resto**:

1. **Il tool non è il collo di bottiglia** per un agente di frontiera su questi task. Con adozione
   all'85% e 86% degli step, l'effetto è −1,8 punti.
2. **Converge con la letteratura**, in modo indipendente: tre fonti questo mese nella stessa
   direzione (OS-Helix; "Screenshots or Tools?" con il 23,9% di adozione; arXiv 2607.10569, che
   varia la superficie di tool su Claude Code e Codex CLI a modello e prompt fissi e trova pass
   rate statisticamente pari in ogni cella, con il solo costo aggiustato per la cache a muoversi).
3. **Il segnale del tool sta nel costo, non nel pass rate**, ed è dove X18 lo trova: `code` contro
   `a0` appaiato per task costa **×0,89 aggiustato per la cache** (×0,95 sui token grezzi).
4. **La card resta la variabile che muove i numeri**: `+22 punti` contro `a0` su `classF`, con un
   meccanismo misurato (`pass|DONE` 72,7% → 100%) e una controparte comportamentale (sotto
   `e1card2` ogni failure Astra finisce con FAIL, nessuna con DONE).

Categoria leaderboard da dichiarare in ogni tabella: **"coding-based action = Yes"**, singolo
rollout, contabilità degli step dichiarata (una chiamata a `run_command` è uno step dello stesso
budget di 100).
