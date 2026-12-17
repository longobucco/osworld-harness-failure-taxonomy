# Tool e Harness Sperimentati nella Tesi (`OSWorld-Verified`)

Questo documento raccoglie in modo rigoroso e verificato sui report del repository tutti gli interventi di **aggiunta di tool** e di **modifica dell'harness** (flusso di controllo e contratti di prompt) progettati, testati o auditati nel corso della sperimentazione su **OSWorld-Verified** (`361` task ufficiali, `100` step max, immagine Daytona `pkgfix3`, modello principale `gpt-6-astra` via `codex-cli 0.153.4`, più confronti storici con Sonnet 5).

Tutti i bracci sono definiti in [arms.py](file://./benchmarks/osworld/arms.py) (`ADDENDA`, `ARM_TOOLS`, `BOUNCE_ARMS`).

---

## 1. Risposta sintetica

**Sì**: durante la sperimentazione abbiamo effettivamente aggiunto sia **nuovi tool MCP** accanto al tool ufficiale `computer` (`run_command` nei bracci `code`/`code2` e `inspect_guest` nel braccio `ro_aci`), sia **meccanismi di harness sul flusso di esecuzione** (`e1bounce`, più lo studio di fattibilità/audit offline di `ARL v1`), sia **card/contratti di prompt** a superficie `computer`-only (`e1card`, `e1card2`, `e1b2`, `spec_anchor`, `a0_clean_h1`).

Il risultato trasversale più netto della tesi è che:
1. **Aggiungere nuovi tool (`run_command`, `inspect_guest`) non ha aumentato il pass rate** — nemmeno quando il modello li ha adottati in modo intenso e selettivo (`85%` delle run e `86%` degli step su `classF` per `run_command`). Il segnale del tool si è spostato sul **costo** (`×0.89` cache-adjusted per `code` vs `a0`), non sulla capacità risolutiva.
2. **Gli interventi complessi di prompt o controllo (`Spec-Anchor`, `e1card2` su task indipendenti, `ARL v1`)** si sono rivelati o non supportati dai dati (`NO-GO` offline per `ARL v1`), o inconclusivi/non sufficienti ai gate di conferma (`e1card2` Fase 1: `INCONCLUSIVE`; `Spec-Anchor`: scartato dopo lo screening).
3. **L'unico intervento confermato su tutto il ciclo sperimentale** (test mirato → non-danno pooled A+B → conferma E1) è il contratto minimale di igiene della tool-surface **`A0-clean-H1`** (zero nuovi tool, zero hint di ambiente/evaluator): azzera le violazioni mirate (`13/38 → 0/38`, `p = 0.0039`), dimostra non-inferiorità su `106` coppie fresche (`+1.89 pp`, IC 95% `[-2.63, +6.40 pp]`, costo `-21.39%`) e si conferma su `55/55` task E1 (`+1.82 pp`, violazioni `3 → 1`, costo `-4.68%`).

---

## 2. Tabella comparativa completa

| Intervento | Categoria | Tool aggiunti | Motivazione principale | Campione / Disegno | Risultato quantitativo chiave | Decisione finale |
|---|---|---|---|---|---|---|
| **`code`** (`run_command`) | Tool MCP + card (`e1card2`) | `run_command` (bash nel guest, 1 step/chiamata) | Superare i fallimenti GUI su impostazioni/file via shell diretta | X12 su `classF` (`55` run Astra) + `controls` (`60` run) | `classF`: `26/55` vs `27/55` (`e1card2`) = **`-1.8 pp`** (criterio `>= +10 pp` fallito), nonostante **85% adozione**; `controls`: `59/60` vs `59/60`; costo `×0.89` vs `a0` | **Abbandonato** (negativo sul pass rate; informativo sul costo) |
| **`code2`** | Tool MCP + divieto `exec` | `run_command` | Eliminare le `7/98` violazioni `exec` di Codex nel braccio `code` (X20) | Variante contrattuale di `code` | Stessa superficie e budget di `code`, con divieto esplicito di tool `exec`/shell nativi | **Abbandonato** con la famiglia `code` |
| **`ro_aci`** (`inspect_guest`) | Tool MCP read-only | `inspect_guest` (`list_dir`, `read_text`, `inspect_office`, `list_windows`, `gsettings_get`) | Ridurre errori di verifica/stato senza concedere scrittura shell | Pilot 3-bracci (`48` run, `47` valide su `8` task) | **`+1/11`** netto vs `A0`, ma **`2/2` regressioni** su task `A0=SUCCESS` | **Fermato** dopo il pilot |
| **`e1bounce`** | Harness (controllo flusso) | Nessuno (solo `computer`) | Rilanciare 1 volta un `[INFEASIBLE]` emesso senza probe diretto | Fase 3 (`f3_ledger`: `2` run) | Meccanismo di bounce implementato (`BOUNCE_MESSAGE` + regex `_PROBE`), ma sostituito da `e1card2` | **Abbandonato** |
| **`ARL v1`** (Action-Recovery Loop) | Harness (in-turn MCP) | Nessuno (messaggio in-turn su `computer`) | Intercettare loop/stalli GUI e iniettare un prompt di recovery | Audit offline su `48` episodi (`24` calib + `24` verif) + `27` failure pilot | Integrazione fattibile in `mcp/server.py`, ma **segnale di stallo assente** nelle traiettorie `GPT6-Astra` | **`NO-GO`** (mai lanciato live) |
| **`e1card`** | Harness (prompt card) | Nessuno (solo `computer`) | Informare l'agente che il desktop è Openbox minimale (`gsettings`/terminale) | Fase 3 (`classF`, `infeasible`) | Alza il pass rate su `classF`, ma trasforma rifiuti corretti in **falsi `DONE`** su task `infeasible` (X5) | **Sostituito** da `e1card2` |
| **`e1card2`** | Harness (prompt card v2) | Nessuno (solo `computer`) | Come `e1card`, ma chiude la regola `[INFEASIBLE]` vietando workaround | Fase 1 `e1card2_mech_test` (`34/34` coppie su `pkgfix3`) | Primario `os` indipendente (`n=20`): `13/20` vs `12/20` (`b=2, c=1`, **`+5.0 pp`**, `p=1.0000`; Bayes `OR=1.105`); `+1` netto dovuto a violazione `A0`, non a `gsettings` | **Chiuso `INCONCLUSIVE`** (nessun no-harm né E1) |
| **`e1b` / `e1b2`** | Harness (prompt card) | Nessuno (solo `computer`) | Aggiungere *evaluator-awareness* generica (persistenza, nessuna colonna extra) | Fase 3 (`e1b2`: `152` run in `f3_ledger`) | `e1b` mai eseguito; `e1b2` esplorato in Fase 3 senza superare i criteri per promozione | **Abbandonato** |
| **`spec_anchor`** | Harness (prompt card) | Nessuno (solo `computer`) | Contratto esplicito `[TASK_CONTRACT]` e verifica `[SPEC_CHECK]` prima di `DONE` | Pilot 3-bracci (`48` run) → screening focalizzato | Pilot: `+3/11` confronti validi, `0` regressioni, `+8.38%` costo; non promosso dopo lo screening | **Abbandonato** |
| **`a0_clean_h1`** (`A0-clean-H1`) | Harness (igiene prompt) | Nessuno (solo `computer`) | Vietare tool built-in/host di Codex (`clock`, `apply_patch`, `file_change`, `exec`) che causano *tool-surface violation* | Mirato `19×2` (`38` coppie) + Pooled A+B (`106/108`) + E1 (`55/55`) | Mirato: violazioni **`13/38 → 0/38`** (`p=0.0039`), pass **`+21.05 pp`**; Pooled A+B: **`+1.89 pp`** (`[-2.63, +6.40 pp]`), costo **`-21.39%`**; E1: **`+1.82 pp`**, violazioni `3→1`, costo **`-4.68%`** | **Promosso e confermato** |

---

## 3. Dettaglio per categoria

### A. Nuovi tool MCP aggiunti accanto a `computer`

#### 1. `code` / `code2` — Aggiunta del tool `run_command`
- **Perché**: Molti fallimenti di `A0` riguardavano impostazioni di sistema, file di configurazione o operazioni batch su file difficili da gestire in puro GUI su Openbox. Si voleva verificare se esporre una shell bash strutturata dentro il guest (`run_command`, servita dallo stesso server MCP e conteggiata come `1` step sul budget di `100`) aumentasse il pass rate oltre la sola card testuale (`e1card2`).
- **Risultati** ([X12_CODE_ARM_REPORT.md](file://./benchmarks/osworld/campaign_analysis/X12_CODE_ARM_REPORT.md)):
  - **Confronto primario (`code` vs `e1card2` su `classF`, Astra)**: `26/55` contro `27/55` (**`-1.8 pp`**; criterio preregistrato `>= +10 pp` **non soddisfatto**).
  - **Adozione alta e selettiva**: Astra ha usato `run_command` nell'**`85%`** delle run `classF` (`47/55`, mediana **`86%`** degli step) e solo nel `12%` dei `controls` (`7/60`, mediana `0%`). Quindi il fallimento sul pass rate **non** è dovuto a mancata adozione.
  - **No-harm sui `controls`**: soddisfatto su entrambi i modelli (Astra `59/60` vs `59/60`; Sonnet `57/60` vs `58/62`).
  - **Audit scorciatoie**: `0` bypass confermati su `81` run `SUCCESS` ispezionate a mano.
  - **Effetto reale**: riduzione del costo (`×0.89` cache-adjusted vs `a0`), non del pass rate.
  - **`code2`**: introdotto perché in `7/98` run di `code` Codex aveva invocato il proprio tool nativo `exec` invece di `run_command`; abbandonato insieme alla famiglia `code`.

#### 2. `ro_aci` — Aggiunta del tool read-only `inspect_guest`
- **Perché**: Nel pilot a 3 bracci (`pilot_3arms`), si è testata un'estensione asimmetrica di sola osservazione (`inspect_guest` con 5 operazioni read-only: `list_dir`, `read_text`, `inspect_office`, `list_windows`, `gsettings_get`), lasciando tutte le modifiche alla GUI (`computer`). L'obiettivo era migliorare la verifica dello stato finale senza i rischi di una shell di scrittura.
- **Risultati** ([pilot_3arms/README.md](file://./benchmarks/osworld/experiments/pilot_3arms/README.md)):
  - Su `47` run valide (`8` task target), `ro_aci` ha ottenuto **`+1/11`** netto contro `A0-pkgfix3`, ma ha introdotto **`2/2` regressioni** su task in cui `A0` aveva successo.
  - **Decisione**: fermato immediatamente dopo il pilot.

---

### B. Interventi di harness sul flusso di controllo (senza nuovi tool)

#### 3. `e1bounce` — Bounce automatico di `[INFEASIBLE]`
- **Perché**: Contrastare le rinunce premature (`[INFEASIBLE]`) senza verifica diretta sul guest. Se l'agente rispondeva `[INFEASIBLE]` senza aver digitato alcun comando di probe (`_PROBE`: `gsettings`, `dconf`, `which`, `dpkg`, ecc.), l'harness respingeva la risposta con `BOUNCE_MESSAGE` e proseguiva nello stesso budget di step.
- **Risultati**: Testato marginalmente (`2` run in `f3_ledger`) e superato da `e1card2`, che agisce preventivamente via card senza alterare il ciclo di terminazione ufficiale.

#### 4. `ARL v1` — Action-Recovery Loop in-turn
- **Perché**: Valutare se un rilevatore di stallo/loop sul confine `computer` (`mcp/server.py`) potesse iniettare un messaggio di recovery all'interno dello stesso turno Codex.
- **Risultati** ([ARL_OFFLINE_AUDIT_REPORT.md](file://./benchmarks/osworld/experiments/arl_audit/ARL_OFFLINE_AUDIT_REPORT.md)):
  - L'audit strettamente offline su `48` episodi (`24` calibrazione + `24` verifica, `0` overlap E1) e `27` fallimenti del pilot ha confermato la fattibilità tecnica ma ha mostrato **l'assenza empirica del segnale di stallo** nelle traiettorie `GPT6-Astra`.
  - **Decisione**: **`NO-GO`** (non implementato nel runner di produzione, zero run live).

---

### C. Card e contratti di prompt nell'harness (`computer`-only, 0 nuovi tool)

#### 5. `e1card` → `e1card2` e `e1b2`
- **Perché**: Fornire conoscenza generica sull'ambiente minimale (Openbox, uso di `gsettings`/terminale) e, in `e1b2`, regole generiche di persistenza/verifica.
- **Risultati**:
  - `e1card` ha causato falsi `DONE` su task `infeasible` (X5) → corretto in `e1card2`.
  - **Fase 1 `e1card2`** ([e1card2_mech_test](file://./benchmarks/osworld/experiments/e1card2_mech_test/)): `34/34` coppie valide su `pkgfix3`. Sul primario `os` indipendente (`n=20`): `13/20` vs `12/20` (`+5.0 pp`, `p = 1.0000`, `OR = 1.105 [0.449, 2.718]`), dove il `+1` netto derivava da una violazione di superficie in `A0` (`48d05431`), non da `gsettings`. Chiuso come **`INCONCLUSIVE`**.

#### 6. `spec_anchor` (`Spec-Anchor`)
- **Perché**: Imporre disciplina di esecuzione esplicita (`[TASK_CONTRACT]` iniziale + `[SPEC_CHECK]` finale prima di `DONE`) per evitare aggiunte non richieste o dimenticanze.
- **Risultati**: Nel pilot a 3 bracci ha segnato `+3/11` confronti validi (`0` regressioni, `+8.38%` costo), ma non ha superato lo screening successivo ed è stato abbandonato.

#### 7. `a0_clean_h1` (`A0-clean-H1`) — Contratto di igiene della tool-surface
- **Perché**: Dalle analisi di Fase 1 e baseline è emerso che `gpt-6-astra` su `codex-cli` subiva fallimenti evitabili chiamando tool nativi/host (`clock`, `apply_patch`, `file_change`, `exec`) vietati dal protocollo `computer`-only. `A0-clean-H1` aggiunge solo 3 frasi (`sha256: 2258340013c2...`) che vietano esplicitamente quei tool, senza alcun hint su task, ambiente o evaluator.
- **Risultati completi**:
  1. **Test mirato (`19` task × `2` rip = `38/38` coppie)**: violazioni **`13/38` (`34.21%`) → `0/38` (`0.00%`)**, `p = 0.0039` (`SIGNIFICANT`); pass rate `12/38` (`31.58%`) → `20/38` (`52.63%`), **`+21.05 pp`** (IC 95% `[+2.53, +39.57 pp]`).
  2. **Non-danno primario Pooled A + B (`106/108` coppie valide)** ([H1_NOHARM_POOLED_AB_REPORT.md](file://./benchmarks/osworld/experiments/h1_noharm_blockB_60/H1_NOHARM_POOLED_AB_REPORT.md)): `84/106` (`79.25%`) → `86/106` (`81.13%`), `Rec/Reg = 4/2`, **`+1.89 pp`** (IC 95% Wald `[-2.63, +6.40 pp]`, Bootstrap `[-2.83, +6.60 pp]` → **non-inferiorità stabilita**), violazioni `0 → 0`, costo API-eq **`-21.39%`** (`\$78.46 → \$61.67`).
  3. **Conferma separata E1 (`55/55` coppie valide)** ([H1_E1_CONFIRMATION_REPORT.md](file://./benchmarks/osworld/experiments/h1_e1_confirmation_55/H1_E1_CONFIRMATION_REPORT.md)): `38/55` (`69.09%`) → `39/55` (`70.91%`), `Rec/Reg = 2/1`, **`+1.82 pp`** (IC 95% Wald `[-4.34, +7.97 pp]`; escl. Coppia 28: `+1.85 pp`), violazioni `3/55 → 1/55`, costo API-eq **`-4.68%`**.
  4. **Pooled descrittivo A+B+E1 (`n = 161`)** ([FINAL_POSTHOC_AND_POOLED_ANALYSIS.md](file://./benchmarks/osworld/experiments/consolidation_20261126/FINAL_POSTHOC_AND_POOLED_ANALYSIS.md)): `122/161` (`75.78%`) → `125/161` (`77.64%`), **`+1.86 pp`** (IC 95% Wald `[-1.78, +5.50 pp]`, Bootstrap `[-1.86, +5.59 pp]`, `p = 0.5078`), violazioni `3/161 → 1/161`, costo **`-12.98%`**.
  5. **Limite documentato nei rerun esplorativi post-hoc**: su `f7dfbef3` (task con istruzione esplicita *"in the command line"*), le `6/11` violazioni `exec.<dynamic>` di `A0-clean-H1` (e `2/11` di `A0-pkgfix3`) non erano chiamate a tool illegali (`0` chiamate non-`computer`), ma un **falso positivo dello scanner statico** `_exec_tool_refs` in [astra_common.py](file://./benchmarks/osworld/runners/astra_common.py#L241-L265) sulla sottostringa `tools` digitata dentro stringhe bash (`pdf-tools-install.log`, `PDF tools`).
