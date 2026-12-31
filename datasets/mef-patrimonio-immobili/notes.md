# Note

## Volume dati

2023: 3.257.044 righe (31 ZIP scaricati e mergiati). Il preprocess scarica
incrementale con cache in `datasets/mef-patrimonio-immobili/cache/` (ignorata
da git); i 31 ZIP pesano ~92 MB.

## Encoding e nomi file

I CSV dentro gli ZIP sono latin-1/utf-8: il preprocess prova utf-8-sig e
ricade su latin-1. Alcuni nomi contengono spazi (es. `EMILIA ROMAGNA`) o
apostrofi (`VALLE D'AOSTA`): normalizzati spazi→trattini,
apostrofi→underscore.

## Anni

La config corrente copre solo il **2023**. Il 2022 ha 12 file (dati comunali
aggregati) contro 31 e non è incluso; per aggiungerlo serve una config per
anno dedicata.

## Primary key e duplicati

`id_bene` NON è univoco: 222.770 gruppi duplicati, 448.217 righe coinvolte e
225.447 righe extra su 3.257.044 (3.031.597 `id_bene` distinti). Lo stesso
immobile appare più volte con quote di proprietà, titoli o enti diversi. Il
dataset è **record-level**, non per bene: deroga `primary_key` nel config.

## Flag booleani

I flag raw MEF sono stringhe `Sì`/`No`/vuoto (con accento). Il clean usa
`decode_flag(..., 'Sì')` per `Immobile Geo-Ref.`, `ui data interamente a
terzi`, `ui data parzialmente a terzi`: un precedente `'Si'` senza accento
rendeva tutti i valori FALSE. Il test `tests/test_data_quality.py` protegge
la decodifica.

## Mart

- `mart_regioni` (20 righe), `mart_province` (107), `mart_sintesi` (1: KPI
  nazionali con superficie globale 36.067.617.290 mq), `mart_utilizzo` (5:
  include `Non specificato` 802.045), `mart_tipologia` (33: esclude 20 righe
  con tipologia NULL), `mart_comuni` (7.873: comune × provincia × regione,
  7 omonimi separati per provincia, coordinate medie non pesate, PK composita).
- `mappa_comuni` della dashboard legge `mart_comuni` e calcola `sup_kmq`;
  `immobili_comune`/`kpi_comune` restano lookup record-level sul clean.

## Georeferenziazione e superficie

- Latitudine/longitudine non nulle: 3.257.042 / 3.257.044 (2 righe null);
  non usare l'affermazione "100% georeferenziati" in senso stretto.
- `superficie_riferimento_mq` somma a 36.067,6 km² (36.067.617.288 mq); i
  valori più grandi sono terreni (boschi, pascoli, aree agricole).
