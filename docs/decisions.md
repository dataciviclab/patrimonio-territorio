# Decision log

## D-001 — Fonte unica MEF e licenza

- decisione: tutti e tre i dataset derivano dal Censimento immobiliare MEF
  (`source_id: mef_de`), pubblicato con licenza CC BY 4.0; codice repo MIT.
- motivo: le tre tabelle sono lo stesso censimento visto da immobili,
  detenzioni ed enti; un'unica fonte permette join su `id_bene` e CF.

## D-002 — Grano record-level e nessuna PK artificiale

- decisione: `mef_patrimonio_immobili` e `mef_patrimonio_detenzioni` non
  dichiarano `primary_key` nel clean; validano `not_null` su `anno` e id.
- motivo: `id_bene` ha 222.770 gruppi duplicati (225.447 righe extra) e
  `id_variazione` 80.836 duplicati extra: lo stesso bene/variazione compare
  con quote, titoli, enti o righe diverse. Forzare una PK sintetica
  nasconderebbe la natura record-level del dato.
- impatto: il contract test accetta `primary_key` **o** `not_null`.

## D-003 — Flag booleani decodificati da `Sì`

- decisione: i flag raw MEF (`Immobile Geo-Ref.`, `ui data interamente/parzialmente
  a terzi`, `Detenzione Intera UI`) si decodificano con
  `decode_flag(..., 'Sì')`; gli altri flag di adempimento usano `LIKE 'S%'`.
- motivo: la fonte scrive `Sì` con accento; il precedente `'Si'` rendeva i tre
  flag booleani degli immobili tutti FALSE su 3,25M righe. Aggiunto test di
  regressione sul clean SQL con fixture `Sì`/`No`/vuoto.

## D-004 — 2022 escluso dal perimetro corrente

- decisione: config, pipeline e pubblicazione coprono solo il 2023.
- motivo: il 2022 ha encoding latin-1 e nomi colonna diversi per `enti`, e
  solo 12 file (contro 31) per `immobili`/`detenzioni`; per includerlo serve
  un trattamento per anno esplicito. Le note storiche non sono un impegno di
  copertura.

## D-005 — Prefisso GCS/registry `patrimonio_territorio`

- decisione: mantenere il prefisso storico con underscore in
  `Makefile`/`pipeline.yml`/dashboard.
- motivo: i parquet pubblicati e il catalogo esistono sotto
  `gs://dataciviclab-{clean,mart}/patrimonio_territorio/`; usare il nome repo
  con hyphen pubblicherebbe su un prefisso nuovo e romperebbe i consumer.
  La migrazione, se decisa, va fatta con sync sul vecchio prefisso.

## D-006 — Dashboard: query quotate e filtro territoriale completo

- decisione: le clausole SQL della dashboard sono costruite da
  `dashboard/sql_helpers.py`, con escape degli apostrofi; `immobili_comune` e
  `kpi_comune` filtrano su comune + provincia + regione.
- motivo: i comuni con apostrofo (309, 99.155 righe, es. L'AQUILA,
  REGGIO NELL'EMILIA) causavano ParserException; 7 comuni omonimi su province
  diverse (Calliano, Castro, Livo, Peglio, Samone, San Teodoro, Valverde)
  mescolavano righe. Verificato anche un trailing comma in `ROUND(...)` che
  rompeva `mappa_comuni`. Test pure_unit su DuckDB (helper) e test delle
  funzioni `sources` su clean sintetico.

## D-007 — Preprocess detenzioni: guardia file e conteggi

- decisione: `total_ok` conta i file processati con successo (`+= 1` dopo la
  lettura dello ZIP) e `rows_this` conta le righe del CSV; la guardia
  `total_ok < total_expected` fallisce se manca anche un solo ZIP.
- motivo: il bug di indentazione rendeva `total_ok` il numero di righe e
  `total_rows` il numero di file: un download fallito veniva saltato con run
  SUCCESS. Test di regressione su ZIP fittizi (caso completo e file mancante).

## D-008 — Allineamento standard repo (2026-12-31)

- decisione: Makefile canonico con `support/datasets/compose`, batch e fasi
  `run-raw|run-clean|run-mart`, `run/<slug>`, `status/<slug>`, `YEARS`;
  workflow `check` (python-ci + validate-config reusable) e `pipeline`
  (detect-paths, `make run-batch`, input `datasets`/`years`); test contract +
  regressioni + smoke dashboard; `docs/` standard e `CONTRIBUTING.md`.
- motivo: il repo era fermo allo scaffold del 4 settembre (MEF 2023): niente
  test/CI pytest, Makefile vecchio, docs/assenti, dashboard con dipendenze
  git e bug SQL. I fix D-003/D-006/D-007 hanno ora test e gate CI.
- impatto: dipendenza dashboard `lab-connectors[duckdb]~=0.22.0` (PyPI);
  il prefisso GCS resta `patrimonio_territorio` (D-005).

## D-009 — MART-first su panoramica, detenzioni e mappa comuni

- decisione: aggiungere 4 MART core (`mart_sintesi`, `mart_utilizzo`,
  `mart_tipologia`, `mart_finalita`) + `mart_comuni`; `01_Panoramica`,
  `04_Detenzioni` e `mappa_comuni` leggono solo MART; `02_Mappa` resta l'unica
  pagina record-level (`immobili_comune`/`kpi_comune`).
- motivo: `01`/`04` facevano query clean per KPI e distribuzioni; `mappa_comuni`
  scansionava 3,25M record solo per popolare le selectbox. Con i MART:
  `kpi_immobili` = `mart_sintesi` (superficie globale esatta, evita i 2 m² di
  arrotondamento della somma regionale); `mart_utilizzo` copre `Non specificato`
  (802.045 beni); `mart_tipologia` 33 tipologie non nulle; `mart_comuni` 7.873
  righe (7 omonimi separati per provincia, PK composita); `mart_finalita` 7
  finalità (inclusa `Non specificata`, 305.835 detenzioni). `kpi_detenzioni` e
  `detenzioni_soggetti` si derivano da `mart_tipo_detenzione` (media pesata
  `SUM(canone_totale)/SUM(con_canone)`), senza nuovo MART.
- impatto: rimossi `query_detenzioni`, `distribuzione_vincoli`,
  `distribuzione_natura`, `where_mappa_comuni`; dashboard testata su MART
  sintetici e su out locale; `mart_adempimento` resta disponibile ma non usato
  da una pagina.

## D-010 — lab-connectors da main per la dashboard (2027-01-02)

- decisione: `dashboard/requirements.txt` e l'extra `dashboard` installano
  `lab-connectors[duckdb]` da GitHub `main`, non più `~=0.22.0` da PyPI.
- motivo: uniformare temporaneamente tutte le dashboard Streamlit del Lab.
- impatto: sostituisce la parte di D-008 sulla dipendenza della dashboard; la
  pipeline non cambia. È una scelta transitoria, non la regola per le altre
  dipendenze.
