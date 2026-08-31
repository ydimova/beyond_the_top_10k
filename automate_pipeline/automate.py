
from google.cloud import bigquery
client = bigquery.Client()

from pathlib import Path
from google.cloud import bigquery

SQL_DIR = Path("sql")

PIPELINE = [
    "01_prefilter_requests.sql",
    "02_candidate_exceptions.sql",
    "03_tracking_requests.sql",
]

def load_sql(filename):
    with open(SQL_DIR / filename, "r", encoding="utf-8") as f:
        return f.read()


import time

def run_query(query, description):
    print(f"\n=== {description} ===", flush=True)

    start = time.time()

    try:
        job = client.query(query)

        job_id = job.job_id

        print(f"Submitted job {job_id}", flush=True)

        while True:
            job = client.get_job(job_id)

            if job.state == "DONE":
                break

            time.sleep(10)

        if job.errors:
            print(job.errors, flush=True)
            raise RuntimeError(job.errors)

        duration = round(time.time() - start, 1)

        print(
            f"Finished {description} in {duration}s",
            flush=True
        )

    except Exception as e:
        print(f"FAILED: {description}", flush=True)
        print(repr(e), flush=True)
        raise

def run_single(list, date):
    year, month, day = date.split("_")
    print("\n" + "=" * 80)
    print(f"Processing {list} | {date}")
    print("=" * 80)

    for sql_file in PIPELINE:

        sql = load_sql(sql_file)
        sql = sql.replace("{LIST_PLACEHOLDER}", list)
        sql = sql.replace("{DATE_PLACEHOLDER}", date)
        sql = sql.replace("{DATE_FORMATTED}", f'{year}-{month}-{day}')

        run_query(
            sql,
            f"{sql_file} | {list} | {date}"
        )


def run_pipleline_whotracksme(date):
    year, month, day = date.split("_")
    print("\n" + "=" * 80)
    print(f"Processing whotracksme | {date}")
    print("=" * 80)
    sql_file = 'whotracksme.sql'
    sql = load_sql(sql_file)
    sql = sql.replace("{DATE_PLACEHOLDER}", date)
    sql = sql.replace("{DATE_FORMATTED}", f'{year}-{month}-{day}')
    run_query(
        sql,
        f"{sql_file} | whotracksme | {date}"
    )

def run_pipleline_disconnect(date):
    year, month, day = date.split("_")
    print("\n" + "=" * 80)
    print(f"Processing disconnect | {date}")
    print("=" * 80)
    sql_file = 'disconnect.sql'
    sql = load_sql(sql_file)
    sql = sql.replace("{DATE_PLACEHOLDER}", date)
    sql = sql.replace("{DATE_FORMATTED}", f'{year}-{month}-{day}')
    run_query(
        sql,
        f"{sql_file} | disconcet | {date}"
    )

def run_pipleline_aggreate_query(date):
    year, month, day = date.split("_")
    print("\n" + "=" * 80)
    print(f"Processing aggregation | {date}")
    print("=" * 80)
    sql_file = 'aggregate_query.sql'
    sql = load_sql(sql_file)
    sql = sql.replace("{DATE_PLACEHOLDER}", date)
    sql = sql.replace("{DATE_FORMATTED}", f'{year}-{month}-{day}')
    run_query(
        sql,
        f"{sql_file} | aggregation | {date}"
    )

all_dates = ['2021_03_01', '2021_06_01', '2021_09_01', '2021_12_01', '2022_03_01', '2022_06_01', '2022_09_01', '2022_12_01',
'2023_03_01', '2023_06_01', '2023_09_01', '2023_12_01', '2024_03_01', '2024_06_01', '2024_09_01', '2024_12_01',
'2025_03_01', '2025_06_01', '2025_09_01', '2025_12_01', '2026_03_01']

for date in all_dates:
    run_pipeline('easylist', date)
    run_pipeline('easyprivacy', date)
    run_pipleline_whotracksme(date)
    run_pipleline_disconnect(date)
    run_pipleline_aggreate_query(date)


