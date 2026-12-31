# Note

## Volume dati

2023: **564.003** righe, 31 ZIP scaricati e mergiati (7,7 MB). Il file raw
unico ha 25 colonne; il clean aggiunge `anno` (26 colonne). Il 2022 non è
coperto dalla config attuale.

## Encoding e nomi file

CSV dentro gli ZIP in latin-1/utf-8 (stesso pattern di immobili), convertiti
in UTF-8 dal preprocess. Nomi file normalizzati: spazi→trattini,
apostrofi→underscore.

## Flag

- `detenzione_intera_ui`: raw `Detenzione Intera UI` = `Sì` (551.284),
  `No`/vuoto → FALSE (12.719). `decode_flag(..., 'Sì')`.
- `soggetto_ricevente_pa`: TRUE se il raw inizia per `S` (212.383 righe).

## Chiavi e duplicati

`id_variazione` non è univoco: 483.167 identificativi distinti, 80.836 righe
extra; il clean non dichiara `primary_key`. Non usare join 1:1 su
`id_variazione`.

## Date

`data_decorrenza` può essere molto vecchia o anomala dalla fonte: 6 righe con
`0019-01-01`, 209 con `1922-03-25`, 23 con `1901-01-01`. `TRY_CAST` conserva
questi valori; vanno trattati come caveat di fonte, non corretti a mano.

## Mart MART-first

- `mart_finalita` (7 righe): `finalita = COALESCE(finalita_pf, 'Non specificata')`,
  `n`, `canone_totale`; `Non specificata` 305.835 righe / €1.475.124.169.
- `kpi_detenzioni` e `detenzioni_soggetti` in dashboard derivano da
  `mart_tipo_detenzione` (somme, media pesata `SUM(canone_totale)/SUM(con_canone)`).

## Guardia preprocess

Il preprocess conta `total_ok` per file riuscito e `rows_this` per riga; con
un download mancante stampa `FATAL: processati X/Y file` ed esce con codice 1.
I test in `tests/test_data_quality.py` coprono entrambi i casi con ZIP fittizi.
