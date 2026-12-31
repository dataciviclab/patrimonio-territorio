# Patrimonio Pubblico Italia — Mappa del patrimonio immobiliare delle PA

[![check](https://github.com/dataciviclab/patrimonio-territorio/actions/workflows/check.yml/badge.svg)](https://github.com/dataciviclab/patrimonio-territorio/actions/workflows/check.yml)

**3,25 milioni di immobili pubblici censiti dal MEF: quanto è utilizzato, quanto è inutilizzato e chi lo detiene?**

Questo repository raccoglie il **censimento MEF degli immobili pubblici
italiani**, le **detenzioni a favore di terzi** e l'anagrafe degli **enti**
obbligati alla comunicazione. I dati sono puliti,
georiferiti e pubblicati come parquet interrogabili; la dashboard Streamlit
permette di esplorarli per territorio e per ente.

- **Stato:** beta
- **Copertura:** 2023 (snapshot MEF; il 2022 non è incluso nella config attuale)
- **Unità di analisi:** immobile/dichiarazione (record-level), detenzione, ente

## Dataset

| Slug | Cosa contiene | Anni | Righe clean |
|---|---|---|---:|
| [`mef-patrimonio-immobili`](datasets/mef-patrimonio-immobili/) | Censimento immobili pubblici: ubicazione, utilizzo, vincoli, superficie, natura | 2023 | 3.257.044 |
| [`mef-patrimonio-detenzioni`](datasets/mef-patrimonio-detenzioni/) | Detenzioni a favore di terzi: tipo, canone, decorrenza, soggetto ricevente | 2023 | 564.003 |
| [`mef-patrimonio-enti`](datasets/mef-patrimonio-enti/) | Anagrafe enti e stato di adempimento al censimento | 2023 | 11.326 |

Schema e definizioni: [`docs/data_dictionary.md`](docs/data_dictionary.md) ·
fonti: [`docs/sources.md`](docs/sources.md) · decisioni:
[`docs/decisions.md`](docs/decisions.md).

Support e compose vivono in `support/` e `compose/` (vuoti in questo repo al
momento); la struttura è quella standard multi-dataset del Lab.

## Numeri chiave (2023, clean pubblicato)

- **21,1%** degli immobili è **non utilizzato** (688.184 beni);
- **3.257.042** immobili su 3.257.044 hanno coordinate (99,9999%;
  2 record senza lat/lon nella fonte);
- superficie di riferimento complessiva: **36.067,6 km²** (somma di
  `superficie_riferimento_mq`);
- **Basilicata** ha il **46,4%** di immobili non utilizzati,
  **Emilia-Romagna** il **7,8%**;
- **564.003** detenzioni verso terzi, **€1.970.134.651** di canoni annui
  (≈ €1,97 mld);
- **11.326** enti censiti, **7.738** hanno inviato la comunicazione (su
  10.449 obbligati, 74,1%);
- il campione 2023 copre 20 regioni, 107 province e 7.866 comuni.

## Domande civiche

- Quali regioni e comuni concentrano gli immobili pubblici inutilizzati?
- Quanto reddito generano le detenzioni a favore di terzi e a quali soggetti?
- Quali tipi di bene sono più inutilizzati o vincolati?
- Quanto è completa la comunicazione degli enti al censimento MEF?

## Dashboard

Streamlit con 5 pagine:

- **Panoramica** — KPI nazionali, stato d'uso, tipologie, ranking regioni;
- **Mappa** — immobili del comune selezionato con filtri tipo/utilizzo;
- **Territorio** — coropleta e ranking regionale;
- **Detenzioni** — canoni, tipologie, finalità, soggetti riceventi;
- **Query SQL** — query libera sui dataset.

## Accesso ai dati

- **MCP del Lab**: `find(...)`, `explore(slug)`, `gcs_query(slug, sql)`;
- **GCS**: `gs://dataciviclab-clean/patrimonio_territorio/` (clean) e
  `gs://dataciviclab-mart/patrimonio_territorio/` (mart);
- **locale**: `out/data/<layer>/<dataset>/<anno>/` dopo `make run-all`.

## Sviluppo

```bash
pip install -e ".[dev,pipeline,dashboard]"
make check          # preflight config (rete)
make run-all        # support → dataset → compose (RAW → CLEAN → MART)
make test           # pytest su tests/ e dashboard/tests/
make lint           # ruff
make dashboard      # Streamlit locale
```

Comandi per dataset: `make run/<slug>`, `make status/<slug>`,
`make run-raw|run-clean|run-mart`, `make batch-all` + `make run-batch`.

## Fonti e licenza

- **Fonte**: MEF — Dipartimento dell'Economia, Censimento immobili pubblici PA
  (art. 2 c. 222 L. 191/2009)
- **Licenza dati**: CC BY 4.0 (MEF); **codice**: MIT.

Questo progetto fa parte di [DataCivicLab](https://github.com/dataciviclab).
