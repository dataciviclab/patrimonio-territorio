"""Helper puri per costruire clausole SQL della dashboard.

Nessuna dipendenza da Streamlit/lab-connectors: li importa `sources.py` e sono
testabili con DuckDB. I valori provengono dalle selectbox (comuni, regioni,
filtri) e vanno sempre quotati come literal SQL.
"""

from __future__ import annotations

from collections.abc import Iterable


def sql_literal(value: str) -> str:
    """Quota un valore stringa per DuckDB, raddoppiando gli apostrofi."""
    return "'" + str(value).replace("'", "''") + "'"


def _in_clause(column: str, values: Iterable[str]) -> str:
    literals = ", ".join(sql_literal(value) for value in values)
    return f"{column} IN ({literals})"


def where_immobili_comune(
    comune: str,
    provincia: str | None = None,
    regione: str | None = None,
    filtro_tipo: Iterable[str] = (),
    filtro_util: Iterable[str] = (),
    *,
    coordinate: bool = True,
) -> str:
    """WHERE per gli immobili di un comune, senza ambiguità tra omonimi."""
    clauses = [f"comune_bene = {sql_literal(comune)}"]
    if provincia:
        clauses.append(f"provincia_bene = {sql_literal(provincia)}")
    if regione:
        clauses.append(f"regione_bene = {sql_literal(regione)}")
    if coordinate:
        clauses.append("latitudine IS NOT NULL AND longitudine IS NOT NULL")
    if filtro_tipo:
        clauses.append(_in_clause("tipologia_bene", filtro_tipo))
    if filtro_util:
        clauses.append(_in_clause("utilizzo_bene", filtro_util))
    return " AND ".join(clauses)


def where_mappa_comuni(regione: str | None = None) -> str:
    """WHERE per l'elenco comuni della mappa (solo righe georeferenziate)."""
    clauses = ["latitudine IS NOT NULL", "longitudine IS NOT NULL"]
    if regione:
        clauses.append(f"regione_bene = {sql_literal(regione)}")
    return " AND ".join(clauses)
