# Registry

Questa cartella contiene `registry/registry.json`, il catalogo del repo
generato dal builder `toolkit registry build`.

- si rigenera con `make registry-write` (dry-run: `make registry`) o via
  pipeline post-merge (`registry-update-pr`)
- non si modifica a mano: dataset, mart, colonne e periodi derivano dai
  metadata/output della pipeline
- è parte del contratto pubblico: i consumer cross-repo leggono questo
  artifact (prefisso GCS `patrimonio_territorio/`)
