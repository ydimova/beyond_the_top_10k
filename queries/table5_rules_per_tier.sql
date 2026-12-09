-- Table 5: number of distinct matched rules per blocklist in three non-overlapping tiers
-- (top 10k, 10k-100k, beyond 100k) in March 2026. scripts/table5_rules_per_tier.py adds the
-- percentages relative to the number of rules in each blocklist (blocklists/).
WITH pages AS (
  SELECT DISTINCT page, rank
  FROM `httparchive.crawl.pages`
  WHERE date = '2026-03-01' AND client = 'desktop' AND is_root_page
),
matches AS (
  SELECT t.page, b.list, r.matched_rule
  FROM `bamboo-chariot-267911.tracking_atlas_public.tracking_requests` t,
    UNNEST(t.blocked_by) b,
    UNNEST(b.matched_rules) r
  WHERE t.date = '2026-03-01'
)
SELECT
  m.list,
  CASE WHEN p.rank <= 10000 THEN '1 top 10k'
       WHEN p.rank <= 100000 THEN '2 10k-100k'
       ELSE '3 long tail' END AS tier,
  COUNT(DISTINCT m.matched_rule) AS matched_rules
FROM matches m
JOIN pages p USING (page)
GROUP BY m.list, tier
ORDER BY m.list, tier
