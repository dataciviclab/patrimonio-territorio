"""Regressioni su clean/preprocess key del patrimonio MEF.

Markers: regression, pure_unit.
"""

from __future__ import annotations

import importlib.util
import io
import sys
import zipfile
from pathlib import Path

import duckdb
import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
IMMOBILI_DIR = REPO_ROOT / "datasets" / "mef-patrimonio-immobili"
DETENZIONI_DIR = REPO_ROOT / "datasets" / "mef-patrimonio-detenzioni"


def _load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _toolkit_macros() -> str:
    import toolkit

    return (Path(toolkit.__file__).parent / "sql" / "macros.sql").read_text(encoding="utf-8")


@pytest.mark.regression
def test_clean_immobili_decodes_accented_si_flags() -> None:
    """I flag MEF sono 'Sì' (accento): 'Si' li rendeva tutti FALSE."""
    preprocess = _load_module("pt_preprocess_immobili", IMMOBILI_DIR / "preprocess.py")
    columns = preprocess.COLUMNS
    con = duckdb.connect()
    try:
        con.execute(_toolkit_macros())
        col_defs = ", ".join(f'"{column}" VARCHAR' for column in columns)
        con.execute(f"CREATE TABLE raw_input ({col_defs})")
        placeholders = ", ".join("?" for _ in columns)
        flags = {
            "Immobile Geo-Ref.": "Sì",
            "ui data interamente a terzi": "Sì",
            "ui data parzialmente a terzi": "No",
        }
        con.execute(
            f"INSERT INTO raw_input VALUES ({placeholders})",
            [flags.get(column) for column in columns],
        )
        con.execute(
            f"INSERT INTO raw_input VALUES ({placeholders})",
            [
                {
                    "Immobile Geo-Ref.": "No",
                    "ui data interamente a terzi": "",
                    "ui data parzialmente a terzi": "Sì",
                }.get(column)
                for column in columns
            ],
        )
        sql = (
            (IMMOBILI_DIR / "sql" / "clean.sql")
            .read_text(encoding="utf-8")
            .replace("{year}", "2023")
        )
        rows = con.execute(sql).fetchall()
        names = [description[0] for description in con.description]
    finally:
        con.close()

    out = [dict(zip(names, row, strict=True)) for row in rows]
    assert [row["immobile_georef"] for row in out] == [True, False]
    assert [row["ui_data_interamente_terzi"] for row in out] == [True, False]
    assert [row["ui_data_parzialmente_terzi"] for row in out] == [False, True]


def _fake_zip(inner_name: str, n_rows: int) -> bytes:
    content = "ID variazione;Amministrazione Denominazione\n" + "".join(
        f"{index};COMUNE_{index}\n" for index in range(1, n_rows + 1)
    )
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as archive:
        archive.writestr(inner_name, content)
    return buf.getvalue()


def _run_detenzioni_preprocess(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    names: list[str],
    failing: set[str] | None = None,
):
    preprocess = _load_module("pt_preprocess_detenzioni", DETENZIONI_DIR / "preprocess.py")
    failing = failing or set()
    zips = {
        f"{name}.zip": _fake_zip(f"{name}.csv", 2 if name.endswith("A") else 1) for name in names
    }

    def fake_download(url: str, timeout: int | None = None) -> bytes:
        if "Dati_Adempimento" in url:
            return (
                "Nome file Detenzioni a favore di terzi\n"
                + "\n".join(f"{name}.csv" for name in names)
                + "\n"
            ).encode()
        filename = url.rsplit("/", 1)[-1]
        if filename in failing:
            raise RuntimeError("download simulato fallito")
        if filename in zips:
            return zips[filename]
        raise RuntimeError(f"URL inatteso: {url}")

    monkeypatch.setattr(preprocess, "download", fake_download)
    monkeypatch.setattr(preprocess, "__file__", str(tmp_path / "preprocess.py"))
    output = tmp_path / "raw_detenzioni_2023.csv"
    monkeypatch.setattr(sys, "argv", ["preprocess.py", "2023", str(output)])
    return preprocess, output


@pytest.mark.regression
def test_preprocess_detenzioni_conta_righe_e_file(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    preprocess, output = _run_detenzioni_preprocess(tmp_path, monkeypatch, ["Det_A", "Det_B"])
    preprocess.main()
    captured = capsys.readouterr()
    assert "Det_A.zip: +2 righe (tot 2)" in captured.err
    assert "Det_B.zip: +1 righe (tot 3)" in captured.err
    assert "Fatto: 3 righe scritte" in captured.err
    assert len(output.read_text(encoding="utf-8").splitlines()) == 4  # header + 3 righe


@pytest.mark.regression
def test_preprocess_detenzioni_fallisce_se_manca_un_file(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    preprocess, output = _run_detenzioni_preprocess(
        tmp_path, monkeypatch, ["Det_A", "Det_B"], failing={"Det_B.zip"}
    )
    output.write_text("contenuto precedente", encoding="utf-8")
    with pytest.raises(SystemExit) as excinfo:
        preprocess.main()
    assert excinfo.value.code == 1
    assert "FATAL: processati 1/2 file" in capsys.readouterr().err
    # Scrittura atomica: il file precedente resta intatto e non trapela il temp.
    assert output.read_text(encoding="utf-8") == "contenuto precedente"
    assert list(tmp_path.glob(".*.tmp")) == []


@pytest.mark.regression
def test_preprocess_detenzioni_riscarica_cache_corrotta(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    preprocess, output = _run_detenzioni_preprocess(tmp_path, monkeypatch, ["Det_A"])
    cache_dir = tmp_path / "cache"
    cache_dir.mkdir()
    (cache_dir / "Det_A.zip").write_bytes(b"non uno zip")
    preprocess.main()
    captured = capsys.readouterr()
    assert "cache corrotta Det_A.zip" in captured.err
    assert "Fatto: 2 righe scritte" in captured.err
    assert output.exists()
    assert zipfile.is_zipfile(cache_dir / "Det_A.zip")


@pytest.mark.pure_unit
def test_dashboard_sql_helpers_quote_e_filtrano() -> None:
    helpers = _load_module("pt_sql_helpers", REPO_ROOT / "dashboard" / "sql_helpers.py")
    con = duckdb.connect()
    try:
        con.execute(
            """
            CREATE TABLE immobili AS SELECT * FROM (VALUES
                ('L''AQUILA','L''AQUILA','ABRUZZO',42.35,13.40,'Ufficio','Utilizzato direttamente'),
                ('Calliano','ASTI','PIEMONTE',45.0,8.0,'Ufficio','Utilizzato direttamente'),
                ('Calliano','TRENTO','TRENTINO ALTO ADIGE',45.9,11.1,'Ufficio','Non utilizzato')
            ) AS t(comune_bene, provincia_bene, regione_bene, latitudine, longitudine,
                   tipologia_bene, utilizzo_bene)
            """
        )
        where_aq = helpers.where_immobili_comune("L'AQUILA", "L'AQUILA", "ABRUZZO")
        assert "comune_bene = 'L''AQUILA'" in where_aq
        assert "provincia_bene = 'L''AQUILA'" in where_aq
        assert con.execute(f"SELECT COUNT(*) FROM immobili WHERE {where_aq}").fetchone()[0] == 1

        where_calliano = helpers.where_immobili_comune("Calliano", "ASTI", "PIEMONTE")
        assert (
            con.execute(f"SELECT COUNT(*) FROM immobili WHERE {where_calliano}").fetchone()[0] == 1
        )

        where_filters = helpers.where_immobili_comune(
            "Calliano",
            "TRENTO",
            "TRENTINO ALTO ADIGE",
            filtro_tipo=("Ufficio", "Palazzo storico, castello"),
            filtro_util=("Non utilizzato",),
        )
        assert (
            con.execute(f"SELECT COUNT(*) FROM immobili WHERE {where_filters}").fetchone()[0] == 1
        )

        where_region = helpers.where_mappa_comuni("VALLE D'AOSTA")
        assert "regione_bene = 'VALLE D''AOSTA'" in where_region
    finally:
        con.close()
