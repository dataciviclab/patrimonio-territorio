# mef-patrimonio-detenzioni

Detenzioni a favore di terzi di immobili pubblici: chi usa beni pubblici e a
quali condizioni.

**Fonte**: MEF Dipartimento Economia — Censimento immobili pubblici PA
(art. 2 c. 222 L. 191/2009) · **Licenza**: CC-BY 4.0
**URL**: 31 ZIP `Det_*_{year}.zip` da `opendata_det/`.

## Copertura

- **2023**: 564.003 righe, 31 file mergiati (7,7 MB di ZIP).
- **2022** non è incluso nella config attuale (stima storica ~600K, non
  verificata): per aggiungerlo serve una config per anno.

## Granularità e colonne

- Una riga = **detenzione a favore di terzi** (26 colonne clean: 25 raw +
  `anno`).
- `id_variazione` **non è univoco**: 483.167 identificativi distinti su
  564.003 righe (80.836 righe extra). Il clean non dichiara una `primary_key`;
  per aggregazioni 1:1 usare `id_bene` o aggregare per chiave di detenzione.
- `id_variazione` (BIGINT) — identificativo variazione MEF (non univoco)
- `id_bene` (BIGINT) — FK → `mef-patrimonio-immobili.id_bene`
- `tipo_detenzione_terzi` — `in locazione`, `in uso gratuito`,
  `in concessione a titolo oneroso/gratuito`, `in gestione per conto di`
- `canone_annuale` — €/anno; somma 2023 = €1.970.134.651
- `data_decorrenza` / `data_scadenza` — periodo (la fonte contiene alcune
  date anomale, es. `0019-01-01` su 6 righe)
- `soggetto_ricevente_denominazione`, `soggetto_ricevente_pa` — beneficiario
- `finalita_pf` — finalità PF

## Preprocess

`preprocess.py` legge `Dati_Adempimento_Anno_2023.csv`, scarica i 31 ZIP in
`cache/`, unisce i CSV (stesso pattern di immobili) in
`raw_detenzioni_2023.csv`. La guardia di completezza conta file processati e
righe; se manca uno ZIP il run fallisce (`FATAL`).

## Join

- `id_bene` → `mef-patrimonio-immobili.id_bene`
- `amministrazione_codice_fiscale` → `mef-patrimonio-enti.amministrazione_codice_fiscale`

## Output pipeline

- clean: `out/data/clean/mef_patrimonio_detenzioni/2023/mef_patrimonio_detenzioni_2023_clean.parquet`
- mart: `mart_tipo_detenzione` (5 righe: tipo × conteggi/canoni/soggetti PA),
  `mart_finalita` (7 righe: finalità × conteggi/canoni, include `Non specificata`)
