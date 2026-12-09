-- Figure 6: average number of tracking domains (eTLD+1) and tracking requests (unique URLs) per page
-- with tracking, for the top 10k pages, the top 100k pages, and all pages, first and last snapshot.
-- As in the paper, "all pages" averages over all pages with tracking, including pages without a CrUX rank.
WITH pages AS (
  SELECT DISTINCT date, page, rank
  FROM `httparchive.crawl.pages`
  WHERE date IN ('2021-03-01', '2026-03-01') AND client = 'desktop' AND is_root_page
),
per_page AS (
  SELECT
    date, page,
    COUNT(DISTINCT NET.REG_DOMAIN(url)) AS tracking_domains,
    COUNT(DISTINCT url) AS tracking_requests
  FROM `bamboo-chariot-267911.tracking_atlas_public.tracking_requests`
  WHERE date IN ('2021-03-01', '2026-03-01')
  GROUP BY date, page
)
SELECT
  t.date,
  s.tier,
  ROUND(AVG(t.tracking_domains), 2) AS tracking_domains_per_page,
  ROUND(AVG(t.tracking_requests), 1) AS tracking_requests_per_page
FROM per_page t
LEFT JOIN pages p USING (date, page),
  UNNEST([STRUCT('1 top 10k' AS tier, 10000 AS max_rank),
          STRUCT('2 top 100k', 100000),
          STRUCT('3 all pages', NULL)]) s
WHERE s.max_rank IS NULL OR p.rank <= s.max_rank
GROUP BY t.date, s.tier
ORDER BY t.date, s.tier
