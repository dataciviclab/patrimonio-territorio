"""Regressioni sulle query della dashboard su clean/mart sintetici.

Markers: regression, policy.
"""

from __future__ import annotations

import sys
from pathlib import Path

import duckdb
import pytest

DASHBOARD_DIR = Path(__file__).resolve().parent.parent


def _load_sources():
    pytest.importorskip("streamlit")
    if str(DASHBOARD_DIR) not in sys.path:
        sys.path.insert(0, str(DASHBOARD_DIR))
    import sources

    for name in (
        "kpi_immobili",
        "distribuzione_utilizzo",
        "distribuzione_tipologia",
        "mappa_comuni",
        "kpi_detenzioni",
        "detenzioni_per_tipo",
        "detenzioni_per_finalita",
        "detenzioni_soggetti",
        "immobili_comune",
        "kpi_comune",
    ):
        cached = getattr(sources, name, None)
        clear = getattr(cached, "clear", None)
        if callable(clear):
            clear()
    return sources


@pytest.mark.regression
@pytest.mark.policy
def test_sources_query_comuni_con_apostrofo_e_omonimi(monkeypatch: pytest.MonkeyPatch) -> None:
    sources = _load_sources()
    con = duckdb.connect()
    con.execute(
        """
        CREATE TABLE clean_input AS SELECT * FROM (VALUES
            ('L''Aquila', 'L''AQUILA', 'ABRUZZO', 42.35, 13.40, 1, 'Ufficio',
             'Utilizzato direttamente', 'Nessuno', 'Demanio', 'Via Roma', '1',
             100.0, '1900', 'COMUNE'),
            ('Calliano', 'ASTI', 'PIEMONTE', 45.0, 8.0, 2, 'Ufficio',
             'Utilizzato direttamente', 'Nessuno', 'Demanio', 'Via A', '1',
             100.0, '1900', 'COMUNE'),
            ('Calliano', 'TRENTO', 'TRENTINO ALTO ADIGE', 45.9, 11.1, 3, 'Ufficio',
             'Non utilizzato', 'Nessuno', 'Demanio', 'Via B', '1',
             100.0, '1900', 'COMUNE'),
            ('Sarre', 'AOSTA', 'VALLE D''AOSTA', 45.7, 7.2, 4, 'Terreno',
             'Non utilizzato', 'Nessuno', 'Demanio', 'Via C', '1',
             200.0, '1900', 'COMUNE')
        ) AS t(comune_bene, provincia_bene, regione_bene, latitudine, longitudine,
               id_bene, tipologia_bene, utilizzo_bene, vincoli, natura_giuridica_bene,
               indirizzo, numero_civico, superficie_riferimento_mq, epoca_costruzione,
               amministrazione_denominazione)
        """
    )

    def fake_query_clean(slug: str, sql: str, years: list[int], **kwargs):
        return con.sql(sql).df()

    monkeypatch.setattr(sources, "_query_clean", fake_query_clean)
    try:
        aq = sources.immobili_comune("L'Aquila", "L'AQUILA", "ABRUZZO")
        assert len(aq) == 1

        calliano_asti = sources.immobili_comune("Calliano", "ASTI", "PIEMONTE")
        assert len(calliano_asti) == 1
        assert calliano_asti.iloc[0]["id_bene"] == 2

        kpi_asti = sources.kpi_comune("Calliano", "ASTI", "PIEMONTE")
        assert int(kpi_asti.iloc[0]["totale"]) == 1

        kpi_filters = sources.kpi_comune(
            "Calliano",
            "TRENTO",
            "TRENTINO ALTO ADIGE",
            filtro_tipo=("Ufficio",),
            filtro_util=("Non utilizzato",),
        )
        assert int(kpi_filters.iloc[0]["totale"]) == 1
    finally:
        con.close()


@pytest.mark.regression
@pytest.mark.policy
def test_sources_mart_first(monkeypatch: pytest.MonkeyPatch) -> None:
    pd = pytest.importorskip("pandas")
    sources = _load_sources()
    frames = {
        (sources.SLUG_IMMOBILI, "mart_sintesi"): pd.DataFrame(
            [
                {
                    "anno": 2023,
                    "totale": 100,
                    "non_utilizzati": 20,
                    "inutilizzabili": 5,
                    "utilizzati": 60,
                    "superficie_totale_mq": 1_234_567.0,
                }
            ]
        ),
        (sources.SLUG_IMMOBILI, "mart_utilizzo"): pd.DataFrame(
            [
                {"anno": 2023, "stato": "Utilizzato direttamente", "n": 60},
                {"anno": 2023, "stato": "Non specificato", "n": 40},
            ]
        ),
        (sources.SLUG_IMMOBILI, "mart_tipologia"): pd.DataFrame(
            [{"anno": 2023, "tipologia_bene": f"Tipo {i}", "n": 100 - i} for i in range(13)]
        ),
        (sources.SLUG_IMMOBILI, "mart_comuni"): pd.DataFrame(
            [
                {
                    "anno": 2023,
                    "regione_bene": "VALLE D'AOSTA",
                    "provincia_bene": "AOSTA",
                    "comune_bene": "Sarre",
                    "lat": 45.7,
                    "lon": 7.2,
                    "totale": 2,
                    "non_utilizzati": 1,
                    "pct_inutilizzati": 50.0,
                    "superficie_totale_mq": 2_000_000.0,
                    "vincolati": 0,
                    "tipologia_top": "Terreno",
                },
                {
                    "anno": 2023,
                    "regione_bene": "ABRUZZO",
                    "provincia_bene": "L'AQUILA",
                    "comune_bene": "L'Aquila",
                    "lat": 42.3,
                    "lon": 13.4,
                    "totale": 1,
                    "non_utilizzati": 0,
                    "pct_inutilizzati": 0.0,
                    "superficie_totale_mq": 100_000.0,
                    "vincolati": 0,
                    "tipologia_top": "Ufficio",
                },
            ]
        ),
        (sources.SLUG_DETENZIONI, "mart_tipo_detenzione"): pd.DataFrame(
            [
                {
                    "anno": 2023,
                    "tipo_detenzione_terzi": "in locazione",
                    "n": 10,
                    "canone_totale": 100.0,
                    "canone_medio": 12.0,
                    "con_canone": 8,
                    "riceventi_pa": 6,
                    "riceventi_non_pa": 4,
                },
                {
                    "anno": 2023,
                    "tipo_detenzione_terzi": "in uso gratuito",
                    "n": 5,
                    "canone_totale": 50.0,
                    "canone_medio": 25.0,
                    "con_canone": 2,
                    "riceventi_pa": 1,
                    "riceventi_non_pa": 4,
                },
            ]
        ),
        (sources.SLUG_DETENZIONI, "mart_finalita"): pd.DataFrame(
            [{"anno": 2023, "finalita": "Non specificata", "n": 15, "canone_totale": 150.0}]
        ),
    }

    def fake_load_mart(slug: str, table: str, year: int = sources.DEFAULT_YEAR):
        return frames[(slug, table)].copy()

    monkeypatch.setattr(sources, "load_mart", fake_load_mart)

    kpi = sources.kpi_immobili()
    assert int(kpi.iloc[0]["totale"]) == 100
    assert float(kpi.iloc[0]["superficie_totale_mq"]) == 1_234_567.0

    utilizzo = sources.distribuzione_utilizzo()
    assert list(utilizzo.columns) == ["stato", "n"]
    assert dict(utilizzo[["stato", "n"]].values)["Non specificato"] == 40

    tipologie = sources.distribuzione_tipologia()
    assert len(tipologie) == 12
    assert list(tipologie.columns) == ["tipologia_bene", "n"]

    mappa = sources.mappa_comuni("VALLE D'AOSTA")
    assert len(mappa) == 1
    assert mappa.iloc[0]["comune_bene"] == "Sarre"
    assert float(mappa.iloc[0]["sup_kmq"]) == 2.0
    assert len(sources.mappa_comuni()) == 2

    kpi_det = sources.kpi_detenzioni()
    row = kpi_det.iloc[0]
    assert int(row["totale"]) == 15
    assert int(row["con_canone"]) == 10
    assert float(row["totale_canoni"]) == 150.0
    assert float(row["media_canone"]) == 15.0

    finalita = sources.detenzioni_per_finalita()
    assert list(finalita.columns) == ["finalita", "n", "canone_totale"]
    assert int(finalita.iloc[0]["n"]) == 15

    soggetti = sources.detenzioni_soggetti().set_index("tipo_pa")["n"].to_dict()
    assert soggetti == {"PA": 7, "Non-PA": 8}
