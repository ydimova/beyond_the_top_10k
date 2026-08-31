CREATE OR REPLACE TABLE `tracking_requests_whotracksme_{DATE_PLACEHOLDER}` AS (

SELECT
  FARM_FINGERPRINT(CONCAT(SUBSTR(url, 0, 1000), page, di.type, document_url)) as id,
  url,
  page,
  di.type,
  REGEXP_REPLACE(document_url, r'^blob:', '') as document_url,
  domain as rule,
  td.type AS rule_type,

FROM `doc_info` AS di

JOIN `whotracksme_domains_{DATE_PLACEHOLDER}` AS td
ON (
  (
    td.type = 'reg_domain'
    AND NET.REG_DOMAIN(url) = td.domain
  )
  OR (
    td.type = 'hostname'
    AND (
      NET.HOST(url) = td.domain
      OR ENDS_WITH(domain, CONCAT('.', NET.HOST(url)))
    )
  )
)

WHERE date = '{DATE_FORMATTED}'
)
