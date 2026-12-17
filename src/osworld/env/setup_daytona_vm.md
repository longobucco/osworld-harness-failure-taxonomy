# Operatore esterno: run Astra su un secondo account Codex + Daytona

Scenario: una persona con un proprio account Codex già collegato a Daytona (la stessa
che ha fornito la `DAYTONA_API_KEY`) esegue un gruppo di run Astra sulla sua macchina,
usando l'harness nativo di questo repo — non un client leggero, non un'azione pilotata
a mano. Risultato: run identici ai nostri per strumentazione e protocollo, senza
sovrapposizioni con la coda locale.

## 1. Pin esatto (da copiare esattamente, non riformulare)

- **Branch e commit**: `osworld-experiments` @ `c925d62cfbdc970f79090e3df0ad3cbd1caf0bae`
- **Immagine guest** (`pkgfix3`, da `config.py` → `SUFFIX_IMAGES`, mai `:latest`):
  `ghcr.io/longobucco/osworld-ab@sha256:5d319f5fe0f6c8cfa9b5563a061fd373bac8280f35f11ccbbf39ac043b32533e`
  Se il pannello non accetta `@sha256` diretto, usare il tag `pkgfix3-20261019` (stesso
  digest) — non un tag più recente.
- **Codex CLI**: `codex-cli 0.153.4` (stessa versione, l'action space del tool può
  cambiare tra versioni)
- **Gruppo assegnato**: `astra code controls` — 20 task × 3 run, 17 ancora mancanti su
  6 task (`030eeff7`, `15aece23`, `0326d92d`, `21760ecb`, `121ba48f`, `734d6579`).
  Nessun altro gruppo: in particolare non `heldoutP` (risultato primario, resta solo
  sulla linea locale).

## 2. Setup sulla loro macchina

```bash
git clone <url repo> && cd agentic-qa
git checkout c925d62cfbdc970f79090e3df0ad3cbd1caf0bae
python3 -m venv .venv && .venv/bin/pip install -r benchmarks/osworld/requirements.txt
export DAYTONA_API_KEY=<la loro chiave>
codex login   # con il loro account Codex, CLI 0.153.4
```

Non serve altro: niente sandbox creata a mano dal pannello, niente `controller.py` a
parte — `phase3.py` crea e pilota la sandbox da solo (immagine pinnata sopra), con lo
stesso codice che genera `commands.jsonl`, il conteggio step e la cattura di stato
finale (V1) dei nostri run.

## 3. Lancio

```bash
.venv/bin/python -m benchmarks.osworld.phase3 run astra code controls
```

I run già giudicati vengono saltati automaticamente; lancia solo i 17 mancanti sui 6
task sopra. Non rilanciare altri gruppi oltre a questo.

## 4. Coordinamento (per evitare sovrapposizioni)

- **Prima che partano**: commentare la riga `astra code controls` in `docs/phase3/queue.txt`
  così il driver locale non ci lavora in parallelo sullo stesso slot.
- **Mentre girano**: nessuna altra condizione da verificare — è l'unico gruppo toccato
  da entrambe le parti, ed è escluso da un lato.
- **A fine run**: rimettere la riga in `queue.txt` (o lasciarla, verrà saltata se già
  completa).

## 5. Rientro dei risultati

Ci rimandano la cartella intera:

```
benchmarks/osworld/results/agent_computer_gpt6astra_max_codex01534_pkgfix3_code_official/
```

(solo le sottocartelle dei 6 task sopra). La si copia nello stesso path nel repo
principale — nessuna rinomina, nessun merge manuale di file singoli.

**Verifica dopo il merge**: confermare che i 6 task abbiano 3/3 run giudicate ciascuno
e nessuna cartella `run_N` duplicata (lo stesso controllo usato nel recap giornaliero,
da `eval.json` contro `benchmarks/osworld/data/phase3_sets.json`).

## 6. Da registrare in `EXPERIMENTS.md` / calendario

Una riga, stesso stile della nota sui due account Claude: run eseguiti, gruppo, commit,
digest immagine, account/Daytona key indipendenti, data del merge, esito della verifica
del punto 5. Senza questa riga i run non sono tracciabili come deviazione dichiarata.
