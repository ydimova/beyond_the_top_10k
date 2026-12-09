-- Figure 2: share of tracking requests per blocklist, computed as unique (page, request URL) pairs,
-- relative to all unique (page, request URL) pairs in HTTP Archive (desktop root pages).
-- Counting all HTTP Archive requests processes several hundred GB per snapshot, so the totals are
-- given as constants (computed by us from httparchive.crawl.requests, see data/httparchive_totals.csv).
WITH totals AS (
  SELECT DATE '2021-03-01' AS date, 573366611 AS requests_in_httparchive UNION ALL
  SELECT DATE '2026-03-01', 1235232517
),
per_list AS (
  SELECT t.date, b.list, COUNT(DISTINCT CONCAT(t.page, ' ', t.url)) AS tracking_requests
  FROM `bamboo-chariot-267911.tracking_atlas_public.tracking_requests` t, UNNEST(t.blocked_by) b
  WHERE t.date IN ('2021-03-01', '2026-03-01')
  GROUP BY t.date, b.list
  UNION ALL
  SELECT date, 'all lists', COUNT(DISTINCT CONCAT(page, ' ', url))
  FROM `bamboo-chariot-267911.tracking_atlas_public.tracking_requests`
  WHERE date IN ('2021-03-01', '2026-03-01')
  GROUP BY date
)
SELECT
  date, list, tracking_requests, requests_in_httparchive,
  ROUND(tracking_requests / requests_in_httparchive * 100, 2) AS pct_tracking_requests
FROM per_list
JOIN totals USING (date)
ORDER BY date, pct_tracking_requests DESC
