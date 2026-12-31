# mef-patrimonio-immobili

Catalogo degli immobili pubblici italiani dichiarati dalle PA nel censimento
MEF (art. 2 c. 222 L. 191/2009).

**Fonte**: MEF Dipartimento dell'Economia — Censimento immobili pubblici PA ·
**Licenza**: CC-BY 4.0

## Copertura

- **2023**: 3.257.044 righe (31 ZIP regionali/settoriali mergiati).
- **2022** non è incluso nella config attuale (12 file e nomi/encoding
  diversi): vedi `notes.md` e `docs/decisions.md` D-004.

## Granularità e colonne

- Una riga = **una dichiarazione di bene** (record-level), non un bene
  unico. `id_bene` **non è univoco**: 222.770 gruppi duplicati, 225.447 righe
  extra su 3.257.044 (lo stesso bene compare con quote, titoli o enti
  diversi). Il clean non dichiara una `primary_key` per questo motivo.
- 52 colonne nel clean (51 raw + `anno`): anagrafica ente, dati catastali,
  localizzazione, coordinate, superficie, utilizzo, finalità, vincoli, natura
  giuridica e flag.

## Schema chiave

- `id_bene` (BIGINT) — identificativo del bene MEF (non univoco)
- `amministrazione_codice_fiscale` — FK → `mef-patrimonio-enti`
- `latitudine` / `longitudine` — WGS84; 3.257.042 righe su 3.257.044
  valorizzate (2 record null)
- `utilizzo_bene` — stato d'uso (`Utilizzato direttamente`, `Non utilizzato`,
  `Inutilizzabile`, `In ristrutturazione/manutenzione`, ...)
- `immobile_georef`, `ui_data_interamente_terzi`, `ui_data_parzialmente_terzi`
  — booleani decodificati da `Sì`/`No`/vuoto
- `vincoli` — vincolo culturale/paesaggistico
- `superficie_riferimento_mq` — superficie di riferimento; la somma 2023 è
  36.067,6 km²

## Preprocess

`preprocess.py` legge `Dati_Adempimento_Anno_2023.csv`, estrae i nomi dei 31
ZIP, li scarica (cache in `cache/`), gestisce encoding latin-1/utf-8 e
normalizza i nomi file (spazi→trattini, apostrofi→underscore), poi unisce in
`raw_immobili_2023.csv`.

## Join

- `id_bene` → `mef-patrimonio-detenzioni.id_bene`
- `amministrazione_codice_fiscale` → `mef-patrimonio-enti.amministrazione_codice_fiscale`

## Output pipeline

- clean: `out/data/clean/mef_patrimonio_immobili/2023/mef_patrimonio_immobili_2023_clean.parquet`
- mart: `mart_regioni` (20), `mart_province` (107), `mart_sintesi` (1),
  `mart_utilizzo` (5), `mart_tipologia` (33), `mart_comuni` (7.873)
