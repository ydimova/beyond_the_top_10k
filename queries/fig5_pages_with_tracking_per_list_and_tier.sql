-- Figure 5: share of pages with at least one tracking request per blocklist, for the top 10k pages
-- and all pages, for the first and last snapshot (desktop root pages). As in the paper, "all pages"
-- counts all pages with tracking in our dataset, including pages without a CrUX rank.
WITH pages AS (
  SELECT DISTINCT date, page, rank
  FROM `httparchive.crawl.pages`
  WHERE date IN ('2021-03-01', '2026-03-01') AND client = 'desktop' AND is_root_page
),
page_totals AS (
  SELECT date, COUNT(*) AS all_pages, COUNTIF(rank <= 10000) AS top_10k_pages
  FROM pages
  GROUP BY date
),
tracked AS (
  SELECT DISTINCT t.date, t.page, b.list
  FROM `bamboo-chariot-267911.tracking_atlas_public.tracking_requests` t, UNNEST(t.blocked_by) b
  WHERE t.date IN ('2021-03-01', '2026-03-01')
),
counts AS (
  SELECT t.date, t.list,
    COUNTIF(p.rank <= 10000) AS top_10k_with_tracking,
    COUNT(*) AS all_with_tracking
  FROM tracked t
  LEFT JOIN pages p USING (date, page)
  GROUP BY t.date, t.list
)
SELECT
  date, list,
  ROUND(top_10k_with_tracking / top_10k_pages * 100, 2) AS pct_top_10k,
  ROUND(all_with_tracking / all_pages * 100, 2) AS pct_all_pages
FROM counts
JOIN page_totals USING (date)
ORDER BY date, list
