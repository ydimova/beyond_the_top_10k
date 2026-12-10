"""Step 1: download the data needed to reproduce the results (run once).

Runs every query in queries/ once against the public dataset bamboo-chariot-267911.tracking_atlas_public
and saves the results in downloads/. It also downloads the per-page metrics of March 2026 for the sampling
experiment (Table 4). Afterwards, `python run.py <experiment>` reproduces all figures and tables from
these local files, without querying BigQuery again.

Before running anything, the script reports the data each query processes (about 725 GB in total, within
the free BigQuery sandbox of 1 TB per month) and asks for confirmation. Files that already exist in
downloads/ are skipped, so running the script again does not query BigQuery again.

Usage:
    python download.py            # show the estimate, ask for confirmation, download missing files
    python download.py --dry-run  # only show the estimate
    python download.py --yes      # download without asking
"""
import argparse
import csv
import os
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
DOWNLOADS = os.path.join(ROOT, "downloads")
QUERIES = os.path.join(ROOT, "queries")
PER_PAGE_TABLE = "bamboo-chariot-267911.tracking_atlas_public.per_page_metrics_2026_03_01"
PER_PAGE_FILE = os.path.join(DOWNLOADS, "per_page_metrics_2026_03_01.parquet")
PER_PAGE_QUERY = (f"SELECT page, stratum, rank, has_tracking, n_tracking_domains, in_both_months, n_id_domains "
                  f"FROM `{PER_PAGE_TABLE}`")
# refuse any single query that would process more than this
MAX_BYTES_BILLED = 250 * 10**9


MAPPING_FILE = os.path.join(ROOT, "domain-entities-mapping.csv")
MAPPING_PLACEHOLDER = "__DOMAIN_ENTITY_MAPPING__"


def sql_string(value):
    return "'" + value.replace("\\", "\\\\").replace("'", "\\'") + "'"


def mapping_literal():
    """Contents of domain-entities-mapping.csv as a list of SQL structs (used by the Table 7 query)."""
    with open(MAPPING_FILE) as f:
        rows = list(csv.DictReader(f))
    return ",\n    ".join(f"STRUCT({sql_string(r['domain'])} AS domain, {sql_string(r['entity'])} AS entity)"
                          for r in rows)


def jobs():
    """(name, sql, output file) for every download."""
    out = []
    for f in sorted(os.listdir(QUERIES)):
        if f.endswith(".sql"):
            name = f[:-4]
            sql = open(os.path.join(QUERIES, f)).read()
            if MAPPING_PLACEHOLDER in sql:
                sql = sql.replace(MAPPING_PLACEHOLDER, mapping_literal())
            out.append((name, sql, os.path.join(DOWNLOADS, f"{name}.csv")))
    out.append(("per_page_metrics_2026_03_01", PER_PAGE_QUERY, PER_PAGE_FILE))
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--dry-run", action="store_true", help="only report the data that would be processed")
    parser.add_argument("--yes", action="store_true", help="do not ask for confirmation")
    args = parser.parse_args()

    from google.cloud import bigquery
    client = bigquery.Client(project=os.environ.get("GOOGLE_CLOUD_PROJECT"))
    os.makedirs(DOWNLOADS, exist_ok=True)

    todo, total = [], 0
    print(f"Billing project: {client.project}\n")
    for name, sql, path in jobs():
        if os.path.exists(path):
            print(f"  {name:45s} already downloaded, skipped")
            continue
        estimate = client.query(sql, job_config=bigquery.QueryJobConfig(dry_run=True, use_query_cache=False))
        gb = estimate.total_bytes_processed / 10**9
        total += gb
        todo.append((name, sql, path))
        print(f"  {name:45s} {gb:7.1f} GB")
    print(f"\nTotal data to process: {total:.1f} GB (free BigQuery sandbox: 1,000 GB per month)")

    if not todo or args.dry_run:
        print("Nothing to download." if not todo else "Dry run only, nothing downloaded.")
        return
    if not args.yes and input("Run these queries now? [y/N] ").strip().lower() != "y":
        print("Aborted, nothing downloaded.")
        return

    config = bigquery.QueryJobConfig(maximum_bytes_billed=MAX_BYTES_BILLED)
    for name, sql, path in todo:
        print(f"Downloading {name} ...", flush=True)
        result = client.query(sql, job_config=config).result()
        if path.endswith(".parquet"):
            import pyarrow.parquet as pq
            # sorted by page, so that the fixed seed of the sampling experiment reproduces the paper's samples
            table = result.to_arrow().sort_by("page")
            pq.write_table(table, path + ".tmp")
        else:
            with open(path + ".tmp", "w", newline="") as f:
                writer = csv.writer(f)
                writer.writerow([field.name for field in result.schema])
                for row in result:
                    writer.writerow(list(row.values()))
        os.replace(path + ".tmp", path)  # only complete files count as downloaded
    print(f"\nDone. All data is in {os.path.relpath(DOWNLOADS, ROOT)}/; "
          f"run `python run.py list` to reproduce the results.")


if __name__ == "__main__":
    sys.exit(main())
