DECLARE target_date DATE DEFAULT DATE('{DATE_FORMATTED}');

INSERT INTO
`tracking_requests_all`

WITH combined AS (

  -- EasyList

  SELECT
    id,
    url,
    page,
    type,
    document_url,

    STRUCT(
      'easylist' AS list,

      ARRAY(
        SELECT AS STRUCT
          r.simplified_rule AS simplified_rule,
          r.rule_type AS rule_type,
          r.lib_rule AS matched_rule,
          CAST(NULL AS STRING) AS organization,
          CAST(NULL AS STRING) AS category
        FROM UNNEST(abp_analysis.rule_evaluation) r
        WHERE r.matched = TRUE
      ) AS matched_rules

    ) AS blocked_by_entry

  FROM `tracking_requests_easylist_{DATE_PLACEHOLDER}`

  WHERE abp_analysis.final_action = 'BLOCKED'
    AND NOT STARTS_WITH(document_url, 'about:')

  UNION ALL

  -- EasyPrivacy

  SELECT
    id,
    url,
    page,
    type,
    document_url,

    STRUCT(
      'easyprivacy' AS list,

      ARRAY(
        SELECT AS STRUCT
          r.simplified_rule AS simplified_rule,
          r.rule_type AS rule_type,
          r.lib_rule AS matched_rule,
          CAST(NULL AS STRING) AS organization,
          CAST(NULL AS STRING) AS category
        FROM UNNEST(abp_analysis.rule_evaluation) r
        WHERE r.matched = TRUE
      ) AS matched_rules

    ) AS blocked_by_entry

  FROM `tracking_requests_easyprivacy_{DATE_PLACEHOLDER}`

  WHERE abp_analysis.final_action = 'BLOCKED'
    AND NOT STARTS_WITH(document_url, 'about:')

  UNION ALL

  -- Disconnect

  SELECT
    id,
    url,
    page,
    type,
    document_url,

    STRUCT(
      'disconnect' AS list,

      [
        STRUCT(
          CAST(NULL AS STRING) AS simplified_rule,
          rule_type AS rule_type,
          tracking_domain AS matched_rule,
          entity AS organization,
          CAST(NULL AS STRING) AS category
        )
      ] AS matched_rules

    ) AS blocked_by_entry

  FROM `tracking_requests_disconnect_{DATE_PLACEHOLDER}`

  WHERE NOT STARTS_WITH(document_url, 'about:')

  UNION ALL

  -- WhoTracksMe

  SELECT
    id,
    url,
    page,
    type,
    document_url,

    STRUCT(
      'whotracksme' AS list,

      [
        STRUCT(
          CAST(NULL AS STRING) AS simplified_rule,
          rule_type AS rule_type,
          rule AS matched_rule,
          CAST(NULL AS STRING) AS organization,
          CAST(NULL AS STRING) AS category
        )
      ] AS matched_rules

    ) AS blocked_by_entry

  FROM `tracking_requests_whotracksme_{DATE_PLACEHOLDER}`

  WHERE NOT STARTS_WITH(document_url, 'about:')

),

list_level AS (

  SELECT
    id,
    url,
    page,
    type,
    document_url,
    blocked_by_entry.list AS list,

    ARRAY_CONCAT_AGG(
      blocked_by_entry.matched_rules
    ) AS all_rules

  FROM combined

  GROUP BY
    id,
    url,
    page,
    type,
    document_url,
    list

),

deduplicated_list_level AS (

  SELECT
    id,
    url,
    page,
    type,
    document_url,
    list,

    ARRAY(
      SELECT DISTINCT AS STRUCT
        simplified_rule,
        rule_type,
        matched_rule,
        organization,
        category
      FROM UNNEST(all_rules)
    ) AS matched_rules

  FROM list_level

)

SELECT
  target_date AS date,
  id,
  url,
  page,
  type,
  document_url,

  ARRAY_AGG(
    STRUCT(
      list,
      matched_rules
    )
    ORDER BY list
  ) AS blocked_by

FROM deduplicated_list_level

GROUP BY
  id,
  url,
  page,
  type,
  document_url;
