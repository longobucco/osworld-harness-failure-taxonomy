# Chiusura benchmark A0/H1

Fotografia operativa del 2026-12-10T12:30+01:00. Aggiornare al congelamento finale con il registro Toshiba e verificare la corrispondenza con il registro locale.

Manifest SHA-256: `967421c48a0ef35dd922633a49488f62dd4ea448753a50f974f55830b7cd91fe`.

Coppie complete: **220/361**. Episodi validi: **441**.

| Applicazione | Previste | Complete | Copertura | Quarantena | Un solo episodio valido fuori quarantena | Senza episodi validi fuori quarantena |
|---|---:|---:|---:|---:|---:|---:|
| base_setup | 11 | 7 | 63.6% | 1 | 0 | 3 |
| chrome | 65 | 38 | 58.5% | 1 | 0 | 26 |
| gimp | 32 | 16 | 50.0% | 1 | 0 | 15 |
| libreoffice_calc | 73 | 47 | 64.4% | 0 | 0 | 26 |
| libreoffice_impress | 51 | 31 | 60.8% | 1 | 0 | 19 |
| libreoffice_writer | 31 | 21 | 67.7% | 0 | 0 | 10 |
| multiapps | 13 | 11 | 84.6% | 0 | 0 | 2 |
| os | 31 | 19 | 61.3% | 0 | 0 | 12 |
| thunderbird | 20 | 11 | 55.0% | 0 | 1 | 8 |
| vlc | 4 | 3 | 75.0% | 0 | 0 | 1 |
| vscode | 30 | 16 | 53.3% | 0 | 0 | 14 |

## Quarantene autorizzate

- Coppia 43 · base_setup · efcf0d81-0835-4880-b2fd-d866e8bc2294 · 0 episodi validi conservati.
- Coppia 83 · chrome · f3977615-2b45-4ac5-8bba-80c17dbe2a37 · 0 episodi validi conservati.
- Coppia 154 · libreoffice_impress · 73c99fb9-f828-43ce-b87a-01dc07faa224 · 0 episodi validi conservati.
- Coppia 157 · gimp · 2a729ded-3296-423d-aec4-7dd55ed5fbb3 · 0 episodi validi conservati.

## Incidente aperto

- Coppia 225 H1. Il valutatore ha restituito EVAL_ERROR senza eval_state. Pillow ha rifiutato il file background.png del riferimento gold. L’episodio A0 valido è conservato. Coppia incompleta, in revisione e fuori dalle quarantene autorizzate.

## Congelamento e analisi

- Al limite di raccolta già configurato, registrare ultimo episodio, motivo di arresto, quota, hash di schedule e manifest, e ricevute di quarantena.
- Contare un contrasto solo quando entrambi gli episodi sono validi. Conservare gli episodi singoli e i tentativi invalidi e riportarli fuori dal denominatore appaiato.
- Applicare il piano statistico congelato alle coppie valide, dichiarare copertura e limiti di generalizzazione ai 361 task. Riportare E2 a parte.
