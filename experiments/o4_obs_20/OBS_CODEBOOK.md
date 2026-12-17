# OBS Codebook: Meccanismo Osservato del Fallimento (7 Classi)

Modulo **separato** dal pacchetto O4 (`../o4_irr_20/`), che resta invariato: nessun file di O4 viene
letto per scriverci, modificato o rinominato. Stessi 20 casi (`O4-01`–`O4-20`), stesso ordine, stessi
`task_id`/`run_dir` del manifesto congelato `o4_sample_manifest_frozen.json`
(sha256 `aebbdc95…f788bf84`). Le etichette si scrivono **solo** in `OBS_ANNOTATION_FORM.csv`.

OBS non sostituisce le 4 categorie di O4 (`agente` / `ambiente` / `evaluator` / `task`, che dicono
*di chi è* il fallimento): registra *che cosa si osserva* nell'evidenza del run. Le due annotazioni
sono distinte e non si derivano l'una dall'altra.

## Ordine Obbligatorio
1. Completare **prima** O4 Fase A e Fase B secondo `../o4_irr_20/O4_CODEBOOK.md`. OBS non va aperto
   né compilato prima, per non contaminare la Fase A (cieca rispetto al checker).
2. Solo dopo, compilare OBS per tutti i 20 casi. OBS può usare tutta l'evidenza di Version B
   (specifica dell'evaluator, motivo di `eval.json`, `eval_state`) e quella del run
   (`final.png`, `final_state/`, `eval_artifacts/`, screenshot nella traiettoria, `agent_output.txt`).
3. Non riaprire né correggere le colonne di O4 dopo aver iniziato OBS.
4. `FIRST_ANNOTATOR_LABELS_SEALED.json` di O4 resta sigillato: OBS non lo legge.

---

## Le 7 Classi (Valori Ammessi in `obs_classe`)

### OBS-1 — Esito equivalente rifiutato
- **Definizione**: Lo stato finale osservato soddisfa un requisito **scritto** nella consegna, ma il
  checker lo rifiuta per la forma (testo, ordine, struttura XML, URL/DOM, file gold esatto).
- **Esempi**: apostrofo tipografico; `run` multipli in `.pptx` con testo identico; pagina corretta con
  parametri di query diversi.

### OBS-2 — Requisito non scritto
- **Definizione**: Il checker richiede uno stato, un valore o un dettaglio che **non è scritto** nella
  consegna e non ne segue in modo univoco; lo stato dell'agente rispetta la consegna così come è
  scritta e manca solo quel requisito.
- **Obbligo**: riportare in `requisito_non_scritto` il requisito del checker (citazione o parafrasi
  breve dalla specifica dell'evaluator) e, in `note`, perché non è deducibile dal testo.
- **Esempi**: nome file o percorso imposto dal checker e non indicato; chiave di configurazione
  specifica fra più modi validi; ordinamento o formato non dichiarato.
- **Distinzione da OBS-1**: in OBS-1 il requisito è scritto e cambia solo la forma; in OBS-2 il
  requisito stesso manca dalla consegna.

### OBS-3 — Stato prodotto errato o incompleto
- **Definizione**: L'agente ha agito e lo stato finale osservato **non** soddisfa un requisito scritto
  (valore, formula, formattazione, elemento mancante o in più, modifica sul bersaglio sbagliato).

### OBS-4 — Lavoro non persistito
- **Definizione**: Il risultato è visibile a schermo (traiettoria o `final.png`) ma non è nello stato
  che viene letto: file non salvato, salvato altrove o in altro formato, impostazione non scritta su
  disco, applicazione chiusa senza conferma.

### OBS-5 — Nessun tentativo efficace / rinuncia
- **Definizione**: L'agente non arriva a modificare lo stato: zero o pochissimi passi, dichiarazione
  `FAIL`/infattibile, o `DONE` senza azioni pertinenti, **in assenza** di un blocco d'ambiente
  osservabile.

### OBS-6 — Blocco d'ambiente osservabile
- **Definizione**: L'evidenza mostra un impedimento esterno all'agente che rende il completamento
  materialmente impossibile o non verificabile: sito bloccato o irraggiungibile, applicazione che non
  si avvia o non renderizza, dipendenza mancante, errore del tool `computer` o dell'harness.

### OBS-7 — Non osservabile
- **Definizione**: L'evidenza disponibile **non basta** a stabilire lo stato finale rispetto alla
  consegna (es. niente `final.png`, niente `final_state/`, nessun artefatto salvato, ultimo screenshot
  della traiettoria non pertinente). Si usa quando nessuna delle classi 1–6 può essere sostenuta
  dall'evidenza, non come scelta di comodo nei casi incerti (per quelli: `obs_confidenza = bassa`).

---

## Regola di Precedenza
Applicare in quest'ordine e fermarsi alla prima classe sostenuta dall'evidenza:
1. Evidenza insufficiente per decidere → **OBS-7**.
2. Impedimento esterno osservabile → **OBS-6**.
3. Nessuna modifica di stato pertinente → **OBS-5**.
4. Risultato visibile ma non nello stato letto → **OBS-4**.
5. Manca solo un requisito non scritto nella consegna → **OBS-2**.
6. Requisito scritto soddisfatto, rifiutato per la forma → **OBS-1**.
7. Altrimenti → **OBS-3**.

## Colonne di `OBS_ANNOTATION_FORM.csv`
| colonna | contenuto |
|---|---|
| `case_id`, `task_id`, `app`, `run_dir` | identificativi, già presenti, non modificare |
| `obs_classe` | una fra `OBS-1` … `OBS-7` |
| `obs_evidenza_decisiva` | una o più fra `final_png`, `final_state`, `eval_artifacts`, `screenshot_traiettoria`, `agent_output`, `eval_json`, `spec_evaluator`, separate da `;` |
| `obs_confidenza` | `alta` / `media` / `bassa` |
| `requisito_non_scritto` | obbligatorio se `OBS-2`, altrimenti vuoto |
| `note` | libero |
