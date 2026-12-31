# Overview — Patrimonio Pubblico Italia

Il repo raccoglie tre dataset derivati dal Censimento MEF degli immobili
pubblici delle pubbliche amministrazioni (snapshot 2023):

| Dataset | Grano | Anno | Clean | Mart |
|---|---|---|---:|---|
| `mef_patrimonio_immobili` | dichiarazione immobile (record-level) | 2023 | 3.257.044 | `mart_regioni`, `mart_province`, `mart_sintesi`, `mart_utilizzo`, `mart_tipologia`, `mart_comuni` |
| `mef_patrimonio_detenzioni` | detenzione a favore di terzi | 2023 | 564.003 | `mart_tipo_detenzione`, `mart_finalita` |
| `mef_patrimonio_enti` | ente/amministrazione | 2023 | 11.326 | `mart_adempimento` |

## Chiavi e grano

- `mef_patrimonio_immobili`: una riga = una dichiarazione di bene da parte di
  un ente. `id_bene` **non è univoco** (222.770 gruppi duplicati, 225.447 righe
  extra su 3,25M): lo stesso bene può comparire con quote, titoli o enti
  diversi. Il clean è quindi record-level e non dichiara una `primary_key`.
- `mef_patrimonio_detenzioni`: una riga = una detenzione a favore di terzi.
  `id_variazione` non è univoco (483.167 distinti su 564.003; 80.836 righe
  extra). Il clean non dichiara una `primary_key`.
- `mef_patrimonio_enti`: una riga = un CF/ente; `amministrazione_codice_fiscale`
  è univoco (11.326 distinti su 11.326).
- Join principali: `id_bene` tra immobili e detenzioni;
  `amministrazione_codice_fiscale` tra i tre dataset.

## Copertura

- Anno corrente: **2023** per tutti e tre i dataset (config e pubblicazione).
- Il 2022 circola in note storiche ma non è nella config attuale (encoding e
  nomi colonna diversi in `enti`, 12 file in `immobili`): escluso
  deliberatamente, vedi [decisions.md](decisions.md) D-004.
- Georeferenziazione: 3.257.042 immobili su 3.257.044 hanno latitudine e
  longitudine non nulle; 2 record restano senza coordinate.
- `superficie_riferimento_mq` somma a 36.067,6 km²; i valori molto grandi sono
  prevalentemente terreni (es. terreni boschivi o agricoli).

## Limiti e caveat

- I dati sono dichiarazioni delle PA: la copertura della comunicazione è
  parziale (7.738 enti adempienti su 10.449 obbligati).
- `id_bene` e `id_variazione` non sono chiavi uniche: non usare join 1:1 senza
  aggregare.
- Le date di decorrenza includono alcuni valori anomali dalla fonte (6 righe
  con `0019-01-01`); `TRY_CAST` non le scarta.
- Il flag `immobile_georef` e i due flag `ui_data_*` sono decodificati dal
  valore raw `Sì` (con accento); i test di regressione coprono la decodifica.
- La copertura regionale/provinciale deriva dal campo MEF del bene; i nomi
  possono non coincidere con codici ISTAT (nessun join territoriale in questo
  repo).

## Domande civiche

- Quanto patrimonio pubblico è inutilizzato e dove si concentra?
- Quanto rendono le detenzioni a favore di terzi e a quali soggetti vanno?
- Quanto è incompleta la comunicazione degli enti al censimento?
- Quali tipologie di beni (uffici, terreni, edifici storici) sono più
  inutilizzate o vincolate?
