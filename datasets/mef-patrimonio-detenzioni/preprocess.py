#!/usr/bin/env python3
"""Scarica, estrae e unisce i 31 ZIP Det_* per un dato anno."""

import sys
from pathlib import Path

from lab_connectors.http import download

_DATASETS_DIR = Path(__file__).resolve().parents[1]
if str(_DATASETS_DIR) not in sys.path:
    sys.path.insert(0, str(_DATASETS_DIR))

from _shared.mef_patrimonio import DETENZIONI_COLUMNS, run  # noqa: E402

MEF_BASE = (
    "https://www.de.mef.gov.it/modules/documenti_it/attivo_patrimonio/immobili_{year}/opendata_det/"
)
ADEMPIMENTI_COLUMN = "Nome file Detenzioni a favore di terzi"
COLUMNS = DETENZIONI_COLUMNS


def main() -> None:
    if len(sys.argv) < 3:
        print("Usage: preprocess.py <year> <output_path>", file=sys.stderr)
        sys.exit(1)
    run(
        sys.argv[1],
        sys.argv[2],
        base_url=MEF_BASE,
        column_name=ADEMPIMENTI_COLUMN,
        columns=COLUMNS,
        download_fn=download,
        cache_dir=Path(__file__).resolve().parent / "cache",
    )


if __name__ == "__main__":
    main()
