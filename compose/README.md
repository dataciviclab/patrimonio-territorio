# compose

Dataset **derivati**: leggono i dataset di `datasets/` (e `support/`) per
produrre output nuovi — join tra fonti, confronti, indicatori compositi.

```
support/  →  datasets/  →  compose/
```

Se il calcolo riguarda una sola fonte, resta in
`datasets/<slug>/sql/mart_*.sql`. Un compose usa lo stesso contratto
`dataset.yml` e gira dopo i dataset con `make compose` / `make run-all`.

Al momento il repo non espone compose dataset.
