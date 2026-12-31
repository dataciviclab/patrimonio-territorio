# mef-patrimonio-enti

Anagrafe degli enti pubblici con lo stato di adempimento al censimento
immobiliare MEF.

**Fonte**: MEF Dipartimento Economia — Censimento immobili pubblici PA
(art. 2 c. 222 L. 191/2009) · **Licenza**: CC-BY 4.0
**URL**: `https://www.de.mef.gov.it/modules/documenti_it/attivo_patrimonio/immobili_{year}/Dati_Adempimento_Anno_{year}.csv`

## Copertura

- **2023**: 11.326 enti; 10.449 obbligati alla comunicazione, 7.738 con
  obbligo e invio (74,1% degli obbligati).
- **2022** non è incluso nella config attuale: il file usa encoding latin-1 e
  nomi colonna diversi (`Numero beni in proprietà` con accento). Per
  aggiungerlo serve un override per anno (`clean.read`/`clean.sql`).

## Granularità

Una riga = un ente/PA; `amministrazione_codice_fiscale` è univoco (11.326
distinti su 11.326 righe). 19 colonne: denominazione, CF, localizzazione
(regione/provincia/comune/codice), numero beni in proprietà/detenzione, flag
adempimento (`dichiarazione_negativa`, `dichiarazione_completezza`,
`invio_comunicazione`, `obbligo_comunicazione`), nomi file immobili/detenzioni.

## Download

`http_file` (toolkit) sul CSV MEF; la config copre il 2023 (UTF-8, delimitatore
`;`). Il 2022 è documentato in `notes.md` come non attivo.

## Join

- `amministrazione_codice_fiscale` → `mef-patrimonio-immobili.amministrazione_codice_fiscale`
- `amministrazione_codice_fiscale` → `mef-patrimonio-detenzioni.amministrazione_codice_fiscale`
- `codice_comune` → `mef-patrimonio-immobili.codice_comune_amministrazione`

## Output pipeline

- clean: `out/data/clean/mef_patrimonio_enti/2023/mef_patrimonio_enti_2023_clean.parquet`
- mart: `mart_adempimento` (20 righe, una per regione)
