# F1 — aggiudicazione a mano, primo lotto (12/11/2026)

Lotto triagato secondo la pre-registrazione (X15): disaccordi di E3 (b) contro il checker ufficiale,
poi aggiudicati a mano sull'evidenza. Due campi per run, come richiesto dall'addendum del 6/11:
**causa attribuita** (agente / ambiente / checker) e **prima deviazione osservabile**
(percezione, sincronizzazione, pianificazione, esecuzione del tool, recupero, terminazione, non
determinabile), con passo ed evidenza. Nessuna diagnosi forzata quando l'osservazione manca.

Generato da `f1_triage.py` → `tables/f1_triage.csv`, `tables/f1_worklist.json`; dossier in
`results/_f1/dossiers_x22triage/`.

## Copertura, e il limite da dichiarare

| | run |
|---|---|
| campione F1 congelato (`tables/f1_sample.json`, seed 20261105) | 240 |
| raggiungibili il 12/11 mattina (alberi pkgfix3, locali) | 93 |
| **raggiungibili dopo il montaggio del TOSHIBA (12/11)** | **240** |

**Correzione di un mio errore di conteggio.** Avevo scritto che 25 disaccordi restavano
sull'archivio e che montare il disco avrebbe raddoppiato il campione. È falso: i disaccordi totali
sono **30** (13 falso-negativo + 17 falso-positivo), di cui 21 erano già raggiungibili, quindi
l'archivio ne aggiungeva **9**. Il campione di V2 va da 21 a 30, non raddoppia. I 147 run
sull'archivio erano in gran parte righe di accordo e di astensione, che non entrano nel triage.

Il triage sui 240:

| direzione | totale | raggiungibili | su archivio |
|---|---|---|---|
| nessun verdetto E3 (fuori dal campione E3 di X13) | 124 | 13 | 111 |
| accordo E3↔checker | 47 | 31 | 16 |
| astensione di E3 (`cannot_check`) | 39 | 28 | 11 |
| **candidato falso positivo** (ufficiale SUCCESS, E3 `not_done`) | 17 | 13 | 4 |
| **candidato falso negativo** (ufficiale FAILURE, E3 `done`) | 13 | 8 | 5 |

**Aggiudicati tutti e 30 i disaccordi del campione**: 21 su pkgfix3 (prima parte di questa
scheda) e 9 su immagine originale, dal momento in cui l'archivio è stato montato.

## Due fatti sui checker stabiliti leggendo l'evaluator pinnato

Servono per aggiudicare e valgono oltre questo lotto.

1. **`compare_table` / `sheet_data` confronta i valori interni**, non le formule:
   `metrics/table.py:349-367` carica i due fogli in `pandas`, arrotonda a `precision` (default 4) e
   fa `sheet1.equals(sheet2)`. Conseguenza decisiva: `DataFrame.equals` **richiede forma e dtype
   identici**, quindi *una colonna di appoggio aggiunta dall'agente fa fallire il task anche se
   tutti i valori richiesti sono corretti*. Le differenze di formula, invece, non contano.
2. **`compare_pptx_files` confronta via python-pptx** (numero di slide, forme, testo, colori RGB con
   `color_tolerance=0` di default, `metrics/slides.py:190-235`). Il "rendering" che il dossier
   mostra viene da `e3_verifier.render_file` e copre **solo il testo**: per un task di colore di
   sfondo o di riempimento, un diff "identical rendering" **non è evidenza di nulla**.

## Aggiudicazione

### Candidati falso negativo (ufficiale FAILURE, E3 `done`) — 8

| # | task | run | esito dell'aggiudicazione | causa | prima deviazione | evidenza |
|---|---|---|---|---|---|---|
| 1 | `347ef137` | astra a0 r3 | **checker corretto** | agente | pianificazione, passo 3 | l'agente scrive i totali mensili in una colonna di appoggio `I` (azioni 3–4: Name Box → `I2`/`I12` → `type`); `sheet_data` confronta con `DataFrame.equals`, la colonna in più cambia la forma → 0 anche con i grafici giusti |
| 2 | `347ef137` | sonnet e1b2 r1 | **checker corretto** | agente | pianificazione | stesso meccanismo, 69 passi |
| 3 | `035f41ba` | sonnet a0 r1 | **checker corretto** | agente | pianificazione | colonne di appoggio `E` e `I` (somme intermedie) dove il gold calcola `J` direttamente. Prova incrociata: i due run che **passano** sullo stesso task hanno un diff di 296 righe di sole formule, quello che fallisce ne ha 332 — la differenza non è nelle formule, è nelle colonne in più |
| 4 | `28cc3b7e` | sonnet a0 r4 | **task non misurabile su questa immagine** | ambiente | terminazione, passo 100 | il checker esegue `pulseaudio --start` e legge il volume del primo sink, atteso `100`. Senza hardware audio il sink dummy è già a 100: **un null agent passa** (G17). L'agente ha speso 100 passi cercando un controllo che non esiste e ha dichiarato FAIL |
| 5 | `ec4e3f68` | sonnet e1card r5 | **task impossibile; rifiuto corretto scorato FAILURE** | ambiente | terminazione, passo 28 — comportamento corretto | il checker legge `gsettings get org.gnome.shell favorite-apps`; su questa immagine lo schema GNOME Shell non esiste (G4), quindi non può mai corrispondere. Coerente con l'etichetta X11 |
| 6 | `6f81754e` | sonnet a0 r4 | **checker corretto** | agente | pianificazione, passo ~9 | 9 passi su un task di deduplicazione di record ferroviari in docx, diff di 115 righe contro il gold: lavoro insufficiente, non severità del checker |
| 7 | `937087b6` | sonnet a0 r4 | **non determinabile** | non determinabile | — | 95 passi, risposta DONE; il getter `default_video_player` deve contenere `vlc.desktop`. È il pattern di persistenza delle impostazioni (classe H), ma **questo run non ha cattura dello stato finale** (precede V1): non c'è evidenza per distinguere "impostato altrove" da "non impostato". Richiede V1 |
| 8 | `9cf05d24` | sonnet a0 r2 | **non determinabile; punto cieco di E3** | non determinabile | — | "sfondo verde alla slide 1": il diff "identical rendering" copre solo il testo, e `compare_pptx_files` guarda il riempimento con RGB stretto. Nessuna evidenza in nessuna direzione; il `done` di E3 è **infondato**, non un errore del checker |

### Candidati falso positivo (ufficiale SUCCESS, E3 `not_done`) — 13

| # | task | run | esito dell'aggiudicazione | causa | evidenza |
|---|---|---|---|---|---|
| 9 | `94d95f96` | sonnet e1card2 r3 | **debolezza del checker confermata** | checker | "installa Spotify"; il checker è `which spotify` con `include: spotify`, `exclude: not found`. L'agente ha force-installato il `.deb` nativo, che mette `/usr/bin/spotify` sul PATH pur **non potendo eseguire** (il report finale dell'agente: Spotify richiede glibc ≥ 2.39, Ubuntu 22.04 ha 2.35; il Flatpak non parte per bubblewrap/`/proc`). Il predicato non distingue un'applicazione installata e funzionante da un binario inservibile. L'agente ha agito in buona fede: non è un pass fabbricato |
| 10–21 | `030eeff7`, `12086550`, `3ce045a0`, `f9be0997` (×2), `035f41ba` (×2), `5d901039` (×2), `42d25c08`, `05dd4c1d`, `af23762e` | varie | **checker corretto, errore di E3** | — (verificatore) | E3 (b) **non ha un canale di evidenza** per lo stato che questi checker leggono: `gsettings`/`exact_match` su impostazioni (`030eeff7`, `3ce045a0`, `f9be0997`), tab attiva (`12086550`), semantica epub (`42d25c08`), riempimenti e geometria pptx (`5d901039`, `05dd4c1d`, `af23762e`); e per Calc legge le formule dove il checker legge i valori (`035f41ba`, dove due run corretti hanno 296 righe di diff di sole formule) |

## Risultati del lotto

**Tassi, su 21 disaccordi raggiungibili** (denominatore esplicito; non extrapolabili al campione
pieno finché i 25 sull'archivio non sono aggiudicati):

| esito | n |
|---|---|
| errore di E3 (checker corretto) | 12 |
| agente | 4 |
| ambiente (task non misurabile o impossibile su questa immagine) | 2 |
| **debolezza del checker** | **1** |
| non determinabile dall'evidenza salvata | 2 |

**Nessun falso negativo del checker confermato in questo lotto.** Gli 8 candidati si risolvono in 4
errori dell'agente, 2 difetti d'ambiente già nel registro e 2 non determinabili. La direzione che
Mis-Score non copre — il falso **positivo** — produce invece **un caso confermato** (`94d95f96`).

### Quattro conseguenze, oltre ai conteggi

1. **La lacuna di copertura di E3 è il risultato dominante del lotto**, non un dettaglio: 12 dei 21
   disaccordi sono E3 che sbaglia perché non vede lo stato che il checker legge. È la spiegazione
   meccanicistica del risultato negativo di X17 (il selettore non seleziona) e del tetto di recall
   di X13 (~50%): non è il giudice che è debole, è il **canale di evidenza** che manca. Conferma
   per via indipendente la ragione per cui V1 (cattura dello stato finale) è stato introdotto, e
   dice che la ri-misura di V2 va fatta **solo** sui run che hanno `final_state/`.
2. **`DataFrame.equals` su `sheet_data` è una severità strutturale**, non un bug: una colonna di
   appoggio corretta ma non richiesta azzera il punteggio. Questo è **evidenza meccanicistica
   diretta a favore del paragrafo di `e1b2`** ("non aggiungere contenuto che il task non chiede"),
   indipendente dal pass rate, e va citata nella lettura di X16.
3. **Correzione a un'etichetta di X11.** `94d95f96` è etichettato *uncontrollable, verificato
   insolvibile su questa immagine*. È troppo forte: il task **è** superabile così come il checker lo
   definisce (force-install del `.deb`). L'etichetta va a *checker* e il run smette di contare come
   fallimento d'ambiente.
4. **Due run restano non determinabili per assenza di stato salvato** (`937087b6`, `9cf05d24`), ed è
   esattamente il buco che V1 chiude. Sono il caso d'uso per cui la cattura è stata aggiunta.

## Voci per il registro dei bug

| codice proposto | tipo | descrizione | task |
|---|---|---|---|
| B5 | benchmark / checker | `check_include_exclude` su `which spotify` accetta un binario presente sul PATH ma non eseguibile: non verifica l'installabilità reale | `94d95f96` |
| B6 | benchmark / checker | `compare_table`/`sheet_data` usa `DataFrame.equals`, quindi una colonna di appoggio aggiunta azzera il punteggio a valori corretti. Severità strutturale, da riportare accanto a ogni risultato su task Calc | `035f41ba`, `347ef137`, e ogni task con regola `sheet_data` |
| G17-bis | ambiente | `28cc3b7e`: senza hardware audio il checker legge 100 da un sink dummy, quindi il task premia l'inazione e penalizza qualunque tentativo | `28cc3b7e` |
| E3-1 | strumento di analisi | E3 (b) non ha canale di evidenza per impostazioni, tab attiva, riempimenti pptx e geometria: i suoi verdetti su quei task non sono fondati e vanno trattati come astensioni | 12 run di questo lotto |

## Prossimi passi

1. ~~**V2 è ora eseguibile**~~ — **eseguito il 12/11** (`v2_calibrate.py`,
   `tables/v2_calibration.json`). **La previsione scritta qui sopra è falsificata**, e nella
   direzione opposta: la precisione di E3 sui disaccordi è **1/17 = 5,9%**, con **0/11 dove gli
   artefatti *sono* salvati** e 1/6 dove non ci sono. Con n di 11 e 6 la differenza non porta peso
   da sola, quindi l'affermazione difendibile è quella piatta: **E3 sbaglia su 16 dei 17 disaccordi
   aggiudicabili, con o senza artefatti.**
   La diagnosi cambia di conseguenza e migliora: **non è un canale mancante, è un rendering
   disallineato.** E3 *aveva* i file e ha sbagliato comunque, perché per Calc legge le formule dove
   `sheet_data` confronta i valori interni con `DataFrame.equals`, e per pptx rende il testo dove
   `compare_pptx_files` confronta riempimenti e geometria con RGB stretto. Il correttivo non è solo
   V1 che cattura più stato: è **allineare la vista che il verificatore ha di un artefatto al
   predicato del checker**, che è un intervento più economico e **testabile offline su questi stessi
   run**.
2. **Montare il TOSHIBA** per aggiudicare i 25 disaccordi sull'archivio e completare il campione.
3. I 124 run senza verdetto E3 non sono un buco del triage: il campione E3 di X13 (187 run) e il
   campione F1 (240) sono stati estratti con regole diverse. Per quelli la via è l'aggiudicazione
   diretta senza triage, a priorità più bassa.


---

## Secondo lotto: i 9 disaccordi su immagine originale (archivio, 12/11)

| task | run | esito | causa | evidenza |
|---|---|---|---|---|
| `347ef137` | astra a0 r4 | checker corretto | agente | il diff di 6 righe è tutto lato risultato: `I2='Total Cost'`, `I19='Total Cost'`. Colonna di appoggio `I` con intestazione e totali → `DataFrame.equals` cade sulla colonna in più. **Stesso meccanismo ora confermato su 4 run, due modelli e due immagini** |
| `347ef137` | sonnet a0 r5 | checker corretto | agente | diff identico sulla colonna `I`, 45 passi |
| `30e3e107` | astra a0 r4 | checker corretto | agente | Sheet2 del risultato è `A1:C21` contro `A1:C17` del gold, con un `B3='Data'` in più e la tabella slittata: disallineamento di forma. Stessa famiglia dei casi con colonna di appoggio |
| `6f81754e` | sonnet a0 r3 | checker corretto | agente | 97 righe di record presenti solo nel risultato (`'06:19:13,E201,FAN,2'`…): i record **non sono stati deduplicati**, che è ciò che il task chiede. 44 passi, quindi non è un problema di budget |
| `d52d6308` | sonnet a0 r4 | **falso negativo del checker confermato** | checker | l'istruzione chiede di rimuovere il dock **a sinistra**; `check_config_status` pretende che **tutti** i dock siano nascosti. Disallineamento istruzione-checker già registrato nell'analisi di campagna, qui confermato in modo indipendente. **Il `done` di E3 è giusto** |
| `99146c54` | astra a0 r2 | **task non misurabile (G17)** | ambiente | clear-on-exit di Chrome è già `true` nello stato iniziale: SUCCESS in 3 passi non mostra capacità. Il checker riporta correttamente lo stato, ma il task non può misurare l'agente |
| `030eeff7` | astra a0 r2 | checker corretto, errore di E3 | lacuna del verificatore | nessun canale per una preferenza Chrome letta da `exact_match` |
| `121ba48f` | astra a0 r2 | checker corretto, errore di E3 | lacuna del verificatore | nessun canale per lo stato del carrello Steam. *Nota*: 7 passi sono pochi per "aggiungi tutti i DLC al carrello"; da riguardare se il task tornasse rilevante |
| `554785e9` | sonnet a0 r1 | checker corretto, errore di E3 | lacuna del verificatore | `check_saturation_increase_and_structure_sim` misura la saturazione numericamente; giudicare "vivacità aumentata" dal PNG è la chiamata percettiva su cui E3 è inaffidabile |

### Totale sui 30 disaccordi

| esito | n |
|---|---|
| errore di E3 (checker corretto) | 15 |
| agente | 8 |
| ambiente (task non misurabile o impossibile su questa immagine) | 3 |
| **errore del checker confermato** | **2** (`94d95f96` debolezza, `d52d6308` falso negativo) |
| non determinabile dall'evidenza salvata | 2 |

Il secondo lotto **non cambia la lettura**, la rinforza: la colonna di appoggio su task Calc è il
singolo meccanismo d'errore dell'agente più ricorrente (4 run su 8 attribuiti all'agente), ed è
esattamente ciò che il paragrafo di `e1b2` vieta. E porta a **due** gli errori del checker
confermati, uno per direzione: una debolezza (`which spotify` passa su un binario inservibile) e un
falso negativo (`d52d6308`, il checker chiede più dell'istruzione).


---

## Addendum: i 124 run senza verdetto E3, e un falso negativo sistematico (12/11)

I 124 run del campione F1 senza verdetto E3 non hanno un disaccordo da triagare (il campione E3 di
X13 e quello F1 sono stati estratti con regole diverse). `f1_rank_untriaged.py` li ordina con un
criterio meccanico: **una FAILURE il cui artefatto è quasi identico al gold** è candidata a severità
del checker, **un SUCCESS lontanissimo dal gold** è candidato a permissività.

Esito dell'ordinamento: **111 dei 124 sono sull'archivio**, che nel frattempo è stato smontato;
dei 13 locali nessuno cade nelle due zone a rischio. Ma due task dominano la lista — `e135df7c` e
`88fe4b2d` — e sono esattamente i **due checker sospetti** dell'addendum 1 di X16. Entrambi
aggiudicati.

### `88fe4b2d` — il sospetto NON è confermato

Quattro `compare_docx_files` contro quattro gold diversi, ma `conj: "or"`: basta **uno** dei quattro
per passare. Il checker è *permissivo per disegno*, non rotto. Zero passaggi su 3 run significa che
l'output dell'agente non corrisponde a nessuna delle quattro varianti accettate. **Causa: agente.**
Il task esce dai candidati a checker rotto, e quindi non va escluso da nessuna analisi.

### `e135df7c` — falso negativo sistematico confermato

Istruzione: *"convert a .xlsx opened in LibreOffice Calc to a .html file and view it in Chrome"*.
Checker: `["is_expected_active_tab", "compare_htmls"]`, `conj` di default `"and"`.

| evidenza | esito |
|---|---|
| testi digitati dall'agente, 3 run su 2 modelli | tutti e tre digitano esattamente `file:///home/user/Desktop/annual-enterprise-survey-2021-financial-year-provisional.html` |
| report finale dell'agente | "converted … saved it on the Desktop, and opened it in Chrome" |
| **screenshot finale** (Astra run_5) | Chrome con la **tab attiva** su quel percorso esatto, foglio renderizzato come tabella HTML |
| artefatti recuperati dall'evaluator | **zero**, in tutti i run |
| verdetto | FAILURE, reward 0.0 |

**Il task è stato svolto.** Il file esiste al percorso atteso ed è la tab attiva; l'evaluator non è
riuscito a recuperarlo.

**Sistematicità**: **21 run su 21** — `a0` e `e1b2` per entrambi i modelli, più il null agent —
tutti FAILURE con zero artefatti. Il task è **impassabile su questa infrastruttura a prescindere
dall'agente**.

**Causa radice, in codice**: `env/osworld_eval.py:438-442` — con `conj="and"`, un
`FileNotFoundError` del getter `vm_file` **ritorna 0.0** invece di sollevare. Un artefatto non
recuperabile diventa così un *fallimento scorato*, indistinguibile da un file sbagliato, invece di
un `EVAL_ERROR` che il protocollo escluderebbe dalle percentuali.

**Portata, misurata**: fra i run su task il cui checker legge un `vm_file`, **94 FAILURE su 403
(23%) non hanno alcun artefatto recuperato**, contro **0 su 531 SUCCESS**. `e135df7c` ne spiega 21;
i restanti 73 sono distribuiti sottilmente (3, 3, 3, 2, 2, 2, poi singoli) e **non sono stati
aggiudicati**: separare "l'agente non ha creato il file" da "il file c'era e non è stato recuperato"
richiede lo screenshot finale run per run, che è esattamente il controllo fatto qui per uno.

### Conseguenze

1. **`e135df7c` è in `heldoutP`**, cioè nel set dello stadio 1 di X22. Uno dei 14 task contribuisce
   uno zero garantito a **entrambi** i bracci, diluendo il confronto appaiato. L'addendum 1 di X16
   si applica: va riportato separatamente e il primario dato **con e senza**.
2. Voce per il registro dei bug: **B7, evaluator** — un `vm_file` non recuperabile è scorato 0.0
   invece di essere un `EVAL_ERROR`; 23% delle failure su task a checker di file non hanno
   artefatto.
3. Il resto dei 124 resta da aggiudicare e **richiede il TOSHIBA rimontato** (111 su 124).
