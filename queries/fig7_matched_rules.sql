-- Figure 7: number of distinct matched rules per blocklist on the top 10k pages and on all pages,
-- for the first and last snapshot. scripts/fig7_matched_rules.py divides these counts by the number
-- of rules in each blocklist snapshot (blocklists/).
WITH top_10k AS (
  SELECT DISTINCT date, page
  FROM `httparchive.crawl.pages`
  WHERE date IN ('2021-03-01', '2026-03-01') AND client = 'desktop' AND is_root_page AND rank <= 10000
),
matches AS (
  SELECT t.date, t.page, b.list, r.matched_rule
  FROM `bamboo-chariot-267911.tracking_atlas_public.tracking_requests` t,
    UNNEST(t.blocked_by) b,
    UNNEST(b.matched_rules) r
  WHERE t.date IN ('2021-03-01', '2026-03-01')
)
SELECT
  m.date,
  m.list,
  COUNT(DISTINCT IF(k.page IS NOT NULL, m.matched_rule, NULL)) AS matched_rules_top_10k,
  COUNT(DISTINCT m.matched_rule) AS matched_rules_all_pages
FROM matches m
LEFT JOIN top_10k k USING (date, page)
GROUP BY m.date, m.list
ORDER BY m.date, m.list
