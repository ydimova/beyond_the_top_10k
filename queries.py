import json
import datetime
from datetime import timedelta
from google.cloud import bigquery
import os


##############################################################################################
#               Queries for third-party tracking easylist and easyprivacy                    #
##############################################################################################

def check_whether_already_in_prefiltered_requests(date, list, index1, index2, part):
    if part is None:
        return f"""
    SELECT 
        distinct index1, index2
    FROM 
        `bamboo-chariot-267911.tracking_atlas.prefiltered_requests_{list}_{date}`
    WHERE
        index1 = {index1}
        and index2 != 0
    """

    return f"""
    SELECT 
        *
    FROM 
        `bamboo-chariot-267911.tracking_atlas.prefiltered_requests_{list}_{date}`
    WHERE
        index1 = {index1}
        and index2 != 0 
        and part = {part}
    """


##############################################################################################
#               Queries easylist/privacy for requests table < 2020/06                       #
##############################################################################################



def check_whether_already_in_tracking_requests(date, list, index1, index2, part):
    if part:
        return f"""
        SELECT 
            *
        FROM 
            `bamboo-chariot-267911.tracking_atlas.tracking_requests_{list}_{date}`
        WHERE
            index1 = {index1}
            and index2 != 0
            and part = {part}
        """
    else:
        return f"""
                SELECT 
                    *
                FROM 
                    `bamboo-chariot-267911.tracking_atlas.tracking_requests_{list}_{date}`
                WHERE
                    index1 = {index1}
                    and index2 != 0 
                """

def check_whether_already_in_tracking_requests_with_rules(date, list, index1, index2, part):
    if part:
        return f"""
        SELECT 
            *
        FROM 
            `bamboo-chariot-267911.tracking_atlas.tracking_requests_{list}_with_rules_{date}`
        WHERE
            index1 = {index1}
            and index2 != 0
            and part = {part}
        """
    else:
        return f"""
                SELECT 
                    *
                FROM 
                    `bamboo-chariot-267911.tracking_atlas.tracking_requests_{list}_with_rules_{date}`
                WHERE
                    index1 = {index1}
                    and index2 != 0 
                """

def get_prefiltering_query(list, date,index1,index2):
    [year, month, day] = date.split("_")
    table_name = f"prefiltered_requests_{list}_{date}"
    query = f"""
        INSERT INTO `bamboo-chariot-267911.tracking_atlas.{table_name}` 

        WITH third_party_urls as (SELECT SUBSTR(url, 0, 1000) as url, page, type
        FROM httparchive.crawl.requests
        WHERE
          date = '{year}-{month}-15' and
          client = 'desktop' and
          is_root_page and
          NET.REG_DOMAIN(page) != NET.REG_DOMAIN(url)),
        
        rules as (SELECT id, rule FROM `bamboo-chariot-267911.tracking_atlas.{list}_{date}_regex_rules` WHERE id > {index1} and id <= {index2})
        
        SELECT DISTINCT {index1}, {index2}, url, page, type, rule
        FROM third_party_urls
        JOIN rules
        ON REGEXP_CONTAINS(url,rule)
        """
    return query


def get_single_query_match_requests_origins_and_types(list, date,index1, index2):
    table_name = f"tracking_requests_{list}_{date}"
    query = (f'CREATE TEMP FUNCTION \n'
             f'MATCHES_{list}(urlToCheck STRING, visitedDomain STRING, type STRING)\n'
             'RETURNS ARRAY<STRING>\n'
             'LANGUAGE js AS """ \n'

             'let currentPageDomain = visitedDomain; \n'
             'let element_type; \n'

             'switch (type){ \n'
             f'case "image": element_type = abp_filter_parser_{list}.elementTypes.IMAGE; \n'
             f'case "other": element_type = abp_filter_parser_{list}.elementTypes.OTHER; \n'
             f'case "script": element_type = abp_filter_parser_{list}.elementTypes.SCRIPT; \n'
             f'case "css": element_type = abp_filter_parser_{list}.elementTypes.STYLESHEET; \n'
             f'case "xml": element_type = abp_filter_parser_{list}.elementTypes.XMLHTTPREQUEST; \n'
             f'case "video": element_type = abp_filter_parser_{list}.elementTypes.OTHER; \n'
             f'case "html": element_type = abp_filter_parser_{list}.elementTypes.DOCUMENT; \n'
             f'case "text": element_type = abp_filter_parser_{list}.elementTypes.DOCUMENT; \n'
             f'case "audio": element_type = abp_filter_parser_{list}.elementTypes.OTHER; \n'
             f'case "font": element_type = abp_filter_parser_{list}.elementTypes.OTHER; \n'
             '} \n' 

             f'const matches = abp_filter_parser_{list}.matches(parsedFilterData_{list}, urlToCheck, {{ \n'
             'domain: currentPageDomain, \n'
             'elementTypeMaskMap: element_type, \n'
             '})\n'
             'return matches; \n'
             '""" \n'

             'OPTIONS \n'
             f'(library = ["gs://abp_filter_parser/adb-filter-parser-{list}-{date}.js"]); \n'  #, "gs://abp_filter_parser/adb-filter-parser-easyprivacy-{date}-2.js"]); \n'

             f'INSERT INTO  `bamboo-chariot-267911.tracking_atlas.{table_name}` \n'

             f'SELECT {index1}, {index2},  url, page, type, MATCHES_{list}(url, NET.REG_DOMAIN(page), type) as matched_rules \n'
             f'FROM `bamboo-chariot-267911.tracking_atlas.prefiltered_requests_with_origin_and_type_{list}_{date}`\n'
             f'WHERE\n'
             f'index1 >= {index1} and\n'
             f'index2 <= {index2} and \n'
             f'ARRAY_LENGTH(MATCHES_{list}(url, NET.REG_DOMAIN(page), type)) > 0\n')
    return query


def get_single_query_match_requests(list, date,index1, index2):
    table_name = f"tracking_requests_{list}_{date}"
    query = (f'CREATE TEMP FUNCTION \n'
             f'MATCHES_{list}(urlToCheck STRING, visitedDomain STRING, type STRING)\n'
             'RETURNS ARRAY<STRING>\n'
             'LANGUAGE js AS """ \n'

             'let currentPageDomain = visitedDomain; \n'
             'let element_type; \n'

             'switch (type){ \n'
             f'case "image": element_type = abp_filter_parser_{list}.elementTypes.IMAGE; \n'
             f'case "other": element_type = abp_filter_parser_{list}.elementTypes.OTHER; \n'
             f'case "script": element_type = abp_filter_parser_{list}.elementTypes.SCRIPT; \n'
             f'case "css": element_type = abp_filter_parser_{list}.elementTypes.STYLESHEET; \n'
             f'case "xml": element_type = abp_filter_parser_{list}.elementTypes.XMLHTTPREQUEST; \n'
             f'case "video": element_type = abp_filter_parser_{list}.elementTypes.OTHER; \n'
             f'case "html": element_type = abp_filter_parser_{list}.elementTypes.DOCUMENT; \n'
             f'case "text": element_type = abp_filter_parser_{list}.elementTypes.DOCUMENT; \n'
             f'case "audio": element_type = abp_filter_parser_{list}.elementTypes.OTHER; \n'
             f'case "font": element_type = abp_filter_parser_{list}.elementTypes.OTHER; \n'
             '} \n' 

             f'const matches = abp_filter_parser_{list}.matches(parsedFilterData_{list}, urlToCheck, {{ \n'
             'domain: currentPageDomain, \n'
             'elementTypeMaskMap: element_type, \n'
             '})\n'
             'return matches; \n'
             '""" \n'

             'OPTIONS \n'
             f'(library = ["gs://abp_filter_parser/adb-filter-parser-{list}-{date}.js"]); \n'  #, "gs://abp_filter_parser/adb-filter-parser-easyprivacy-{date}-2.js"]); \n'

             f'INSERT INTO  `bamboo-chariot-267911.tracking_atlas.{table_name}` \n'

             f'SELECT {index1}, {index2},  url, page, type, MATCHES_{list}(url, NET.REG_DOMAIN(page), type) as matched_rules \n'
             f'FROM `bamboo-chariot-267911.tracking_atlas.prefiltered_requests_{list}_{date}`\n'
             f'WHERE\n'
             f'index1 >= {index1} and\n'
             f'index2 <= {index2} and \n'
             f'ARRAY_LENGTH(MATCHES_{list}(url, NET.REG_DOMAIN(page), type)) > 0\n')
    return query


##############################################################################################
#               Queries easylist/privacy for ALL table >= 2020/06                            #
##############################################################################################

def get_third_party_requests_all_table_query(date, part):
    [year,month, day] = date.split("_")
    if part == 1:
        sign = "<="
    else:
        sign = ">"
    table_name = f"third_parties_{date}_part_{part}"
    query = f"""
    INSERT INTO `bamboo-chariot-267911.tracking_atlas.{table_name}`
SELECT
  SUBSTR(url, 0, 1000) as url, page, type,
FROM
  `httparchive.crawl.requests`
WHERE
  date = "{year}-{month}-{day}"
  AND client = 'desktop'
  AND is_root_page = TRUE
  AND NET.REG_DOMAIN(url) != NET.REG_DOMAIN(page)

QUALIFY ROW_NUMBER() OVER (ORDER BY SUBSTR(url, 0, 1000)) {sign} (
  SELECT COUNT(*)/2
  FROM `httparchive.crawl.requests`
  WHERE
    date = "{year}-{month}-{day}"
    AND client = 'desktop'
    AND is_root_page = TRUE
    AND NET.REG_DOMAIN(url) != NET.REG_DOMAIN(page)
)"""
    return query


def get_prefiltered_requests_all_query(list, date, part, index1, index2):
    table_name = f"prefiltered_requests_{list}_{date}"
    query = f"""
    INSERT INTO `bamboo-chariot-267911.tracking_atlas.{table_name}`
    WITH rules as (SELECT id, rule FROM `bamboo-chariot-267911.tracking_atlas.{list}_{date}_regex_rules` WHERE id > {index1} and id <= {index2})

    SELECT {index1}, {index2}, {part}, url, page,type, rule
    FROM `bamboo-chariot-267911.tracking_atlas.third_parties_{date}_part_{part}`
    JOIN rules
    ON REGEXP_CONTAINS(url,rule)
    """
    return query



def get_query_match_requests_all(list, date, part, index1, index2):
    table_name = f"tracking_requests_{list}_{date}"
    query = (f'CREATE TEMP FUNCTION \n'
             f'MATCHES_{list}(urlToCheck STRING, visitedDomain STRING, type STRING)\n'
             'RETURNS ARRAY<STRING>\n'
             'LANGUAGE js AS """ \n'

             'let currentPageDomain = visitedDomain; \n'
             'let element_type; \n'

             'switch (type){ \n'
             f'case "image": element_type = abp_filter_parser_{list}.elementTypes.IMAGE; \n'
             f'case "other": element_type = abp_filter_parser_{list}.elementTypes.OTHER; \n'
             f'case "script": element_type = abp_filter_parser_{list}.elementTypes.SCRIPT; \n'
             f'case "css": element_type = abp_filter_parser_{list}.elementTypes.STYLESHEET; \n'
             f'case "xml": element_type = abp_filter_parser_{list}.elementTypes.XMLHTTPREQUEST; \n'
             f'case "video": element_type = abp_filter_parser_{list}.elementTypes.OTHER; \n'
             f'case "html": element_type = abp_filter_parser_{list}.elementTypes.DOCUMENT; \n'
             f'case "text": element_type = abp_filter_parser_{list}.elementTypes.DOCUMENT; \n'
             f'case "audio": element_type = abp_filter_parser_{list}.elementTypes.OTHER; \n'
             f'case "font": element_type = abp_filter_parser_{list}.elementTypes.OTHER; \n'
             '} \n' 

             f'const matches = abp_filter_parser_{list}.matches(parsedFilterData_{list}, urlToCheck, {{ \n'
             'domain: currentPageDomain, \n'
             'elementTypeMaskMap: element_type, \n'
             '})\n'
             'return matches; \n'
             '""" \n'

             'OPTIONS \n'
             f'(library = ["gs://abp_filter_parser/adb-filter-parser-{list}-{date}.js"]); \n'  #, "gs://abp_filter_parser/adb-filter-parser-easyprivacy-{date}-2.js"]); \n'

             f'INSERT INTO  `bamboo-chariot-267911.tracking_atlas.{table_name}` \n'

             f'SELECT {index1}, {index2}, {part}, url, page, type, MATCHES_{list}(url, NET.REG_DOMAIN(page), type) as matched_rules \n'
             f'FROM `bamboo-chariot-267911.tracking_atlas.prefiltered_requests_{list}_{date}`\n'
             f'WHERE\n'
             f'part = {part} and\n'
             f'index1 >= {index1} and\n'
             f'index2 <= {index2} and \n'
             f'ARRAY_LENGTH(MATCHES_{list}(url, NET.REG_DOMAIN(page), type)) > 0\n')
    return query

def get_query_match_requests_all_with_rules(list, date, part, index1, index2):
    table_name = f"tracking_requests_{list}_with_rules_{date}"
    query = (f'CREATE TEMP FUNCTION \n'
             f'MATCHES_{list}(urlToCheck STRING, visitedDomain STRING, type STRING)\n'
             
             'RETURNS BOOL\n'
             'LANGUAGE js AS """ \n'

             'let currentPageDomain = visitedDomain; \n'
             'let element_type; \n'

             'switch (type){ \n'
             f'case "image": element_type = abp_filter_parser_{list}.elementTypes.IMAGE; \n'
             f'case "other": element_type = abp_filter_parser_{list}.elementTypes.OTHER; \n'
             f'case "script": element_type = abp_filter_parser_{list}.elementTypes.SCRIPT; \n'
             f'case "css": element_type = abp_filter_parser_{list}.elementTypes.STYLESHEET; \n'
             f'case "xml": element_type = abp_filter_parser_{list}.elementTypes.XMLHTTPREQUEST; \n'
             f'case "video": element_type = abp_filter_parser_{list}.elementTypes.OTHER; \n'
             f'case "html": element_type = abp_filter_parser_{list}.elementTypes.DOCUMENT; \n'
             f'case "text": element_type = abp_filter_parser_{list}.elementTypes.DOCUMENT; \n'
             f'case "audio": element_type = abp_filter_parser_{list}.elementTypes.OTHER; \n'
             f'case "font": element_type = abp_filter_parser_{list}.elementTypes.OTHER; \n'
             '} \n'

             f'if (abp_filter_parser_{list}.matches(parsedFilterData_{list}, urlToCheck, {{ \n'
             'domain: currentPageDomain, \n'
             'elementTypeMaskMap: element_type, \n'
             '})\n'
             ')  { \n'
             'return true; \n'
             '} else { \n'
             'return false; \n'
             '} \n'
             '""" \n'

             'OPTIONS \n'
             f'(library = ["gs://abp_filter_parser/adb-filter-parser-{list}-{date}.js"]); \n'  # , "gs://abp_filter_parser/adb-filter-parser-easyprivacy-{date}-2.js"]); \n'

             f'INSERT INTO  `bamboo-chariot-267911.tracking_atlas.{table_name}` \n'

             f'SELECT  {index1}, {index2}, {part}, url, page, type, rule \n'
             f'FROM `bamboo-chariot-267911.tracking_atlas.prefiltered_requests_{list}_{date}`\n'
             f'WHERE\n'
             f'part = {part} and\n'
             f'index1 >= {index1} and\n'
             f'index2 <= {index2} and \n'
             f'MATCHES_{list}(url, NET.REG_DOMAIN(page), type)\n')
    return query

def get_easylsit_easyprivacy_domains_query(date, list, use_origins_and_types_table):
    [year, month, day] = date.split("_")
    if datetime.date(int(year), int(month), int(day)) >= datetime.date(2022, 6, 1):
        return f"""
        INSERT INTO `bamboo-chariot-267911.tracking_atlas.tracking_requests_{list}_{date}`
        SELECT DISTINCT * FROM
        (SELECT 
          0,
          0,
          0,
          url, 
          page, 
          req.type as type, 
          ARRAY[domain] as rule
        FROM
          `bamboo-chariot-267911.tracking_atlas.third_parties_{date}_part_1` as req
        JOIN
          `bamboo-chariot-267911.tracking_atlas.{list}_{date}_domains` as domains
        ON 
          NET.REG_DOMAIN(url) = domain
        WHERE   
          domains.type = 'reg_domain'
        UNION ALL
        SELECT 
          0,
          0,
          0,
          url, 
          page, 
          req.type as type, 
          ARRAY[domain] as rule
        FROM
          `bamboo-chariot-267911.tracking_atlas.third_parties_{date}_part_1` as req
        JOIN
          `bamboo-chariot-267911.tracking_atlas.{list}_{date}_domains` as domains
        ON 
          NET.HOST(url) = domain
        WHERE   
          domains.type = 'hostname'
        UNION ALL
        SELECT
          0,
          0,
          0,
          url, 
          page, 
          req.type as type,
          ARRAY[domain] as rule
        FROM
          `bamboo-chariot-267911.tracking_atlas.third_parties_{date}_part_2` as req
        JOIN
          `bamboo-chariot-267911.tracking_atlas.{list}_{date}_domains` as domains
        ON 
          NET.REG_DOMAIN(url) = domain
        WHERE   
          domains.type = 'reg_domain'
        UNION ALL
        SELECT 
          0,
          0,
          0,
          url, 
          page, 
          req.type as type, 
          ARRAY[domain] as rule
        FROM
          `bamboo-chariot-267911.tracking_atlas.third_parties_{date}_part_2` as req
        JOIN
          `bamboo-chariot-267911.tracking_atlas.{list}_{date}_domains` as domains
        ON 
          NET.HOST(url) = domain
        WHERE   
          domains.type = 'hostname' )
      """
    elif use_origins_and_types_table:
        return f"""
        INSERT INTO `bamboo-chariot-267911.tracking_atlas.tracking_requests_{list}_{date}`
        SELECT DISTINCT * FROM
        (SELECT 
          0,
          0,
          url, 
          page, 
          req.type,
          ARRAY[domain] as rule
        FROM
          `bamboo-chariot-267911.tracking_atlas.prefiltered_requests_with_origin_and_type_{list}_{date}` as req
        JOIN
          `bamboo-chariot-267911.tracking_atlas.{list}_{date}_domains` as domains
        ON 
          NET.REG_DOMAIN(url) = domain
        WHERE   
          domains.type = 'reg_domain'
        UNION ALL
        SELECT 
          0,
          0,
          url, 
          page, 
          req.type,
          ARRAY[domain] as rule
        FROM
          `bamboo-chariot-267911.tracking_atlas.prefiltered_requests_with_origin_and_type_{list}_{date}` as req
        JOIN
          `bamboo-chariot-267911.tracking_atlas.{list}_{date}_domains` as domains
        ON 
          NET.HOST(url) = domain
        WHERE   
          domains.type = 'hostname'
        )
        """
    else:
        return f"""
                INSERT INTO `bamboo-chariot-267911.tracking_atlas.tracking_requests_{list}_{date}`
                SELECT DISTINCT * FROM
                (SELECT 
                  0,
                  0,
                  url, 
                  page, 
                  req.type,
                  ARRAY[domain] as rule
                FROM
                  `bamboo-chariot-267911.tracking_atlas.prefiltered_requests_{list}_{date}` as req
                JOIN
                  `bamboo-chariot-267911.tracking_atlas.{list}_{date}_domains` as domains
                ON 
                  NET.REG_DOMAIN(url) = domain
                WHERE   
                  domains.type = 'reg_domain'
                UNION ALL
                SELECT 
                  0,
                  0,
                  url, 
                  page, 
                  req.type,
                  ARRAY[domain] as rule
                FROM
                  `bamboo-chariot-267911.tracking_atlas.prefiltered_requests_{list}_{date}` as req
                JOIN
                  `bamboo-chariot-267911.tracking_atlas.{list}_{date}_domains` as domains
                ON 
                  NET.HOST(url) = domain
                WHERE   
                  domains.type = 'hostname'
                )
                """


def get_tracking_requests_disconnect_whotracksme(list,date):
    [year, month, day] = date.split("_")
    table_name = f"tracking_requests_{list}_{date}"
    query = f"""
                INSERT INTO
  `bamboo-chariot-267911.tracking_atlas.tracking_requests_{list}_{date}`
SELECT
  SUBSTR(url, 0, 1000) AS url,
  page,
  type
FROM
  `httparchive.crawl.requests` AS req
JOIN
  `bamboo-chariot-267911.tracking_atlas.{list}_domains_{date}`
ON
  domain = NET.REG_DOMAIN(url)
WHERE
  date = '{year}-{month}-{day}'
  AND client = 'desktop'
  AND is_root_page = TRUE"""
    return query

def get_all_tracking_requests_all_lists(date):
    [year, month, day] = date.split("_")
    table_name = f"tracking_requests"
    query = f"""
    INSERT INTO `bamboo-chariot-267911.tracking_atlas.{table_name}`
SELECT 
        DATE({year}, {month}, {day}) as date,
        url,
        page,
        tracking_domain,
        type, 
        ARRAY_AGG(STRUCT(list, matched_rules)) as tracking_lists
FROM (

SELECT DISTINCT 
        url,
        page,
        tracking_domain,
        type,
        list, 
        ARRAY_AGG(matched_rule) as matched_rules
       
FROM
  (SELECT 
        url,
        page,
        NET.REG_DOMAIN(url) as tracking_domain,
        type,
        'easylist' AS list,
        matched_rules
   FROM `bamboo-chariot-267911.tracking_atlas.tracking_requests_easylist_{date}`
UNION ALL 
    SELECT 
        url,
        page,
        NET.REG_DOMAIN(url) as tracking_domain,
        type,
        'easyprivacy' AS list,
        matched_rules
   FROM `bamboo-chariot-267911.tracking_atlas.tracking_requests_easyprivacy_{date}`
UNION ALL 
   SELECT 
        url,
        page,
        NET.REG_DOMAIN(url) as tracking_domain,
        type,
        'disconnect' AS list,
        ARRAY[NET.REG_DOMAIN(url)] as matched_rules
   FROM `bamboo-chariot-267911.tracking_atlas.tracking_requests_disconnect_{date}`
UNION ALL 
   SELECT 
        url,
        page,
        NET.REG_DOMAIN(url) as tracking_domain,
        type,
        'whotracksme' AS list,
        ARRAY[NET.REG_DOMAIN(url)] as matched_rules
   FROM `bamboo-chariot-267911.tracking_atlas.tracking_requests_whotracksme_{date}`),
UNNEST(matched_rules) as matched_rule
GROUP BY url,
        page,
        tracking_domain,
        type,
        list

)
GROUP BY date,
url,
page,
tracking_domain,
type"""
    return query



##############################################################################################
#               Queries for creating new tables with schema                                  #
##############################################################################################


# Queries for all table so >= 2022/06

def create_third_parties_table(date, part):
    table_name = f"third_parties_{date}_part_{part}"

    dataset = client.dataset("tracking_atlas")
    schema = [
        bigquery.SchemaField("url", "STRING", mode="REQUIRED"),
        bigquery.SchemaField("page", "STRING", mode="REQUIRED"),
        bigquery.SchemaField("type", "STRING", mode="REQUIRED"),
    ]
    table_ref = bigquery.TableReference(dataset, table_name)
    table = bigquery.Table(table_ref, schema=schema)
    # dt = datetime.datetime.now() + timedelta(days=30)
    # table.expires = dt
    client.create_table(table)

def create_prefiltered_requests_all(list,date):
    table_name = f"prefiltered_requests_{list}_{date}"

    dataset = client.dataset("tracking_atlas")
    schema = [
        bigquery.SchemaField("index1", "INTEGER", mode="REQUIRED"),
        bigquery.SchemaField("index2", "INTEGER", mode="REQUIRED"),
        bigquery.SchemaField("part", "INTEGER", mode="REQUIRED"),
        bigquery.SchemaField("url", "STRING", mode="REQUIRED"),
        bigquery.SchemaField("page", "STRING", mode="REQUIRED"),
        bigquery.SchemaField("type", "STRING", mode="REQUIRED"),
        bigquery.SchemaField("rule", "STRING", "REQUIRED")
    ]
    table_ref = bigquery.TableReference(dataset, table_name)
    table = bigquery.Table(table_ref, schema=schema)
    # dt = datetime.datetime.now() + timedelta(days=30)
    # table.expires = dt
    client.create_table(table)

def create_prefilter_table(list, date):
    table_name = f"prefiltered_requests_{list}_{date}"

    dataset = client.dataset("tracking_atlas")
    schema = [
        bigquery.SchemaField("index1", "INTEGER", mode="REQUIRED"),
        bigquery.SchemaField("index2", "INTEGER", mode="REQUIRED"),
        bigquery.SchemaField("url", "STRING", mode="REQUIRED"),
        bigquery.SchemaField("page", "STRING", mode="REQUIRED"),
        bigquery.SchemaField("type", "STRING", mode="REQUIRED"),
        bigquery.SchemaField("rule", "STRING", mode="REQUIRED")
    ]
    table_ref = bigquery.TableReference(dataset, table_name)
    table = bigquery.Table(table_ref, schema=schema)
    client.create_table(table)

def create_origins_and_types_table(list, date,index1, index2):

    table_name = f"prefiltered_requests_with_origin_and_type_{list}_{date}"

    dataset = client.dataset("tracking_atlas")
    schema = [
        bigquery.SchemaField("index1", "INTEGER", mode="REQUIRED"),
        bigquery.SchemaField("index2", "INTEGER", mode="REQUIRED"),
        bigquery.SchemaField("url", "STRING", mode="REQUIRED"),
        bigquery.SchemaField("page", "STRING", mode="REQUIRED"),
        bigquery.SchemaField("type", "STRING", mode="REQUIRED"),
    ]
    table_ref = bigquery.TableReference(dataset, table_name)
    table = bigquery.Table(table_ref, schema=schema)
    # dt = datetime.datetime.now() + timedelta(days=30)
    # table.expires = dt
    client.create_table(table)

def create_tracking_requests_table(list, date):

    table_name = f"tracking_requests_{list}_{date}"

    dataset = client.dataset("tracking_atlas")
    schema = [
        bigquery.SchemaField("index1", "INTEGER", mode="REQUIRED"),
        bigquery.SchemaField("index2", "INTEGER", mode="REQUIRED"),
        bigquery.SchemaField("url", "STRING", mode="REQUIRED"),
        bigquery.SchemaField("page", "STRING", mode="REQUIRED"),
        bigquery.SchemaField("type", "STRING", mode="REQUIRED"),
        bigquery.SchemaField("matched_rules", "STRING", mode="REPEATED")
    ]
    table_ref = bigquery.TableReference(dataset, table_name)
    table = bigquery.Table(table_ref, schema=schema)
    # dt = datetime.datetime.now() + timedelta(days=30)
    # table.expires = dt
    client.create_table(table)

def create_tracking_requests_table_all(list, date):

    table_name = f"tracking_requests_{list}_{date}"

    dataset = client.dataset("tracking_atlas")
    schema = [
        bigquery.SchemaField("index1", "INTEGER", mode="REQUIRED"),
        bigquery.SchemaField("index2", "INTEGER", mode="REQUIRED"),
        bigquery.SchemaField("part", "INTEGER", mode="REQUIRED"),
        bigquery.SchemaField("url", "STRING", mode="REQUIRED"),
        bigquery.SchemaField("page", "STRING", mode="REQUIRED"),
        bigquery.SchemaField("type", "STRING", mode="REQUIRED"),
        bigquery.SchemaField("matched_rules", "STRING", mode="REPEATED"),
    ]
    table_ref = bigquery.TableReference(dataset, table_name)
    table = bigquery.Table(table_ref, schema=schema)
    # dt = datetime.datetime.now() + timedelta(days=30)
    # table.expires = dt
    client.create_table(table)

def create_tracking_requests_table_all_with_rules(list, date):

    table_name = f"tracking_requests_{list}_with_rules_{date}"

    dataset = client.dataset("tracking_atlas")
    schema = [
        bigquery.SchemaField("index1", "INTEGER", mode="REQUIRED"),
        bigquery.SchemaField("index2", "INTEGER", mode="REQUIRED"),
        bigquery.SchemaField("part", "INTEGER", mode="REQUIRED"),
        bigquery.SchemaField("url", "STRING", mode="REQUIRED"),
        bigquery.SchemaField("page", "STRING", mode="REQUIRED"),
        bigquery.SchemaField("type", "STRING", mode="REQUIRED"),
        bigquery.SchemaField("rule", "STRING", mode="REQUIRED"),
    ]
    table_ref = bigquery.TableReference(dataset, table_name)
    table = bigquery.Table(table_ref, schema=schema)
    # dt = datetime.datetime.now() + timedelta(days=30)
    # table.expires = dt
    client.create_table(table)

def create_tracking_requests_table_easylist_easyprivacy(list, date):
    table_name = f"tracking_requests_{list}_{date}"

    dataset = client.dataset("tracking_atlas")
    schema = [
        bigquery.SchemaField("url", "STRING", mode="REQUIRED"),
        bigquery.SchemaField("page", "STRING", mode="REQUIRED"),
        bigquery.SchemaField("type", "STRING", mode="REQUIRED"),
    ]
    table_ref = bigquery.TableReference(dataset, table_name)
    table = bigquery.Table(table_ref, schema=schema)
    client.create_table(table)

def create_tracking_requests_table_disconnect(date):
    #TODO
    table_name = f"tracking_requests_disconnect_{date}"

    dataset = client.dataset("tracking_atlas")
    schema = [
        bigquery.SchemaField("url", "STRING", mode="REQUIRED"),
        bigquery.SchemaField("page", "STRING", mode="REQUIRED"),
        bigquery.SchemaField("type", "STRING", mode="REQUIRED"),
    ]
    table_ref = bigquery.TableReference(dataset, table_name)
    table = bigquery.Table(table_ref, schema=schema)
    client.create_table(table)

def create_tracking_requests_table_whotracksme(date):
    table_name = f"tracking_requests_whotracksme_{date}"

    dataset = client.dataset("tracking_atlas")
    schema = [
        bigquery.SchemaField("url", "STRING", mode="REQUIRED"),
        bigquery.SchemaField("page", "STRING", mode="REQUIRED"),
        bigquery.SchemaField("type", "STRING", mode="REQUIRED"),
    ]
    table_ref = bigquery.TableReference(dataset, table_name)
    table = bigquery.Table(table_ref, schema=schema)
    client.create_table(table)

def create_all_tracking_requests(date):
    table_name = f"tracking_requests_{date}"

    dataset = client.dataset("tracking_atlas")
    schema = [
        bigquery.SchemaField("url", "STRING", mode="REQUIRED"),
        bigquery.SchemaField("page", "STRING", mode="REQUIRED"),
        bigquery.SchemaField("type", "STRING", mode="REQUIRED"),
        bigquery.SchemaField("list", "STRING", "REPEATED")
    ]
    table_ref = bigquery.TableReference(dataset, table_name)
    table = bigquery.Table(table_ref, schema=schema)
    client.create_table(table)
