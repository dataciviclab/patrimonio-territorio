"""Regressioni sulle query della dashboard su un clean sintetico.

Markers: regression, policy.
"""

from __future__ import annotations

import sys
from pathlib import Path

import duckdb
import pytest

DASHBOARD_DIR = Path(__file__).resolve().parent.parent


@pytest.mark.regression
@pytest.mark.policy
def test_sources_query_comuni_con_apostrofo_e_omonimi(monkeypatch: pytest.MonkeyPatch) -> None:
    pytest.importorskip("streamlit")
    if str(DASHBOARD_DIR) not in sys.path:
        sys.path.insert(0, str(DASHBOARD_DIR))
    import sources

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
        mappa = sources.mappa_comuni("VALLE D'AOSTA")
        assert len(mappa) == 1
        assert mappa.iloc[0]["comune_bene"] == "Sarre"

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
