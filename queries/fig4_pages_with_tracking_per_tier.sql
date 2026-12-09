-- Figure 4: share of pages with at least one tracking request (all four blocklists) for the
-- top 10k pages, the top 100k pages, and all pages, for the first and last snapshot.
-- Ranks are the CrUX rank buckets provided by HTTP Archive (desktop root pages). As in the paper,
-- "all pages" counts all pages with tracking in our dataset, including pages without a CrUX rank.
WITH pages AS (
  SELECT DISTINCT date, page, rank
  FROM `httparchive.crawl.pages`
  WHERE date IN ('2021-03-01', '2026-03-01') AND client = 'desktop' AND is_root_page
),
tracked AS (
  SELECT DISTINCT date, page
  FROM `bamboo-chariot-267911.tracking_atlas_public.tracking_requests`
  WHERE date IN ('2021-03-01', '2026-03-01')
),
top_tiers AS (
  SELECT p.date, s.tier, COUNT(*) AS pages, COUNTIF(t.page IS NOT NULL) AS pages_with_tracking
  FROM pages p
  LEFT JOIN tracked t USING (date, page),
    UNNEST([STRUCT('1 top 10k' AS tier, 10000 AS max_rank), STRUCT('2 top 100k', 100000)]) s
  WHERE p.rank <= s.max_rank
  GROUP BY p.date, s.tier
),
all_pages AS (
  SELECT date, '3 all pages' AS tier,
    (SELECT COUNT(DISTINCT page) FROM pages p WHERE p.date = d.date) AS pages,
    COUNT(*) AS pages_with_tracking
  FROM tracked d
  GROUP BY date
)
SELECT date, tier, pages, pages_with_tracking,
  ROUND(pages_with_tracking / pages * 100, 2) AS pct_pages_with_tracking
FROM (SELECT * FROM top_tiers UNION ALL SELECT * FROM all_pages)
ORDER BY date, tier
