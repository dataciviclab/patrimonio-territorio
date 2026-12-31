# Fonti ufficiali

## Fonte primaria

- **Ente**: Ministero dell'Economia e delle Finanze (MEF) — Dipartimento
  dell'Economia, attivo patrimonio.
- **Pagina ufficiale**: Censimento del patrimonio immobiliare pubblico degli
  enti pubblici (art. 2 c. 222 L. 191/2009).
- **Licenza**: CC BY 4.0 (dati MEF); codice repo MIT.
- **`source_id`**: `mef_de`.

## URL e modalità di acquisizione (2023)

| Dataset | URL / sorgente | Modalità | Note |
|---|---|---|---|
| `mef_patrimonio_enti` | `https://www.de.mef.gov.it/modules/documenti_it/attivo_patrimonio/immobili_2023/Dati_Adempimento_Anno_2023.csv` | `http_file` | CSV `;`, UTF-8, 2,6 MB |
| `mef_patrimonio_immobili` | elenco file in `Dati_Adempimento_Anno_2023.csv` → 31 ZIP in `.../immobili_2023/opendata_imm/` | `script` (`preprocess.py`) | CSV latin-1/utf-8 dentro ZIP, merge in un CSV unico; ~92 MB di ZIP |
| `mef_patrimonio_detenzioni` | stesso elenco → 31 ZIP in `.../immobili_2023/opendata_det/` | `script` (`preprocess.py`) | CSV latin-1/utf-8 dentro ZIP, merge in un CSV unico; 7,7 MB di ZIP |

Entrambi i preprocess normalizzano spazi→trattini e apostrofi→underscore nei
nomi dei file; i CSV dentro gli ZIP sono letti e ricondotti a UTF-8. I download
sono gestiti da `lab_connectors.http.download`; i preprocess usano
`TOOLKIT_ALLOW_SCRIPT_SOURCE=1`.

## Versioning e qualità

- Lo snapshot è annuale (config attuale: solo **2023**). Il 2022 esiste nella
  fonte con nomi colonna/encoding diversi e 12 file anziché 31; non è incluso
  finché non viene gestito esplicitamente.
- I valori booleani MEF sono stringhe `Sì`/`No` (con accento) oppure vuote:
  `decode_flag(..., 'Sì')` converte in booleano.
- I CSV possono contenere date anomale (es. `01/01/0019`) e importi/quote con
  separatori italiani; il clean usa `TRY_CAST` e macro standard del toolkit.
- Volume: `immobili` 31 file, `detenzioni` 31 file, `enti` 1 CSV.

## Fonti correlate

- MEF — Pubblicazioni open data: <https://www.de.mef.gov.it/modules/documenti_it/attivo_patrimonio/>
- Repository Lab: `toolkit` per pipeline/macro SQL; `data-explorer` per le
  pagine pubbliche; `.github` per workflow condivisi.
