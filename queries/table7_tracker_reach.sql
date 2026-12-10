-- Table 7 and Figure 8: reach of tracking entities per tier (March 2026). Tracking requests are mapped
-- to entities via their registrable domain (domain_entity_mapping, from Disconnect and WhoTracksMe;
-- domains without a known parent are their own entity). Reach = pages with at least one tracking
-- request of the entity / pages with tracking in the tier. Returns the 100 most prevalent entities
-- per tier; `python run.py table7` prints the top 10 (Table 7) and the overlap (Figure 8).
-- As in the paper, entity reach counts desktop root pages with a CrUX rank, divided by all pages with
-- tracking in the tier (for "all pages", this includes about 5k pages without a rank).
WITH mapping AS (
  SELECT domain, entity FROM UNNEST([__DOMAIN_ENTITY_MAPPING__])
),
pages AS (
  SELECT DISTINCT page, rank
  FROM `httparchive.crawl.pages`
  WHERE date = '2026-03-01' AND client = 'desktop' AND is_root_page
),
requests AS (
  SELECT DISTINCT t.page, NET.REG_DOMAIN(t.url) AS domain
  FROM `bamboo-chariot-267911.tracking_atlas_public.tracking_requests` t
  WHERE t.date = '2026-03-01'
),
tiers AS (
  SELECT s.tier, r.page, r.domain
  FROM requests r
  JOIN pages p USING (page),
    UNNEST([STRUCT('top 10k' AS tier, 10000 AS max_rank),
            STRUCT('top 100k', 100000),
            STRUCT('all pages', 1000000000)]) s
  WHERE p.rank <= s.max_rank
),
tracked_pages AS (
  SELECT tier, COUNT(DISTINCT page) AS pages_with_tracking FROM tiers WHERE tier != 'all pages' GROUP BY tier
  UNION ALL
  SELECT 'all pages', COUNT(DISTINCT page) FROM requests
),
entity_pages AS (
  SELECT tier, m.entity, COUNT(DISTINCT page) AS pages
  FROM tiers
  JOIN mapping m USING (domain)
  GROUP BY tier, m.entity
)
SELECT
  tier,
  ROW_NUMBER() OVER (PARTITION BY tier ORDER BY pages DESC, entity) AS position,
  entity,
  ROUND(pages / pages_with_tracking * 100, 2) AS reach_pct
FROM entity_pages
JOIN tracked_pages USING (tier)
QUALIFY position <= 100
ORDER BY tier, position
