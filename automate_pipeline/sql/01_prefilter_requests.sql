
CREATE OR REPLACE TABLE `prefiltered_requests_{LIST_PLACEHOLDER}_{DATE_PLACEHOLDER}` AS (

-- Step 1: Isolate and deduplicate your active request targets safely
WITH deduped_requests AS (
  SELECT 
    page,
    url,
    type,
    document_url,
    SUBSTR(url, 0, 1000) as url_truncated,
    NET.HOST(url) as url_host,
    NET.REG_DOMAIN(url) as url_reg_domain
  FROM `doc_info`
  WHERE 
    date = '{DATE_FORMATTED}'
    and document_url is not null
  GROUP BY page, url, type, document_url
),

-- Step 2: Guarded relational matches (Ensures full_rule pattern actually matches the URL text)
matched_flat_rules AS (
  -- Tier A: Match Hostnames 
  SELECT 
    req.page, req.url_truncated, req.type, req.document_url,
    host.domain AS rule, 'hostname' AS rule_type, host.full_rule AS full_rule
  FROM deduped_requests req
  JOIN `{LIST_PLACEHOLDER}_{DATE_PLACEHOLDER}_domains` host 
    ON host.type = 'hostname' AND (req.url_host = host.domain OR ENDS_WITH(req.url_host, CONCAT('.', host.domain)))

  UNION ALL

  -- Tier B: Match Registered Domains
  SELECT 
    req.page, req.url_truncated, req.type, req.document_url,
    reg_dom.domain AS rule, 'reg_domain' AS rule_type, reg_dom.full_rule AS full_rule
  FROM deduped_requests req
  JOIN `\{LIST_PLACEHOLDER}_{DATE_PLACEHOLDER}_domains` reg_dom 
    ON reg_dom.type = 'reg_domain' 
    AND req.url_reg_domain = reg_dom.domain 

  UNION ALL

  -- Tier C: Match Substrings
SELECT 
  req.page, req.url_truncated, req.type, req.document_url,
  sub.rule AS rule, 'substring' AS rule_type, sub.full_rule AS full_rule
FROM deduped_requests req
CROSS JOIN `\{LIST_PLACEHOLDER}_{DATE_PLACEHOLDER}_regex_rules` sub
WHERE sub.type = 'substring'
  AND STRPOS(req.url_truncated, sub.rule) > 0

  UNION ALL

  -- Tier D: Match Regexes 
  SELECT 
    req.page, req.url_truncated, req.type, req.document_url,
    reg.rule AS rule, 'regexp' AS rule_type, reg.full_rule AS full_rule
  FROM deduped_requests req
  CROSS JOIN `\{LIST_PLACEHOLDER}_{DATE_PLACEHOLDER}_regex_rules` reg
  WHERE reg.type = 'regexp'
    AND REGEXP_CONTAINS(req.url_truncated, reg.rule)
)

-- Step 3: Fast aggregation using a group by to build the clean final structures
SELECT 
  FARM_FINGERPRINT(CONCAT(url_truncated, page, type, document_url)) as id, 
  url_truncated as url,
  page,
  type,
  document_url,
  ARRAY_AGG(STRUCT(rule, rule_type, full_rule )) as matched_rules
FROM matched_flat_rules
GROUP BY id, page, url_truncated, type, document_url
    )
    
