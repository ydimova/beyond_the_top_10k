CREATE OR REPLACE TABLE
`prefiltered_requests_with_candidate_exceptions_{LIST_PLACEHOLDER}_{DATE_PLACEHOLDER}`
AS

WITH flattened_requests AS (
  SELECT
    req.id,
    req.url,
    req.page,
    req.type,
    req.document_url,

    REGEXP_REPLACE(req.document_url, r'^blob:', '')
      AS normalized_document_url,

    mr.full_rule AS sql_prefilter_rule,
    mr.rule AS simplified_rule,
    mr.rule_type AS rule_type

  FROM `prefiltered_requests_{LIST_PLACEHOLDER}_{DATE_PLACEHOLDER}` req
  LEFT JOIN UNNEST(req.matched_rules) mr
),

requests_with_domains AS (
  SELECT
    id,
    url,
    page,
    type,
    document_url,

    NET.HOST(url) AS url_hostname,
    NET.REG_DOMAIN(url) AS url_reg_domain,

    NET.HOST(normalized_document_url) AS doc_hostname,
    NET.REG_DOMAIN(normalized_document_url) AS doc_reg_domain,

    NET.REG_DOMAIN(url) != NET.REG_DOMAIN(normalized_document_url)
      AS is_third_party,

    sql_prefilter_rule,
    simplified_rule,
    rule_type

  FROM flattened_requests
)

SELECT
  f.id,
  f.url,
  f.page,
  f.type,
  f.document_url,

  f.is_third_party,
  f.doc_hostname,
  f.doc_reg_domain,

  f.sql_prefilter_rule,
  f.simplified_rule,
  f.rule_type,

  ARRAY_SLICE(
    ARRAY_AGG(el.full_rule IGNORE NULLS),
    0,
    100
  ) AS candidate_exceptions

FROM requests_with_domains f

LEFT JOIN `{LIST_PLACEHOLDER}_{DATE_PLACEHOLDER}_exceptions` el
ON (
  (
    (el.rule_type = 'hostname'
      OR el.rule_type = 'reg_domain')
    AND (
      f.url_hostname = el.simplified_rule
      OR f.url_reg_domain = el.simplified_rule
    )
  )
  OR (
    el.rule_type = 'regexp'
    AND REGEXP_CONTAINS(f.url, el.simplified_rule)
  )
  OR (
    el.rule_type = 'substring'
    AND INSTR(f.url, el.simplified_rule) > 0
  )
)

GROUP BY
  f.id,
  f.url,
  f.page,
  f.type,
  f.document_url,
  f.is_third_party,
  f.doc_hostname,
  f.doc_reg_domain,
  f.sql_prefilter_rule,
  f.simplified_rule,
  f.rule_type;
