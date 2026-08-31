CREATE OR REPLACE TABLE `tracking_requests_disconnect_{DATE_PLACEHOLDER}` AS (


WITH requests AS (

  SELECT
    FARM_FINGERPRINT(
      CONCAT(
        SUBSTR(url, 0, 1000),
        page,
        type,
        document_url
      )
    ) AS id,
    url,
    page,
    type,
    REGEXP_REPLACE(document_url, r'^blob:', '') AS document_url,
    NET.HOST(url) AS request_host,
    NET.REG_DOMAIN(url) AS request_reg_domain,
    NET.REG_DOMAIN(
      REGEXP_REPLACE(document_url, r'^blob:', '')
    ) AS document_reg_domain
  FROM `doc_info.doc_info`
  WHERE date = '{DATE_FORMATTED}'
    AND document_url IS NOT NULL

),

tracker_requests AS (

  SELECT
    r.*,
    t.organization,
    t.tracking_domain,
    t.rule_type
  FROM requests r
  JOIN `disconnect_trackers_{DATE_PLACEHOLDER}` t
    ON r.request_host = t.tracking_domain
  WHERE t.rule_type = 'hostname'

  UNION ALL

  SELECT
    r.*,
    t.organization,
    t.tracking_domain,
    t.rule_type
  FROM requests r
  JOIN `disconnect_trackers_{DATE_PLACEHOLDER}` t
    ON r.request_reg_domain = t.tracking_domain
  WHERE t.rule_type = 'reg_domain'

),

entity_check AS (

  SELECT
    tr.*,
    e.entity AS document_organization
  FROM tracker_requests tr
  LEFT JOIN
  `disconnect_entities_{DATE_PLACEHOLDER}` e
    ON tr.document_reg_domain = e.domain

)

SELECT
  id,
  url,
  page,
  type,
  document_url,
  tracking_domain,
  organization AS entity,
  rule_type
FROM entity_check
WHERE
  document_organization IS NULL
  OR organization != document_organization
)
