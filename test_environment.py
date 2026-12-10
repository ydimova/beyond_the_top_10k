"""Check that the environment is set up correctly (see ARTIFACT-APPENDIX.md, "Testing the Environment").

1. Python packages can be imported.
2. The local data files are present (blocklists, coding sheets).
3. Google Cloud credentials are found, and which account and billing project they belong to.
4. The account can read the public dataset (dry run of a query, free).
5. The account can actually run a query: a query on the dataset's metadata (at most 10 MB billed,
   i.e., practically free), which fails if billing, permissions, or the query quota are not set up.
"""
import os
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
DATASET = "bamboo-chariot-267911.tracking_atlas_public"
EXPECTED_SNAPSHOTS = 21
ok = True


def check(name, fn):
    global ok
    try:
        result = fn()
        print(f"[ OK ] {name}{': ' + result if result else ''}")
    except Exception as e:  # noqa: BLE001 - report any failure
        ok = False
        message = str(e).splitlines()[0] if str(e) else type(e).__name__
        print(f"[FAIL] {name}: {message}")


def packages():
    import google.cloud.bigquery, numpy, pyarrow  # noqa: F401
    return f"numpy {numpy.__version__}, pyarrow {pyarrow.__version__}, google-cloud-bigquery {google.cloud.bigquery.__version__}"


def files():
    needed = [os.path.join("blocklists", f"{l}_{d}.{'txt' if l.startswith('easy') else 'csv'}")
              for l in ("easylist", "easyprivacy", "whotracksme", "disconnect") for d in ("2021_03_01", "2026_03_01")]
    needed += [os.path.join("domains mapping", "domains sheet results.csv"),
               os.path.join("domains mapping", "blocklist coverage.csv"),
               os.path.join("survey", "coding sheet results.csv"),
               "domain-entities-mapping.csv"]
    missing = [f for f in needed if not os.path.exists(os.path.join(ROOT, f))]
    if missing:
        raise FileNotFoundError(", ".join(missing))
    return f"{len(needed)} files"


def client():
    from google.cloud import bigquery as bq
    return bq.Client(project=os.environ.get("GOOGLE_CLOUD_PROJECT"))


def credentials():
    import google.auth
    key = os.environ.get("GOOGLE_APPLICATION_CREDENTIALS")
    if key and not os.path.exists(key):
        raise FileNotFoundError(f"GOOGLE_APPLICATION_CREDENTIALS points to {key}, which does not exist")
    creds, default_project = google.auth.default()
    account = (getattr(creds, "service_account_email", None) or getattr(creds, "account", None)
               or "user credentials (gcloud auth application-default login)")
    project = os.environ.get("GOOGLE_CLOUD_PROJECT") or default_project
    if not project:
        raise RuntimeError("no billing project: set GOOGLE_CLOUD_PROJECT to your project ID")
    return f"{account}, billing project {project}"


def dataset_access():
    from google.cloud import bigquery as bq
    sql = open(os.path.join(ROOT, "queries", "table3_identifier_cookies.sql")).read()
    job = client().query(sql, job_config=bq.QueryJobConfig(dry_run=True, use_query_cache=False))
    return f"dry run of Table 3 query: {job.total_bytes_processed / 10**9:.2f} GB"


def query():
    from google.cloud import bigquery as bq
    sql = (f"SELECT COUNT(*) AS snapshots FROM `{DATASET}.INFORMATION_SCHEMA.PARTITIONS` "
           f"WHERE table_name = 'tracking_requests' AND partition_id != '__NULL__' AND total_rows > 0")
    job = client().query(sql, job_config=bq.QueryJobConfig(use_query_cache=False, maximum_bytes_billed=10**8))
    snapshots = list(job.result())[0]["snapshots"]
    if snapshots != EXPECTED_SNAPSHOTS:
        raise RuntimeError(f"found {snapshots} snapshots in {DATASET}.tracking_requests, expected {EXPECTED_SNAPSHOTS}")
    return f"query ran in project {job.project}, {snapshots} snapshots found in tracking_requests"


check("Python packages", packages)
check("Local data files", files)
check("Google Cloud credentials", credentials)
check("Access to the public dataset", dataset_access)
check("Running a query", query)
print("\nEnvironment is ready." if ok else "\nSome checks failed, see above.")
sys.exit(0 if ok else 1)
