# Support dataset

Questa cartella ospita le anagrafiche / support dataset usati dai dataset
principali in `datasets/` (es. liste comuni, codici gestionali, dizionari).

## Regole

- un support dataset è una directory con `dataset.yml` + `sql/`, come i
  dataset principali
- si esegue con `make seeds` (prima dei dataset principali)
- si dichiara nei `mart` o nei `clean` dei dataset che lo consumano
- quando è condiviso tra più repo del Lab, valutare il repo dedicato

Al momento il repo non espone support dataset.
