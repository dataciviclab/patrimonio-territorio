"""Motore condiviso dei preprocess MEF patrimonio (immobili e detenzioni)."""

from __future__ import annotations

import csv
import io
import os
import sys
import tempfile
import zipfile
from collections.abc import Callable, Sequence
from pathlib import Path
from urllib.parse import quote

from lab_connectors.http import download

MEF_ROOT = "https://www.de.mef.gov.it/modules/documenti_it/attivo_patrimonio/immobili_{year}/"
ADEMPIMENTI_URL = MEF_ROOT + "Dati_Adempimento_Anno_{year}.csv"

IMMOBILI_COLUMNS = [
    "Settore Istituzionale",
    "Macrocategoria Amministrazione",
    "Tipologia Amministrazione",
    "Amministrazione Denominazione",
    "Amministrazione Codice Fiscale",
    "Regione (Amministrazione)",
    "Provincia (Amministrazione)",
    "Comune (Amministrazione)",
    "Cod. Comune (Amministrazione)",
    "Titolo proprietà",
    "Quota proprietà",
    "Titolo detenzione",
    "Detenzione Intera UI",
    "Superficie in detenzione",
    "Canone annuale",
    "Sogg. cedente (denominazione)",
    "Soggetto cedente (CF)",
    "ID bene",
    "Natura del bene",
    "Stato Accatastamento",
    "Sistema Catastale",
    "Regione del bene",
    "Provincia del bene",
    "Comune del bene",
    "Codice Comune del bene",
    "Indirizzo",
    "Numero Civico",
    "Fonte Georeferenziazione",
    "Precisione Georeferenziazione",
    "Immobile Geo-Ref.",
    "Latitudine",
    "Longitudine",
    "Identificativo catastale",
    "Codice Bene non accatastato",
    "Tipologia Bene Immobile",
    "Superficie (mq)",
    "Cubatura (mc)",
    "Sup. aree pertinenziali (mq)",
    "Superficie di Riferimento (mq)",
    "Epoca Costruzione",
    "Vinc. culturale/paesaggistico",
    "Natura Giuridica del Bene",
    "Diritto gravante sul terreno",
    "ID Compendio",
    "Descrizione Compendio",
    "Tipologia Compendio",
    "Utilizzo del bene",
    "Finalità",
    "Altra finalità",
    "ui data interamente a terzi",
    "ui data parzialmente a terzi",
]

DETENZIONI_COLUMNS = [
    "ID variazione",
    "Settore Istituzionale",
    "Macrocategoria Amministrazione",
    "Tipologia Amministrazione",
    "Amministrazione Denominazione",
    "Amministrazione Codice Fiscale",
    "Regione (Amministrazione)",
    "Provincia (Amministrazione)",
    "Comune (Amministrazione)",
    "Cod. Comune (Amministrazione)",
    "Tipo detenzione a terzi",
    "Detenzione Intera UI",
    "Superficie in detenzione",
    "Canone annuale",
    "Data decorrenza",
    "Data scadenza",
    "Sogg. ricevente (tipo)",
    "Sogg. ricevente (denominaz.)",
    "Sogg. ricevente (CF)",
    "Soggetto ricevente PA",
    "Finalità PF",
    "ID bene",
    "Natura del bene",
    "Tipologia Bene Immobile",
    "Superficie di Riferimento (mq)",
]


def _log(message: str) -> None:
    print(f"[preprocess] {message}", file=sys.stderr)


def _zip_variants(zip_name: str) -> list[str]:
    base = zip_name.replace(" ", "-")
    variants = [base]
    if "'" in base:
        variants.append(base.replace("'", "_"))
        variants.append(base.replace("'", ""))
    return variants


def _download_to_cache(
    zip_name: str,
    year: str,
    dest: Path,
    *,
    base_url: str,
    download_fn: Callable[..., bytes],
    timeout: int,
) -> tuple[bool, str]:
    errors: list[str] = []
    tmp_path = dest.with_name(f".{dest.name}.part")
    for variant in _zip_variants(zip_name):
        url = base_url.format(year=year) + quote(variant)
        try:
            payload = download_fn(url, timeout=timeout)
        except (RuntimeError, ValueError, OSError) as exc:
            errors.append(f"{variant}: {exc}")
            _log(f"download fallito {variant}: {exc}")
            continue
        try:
            tmp_path.write_bytes(payload)
            if not zipfile.is_zipfile(tmp_path):
                raise zipfile.BadZipFile("payload non è uno ZIP valido")
            tmp_path.replace(dest)
            return True, ""
        except (OSError, zipfile.BadZipFile) as exc:
            errors.append(f"{variant}: {exc}")
            _log(f"download non valido {variant}: {exc}")
            tmp_path.unlink(missing_ok=True)
            continue
    tmp_path.unlink(missing_ok=True)
    return False, "; ".join(errors)


def _read_csv_from_zip(zip_path: Path, csv_name: str) -> str:
    with zipfile.ZipFile(zip_path) as archive:
        names = archive.namelist()
        inner_csv = csv_name if csv_name in names else next(n for n in names if n.endswith(".csv"))
        raw = archive.read(inner_csv)
    try:
        return raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        return raw.decode("latin-1")


def _load_zip_csv(
    zip_name: str,
    csv_name: str,
    *,
    year: str,
    cache_dir: Path,
    base_url: str,
    download_fn: Callable[..., bytes],
    timeout: int,
) -> tuple[str | None, str]:
    zip_path = cache_dir / zip_name
    if zip_path.exists() and not zipfile.is_zipfile(zip_path):
        _log(f"cache corrotta {zip_name}: rimossa e riscaricata")
        zip_path.unlink(missing_ok=True)
    for attempt in range(2):
        if not zip_path.exists():
            ok, error = _download_to_cache(
                zip_name,
                year,
                zip_path,
                base_url=base_url,
                download_fn=download_fn,
                timeout=timeout,
            )
            if not ok:
                return None, error
        try:
            return _read_csv_from_zip(zip_path, csv_name), ""
        except (OSError, KeyError, StopIteration, zipfile.BadZipFile) as exc:
            zip_path.unlink(missing_ok=True)
            if attempt == 0:
                _log(f"cache corrotta {zip_name} ({exc}): rimossa e riscaricata")
                continue
            return None, str(exc)
    return None, "cache non leggibile"


def run(
    year: str,
    output_path: str | Path,
    *,
    base_url: str,
    column_name: str,
    columns: Sequence[str],
    download_fn: Callable[..., bytes] = download,
    cache_dir: Path | None = None,
    timeout: int = 120,
) -> None:
    """Scarica i CSV elencati negli adempimenti, li unisce e scrive l'output."""
    output_path = Path(output_path)
    cache_dir = Path(cache_dir) if cache_dir is not None else Path.cwd() / "cache"
    cache_dir.mkdir(parents=True, exist_ok=True)

    ademp_url = ADEMPIMENTI_URL.format(year=year)
    _log(f"Download adempimenti: {ademp_url}")
    raw = download_fn(ademp_url, timeout=timeout)
    try:
        ademp_raw = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        ademp_raw = raw.decode("latin-1")

    reader = csv.DictReader(io.StringIO(ademp_raw), delimiter=";")
    csv_names = sorted(
        {row.get(column_name, "").strip() for row in reader if row.get(column_name, "").strip()}
    )
    total_expected = len(csv_names)
    _log(f"Trovati {total_expected} file da scaricare")

    tmp_fd, tmp_name = tempfile.mkstemp(
        prefix=f".{output_path.name}.", suffix=".tmp", dir=str(output_path.parent)
    )
    os.close(tmp_fd)
    tmp_path = Path(tmp_name)
    total_ok = 0
    total_rows = 0
    failed: list[str] = []
    try:
        with open(tmp_path, "w", newline="", encoding="utf-8") as fout:
            writer = csv.DictWriter(fout, fieldnames=list(columns), delimiter=";")
            writer.writeheader()
            for csv_name in csv_names:
                base_zip = csv_name.replace(".csv", ".zip")
                content, error = _load_zip_csv(
                    base_zip,
                    csv_name,
                    year=year,
                    cache_dir=cache_dir,
                    base_url=base_url,
                    download_fn=download_fn,
                    timeout=timeout,
                )
                if content is None:
                    failed.append(base_zip)
                    _log(f"ERRORE download {base_zip}, skip: {error}")
                    continue
                rows_this = 0
                row_reader = csv.DictReader(io.StringIO(content), delimiter=";")
                for row in row_reader:
                    writer.writerow(row)
                    rows_this += 1
                total_ok += 1
                total_rows += rows_this
                _log(f"{base_zip}: +{rows_this} righe (tot {total_rows})")

        if total_ok < total_expected:
            detail = f"; falliti: {', '.join(failed)}" if failed else ""
            _log(f"FATAL: processati {total_ok}/{total_expected} file{detail}")
            sys.exit(1)

        tmp_path.replace(output_path)
        _log(f"Fatto: {total_rows} righe scritte in {output_path}")
    finally:
        tmp_path.unlink(missing_ok=True)
