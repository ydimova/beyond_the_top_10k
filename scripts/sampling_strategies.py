"""Table 4: compare sampling strategies of 100k pages against the full dataset (March 2026, Section 5.4).

For each strategy we draw 1,000 samples of 100,000 pages and compute four metrics:
  - share of pages with tracking (blocklists)
  - tracking density: tracking domains per page with tracking
  - share of pages with an identifier cookie, over pages crawled in both February and March 2026
  - identifier-cookie density: domains setting identifier cookies per page with an identifier cookie
Strategies:
  - top 100k:                the pages ranked in the top 100k (deterministic)
  - random 100k:             simple random sample from all pages
  - stratified (unweighted): all top-10k pages + 31,192 pages from each of 10k-100k, 100k-1M, rest
  - stratified (weighted):   same samples, each page weighted by N_tier / n_tier
Reads the per-page metrics downloaded by `python download.py` (downloads/), sorted by page URL, so the
fixed seed reproduces the samples of the paper.
"""
import os

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(ROOT, "downloads", "per_page_metrics_2026_03_01.parquet")
N_RUNS = 1000
SAMPLE_SIZE = 100_000
PER_LOWER_TIER = 31_192
SEED = 20260301
METRICS = ["% pages with tracking", "domains/page", "% pages with id. cookie", "id. domains/page"]


def load():
    import pyarrow.parquet as pq
    if not os.path.exists(CACHE):
        raise SystemExit(f"{os.path.relpath(CACHE, ROOT)} not found. Run `python download.py` first (once).")
    t = pq.read_table(CACHE)
    return {
        "stratum": np.array(t["stratum"].to_pylist()),
        "rank": t["rank"].to_numpy(),
        "tracked": t["has_tracking"].to_numpy(zero_copy_only=False).astype(bool),
        "domains": t["n_tracking_domains"].to_numpy().astype(np.float64),
        "both": t["in_both_months"].to_numpy(zero_copy_only=False).astype(bool),
        "id_domains": t["n_id_domains"].to_numpy().astype(np.float64),
    }


def metrics(d, idx, weights=None):
    w = np.ones(len(idx)) if weights is None else weights
    tracked, domains = d["tracked"][idx], d["domains"][idx]
    both, id_domains = d["both"][idx], d["id_domains"][idx]
    has_id = id_domains > 0
    return (w[tracked].sum() / w.sum() * 100,
            (w[tracked] * domains[tracked]).sum() / w[tracked].sum(),
            w[has_id].sum() / w[both].sum() * 100,
            (w[has_id] * id_domains[has_id]).sum() / w[has_id].sum())


def main():
    d = load()
    n_pages = len(d["tracked"])
    print(f"loaded {n_pages:,} pages; drawing {N_RUNS} samples per strategy (takes a few minutes)")
    results = {"Full dataset": [metrics(d, np.arange(n_pages))],
               "Top 100k": [metrics(d, np.flatnonzero(d["rank"] <= 100_000))]}

    strata = {s: np.flatnonzero(d["stratum"] == s) for s in np.unique(d["stratum"])}
    sizes = {s: (len(idx) if s == "1_top_10k" else PER_LOWER_TIER) for s, idx in strata.items()}
    assert sum(sizes.values()) == SAMPLE_SIZE, sizes

    rng = np.random.default_rng(SEED)
    for name in ("Random 100k", "Stratified (unweighted)", "Stratified (weighted)"):
        results[name] = []
    for _ in range(N_RUNS):
        idx = rng.choice(n_pages, SAMPLE_SIZE, replace=False)
        results["Random 100k"].append(metrics(d, idx))
        parts, weights = [], []
        for s, members in strata.items():
            chosen = members if sizes[s] == len(members) else rng.choice(members, sizes[s], replace=False)
            parts.append(chosen)
            weights.append(np.full(len(chosen), len(members) / len(chosen)))
        idx, w = np.concatenate(parts), np.concatenate(weights)
        results["Stratified (unweighted)"].append(metrics(d, idx))
        results["Stratified (weighted)"].append(metrics(d, idx, w))

    print(f"\n{'Sample':25s}" + "".join(f"{m:>28s}" for m in METRICS))
    for name, runs in results.items():
        values = np.array(runs)
        cells = []
        for k in range(len(METRICS)):
            if len(values) == 1:
                cells.append(f"{values[0, k]:.2f}")
            else:
                lo, hi = np.percentile(values[:, k], [2.5, 97.5])
                cells.append(f"{values[:, k].mean():.2f} [{lo:.2f}, {hi:.2f}]")
        print(f"{name:25s}" + "".join(f"{c:>28s}" for c in cells))


if __name__ == "__main__":
    main()
