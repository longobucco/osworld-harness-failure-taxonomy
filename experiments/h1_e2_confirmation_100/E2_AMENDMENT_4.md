# Emendamento E2-AM4 al protocollo `h1_e2_confirmation_100`

| campo | valore |
|---|---|
| Stesura | 2026-12-04, dopo lo stop del 03/12 e **prima di qualsiasi lettura di esiti di E2** |
| Stato | **FIRMATO. Le modifiche ai §3–§4 sono attive dalla firma (§9).** |
| Bracci | applicato in modo identico ai due bracci (`A0-pkgfix3`, `A0-clean-H1`) |
| Redazione | testo redatto da un modello (Claude Opus 5.5, Claude Code) su istruzione dell'utente; da dichiarare come contenuto prodotto da un modello |

Questo emendamento corregge solo difetti infrastrutturali. Non modifica bracci, popolazione, schedule, regole di stop
sugli esiti, ipotesi o analisi. Le motivazioni non dipendono da alcun esito: il solo esito tecnico consultato è
"valido / non valido" e la causa dello stop.

## 1. Evento: `STOP_INFRA_DEFECT` del 03/12 alle 23:20Z

- Il manifest (`h1_e2_manifest.jsonl`) registra `STOP_INFRA_DEFECT` per la coppia 1, braccio `A0-pkgfix3`, alle
  `2026-12-03T23:20:23Z` (04/12 alle 00:20 CET).
- **Causa:** `harness_dirty: true` nell'unico episodio eseguito (coppia 1, `A0-pkgfix3`, slot 1). Lo stop scatta per
  la regola `run_h1_e2.py`: `infra_ok = … and harness_dirty is not True`.
- **Origine del difetto:**
  - il runner scriveva le sonde di quota in `h1_e2_quota_register.jsonl`, un file **tracciato** da git;
  - le due sonde scritte prima della coppia 1 (03/12 alle 23:17:16Z e 23:17:46Z) hanno reso sporco il working tree;
  - l'episodio, lanciato subito dopo, ha registrato `harness_dirty: true`.

  Il difetto è nel runner stesso e non dipende dal braccio né dall'esito.
- **Episodi eseguiti:** il braccio `A0-clean-H1` della coppia 1 non è mai stato lanciato. Il manifest contiene tre
  `e2_segment_start` (23:16:49Z, 23:17:15Z, 23:17:46Z); solo il terzo ha eseguito un episodio.

## 2. Coppia 1: non valida

- La coppia 1 è **non valida per difetto dell'harness**. La ragione è indipendente dall'esito, che non è stato letto.
- **Artefatti conservati:** l'episodio resta nel manifest (append-only) e nella sua cartella, che non viene
  cancellata né sovrascritta:
  `results/agent_computer_gpt6astra_max_codex01534_pkgfix3c_official/08aced46-45a2-48d7-993b-ed3fb5b32302/run_1`.
- Al lancio successivo alla firma si aggiunge al manifest un evento:
  ```json
  {"event": "PAIR_VOIDED", "pair_index": 1, "amendment": "E2-AM4",
   "reason": "harness_dirty=true caused by the runner writing a tracked quota register (infra defect, outcome-independent)",
   "voided_run_dirs": ["benchmarks/osworld/results/agent_computer_gpt6astra_max_codex01534_pkgfix3c_official/08aced46-45a2-48d7-993b-ed3fb5b32302/run_1"],
   "artifacts_kept": true}
  ```
- **Rilancio nella stessa posizione:** la coppia 1 viene rifatta per prima, con entrambi i bracci, nell'ordine dello
  schedule (`AB`).
- **Slot dei bracci:**
  - `A0-pkgfix3` usa lo slot 2, cioè sopra lo slot già usato dall'episodio annullato;
  - `A0-clean-H1` usa lo slot 1, perché non era mai stato lanciato;
  - un eventuale rilancio per invalidità infrastrutturale usa lo slot successivo.
- L'episodio annullato **non** entra in alcuna analisi primaria o secondaria. Viene riportato solo come evento
  infrastrutturale.

## 3. Modifiche al runner (`run_h1_e2.py`)

| # | modifica | perché |
|---|---|---|
| 3a | Il registro quota si sposta in `h1_e2_confirmation_100/runtime/h1_e2_quota_register.jsonl`. La cartella `runtime/` è in `.gitignore`. Il runner è l'unico script che scrive il registro, sonda compresa; nessun altro file del repository lo nomina. | Una scrittura in un file ignorato non cambia `git status --porcelain --untracked-files=no`. |
| 3b | Il vecchio `h1_e2_quota_register.jsonl` tracciato resta come documento storico e non viene più scritto. Le sue 2 sonde del 03/12 sono state committate in `b6e7266` (§6). | storicità |
| 3c | `load_manifest_state()` gestisce `PAIR_VOIDED`. Scarta tutti i record precedenti della coppia: `pair_done`, bracci validi, primi tentativi falliti e il contributo a `cum_delta_fd`. Fissa per ogni braccio uno *slot floor*, pari allo slot più alto già usato. I record successivi all'evento contano normalmente. I contatori di rilanci e di 429 includono anche gli episodi annullati (scelta prudente). | Senza questa gestione la ripresa riuserebbe il braccio `A0-pkgfix3` della coppia 1 (`is_valid: true`) e non rifarebbe la coppia. Verificato sul manifest reale, leggendo solo le chiavi tecniche: `done_arms = {(1, A0-pkgfix3)}`. |
| 3d | Controllo fail-closed: se lo slot di destinazione ha già `result.json` o `eval.json`, il runner registra `episode_error` con `reason: run_slot_already_used` e non lancia l'episodio. Ne segue `STOP_INFRA_DEFECT`. | `run.py --runs k` salta uno slot che ha già `eval.json`. Rilanciare sullo slot 1 avrebbe fatto rileggere al runner l'episodio annullato come se fosse nuovo. |
| 3e | `episode_error` registra anche `run_slot`. | Serve a calcolare lo slot floor. |
| 3f | Estensione della guardia 3d agli slot inferiori. Lanciando lo slot k, ogni slot j < k deve avere `eval.json`. Altrimenti il runner registra `episode_error` con `reason: lower_run_slot_not_done` e l'elenco `undone_slots`, non lancia e si ferma con `STOP_INFRA_DEFECT`. | `run.py --runs k` esegue tutti gli slot da 1 a k che non hanno `eval.json` (`core/run.py`: `is_done` = esiste `eval.json`; E2 non usa `--no-eval`). Un tentativo che lascia solo `result.json`, come fa `write_infra_error`, verrebbe rieseguito dal rilancio in modo invisibile al manifest. |
| 3g | Controllo fail-closed sull'ora di ultimo lancio. `LAST_LAUNCH_DEADLINE` vale `2026-12-12T08:00:00+01:00` (CET, fuso esplicito). Si valuta **solo fra una coppia e l'altra**, prima della sonda di quota di ogni coppia; la coppia in corso si completa. | Le scadenze del protocollo non erano applicate dal codice (§7). |
| | – ora ≥ scadenza: evento `STOP_LAUNCH_DEADLINE`, codice di uscita 5, nessuna sonda e nessun episodio | |
| | – ora non leggibile (eccezione dell'orologio, valore non `datetime`, `datetime` senza fuso) o confronto fallito: `STOP_INFRA_DEFECT` con `reason: launch_deadline_unreadable`, codice 4 | |
| — | **`harness_dirty` non è allentato.** La condizione `infra_ok` è invariata. | vincolo dell'utente |

**Conseguenza della 3f:** un rilancio che prima avrebbe rieseguito in silenzio uno slot non valutato ora diventa uno
stop infrastrutturale. Ogni stop di questo tipo va gestito a mano: nessuna ripresa automatica.

**Test:** `test_run_h1_e2_am4.py`, 26 casi, tutti superati il 04/12. Coprono:
- il registro ignorato e non tracciato;
- la ripresa senza void, che riusa il braccio valido (comportamento precedente);
- la ripresa con void: coppia rifatta, slot floor A0 = 1, H1 rifatto dallo slot 1;
- i record successivi al void;
- l'annullamento di `pair_done` e del delta di falsi DONE;
- lo slot floor ricavato da `episode_error`;
- il rifiuto di uno slot già usato, con `result.json` o `eval.json`;
- il rifiuto quando uno slot inferiore ha solo `result.json` o manca del tutto;
- il lancio regolare quando gli slot inferiori sono valutati, e dallo slot 1;
- `launch_deadline_state`:
  - prima della scadenza: 07:59:59 CET e 06:59:59Z;
  - dopo la scadenza: 08:00 CET esatte, 07:00Z, 13/12;
  - ora non valida: senza fuso, `None`, stringa;
- il ciclo: prima della scadenza arriva alla sonda della coppia 1; dopo la scadenza si ferma con
  `STOP_LAUNCH_DEADLINE` senza sonde né episodi; con ora non leggibile (`None`, senza fuso, eccezione) si ferma con
  `STOP_INFRA_DEFECT`.

**Suite esistenti, rilanciate lo stesso giorno:**
- `benchmarks/osworld/tests`: 659 superati;
- `core/tests`: 24 superati;
- test di `experiments/*`: 49 superati e 1 fallito.

Il fallito è `pilot_3arms/test_pilot_3arms.py::test_ro_aci_blocks_daytona_tmp_files_and_protocol_uuids_are_valid_and_disjoint_from_confirmation`.
Cerca `campaign_analysis/dossier_neon_20261124/campioni/insieme_conferma.json`, che non è sul disco e non è mai stato
in git. Il fallimento precede AM4 ed è estraneo a E2.

## 4. Prova 7b (senza modello e senza quota)

- **Data:** 04/12 alle 17:37:43Z.
- **Comando:**
  ```
  .venv/bin/python <scratchpad>/am4_7b.py
  ```
  Lo script usa `append_jsonl` del runner per scrivere una riga `{"event": "AM4_DRYCHECK_7B", …}` sia nel nuovo
  registro sia nel manifest. Legge `_harness_revision()` e `git status --porcelain --untracked-files=no` prima e
  dopo le scritture.
- **Esito:**
  - l'output di porcelain è **identico** prima e dopo;
  - né il registro né il manifest vi compaiono;
  - il registro risulta ignorato (`git check-ignore`);
  - il manifest è non tracciato, e i file non tracciati non contano.
- **`harness_dirty`:** valeva `true` sia prima sia dopo. Lo causavano solo le modifiche di questo emendamento non
  ancora committate (`run_h1_e2.py`, `.gitignore`), non le scritture.
- **Verifica di `harness_dirty: false`:** si fa al preflight successivo alla firma, sul tree committato (§8), prima di
  qualsiasi lancio.
- **Pulizia:**
  - la riga di prova è stata rimossa dal registro, che ora è vuoto;
  - nel manifest resta, perché è append-only: `AM4_DRYCHECK_7B` delle 17:37:43Z;
  - il loader ignora gli eventi che non conosce.

## 5. Nota su `protocol.plan` (punto 7d: limite documentato, nessun controllo aggiunto)

- **Commit `039ee84`:**
  - creato alle 01:49 CET del 04/12, fuori dalla sessione;
  - già pubblicato su `origin/exp/arl-offline-audit`;
  - **precede** il rilancio di E2;
  - ha tolto la riga `protocol.plan` da `benchmarks/osworld/astra_official361_lock.json`.
- **Perché non tocca E2:**
  - `_validate_campaign_lock` (`runners/gpt_astra.py`) controlla `release`, `model`, `reasoning_effort`,
    `codex_cli_version`, `population` (hash) e `tool_policy`;
  - non legge la sezione `protocol`;
  - nessun codice calcola l'hash del file di lock.
- **Perché non si può controllare l'hash:** il file a cui puntava `protocol.plan`
  (`docs/superpowers/plans/2026-09-24-osworld-official-fidelity.md`) non esiste sul disco né in alcun commit
  (`git log --all` è vuoto). Un controllo fail-closed del suo hash non ha quindi un oggetto da verificare.
- **Limite:** l'integrità della sezione `protocol` del lock (backend, screen, `max_steps`,
  `system_prompt_channel`) non è verificata da codice né prima né dopo questo emendamento.

## 6. Stato del repository rispetto al rilancio

- **`039ee84`** (01:49 CET, fuori sessione, su origin):
  - ha tolto dal tracciamento 47 `.md`;
  - ha tolto `protocol.plan` dal lock;
  - ha modificato due test e i file d'archivio di `pilot_3arms`.

  Nessuno di questi file è codice eseguito da E2.
- **`56f44c3`**, locale e **non pubblicato**, successivo e separato: ripristina allo stato di `608b5a2` quattro file
  d'archivio di `pilot_3arms`:
  - `run_tranche1.py`
  - `run_tranche2.py`
  - `tranche2_live_manifest.jsonl`
  - `SHA256SUMS.txt`

  Dopo il ripristino `sha256sum -c` dà OK su tutti e 4 i file, e il `launcher_sha256` del manifest (`bc271f…`)
  coincide con lo script.
- **Effetto del ripristino:** i percorsi `.gemini/antigravity/...` tornano di proposito in 3 punti, per mantenere
  validi gli hash registrati:
  - `run_tranche1.py:27`
  - `run_tranche2.py:19`
  - `tranche2_live_manifest.jsonl`, riga 1 (`launcher_path`)
- **`b6e7266`**, locale e **non pubblicato**: committa le 2 sonde di quota del 03/12 nel registro tracciato storico.
- **Backup** dello stato precedente in `_backup_e2am4_20261204T011613Z/`, non tracciato e conservato.

## 7. Scadenze e quota (sostituiscono `hard_stop_cet` e `last_run_deadline` del protocollo congelato)

| voce | valore |
|---|---|
| Ultimo lancio di una coppia | **sab 12/12 alle 08:00 CET** (`2026-12-12T08:00:00+01:00`). Dopo quest'ora non si avvia nessuna nuova coppia; quella in corso si completa. Applicato dal runner (3g). |
| Fine raccolta | 12/12 alle 10:00 CET |
| Analisi | 12/12, 10:00–18:00 CET (si apre il manifest con gli esiti solo da qui in poi) |
| Chiusura e freeze | 12/12 alle 20:00 CET |
| Reset quota atteso | 10/12 alle 10:42Z (11:42 CET), come annunciato da `reset_at` nella sonda del 03/12 |
| Sonde quota | una al giorno, più una il **10/12 alle 11:45 CET** per verificare il reset; tutte nel registro `runtime/` |
| Regole di stop invariate | burst di 429; quota; regola dei falsi DONE; nessuna analisi intermedia degli esiti |

- **Scadenze orarie.**
  - Prima di questo emendamento il runner non applicava alcuna scadenza: `hard_stop_cet` e `last_run_deadline` del
    protocollo congelato non erano letti da `run_h1_e2.py`.
  - Da AM4 l'ultimo lancio è applicato dal codice (3g).
  - Fine raccolta, analisi e chiusura restano scadenze operative.
- **Soglia quota: vale quella del codice, che non viene modificato.**
  - Il protocollo congelato dice "stop se `used > 75 %`".
  - Il runner applica `active_used_pct + riserva > 77`, con riserva 3 a inizio blocco e 0,5 fra le coppie.
  - Le soglie reali sono quindi: stop se `used > 74 %` a inizio blocco, e se `used > 76,5 %` prima di ogni altra
    coppia.
  - La differenza precede AM4: è nel runner dal congelamento iniziale. Si riportano entrambe le soglie.

## 8. Procedura dopo la firma (non eseguita)

1. Ricalcolare gli hash di `run_h1_e2.py` in `SHA256SUMS_E2_PROTOCOL.txt`. Creare `SHA256SUMS_E2_AMENDMENT_4.txt`
   con questo file, il diff dell'emendamento e il test.
2. **Commit locale** dei soli file di E2, senza push e senza riga `Co-Authored-By`:
   - `run_h1_e2.py`
   - `.gitignore`
   - `test_run_h1_e2_am4.py`
   - i due `SHA256SUMS`
   - il diff

   Questo `.md` resta non tracciato, come gli altri documenti, ed è vincolato al commit dal suo hash.
3. **Preflight:**
   - `git status --porcelain --untracked-files=no` deve essere vuoto;
   - `_harness_revision()` deve dare `harness_dirty: false`;
   - sonda di gpt1;
   - sonda di gpt2, solo da registrare.
4. Aggiungere `PAIR_VOIDED` al manifest (§2).
5. **Lancio staccato:** `nohup` più `caffeinate -dimsu -w <pid>`, con log e manifest nella cartella dell'esperimento.
6. **Copia su Drive** del manifest a ogni rapporto di stato.
7. Dopo la prima coppia, riportare solo "valido / non valido" (`harness_dirty`). Per ogni `STOP_INFRA_DEFECT`: nessuna
   ripresa automatica, avviso all'utente.

**Decisioni dell'utente (04/12):**
- (i) Soglia quota: vale quella del codice; il codice non cambia (§7).
- (ii) Ultimo lancio: controllo fail-closed nel runner (3g).
- (iii) Guardia estesa agli slot inferiori non valutati (3f).

## 9. Firma

Firma (nome, data e ora): Luca Visconti, 2026-12-05 12:47 CET
