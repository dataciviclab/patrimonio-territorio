# Contribuire a `patrimonio-territorio`

Repo multi-dataset del Lab sul censimento MEF degli immobili pubblici,
detenzioni e enti (snapshot 2023). Il motore della pipeline vive in `toolkit`;
qui vivono config, SQL, preprocess, dashboard e test.

## Comandi

```bash
make check       # preflight config (rete) + sintassi SQL
make run-all     # support → dataset → compose (RAW → CLEAN → MART)
make run/<slug>  # un solo dataset (es. make run/mef-patrimonio-immobili)
make run-raw|run-clean|run-mart
make seeds       # support dataset
make compose     # compose dataset
make test        # pytest tests/ dashboard/tests/
make lint        # ruff check .
make batch-all + make run-batch STEP=all|raw|clean|mart
make clean       # pulisci output locali
```

Variabili: `YEARS=latest` (o lista `2023`, vuoto = tutti) e `STEP`.

## Struttura

```
datasets/<slug>/
├── dataset.yml       contratto pipeline
├── preprocess.py     solo per fonti script (immobili, detenzioni)
├── sql/clean.sql     RAW → CLEAN (macro standard toolkit)
├── sql/mart_*.sql    CLEAN → MART (1 file = 1 tabella)
├── README.md / notes.md
dashboard/            Streamlit + lab-connectors
docs/                 overview, sources, data dictionary, decisions
tests/                contract test + regressioni
dashboard/tests/      smoke pagine
registry/             registry.json (generato)
support/ compose/     anagrafiche e derivati (vuoti al momento)
```

## Standard

- [docs/contributing.md](docs/contributing.md) — guida locale
- [docs/decisions.md](docs/decisions.md) — decisioni dati/dashboard
- [docs/lab_links.md](docs/lab_links.md) — policy e riferimenti Lab
- [.github](https://github.com/dataciviclab/.github) — policy organizzative
- [toolkit](https://github.com/dataciviclab/toolkit) — CLI e contratti motore
