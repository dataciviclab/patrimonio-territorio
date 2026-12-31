-- mart_finalita: detenzioni e canoni per finalità PF (include Non specificata)
SELECT
    anno,
    COALESCE(finalita_pf, 'Non specificata') AS finalita,
    COUNT(*) AS n,
    ROUND(SUM(COALESCE(canone_annuale, 0)), 0) AS canone_totale
FROM clean_input
GROUP BY 1, 2
ORDER BY n DESC, finalita
