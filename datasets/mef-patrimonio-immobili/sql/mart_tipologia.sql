-- mart_tipologia: distribuzione degli immobili per tipologia (solo tipologie valorizzate)
SELECT
    anno,
    tipologia_bene,
    COUNT(*) AS n
FROM clean_input
WHERE tipologia_bene IS NOT NULL
GROUP BY 1, 2
ORDER BY n DESC, tipologia_bene
