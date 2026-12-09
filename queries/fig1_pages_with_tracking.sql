-- Figure 1: pages in HTTP Archive and pages with at least one tracking request (all four blocklists),
-- for the first and last snapshot. Desktop root pages only, as in the paper.
WITH all_pages AS (
  SELECT date, COUNT(DISTINCT page) AS pages
  FROM `httparchive.crawl.pages`
  WHERE date IN ('2021-03-01', '2026-03-01') AND client = 'desktop' AND is_root_page
  GROUP BY date
),
tracked_pages AS (
  SELECT date, COUNT(DISTINCT page) AS pages_with_tracking
  FROM `bamboo-chariot-267911.tracking_atlas_public.tracking_requests`
  WHERE date IN ('2021-03-01', '2026-03-01')
  GROUP BY date
)
SELECT
  date,
  pages AS pages_in_httparchive,
  pages_with_tracking,
  ROUND(pages_with_tracking / pages * 100, 2) AS pct_pages_with_tracking
FROM all_pages
JOIN tracked_pages USING (date)
ORDER BY date
