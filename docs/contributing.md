# Contributing

Guida rapida per lavorare sul repo `patrimonio-territorio`. Le policy comuni
del Lab stanno in `.github`; qui c'è solo il minimo locale.

## Setup

- Python 3.12 e accesso al repo; lavora dalla root.
- `pip install -e ".[dev,pipeline,dashboard]"` per test, pipeline e dashboard.
- Il motore della pipeline è il repo `toolkit` (CLI esterna); qui vivono
  config, SQL, preprocess e dashboard.

## Test e verifica

```sh
make test       # pytest tests/ dashboard/tests/ -v
make lint       # ruff check .
make check      # preflight config + raggiungibilità fonti (rete)
make run-all    # support → datasets → compose (RAW → CLEAN → MART)
```

I test non verificano il toolkit: controllano il contratto della repo
(config/SQL/path/mart), le regressioni note (flag `Sì`, preprocess
detenzioni, query dashboard) e la compilazione delle pagine Streamlit.

## Comandi canonici

- `make run/<slug>` (es. `make run/mef-patrimonio-immobili`)
- `make status/<slug>`
- `make seeds` / `make compose`
- `make run-raw|run-clean|run-mart` — richiedono input layer in locale
- `make batch-all` + `make run-batch STEP=all|raw|clean|mart`
- `make run-all YEARS=latest` oppure `YEARS=2023`
- `make dashboard` — Streamlit locale

## Dove scrivere cosa

- `datasets/<slug>/dataset.yml`, `sql/`, `preprocess.py` — contratto e
  trasformazioni
- `docs/sources.md`, `docs/decisions.md`, `docs/data_dictionary.md` — fonti,
  decisioni e schema
- `tests/` — contract test e regressioni; `dashboard/tests/` — smoke dashboard
- `registry/registry.json` — generato da `make registry-write` / pipeline,
  non si modifica a mano

## Pubblicazione

Dopo il merge la pipeline fa sync su GCS (`patrimonio_territorio/` clean e
mart) e apre una PR di aggiornamento registry. I fix ai dati (SQL/preprocess)
devono essere verificati con rerun locale e `validate` prima della PR.
