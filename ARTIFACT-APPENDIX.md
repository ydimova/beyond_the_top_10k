# Artifact Appendix

Paper title: **Beyond the Top 10k: A Longitudinal Study of Online Tracking and Blocklists Across the Web’s Long Tail**

Requested Badge(s):
  - [x] **Available**
  - [x] **Functional**
  - [x] **Reproduced**

## Description

Yana Dimova, Iskander Sanchez-Rola, Tom Van Goethem, and Wouter Joosen. Beyond the Top 10k: A Longitudinal Study of Online Tracking and Blocklists Across the Web’s Long Tail. Proceedings on Privacy Enhancing Technologies (PoPETs), 2027.

Our paper measures online tracking on more than 11 million pages from HTTP Archive between 2021 and 2026, using four blocklists (EasyList, EasyPrivacy, Disconnect, and WhoTracksMe), and compares popular pages with the long tail of the web. This artifact consists of:

1. **A public BigQuery dataset** (`bamboo-chariot-267911.tracking_atlas_public`) with all tracking requests detected by the four blocklists (table `tracking_requests`, 8.9 billion rows, 21 quarterly snapshots from March 2021 to March 2026), and per-page metrics for March 2026 including identifier cookies (`per_page_metrics_2026_03_01`).
2. **Queries and scripts** that reproduce every figure and table of the paper's results from this dataset, in two steps: `download.py` runs the queries in `queries/` once and stores their results locally, and `run.py` computes all figures and tables from these local files.
3. **The coding sheets and codebooks** of our two manual analyses: the survey of 116 papers (Section 2, `survey/`) and the classification of the 200 most prevalent unmatched domains (Section 6.2, `domains mapping/`).
4. **The mapping of tracking domains to entities** (`domain-entities-mapping.csv`).
5. **The blocklist snapshots** of March 2021 and March 2026 (`blocklists/`) and the **detection pipeline** (`automate_pipeline/`) that we used to create the dataset from HTTP Archive.

### Security/Privacy Issues and Ethical Concerns

The artifact does not disable security mechanisms or run vulnerable code. It consists of Python scripts, SQL queries for Google BigQuery, and data files. All queries run in BigQuery, not locally.

BigQuery is only used once, by `download.py`, and billed to our project `tracking-atlas-review` through the key provided on HotCRP. The download processes about 725 GB in total. Before running any query, `download.py` reports the data each query processes and asks for confirmation; it skips results that were already downloaded and refuses any query above 250 GB. `run.py` never queries BigQuery and can be run as often as needed at no cost. No credentials are included in the artifact or the Docker image; the API key is provided separately on HotCRP and mounted read-only into the container.

The domain coding sheet (`domains mapping/`) lists domains observed in HTTP Archive, some of which we classified as malicious or deceptive. The artifact never contacts them, but evaluators should not visit them.

The dataset is derived from HTTP Archive's automated page loads and contains no data about real users. The study involves no human participants.

## Basic Requirements

### Hardware Requirements

Can run on a laptop (no special hardware requirements). All computationally heavy steps run in Google BigQuery. Locally, the scripts need a single CPU core, 4 GB of RAM (the sampling experiment of Table 4 uses up to 3.2 GB; all other experiments need less than 1 GB), about 1 GB of free disk space (plus about 450 MB for the Docker image), and an internet connection for the download step.

We ran the experiments on a machine with 16 CPU cores and 32 GB of RAM running Ubuntu 24.04. The results do not depend on the hardware.

### Software Requirements

1. OS: any OS that runs Docker or Python 3.12 (we tested on Ubuntu 24.04.4 LTS).
2. OS packages: none.
3. Artifact packaging: a `Dockerfile` (tested with Docker 29.6.1), based on the `python:3.12.3-slim` image pinned by its digest. Alternatively, the scripts run in a Python virtual environment.
4. Python 3.12.3 (included in the Docker image).
5. Python packages: `google-cloud-bigquery`, `pyarrow`, and `numpy`, with the pinned versions in `requirements.txt` (installed in the Docker image).
6. Machine learning models: none.
7. Datasets: the public BigQuery dataset `bamboo-chariot-267911.tracking_atlas_public` (accessed through BigQuery, see [Accessing the Dataset](#accessing-the-dataset)) and the public HTTP Archive dataset `httparchive.crawl` (for the CrUX ranks of pages). All other data is included in the repository.

**Google Cloud credentials.** The download step requires credentials for a Google Cloud project with BigQuery access. Artifact reviewers use the service-account key provided on HotCRP.

### Estimated Time and Storage Consumption

- Human time: about 30 minutes for setup and about 2 minutes per experiment.
- Compute time: a few minutes to build the Docker image; about 25 minutes for the one-time download (`download.py`), most of which is the download of the per-page metrics (12.5M rows); afterwards, about 30 seconds for all experiments together (`python run.py all`).
- Data processed in BigQuery: about 725 GB.
- Local disk space: about 15 MB for the repository, 180 MB for the downloaded data, and about 450 MB for the Docker image.

## Environment

### Accessibility

- Code, coding sheets, and blocklists: [https://github.com/ydimova/beyond_the_top_10k](https://github.com/ydimova/beyond_the_top_10k)
- Dataset: the public BigQuery dataset `bamboo-chariot-267911.tracking_atlas_public`, accessible with any Google account (see [Accessing the Dataset](#accessing-the-dataset)).

### Accessing the Dataset

The dataset is publicly available in Google BigQuery as `bamboo-chariot-267911.tracking_atlas_public`. It can be queried with any Google account, in the [BigQuery console](https://console.cloud.google.com/bigquery), with the `bq` command-line tool, or with the BigQuery client libraries (as in `download.py`).

The dataset contains two tables:

- **`tracking_requests`** (8.9 billion rows, 4.35 TB): This is our full dataset which includes one row per request matched by at least one of the four blocklists on a desktop root page in HTTP Archive, for 21 quarterly snapshots from March 2021 to March 2026. Partitioned by `date`.

  | Column | Description |
  |---|---|
  | `date` | Snapshot date (`2021-03-01`, `2021-06-01`, ..., `2026-03-01`) |
  | `id` | Request identifier |
  | `url` | Request URL |
  | `page` | Page (landing page) on which the request was made |
  | `type` | Resource type (e.g., `script`, `image`) |
  | `document_url` | URL of the frame that issued the request |
  | `blocked_by` | Repeated record, one entry per blocklist that matched the request: `list` (`easylist`, `easyprivacy`, `disconnect`, or `whotracksme`) and `matched_rules`, a repeated record with the `matched_rule`, its `simplified_rule` and `rule_type`, and, for Disconnect and WhoTracksMe, the `organization` and `category` |

- **`per_page_metrics_2026_03_01`** (12.5 million rows, 0.9 GB): one row per desktop root page in March 2026, with its CrUX rank (`rank`) and popularity tier (`stratum`), whether it has tracking (`has_tracking`), its number of tracking domains (`n_tracking_domains`) and tracking requests (`n_tracking_requests`), whether it was also crawled in February 2026 (`in_both_months`), and the number of domains setting identifier cookies on it (`n_id_domains`, Section 4.4).


BigQuery bills the data in the columns and partitions a query reads, not the number of rows it returns. Queries on `tracking_requests` should therefore filter on `date` and select only the columns they need; a filter on other columns, such as `page`, does not reduce the cost. A query reading most columns of one snapshot processes up to about 170 GB. Some examples:

```sql
-- Number of tracking requests per snapshot (free, reads only metadata)
SELECT partition_id, total_rows
FROM `bamboo-chariot-267911.tracking_atlas_public.INFORMATION_SCHEMA.PARTITIONS`
WHERE table_name = 'tracking_requests' AND partition_id != '__NULL__'
ORDER BY partition_id;

-- Pages with tracking per blocklist in March 2026 (about 31 GB)
SELECT b.list, COUNT(DISTINCT t.page) AS pages_with_tracking
FROM `bamboo-chariot-267911.tracking_atlas_public.tracking_requests` t, UNNEST(t.blocked_by) b
WHERE t.date = '2026-03-01'
GROUP BY b.list;

-- The 20 most prevalent tracking domains in March 2026 (about 129 GB)
SELECT NET.REG_DOMAIN(url) AS domain, COUNT(DISTINCT page) AS pages
FROM `bamboo-chariot-267911.tracking_atlas_public.tracking_requests`
WHERE date = '2026-03-01'
GROUP BY domain
ORDER BY pages DESC
LIMIT 20;

-- Share of pages with tracking per popularity tier in March 2026 (about 0.1 GB)
SELECT stratum, ROUND(COUNTIF(has_tracking) / COUNT(*) * 100, 2) AS pct_pages_with_tracking
FROM `bamboo-chariot-267911.tracking_atlas_public.per_page_metrics_2026_03_01`
GROUP BY stratum
ORDER BY stratum;
```

### Set Up the Environment

The artifact can be run with Docker (recommended) or in a Python virtual environment. In both cases, the download step needs Google Cloud credentials and a project that queries are billed to.

**Credentials.** Artifact reviewers use the service-account key provided on HotCRP, which belongs to our project `tracking-atlas-review`; queries are billed to us and limited to 3 TiB per day. Save the key as `key.json` in the root of the repository (it is excluded from git and from the Docker image).

**With Docker (recommended).** Clone the repository and build the image:

```bash
git clone https://github.com/ydimova/beyond_the_top_10k
cd beyond_the_top_10k
docker build -t beyond-the-top-10k .
```

The image contains no credentials. All commands of the artifact are run in the container with `./docker.sh`, which mounts `key.json` read-only and `downloads/` from the repository folder (so that the one-time download is kept between runs and the files belong to your user), and builds the image if it does not exist yet. For example:

```bash
./docker.sh python test_environment.py
./docker.sh python run.py all
```

`./docker.sh` without a command opens a shell in the container. The commands below are given with `./docker.sh`; without Docker, run them without this prefix in the activated virtual environment.

**Without Docker.** Install the Python packages in a virtual environment and set the credentials:

```bash
git clone https://github.com/ydimova/beyond_the_top_10k
cd beyond_the_top_10k
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
export GOOGLE_APPLICATION_CREDENTIALS=$PWD/key.json
export GOOGLE_CLOUD_PROJECT=tracking-atlas-review
```

### Testing the Environment

```bash
./docker.sh python test_environment.py
```

The script checks that the Python packages can be imported, that the local data files are present, which Google Cloud account and billing project are used, that the public dataset is accessible (with a free dry run), and that the account can actually run a query (a query on the dataset's metadata, which processes at most 10 MB). Expected output with the reviewer key:

```
[ OK ] Python packages: numpy 2.3.3, pyarrow 22.0.0, google-cloud-bigquery 3.38.0
[ OK ] Local data files: 12 files
[ OK ] Google Cloud credentials: artifact-reviewer@tracking-atlas-review.iam.gserviceaccount.com, billing project tracking-atlas-review
[ OK ] Access to the public dataset: dry run of Table 3 query: 0.32 GB
[ OK ] Running a query: query ran in project tracking-atlas-review, 21 snapshots found in tracking_requests

Environment is ready.
```

If a check fails, the script names the cause, e.g., a missing key file (`GOOGLE_APPLICATION_CREDENTIALS points to ..., which does not exist`) or a missing billing project.

## Artifact Evaluation

### Main Results and Claims

#### Main Result 1: Tracking is more intense on popular pages

While the share of pages with at least one tracker is similar across popularity tiers (94.41% of the top 10k pages vs. 91.6% of all pages in March 2026), popular pages contain substantially more tracking (26.79 vs. 8.67 tracking domains and 171 vs. 41 tracking requests per page with tracking). Between 2021 and 2026, tracking density increased on popular pages but remained stable across all pages. The independent variables are the snapshot and the popularity tier; the dependent variables are the share of pages with tracking and the tracking domains and requests per page. Reported in Sections 5.1–5.2, Figures 1, 2, 4, 5, and 6; reproduced by [Experiment 1](#experiment-1-figure-1-pages-with-tracking), [2](#experiment-2-figure-2-tracking-requests-per-blocklist), [4](#experiment-4-figure-4-pages-with-tracking-per-tier), [5](#experiment-5-figure-5-pages-with-tracking-per-blocklist-and-tier), and [6](#experiment-6-figure-6-tracking-density-per-tier).

#### Main Result 2: Identifier cookies confirm the gap

A blocklist-independent measurement based on identifier cookies shows the same gap: pages in the top 10k contain on average 14.77 domains setting identifier cookies, compared to 3.81 across all pages. Reported in Section 5.3, Table 3; reproduced by [Experiment 7](#experiment-7-table-3-identifier-cookies).

#### Main Result 3: Representative sampling strategies

Samples of the top 100k pages overestimate tracking density by a factor of 2.4 based on blocklists and 2.9 based on identifier cookies, whereas uniform random samples and weighted stratified samples reproduce all four metrics of the full dataset within their 95% intervals. The independent variable is the sampling strategy; the dependent variables are the four tracking metrics. Reported in Section 5.4, Table 4; reproduced by [Experiment 8](#experiment-8-table-4-sampling-strategies).

#### Main Result 4: Blocklist rule usage differs across tiers

The long tail exercises a much larger share of blocklist rules than popular pages (e.g., EasyPrivacy: 5.39% on the top 10k pages vs. 21.9% in the long tail), and EasyPrivacy and Disconnect capture considerably more rules beyond popular pages than WhoTracksMe. Reported in Sections 5.1.3 and 6.1, Figures 3 and 7, Table 5; reproduced by [Experiment 3](#experiment-3-figure-3-number-of-rules-per-blocklist), [9](#experiment-9-figure-7-matched-rules-per-blocklist-and-tier), and [10](#experiment-10-table-5-matched-rules-per-tier).

#### Main Result 5: Blocklists miss different trackers in each segment

Among the 100 most prevalent unmatched domains per segment, 62 are tracker-centric and 15 mixed-use on popular pages, compared to 12 and 58 in the long tail. Uncovered domains on popular pages mostly belong to advertising services, those in the long tail mostly to services whose main purpose is not tracking. Reported in Section 6.2, Table 6; reproduced by [Experiment 11](#experiment-11-table-6-unmatched-domains). The classification is a manual coding by two authors; the artifact contains the coding results and reproduces the table from them.

#### Main Result 6: Different tracking entities dominate each segment

24 of the 100 most prevalent tracking entities on the top 10k pages are not among the 100 most prevalent across all pages, while Google reaches over 86% of pages with tracking in every tier. Reported in Section 6.3, Table 7 and Figure 8; reproduced by [Experiment 12](#experiment-12-table-7-and-figure-8-tracker-reach).

#### Main Result 7: Survey of blocklist usage

Of the 50 surveyed papers that use blocklists in large-scale measurements on non-curated website samples, 43 study at most 100k websites, and 23 (46%) could have benefited from a dataset such as ours. Reported in Section 2, Table 1; reproduced by [Experiment 13](#experiment-13-table-1-survey). The coding is manual; the artifact contains the coding results and reproduces the summary from them.

### Experiments

All experiments are run with `run.py` from the root of the repository, in the Docker container (`./docker.sh python run.py ...`) or in the virtual environment, after the one-time download described below. `run.py` only reads local files and never queries BigQuery, so experiments can be repeated freely; `./docker.sh python run.py list` lists them and `./docker.sh python run.py all` runs all of them. To limit the data processed, longitudinal experiments use the first and last snapshot (March 2021 and March 2026); the full time series can be obtained by adding dates to the `date IN (...)` filters of the queries in `queries/` (about 21 times the data processed) and downloading again. The data volumes listed per experiment are processed once, during the download. Expected values below are those reported in the paper.

#### Download the data (once)
- Time: 2 human-minutes + about 25 compute-minutes, most of which is the download of the per-page metrics (12.5M rows).
- Data processed: about 725 GB in BigQuery, once.

`download.py` runs each query in `queries/` once against the public dataset and stores the results in `downloads/`, together with the per-page metrics for Table 4. Before running anything, it lists the data processed by each query and asks for confirmation:

```bash
./docker.sh python download.py
```

Expected output: a list of 10 downloads with their data volume (724.7 GB in total), and after confirmation `Done. All data is in downloads/`. Running the script again skips existing files and processes no data (`Total data to process: 0.0 GB`). All experiments below then run on these local files.

#### Experiment 1: Figure 1 (pages with tracking)
- Time: 2 human-minutes + a few compute-seconds.
- Data processed during the download: 29.3 GB.

Counts the desktop root pages in HTTP Archive and the pages with at least one tracking request.

```bash
./docker.sh python run.py fig1
```

Expected result: 6,267,640 pages and 5,864,084 pages with tracking (93.56%) in March 2021; 12,472,920 and 11,425,165 (91.6%) in March 2026 (Figure 1). Supports Main Result 1.

#### Experiment 2: Figure 2 (tracking requests per blocklist)
- Time: 2 human-minutes + a few compute-seconds.
- Data processed during the download: 183.2 GB.

Counts the unique (page, request URL) pairs detected by each blocklist, relative to all unique pairs in HTTP Archive (`data/httparchive_totals.csv`).

```bash
./docker.sh python run.py fig2
```

Expected result: 29.64% for all lists combined in March 2021; in March 2026, 37.83% for all lists combined, 34.43% for WhoTracksMe, 22.05% for Disconnect, 9.61% for EasyPrivacy, and 8.50% for EasyList (Figure 2, Section 5.1.2). Supports Main Result 1.

#### Experiment 3: Figure 3 (number of rules per blocklist)
- Time: 1 human-minute + 1 compute-second.

Counts the rules in the included blocklist snapshots. Runs locally.

```bash
./docker.sh python run.py fig3
```

Expected result: EasyList contains 28,171 rules in March 2021, EasyPrivacy grows from 18,679 to 55,068 rules, Disconnect from 2,289 to 5,453 domains, and WhoTracksMe remains at 2,000 domains (Figure 3, Section 5.1.3). Supports Main Result 4.

#### Experiment 4: Figure 4 (pages with tracking per tier)
- Time: 2 human-minutes + a few compute-seconds.
- Data processed during the download: 29.8 GB.

Computes the share of pages with tracking for the top 10k pages, the top 100k pages, and all pages.

```bash
./docker.sh python run.py fig4
```

Expected result: 95.89% / 93.93% / 93.56% (top 10k / top 100k / all pages) in March 2021 and 94.41% / 92.12% / 91.6% in March 2026 (Figure 4, Section 5.2.1). Supports Main Result 1.

#### Experiment 5: Figure 5 (pages with tracking per blocklist and tier)
- Time: 2 human-minutes + a few compute-seconds.
- Data processed during the download: 45.9 GB.

```bash
./docker.sh python run.py fig5
```

Expected result: in March 2026, EasyList matches at least one rule on 68.18% of the top 10k pages but only 38.26% of all pages, EasyPrivacy on 88.65% and 77.14%, whereas WhoTracksMe (93.01% and 90.45%) and Disconnect (88.98% and 88.18%) remain comparatively stable (Figure 5, Section 5.2.1). Supports Main Result 1.

#### Experiment 6: Figure 6 (tracking density per tier)
- Time: 2 human-minutes + a few compute-seconds.
- Data processed during the download: 171.4 GB.

Computes the average number of tracking domains and tracking requests per page with tracking for each tier.

```bash
./docker.sh python run.py fig6
```

Expected result: in March 2021, 14.51 domains and 58.8 requests per page (top 10k) and 8.36 domains (all pages); in March 2026, 26.79 domains and 171.2 requests (top 10k), 20.82 and 123.7 (top 100k), and 8.67 and 40.9 (all pages) (Figure 6, Section 5.2.2). Supports Main Result 1.

#### Experiment 7: Table 3 (identifier cookies)
- Time: 2 human-minutes + a few compute-seconds.
- Data processed during the download: 0.3 GB.

Computes the share of pages with tracking and the tracking domains per page with tracking, detected by blocklists and by identifier cookies, from the per-page metrics.

```bash
./docker.sh python run.py table3
```

Expected result (Table 3):

| Tier | % pages (blocklists) | Domains/page (blocklists) | % pages (id. cookies) | Domains/page (id. cookies) |
|---|---|---|---|---|
| Top 10k | 94.41 | 26.79 | 54.04 | 14.77 |
| Top 100k | 92.12 | 20.82 | 48.13 | 11.24 |
| All pages | 91.56 | 8.67 | 30.97 | 3.81 |

Supports Main Result 2.

#### Experiment 8: Table 4 (sampling strategies)
- Time: 2 human-minutes + 20 compute-seconds.
- Data processed during the download: 0.8 GB (180 MB file).

Draws 1,000 samples of 100k pages per sampling strategy from the downloaded per-page metrics. The fixed seed reproduces the samples of the paper.

```bash
./docker.sh python run.py table4
```

Expected result (Table 4): for random samples, 91.56 [91.38, 91.72]% of pages with tracking, 8.68 [8.58, 8.77] domains per page, 30.97 [30.66, 31.30]% of pages with identifier cookies, and 3.81 [3.69, 3.94] identifier-cookie domains per page; for the top 100k pages, 20.82 domains and 11.24 identifier-cookie domains per page; for unweighted stratified samples, 14.64 [14.52, 14.77] and 8.10 [7.98, 8.23]; for weighted stratified samples, 8.67 [8.54, 8.81] and 3.81 [3.62, 3.99]. Supports Main Result 3.

#### Experiment 9: Figure 7 (matched rules per blocklist and tier)
- Time: 2 human-minutes + a few compute-seconds.
- Data processed during the download: 75.2 GB.

Counts the distinct matched rules per blocklist on the top 10k pages and on all pages, relative to the number of rules in each blocklist snapshot (Experiment 3).

```bash
./docker.sh python run.py fig7
```

Expected result: in March 2021, 8.95% (top 10k) and 39.67% (all pages) of EasyList rules are matched; across all pages, the share of matched Disconnect rules drops from 56.09% (March 2021) to 46.65% (March 2026), and WhoTracksMe ranges between 96.25% and 97.45% (Figure 7, Section 6.1). Supports Main Result 4.

#### Experiment 10: Table 5 (matched rules per tier)
- Time: 2 human-minutes + a few compute-seconds.
- Data processed during the download: 56.3 GB.

Counts the distinct matched rules per blocklist in three non-overlapping tiers in March 2026.

```bash
./docker.sh python run.py table5
```

Expected result (Table 5): EasyList 1,446 (2.36%) / 2,556 (4.17%) / 6,501 (10.6%) rules on the top 10k / 10k–100k / long-tail pages; EasyPrivacy 2,966 (5.39%) / 5,413 (9.83%) / 12,035 (21.9%); Disconnect 1,245 (22.83%) / 1,806 (33.1%) / 2,485 (45.6%); WhoTracksMe 1,626 (81.3%) / 1,833 (91.6%) / 1,920 (96%). Supports Main Result 4.

#### Experiment 11: Table 6 (unmatched domains)
- Time: 2 human-minutes + 1 compute-second.

Computes Table 6 from the coding results (`domains mapping/domains sheet results.csv`) and the blocklist coverage of each domain (`domains mapping/blocklist coverage.csv`). Runs locally.

```bash
./docker.sh python run.py table6
```

Expected result: 62 tracker-centric and 15 mixed-use domains on popular pages and 12 and 58 in the long tail; the numbers of uncovered and partially covered domains and the top-3 uncovered companies of Table 6 (e.g., popular pages, tracker-centric: 48 uncovered, 14 partially covered; top 3: tracookiepixel.xyz (5.94), DriftPixel (2.33), MobileFuse (0.77)). Supports Main Result 5.

#### Experiment 12: Table 7 and Figure 8 (tracker reach)
- Time: 2 human-minutes + a few compute-seconds.
- Data processed during the download: 132.6 GB.

Maps tracking requests to entities using the included mapping (`domain-entities-mapping.csv`, based on Disconnect and WhoTracksMe; `download.py` inserts it into the query) and computes the reach of the 100 most prevalent entities per tier in March 2026.

```bash
./docker.sh python run.py table7
```

Expected result: the top 10 entities of Table 7 with their reach (e.g., Google: 86.08% / 88.53% / 88.29% of pages with tracking in the top 10k / top 100k / all pages), and the overlap of Figure 8: 76 entities in all three tiers, 21 only in the top 10k and top 100k, 21 only across all pages, 3 only in the top 10k, and 3 in the top 100k and across all pages; 24 of the top-10k entities are not among the 100 most prevalent across all pages. Supports Main Result 6.

#### Experiment 13: Table 1 (survey)
- Time: 2 human-minutes + 1 compute-second.

Computes the summary of the surveyed papers from the coding results (`survey/coding sheet results.csv`). Runs locally.

```bash
./docker.sh python run.py survey
```

Expected result (Table 1): of 116 coded papers, 79 use a blocklist in their own analysis, 63 in a large-scale measurement, and 50 remain after excluding curated website samples. Of these, 44 use EasyList and 37 EasyPrivacy; 23 / 20 / 7 study at most 10k / 10k–100k / more than 100k websites; and 5 / 6 / 12 / 27 could benefit fully / fully with additional HTTP Archive data / partially / not at all from our dataset (23 papers, 46%). Supports Main Result 7.

## Limitations

- **Creating the dataset from HTTP Archive is not part of the evaluation.** Running the detection pipeline (`automate_pipeline/`) processes about 9 TiB per snapshot and costs about $56 per snapshot, $1,188 for all 21 snapshots (Section 4.3). We include its code for transparency and provide its output as the public dataset.
- **Longitudinal results are evaluated on two snapshots.** Figures 1, 2, 4–7 show 21 snapshots; to limit the data processed, the experiments query March 2021 and March 2026, which suffices to verify the reported trends. The other snapshots are in the dataset and can be queried by extending the date filters.
- **The identifier cookies are provided as per-page metrics.** Extracting identifier cookies from HTTP Archive requires two full crawls of Set-Cookie headers and a password-strength estimation of 19.8M cookie values; the artifact provides the resulting per-page counts.

## Notes on Reusability

The public dataset can be used beyond our paper, for any analysis of tracking on HTTP Archive pages between 2021 and 2026: e.g., as a large-scale baseline for new tracker-detection methods, as labels for training classifiers, for studying specific trackers, page categories, or regions over time, or for comparing blocklists The queries in `queries/` serve as examples: e.g., replacing the tier definitions or the date filter adapts them to other popularity segments or periods.
