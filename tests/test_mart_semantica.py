"""Semantica dei nuovi mart MART-first su fixture DuckDB.

Markers: regression, contract.
"""

from __future__ import annotations

from pathlib import Path

import duckdb
import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
IMMOBILI_SQL = REPO_ROOT / "datasets" / "mef-patrimonio-immobili" / "sql"
DETENZIONI_SQL = REPO_ROOT / "datasets" / "mef-patrimonio-detenzioni" / "sql"


def run_sql(sql_path: Path, columns: list[str], values: str) -> list[dict]:
    con = duckdb.connect()
    try:
        con.execute(
            f"CREATE TABLE clean_input AS SELECT * FROM (VALUES {values}) "
            f"AS t({', '.join(columns)})"
        )
        rel = con.execute(sql_path.read_text(encoding="utf-8"))
        names = [description[0] for description in rel.description]
        return [dict(zip(names, row, strict=True)) for row in rel.fetchall()]
    finally:
        con.close()


@pytest.mark.contract
@pytest.mark.regression
def test_mart_sintesi_somma_globale() -> None:
    rows = run_sql(
        IMMOBILI_SQL / "mart_sintesi.sql",
        ["anno", "utilizzo_bene", "superficie_riferimento_mq"],
        "(2023,'Utilizzato direttamente',100.0),"
        "(2023,'Non utilizzato',50.0),"
        "(2023,'Inutilizzabile',NULL),"
        "(2023,NULL,NULL)",
    )
    assert rows == [
        {
            "anno": 2023,
            "totale": 4,
            "non_utilizzati": 1,
            "inutilizzabili": 1,
            "utilizzati": 1,
            "superficie_totale_mq": 150.0,
        }
    ]


@pytest.mark.contract
@pytest.mark.regression
def test_mart_utilizzo_include_non_specificato() -> None:
    rows = run_sql(
        IMMOBILI_SQL / "mart_utilizzo.sql",
        ["anno", "utilizzo_bene"],
        "(2023,'Non utilizzato'),(2023,NULL),(2023,'Non utilizzato')",
    )
    assert rows == [
        {"anno": 2023, "stato": "Non utilizzato", "n": 2},
        {"anno": 2023, "stato": "Non specificato", "n": 1},
    ]


@pytest.mark.contract
@pytest.mark.regression
def test_mart_tipologia_esclude_null() -> None:
    rows = run_sql(
        IMMOBILI_SQL / "mart_tipologia.sql",
        ["anno", "tipologia_bene"],
        "(2023,'Abitazione'),(2023,'Ufficio'),(2023,NULL),(2023,'Ufficio')",
    )
    assert rows == [
        {"anno": 2023, "tipologia_bene": "Ufficio", "n": 2},
        {"anno": 2023, "tipologia_bene": "Abitazione", "n": 1},
    ]


@pytest.mark.contract
@pytest.mark.regression
def test_mart_comuni_separa_omonimi_e_media_coordinate() -> None:
    rows = run_sql(
        IMMOBILI_SQL / "mart_comuni.sql",
        [
            "anno",
            "regione_bene",
            "provincia_bene",
            "comune_bene",
            "latitudine",
            "longitudine",
            "utilizzo_bene",
            "superficie_riferimento_mq",
            "vincoli",
            "tipologia_bene",
        ],
        "(2023,'PIEMONTE','ASTI','Calliano',45.0,8.0,"
        "'Non utilizzato',100.0,'Nessuno','Ufficio'),"
        "(2023,'PIEMONTE','ASTI','Calliano',45.2,8.2,"
        "'Utilizzato direttamente',300.0,'Nessuno','Ufficio'),"
        "(2023,'TRENTINO ALTO ADIGE','TRENTO','Calliano',45.9,11.1,"
        "'Non utilizzato',200.0,'Nessuno','Terreno'),"
        "(2023,'PIEMONTE','ASTI','Calliano',45.0,8.0,'Non utilizzato',NULL,NULL,NULL),"
        "(2023,'ABRUZZO','L''AQUILA','Senza coordinate',"
        "NULL,NULL,'Non utilizzato',1.0,'Nessuno','Ufficio')",
    )
    assert len(rows) == 2
    asti = next(row for row in rows if row["provincia_bene"] == "ASTI")
    assert asti["comune_bene"] == "Calliano"
    assert asti["totale"] == 3
    assert asti["non_utilizzati"] == 2
    assert asti["pct_inutilizzati"] == pytest.approx(66.7)
    assert asti["lat"] == pytest.approx(45.06667, abs=1e-5)
    assert asti["superficie_totale_mq"] == 400.0
    assert asti["tipologia_top"] == "Ufficio"
    trento = next(row for row in rows if row["provincia_bene"] == "TRENTO")
    assert trento["non_utilizzati"] == 1
    assert all(row["comune_bene"] != "Senza coordinate" for row in rows)


@pytest.mark.contract
@pytest.mark.regression
def test_mart_comuni_tie_break_tipologia_deterministico() -> None:
    columns = [
        "anno",
        "regione_bene",
        "provincia_bene",
        "comune_bene",
        "latitudine",
        "longitudine",
        "utilizzo_bene",
        "superficie_riferimento_mq",
        "vincoli",
        "tipologia_bene",
    ]
    values = (
        "(2023,'PIEMONTE','ASTI','Calliano',45.0,8.0,'Non utilizzato',10.0,'Nessuno','Ufficio'),"
        "(2023,'PIEMONTE','ASTI','Calliano',45.1,8.1,'Non utilizzato',10.0,'Nessuno','Abitazione')"
    )
    rows = run_sql(IMMOBILI_SQL / "mart_comuni.sql", columns, values)
    assert len(rows) == 1
    assert rows[0]["tipologia_top"] == "Abitazione"


@pytest.mark.contract
@pytest.mark.regression
def test_mart_finalita_coalesce_null_e_canoni() -> None:
    rows = run_sql(
        DETENZIONI_SQL / "mart_finalita.sql",
        ["anno", "finalita_pf", "canone_annuale"],
        "(2023,NULL,10.0),(2023,NULL,NULL),(2023,'Edilizia residenziale pubblica',5.0)",
    )
    assert rows == [
        {"anno": 2023, "finalita": "Non specificata", "n": 2, "canone_totale": 10.0},
        {"anno": 2023, "finalita": "Edilizia residenziale pubblica", "n": 1, "canone_totale": 5.0},
    ]
