-- mart_comuni: aggregato per comune (comune omonimo in provincia diversa = riga diversa)
-- Usato dalla dashboard per l'elenco comuni della mappa; coordinate medie non pesate.
-- tipologia_top: tipologia modale con tie-break alfabetico deterministico.
WITH base AS (
    SELECT *
    FROM clean_input
    WHERE latitudine IS NOT NULL AND longitudine IS NOT NULL
),
tip_counts AS (
    SELECT
        anno,
        regione_bene,
        provincia_bene,
        comune_bene,
        tipologia_bene,
        COUNT(*) AS n
    FROM base
    GROUP BY 1, 2, 3, 4, 5
),
top_tip AS (
    SELECT anno, regione_bene, provincia_bene, comune_bene, tipologia_bene AS tipologia_top
    FROM (
        SELECT
            *,
            ROW_NUMBER() OVER (
                PARTITION BY anno, regione_bene, provincia_bene, comune_bene
                ORDER BY n DESC, tipologia_bene
            ) AS rn
        FROM tip_counts
    ) ranked
    WHERE rn = 1
),
aggregati AS (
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
        COUNT(CASE WHEN vincoli != 'Nessuno' AND vincoli IS NOT NULL THEN 1 END) AS vincolati
    FROM base
    GROUP BY 1, 2, 3, 4
)
SELECT
    a.anno,
    a.regione_bene,
    a.provincia_bene,
    a.comune_bene,
    a.lat,
    a.lon,
    a.totale,
    a.non_utilizzati,
    a.inutilizzabili,
    a.pct_inutilizzati,
    a.superficie_totale_mq,
    a.vincolati,
    t.tipologia_top
FROM aggregati a
LEFT JOIN top_tip t
    ON a.anno = t.anno
    AND a.regione_bene = t.regione_bene
    AND a.provincia_bene = t.provincia_bene
    AND a.comune_bene = t.comune_bene
ORDER BY a.regione_bene, a.provincia_bene, a.comune_bene
