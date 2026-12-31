# Data Dictionary

Schema sintetico dei dataset del repo. Tutti gli importi sono in euro; le
superfici in metri quadri (`_mq`). Le colonne tecniche del toolkit
(`occorrenza`, `match_sut` dove presenti) non sono elencate qui.

## Clean — `mef_patrimonio_immobili` (52 colonne)

Grano: dichiarazione record-level di un immobile. `id_bene` non univoco.

| Colonna | Tipo | Descrizione |
|---|---|---|
| `anno` | INTEGER | Anno snapshot (2023) |
| `amministrazione_denominazione`, `amministrazione_codice_fiscale` | VARCHAR | Ente dichiarante |
| `reg_amministrazione`, `prov_amministrazione`, `comune_amministrazione` | VARCHAR | Sede dell'ente |
| `id_bene` | BIGINT | Identificativo bene MEF (non univoco) |
| `titolo_proprieta`, `quota_proprieta`, `titolo_detenzione` | VARCHAR/DOUBLE | Titolo e quota |
| `detenzione_intera_ui`, `superficie_detenzione_mq`, `canone_annuale` | BOOLEAN/DOUBLE | Dati detenzione |
| `regione_bene`, `provincia_bene`, `comune_bene`, `codice_comune_bene` | VARCHAR | Localizzazione del bene |
| `latitudine`, `longitudine` | DOUBLE | Coordinate WGS84 (2 record null) |
| `immobile_georef`, `fonte_georef`, `precisione_georef` | BOOLEAN/VARCHAR | Flag e fonte georeferenziazione |
| `tipologia_bene`, `natura_bene`, `natura_giuridica_bene` | VARCHAR | Classificazione bene |
| `superficie_mq`, `superficie_riferimento_mq`, `sup_aree_pertinenziali_mq` | DOUBLE | Superfici |
| `epoca_costruzione`, `vincoli` | VARCHAR | Epoca e vincolo culturale/paesaggistico |
| `utilizzo_bene`, `finalita`, `altra_finalita` | VARCHAR | Stato d'uso e destinazione |
| `ui_data_interamente_terzi`, `ui_data_parzialmente_terzi` | BOOLEAN | Unità immobiliare data a terzi |
| Altre | VARCHAR/BIGINT | `settore_istituzionale`, `macrocategoria_*`, `tipologia_amministrazione`, `soggetto_cedente*`, `stato_accatastamento`, `sistema_catastale`, `indirizzo`, `numero_civico`, `identificativo_catastale`, `codice_bene_non_accatastato`, `cubatura_mc`, `diritto_gravante_terreno`, `id_compendio`, `descrizione_compendio`, `tipologia_compendio` |

## Clean — `mef_patrimonio_detenzioni` (26 colonne)

Grano: detenzione a favore di terzi. `id_variazione` non univoco.

| Colonna | Tipo | Descrizione |
|---|---|---|
| `anno` | INTEGER | Anno snapshot (2023) |
| `id_variazione` | BIGINT | Identificativo variazione MEF (non univoco) |
| `id_bene` | BIGINT | FK verso `mef_patrimonio_immobili.id_bene` |
| `amministrazione_denominazione`, `amministrazione_codice_fiscale` | VARCHAR | Ente concedente |
| `tipo_detenzione_terzi` | VARCHAR | Locazione, uso gratuito, concessione, gestione per conto di |
| `detenzione_intera_ui` | BOOLEAN | UI interamente data a terzi |
| `superficie_detenzione_mq`, `canone_annuale` | DOUBLE | Superficie e canone annuo |
| `data_decorrenza`, `data_scadenza` | DATE | Periodo (alcuni valori anomali dalla fonte) |
| `soggetto_ricevente_tipo`, `soggetto_ricevente_denominazione`, `soggetto_ricevente_cf` | VARCHAR | Beneficiario |
| `soggetto_ricevente_pa` | BOOLEAN | Beneficiario è una PA |
| `finalita_pf` | VARCHAR | Finalità PF |
| `natura_bene`, `tipologia_bene`, `superficie_riferimento_mq` | VARCHAR/DOUBLE | Attributi del bene |
| Altre | VARCHAR | `settore_istituzionale`, `macrocategoria_*`, `tipologia_amministrazione`, `reg_amministrazione`, `prov_amministrazione`, `comune_amministrazione`, `codice_comune_amministrazione` |

## Clean — `mef_patrimonio_enti` (19 colonne)

Grano: ente (`amministrazione_codice_fiscale` univoco).

| Colonna | Tipo | Descrizione |
|---|---|---|
| `anno` | INTEGER | Anno snapshot (2023) |
| `amministrazione_denominazione`, `amministrazione_codice_fiscale` | VARCHAR | Ente |
| `regione`, `provincia`, `comune`, `codice_comune` | VARCHAR | Localizzazione ente |
| `num_beni_proprieta`, `num_beni_detenzione` | BIGINT | Beni dichiarati |
| `dichiarazione_negativa`, `dichiarazione_completezza`, `invio_comunicazione`, `obbligo_comunicazione` | BOOLEAN | Flag adempimento |
| `settore_istituzionale`, `macrocategoria_amministrazione`, `tipologia_amministrazione`, `nome_sezione`, `nome_file_immobili`, `nome_file_detenzioni` | VARCHAR | Classificazione e riferimenti file |

## Mart

| Mart | Grano / PK | Colonne principali |
|---|---|---|
| `mef_patrimonio_immobili__mart_regioni` | `(anno, regione_bene)` | `totale`, `utilizzati`, `non_utilizzati`, `inutilizzabili`, `in_ristrutturazione`, `pct_inutilizzati`, `superficie_totale_mq`, `superficie_inutilizzata_mq`, `demanio`, `patrimonio_indisponibile`, `patrimonio_disponibile`, `vincolati` |
| `mef_patrimonio_immobili__mart_province` | `(anno, regione_bene, provincia_bene)` | `totale`, `non_utilizzati`, `pct_inutilizzati`, `superficie_totale_mq`, `vincolati` |
| `mef_patrimonio_immobili__mart_sintesi` | `(anno)` | `totale`, `non_utilizzati`, `inutilizzabili`, `utilizzati`, `superficie_totale_mq` (KPI nazionali) |
| `mef_patrimonio_immobili__mart_utilizzo` | `(anno, stato)` | `n`; `stato = COALESCE(utilizzo_bene, 'Non specificato')` |
| `mef_patrimonio_immobili__mart_tipologia` | `(anno, tipologia_bene)` | `n`; solo `tipologia_bene IS NOT NULL` |
| `mef_patrimonio_immobili__mart_comuni` | `(anno, regione_bene, provincia_bene, comune_bene)` | `lat`, `lon` (media record), `totale`, `non_utilizzati`, `inutilizzabili`, `pct_inutilizzati`, `superficie_totale_mq`, `vincolati`, `tipologia_top`; la dashboard aggiunge `sup_kmq` |
| `mef_patrimonio_detenzioni__mart_tipo_detenzione` | `(anno, tipo_detenzione_terzi)` | `n`, `canone_totale`, `canone_medio`, `con_canone`, `riceventi_pa`, `riceventi_non_pa` |
| `mef_patrimonio_detenzioni__mart_finalita` | `(anno, finalita)` | `n`, `canone_totale`; `finalita = COALESCE(finalita_pf, 'Non specificata')` |
| `mef_patrimonio_enti__mart_adempimento` | `(anno, regione)` | `totale_enti`, `obbligo_sì_invio_sì`, `obbligo_sì_invio_no`, `senza_obbligo`, `pct_adempimento`, `totale_beni_proprieta`, `totale_beni_detenzione` |
