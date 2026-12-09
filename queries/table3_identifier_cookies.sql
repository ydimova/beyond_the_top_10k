-- Table 3: share of pages with tracking and tracking domains per page with tracking, detected by
-- blocklists and by identifier cookies, per tier (March 2026). Reads the per-page metrics table:
--   has_tracking / n_tracking_domains: blocklist-based detections (all four lists)
--   in_both_months: page also crawled in February 2026 (denominator for identifier cookies)
--   n_id_domains: domains setting identifier cookies on the page (Section 4.4)
SELECT
  s.tier,
  ROUND(COUNTIF(has_tracking) / COUNT(*) * 100, 2) AS pct_pages_blocklists,
  ROUND(AVG(IF(has_tracking, n_tracking_domains, NULL)), 2) AS domains_per_page_blocklists,
  ROUND(COUNTIF(n_id_domains > 0) / COUNTIF(in_both_months) * 100, 2) AS pct_pages_id_cookies,
  ROUND(AVG(IF(n_id_domains > 0, n_id_domains, NULL)), 2) AS domains_per_page_id_cookies
FROM `bamboo-chariot-267911.tracking_atlas_public.per_page_metrics_2026_03_01`,
  UNNEST([STRUCT('1 top 10k' AS tier, 10000 AS max_rank),
          STRUCT('2 top 100k', 100000),
          STRUCT('3 all pages', 1000000000)]) s
WHERE rank <= s.max_rank
GROUP BY s.tier
ORDER BY s.tier
