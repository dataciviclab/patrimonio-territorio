"""Fonti dati per la dashboard Patrimonio Pubblico Italia.

Pattern standard Lab: lab_connectors.duckdb.queries + registry.
Auto-detect locale/GCS: in locale legge da out/, su GCS da gs://.
"""

from __future__ import annotations

import pandas as pd
import streamlit as st
from lab_connectors.duckdb.queries import (
    load_mart_table as _load_mart_table,
)
from lab_connectors.duckdb.queries import (
    query_clean as _query_clean,
)
from lab_connectors.formatters import (
    fmt_eur as _fmt_eur,
)
from lab_connectors.formatters import (
    fmt_num as _fmt_num,
)
from sql_helpers import where_immobili_comune

# ── Costanti dominio ─────────────────────────────────────────────────────────

PREFIX = "patrimonio_territorio/"
YEARS = [2023]
DEFAULT_YEAR = 2023

# Slugs
SLUG_IMMOBILI = "mef_patrimonio_immobili"
SLUG_DETENZIONI = "mef_patrimonio_detenzioni"
SLUG_ENTI = "mef_patrimonio_enti"


# ── Cached wrappers ──────────────────────────────────────────────────────────


@st.cache_data(ttl=3600, show_spinner=False)
def query_immobili(sql: str, year: int = DEFAULT_YEAR):
    return _query_clean(SLUG_IMMOBILI, sql, [year], prefix=PREFIX)


@st.cache_data(ttl=3600, show_spinner=False)
def load_mart(slug: str, table: str, year: int = DEFAULT_YEAR):
    return _load_mart_table(slug, table, year, prefix=PREFIX)


# ── Funzioni di dominio (cachate) ────────────────────────────────────────────


@st.cache_data(ttl=3600, show_spinner=False)
def kpi_immobili():
    return load_mart(SLUG_IMMOBILI, "mart_sintesi")


@st.cache_data(ttl=3600, show_spinner=False)
def distribuzione_utilizzo():
    return load_mart(SLUG_IMMOBILI, "mart_utilizzo")[["stato", "n"]]


@st.cache_data(ttl=3600, show_spinner=False)
def distribuzione_tipologia():
    df = load_mart(SLUG_IMMOBILI, "mart_tipologia")
    return df[["tipologia_bene", "n"]].head(12)


@st.cache_data(ttl=3600, show_spinner=False)
def regioni_inutilizzati():
    return load_mart(SLUG_IMMOBILI, "mart_regioni")


@st.cache_data(ttl=3600, show_spinner=False)
def mappa_comuni(regione: str | None = None):
    df = load_mart(SLUG_IMMOBILI, "mart_comuni").copy()
    if regione:
        df = df[df["regione_bene"] == regione]
    df["sup_kmq"] = (df["superficie_totale_mq"] / 1_000_000).round(2)
    return df


@st.cache_data(ttl=3600, show_spinner=False)
def immobili_comune(
    comune: str,
    provincia: str,
    regione: str,
    filtro_tipo: tuple = (),
    filtro_util: tuple = (),
):
    where_sql = where_immobili_comune(comune, provincia, regione, filtro_tipo, filtro_util)
    return query_immobili(f"""
        SELECT latitudine AS lat, longitudine AS lon,
            id_bene, tipologia_bene, utilizzo_bene, vincoli,
            natura_giuridica_bene, indirizzo, numero_civico,
            superficie_riferimento_mq, epoca_costruzione,
            amministrazione_denominazione
        FROM clean_input WHERE {where_sql}
    """)


@st.cache_data(ttl=3600, show_spinner=False)
def kpi_comune(
    comune: str,
    provincia: str | None = None,
    regione: str | None = None,
    filtro_tipo: tuple = (),
    filtro_util: tuple = (),
):
    where_sql = where_immobili_comune(
        comune,
        provincia,
        regione,
        filtro_tipo,
        filtro_util,
        coordinate=False,
    )
    return query_immobili(f"""
        SELECT COUNT(*) AS totale,
            COUNT(CASE WHEN utilizzo_bene = 'Non utilizzato' THEN 1 END) AS non_utilizzati,
            COUNT(CASE WHEN utilizzo_bene = 'Inutilizzabile' THEN 1 END) AS inutilizzabili,
            ROUND(SUM(COALESCE(superficie_riferimento_mq, 0)), 0) AS superficie,
            COUNT(CASE WHEN vincoli != 'Nessuno' AND vincoli IS NOT NULL THEN 1 END) AS vincolati
        FROM clean_input WHERE {where_sql}
    """)


@st.cache_data(ttl=3600, show_spinner=False)
def kpi_detenzioni():
    df_tipo = load_mart(SLUG_DETENZIONI, "mart_tipo_detenzione")
    totale = int(df_tipo["n"].sum())
    con_canone = int(df_tipo["con_canone"].sum())
    totale_canoni = round(float(df_tipo["canone_totale"].sum()), 0)
    media_canone = round(totale_canoni / con_canone, 0) if con_canone else None
    return pd.DataFrame(
        [
            {
                "totale": totale,
                "con_canone": con_canone,
                "totale_canoni": totale_canoni,
                "media_canone": media_canone,
            }
        ]
    )


@st.cache_data(ttl=3600, show_spinner=False)
def detenzioni_per_tipo():
    return load_mart(SLUG_DETENZIONI, "mart_tipo_detenzione")


@st.cache_data(ttl=3600, show_spinner=False)
def detenzioni_per_finalita():
    return load_mart(SLUG_DETENZIONI, "mart_finalita")[["finalita", "n", "canone_totale"]]


@st.cache_data(ttl=3600, show_spinner=False)
def detenzioni_soggetti():
    df_tipo = load_mart(SLUG_DETENZIONI, "mart_tipo_detenzione")
    return pd.DataFrame(
        [
            {"tipo_pa": "PA", "n": int(df_tipo["riceventi_pa"].sum())},
            {"tipo_pa": "Non-PA", "n": int(df_tipo["riceventi_non_pa"].sum())},
        ]
    )


# ── Formattazione ────────────────────────────────────────────────────────────


def fmt_num(val):
    """Numero con separatori italiani (formatter canonico del Lab)."""
    return _fmt_num(val)


def fmt_eur(val):
    """Euro compatti (mld/mln) con formatter canonico del Lab."""
    return _fmt_eur(val, compact=True)


def fmt_mq(val):
    if val is None or val != val:
        return "-"
    if abs(val) >= 1e6:
        km2 = f"{val / 1e6:,.1f}".replace(",", "X").replace(".", ",").replace("X", ".")
        return f"{km2} km²"
    if abs(val) >= 1e3:
        return f"{val / 1e3:,.0f}".replace(",", ".") + " k mq"
    return f"{val:,.0f}".replace(",", ".") + " mq"
