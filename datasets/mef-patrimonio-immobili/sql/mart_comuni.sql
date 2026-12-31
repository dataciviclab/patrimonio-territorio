-- mart_comuni: aggregato per comune (comune omonimo in provincia diversa = riga diversa)
-- Usato dalla dashboard per l'elenco comuni della mappa; coordinate medie non pesate.
SELECT
    anno,
    regione_bene,
    provincia_bene,
    comune_bene,
    ROUND(AVG(latitudine), 5) AS lat,
    ROUND(AVG(longitudine), 5) AS lon,
    COUNT(*) AS totale,
    COUNT(CASE WHEN utilizzo_bene = 'Non utilizzato' THEN 1 END) AS non_utilizzati,
    COUNT(CASE WHEN utilizzo_bene = 'Inutilizzabile' THEN 1 END) AS inutilizzabili,
    ROUND(
        100.0 * COUNT(CASE WHEN utilizzo_bene = 'Non utilizzato' THEN 1 END)
        / COUNT(*),
        1
    ) AS pct_inutilizzati,
    ROUND(SUM(COALESCE(superficie_riferimento_mq, 0)), 0) AS superficie_totale_mq,
    COUNT(CASE WHEN vincoli != 'Nessuno' AND vincoli IS NOT NULL THEN 1 END) AS vincolati,
    MODE() WITHIN GROUP (ORDER BY tipologia_bene) AS tipologia_top
FROM clean_input
WHERE latitudine IS NOT NULL AND longitudine IS NOT NULL
GROUP BY 1, 2, 3, 4
ORDER BY regione_bene, provincia_bene, comune_bene
