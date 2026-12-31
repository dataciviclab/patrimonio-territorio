-- mart_utilizzo: distribuzione degli immobili per stato d'uso (include Non specificato)
SELECT
    anno,
    COALESCE(utilizzo_bene, 'Non specificato') AS stato,
    COUNT(*) AS n
FROM clean_input
GROUP BY 1, 2
ORDER BY n DESC, stato
