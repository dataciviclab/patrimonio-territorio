-- mart_sintesi: KPI nazionali degli immobili pubblici (una riga per anno)
SELECT
    anno,
    COUNT(*) AS totale,
    COUNT(CASE WHEN utilizzo_bene = 'Non utilizzato' THEN 1 END) AS non_utilizzati,
    COUNT(CASE WHEN utilizzo_bene = 'Inutilizzabile' THEN 1 END) AS inutilizzabili,
    COUNT(CASE WHEN utilizzo_bene = 'Utilizzato direttamente' THEN 1 END) AS utilizzati,
    ROUND(SUM(COALESCE(superficie_riferimento_mq, 0)), 0) AS superficie_totale_mq
FROM clean_input
GROUP BY anno
ORDER BY anno
