CREATE TEMP FUNCTION TEST_ABP_MATCH(
  urlToCheck STRING,
  visitedHost STRING,
  visitedRegDomain STRING,
  requestType STRING,
  isThirdParty BOOL,
  sqlPrefilterRule STRING,
  simplifiedRule STRING,
  ruleType STRING,
  candidateExceptions ARRAY<STRING>
)
RETURNS STRUCT<
  exception_rules_triggered ARRAY<STRING>,
  rule_evaluation ARRAY<
    STRUCT<
      lib_rule STRING,
      sql_prefilter_rule STRING,
      simplified_rule STRING,
      rule_type STRING,
      matched BOOL,
      final_action STRING
    >
  >,
  final_action STRING
>
LANGUAGE js AS '''

const masks = abp_filter_parser_easylist.elementTypes;

let elementType;

switch ((requestType || '').toLowerCase()) {

  case 'script':
    elementType = masks.SCRIPT;
    break;

  case 'image':
    elementType = masks.IMAGE;
    break;

  case 'css':
  case 'stylesheet':
    elementType = masks.STYLESHEET;
    break;

  case 'xml':
  case 'xhr':
  case 'fetch':
    elementType = masks.XMLHTTPREQUEST;
    break;

  case 'html':
  case 'text':
  case 'document':
    elementType = masks.DOCUMENT;
    break;

  case 'font':
  case 'video':
  case 'audio':
  case 'media':
    elementType = masks.OTHER;
    break;

  default:
    elementType = masks.OTHER;
}

const options = {
  domain: visitedHost,
  elementTypeMask: elementType,
  "third-party": isThirdParty
};

let blockContainer = {};

abp_filter_parser_easylist.parse(
  [sqlPrefilterRule],
  blockContainer
);

let blockMatches =
  abp_filter_parser_easylist.matches(
    blockContainer,
    urlToCheck,
    options
  ) || [];

let blocked = blockMatches.length > 0;

let matchedExceptions = [];

if (
  blocked &&
  candidateExceptions &&
  candidateExceptions.length > 0
) {

  let exceptionContainer = {};

  abp_filter_parser_easylist.parse(
    candidateExceptions,
    exceptionContainer
  );

  matchedExceptions =
    abp_filter_parser_easylist.matches(
      exceptionContainer,
      urlToCheck,
      options
    ) || [];
}

let finalAction = 'ALLOWED_DEFAULT';

if (blocked) {
  finalAction =
    matchedExceptions.length > 0
      ? 'EXCEPTED'
      : 'BLOCKED';
}

let evaluatedRule = [{
  lib_rule: blocked
    ? (
        typeof blockMatches[0] === 'string'
          ? blockMatches[0]
          : (
              blockMatches[0].rule ||
              blockMatches[0].rawFilter ||
              ''
            )
      )
    : null,

  sql_prefilter_rule: sqlPrefilterRule,
  simplified_rule: simplifiedRule,
  rule_type: ruleType,
  matched: blocked,
  final_action: finalAction
}];

return {
  exception_rules_triggered: matchedExceptions,
  rule_evaluation: evaluatedRule,
  final_action: finalAction
};

'''
OPTIONS (
  library = ["gs://abp_filter_parser/abp-filter-parser.js"]
);

CREATE OR REPLACE TABLE
`tracking_requests_{LIST_PLACEHOLDER}_{DATE_PLACEHOLDER}`
AS

WITH evaluated_rules AS (
  SELECT
    id,
    url,
    page,
    type,
    document_url,

    TEST_ABP_MATCH(
      url,
      doc_hostname,
      doc_reg_domain,
      type,
      is_third_party,
      sql_prefilter_rule,
      simplified_rule,
      rule_type,
      candidate_exceptions
    ) AS analysis

  FROM `prefiltered_requests_with_candidate_exceptions_{LIST_PLACEHOLDER}_{DATE_PLACEHOLDER}`
)

SELECT
  id,

  ANY_VALUE(url) AS url,
  ANY_VALUE(page) AS page,
  ANY_VALUE(type) AS type,
  ANY_VALUE(document_url) AS document_url,

  STRUCT(

    ARRAY_CONCAT_AGG(
      analysis.exception_rules_triggered
    ) AS exception_rules_triggered,

    ARRAY_CONCAT_AGG(
      analysis.rule_evaluation
    ) AS rule_evaluation,

    CASE
      WHEN LOGICAL_OR(
        analysis.final_action = 'EXCEPTED'
      )
        THEN 'EXCEPTED'

      WHEN LOGICAL_OR(
        analysis.final_action = 'BLOCKED'
      )
        THEN 'BLOCKED'

      ELSE 'ALLOWED_DEFAULT'
    END AS final_action

  ) AS abp_analysis

FROM evaluated_rules
GROUP BY id;
