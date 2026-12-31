# Note

## Perimetro

La config copre solo il **2023** (11.326 enti, 19 colonne). Il 2022 (11.196
enti stimati) non è incluso: encoding latin-1 e nomi colonna diversi.

## Encoding e nomi colonna

2023: UTF-8, delimitatore `;`. Il 2022 usa latin-1 e la colonna
`Numero beni in proprietà` (accento) invece di `Numero beni in proprieta'`
(apostrofo, mappata da `clean.sql`). Per aggiungere il 2022 serve un override
per anno in `clean.read.overrides` o un read per anno.

## Flag

`dichiarazione_negativa`, `dichiarazione_completezza`, `invio_comunicazione`,
`obbligo_comunicazione` sono decodificati come TRUE se il raw inizia per `S`
(`Sì`/`S`). `mart_adempimento` espone `obbligo_sì_invio_sì` e
`pct_adempimento` per regione.
