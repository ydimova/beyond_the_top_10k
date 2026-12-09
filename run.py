"""Step 2: reproduce the figures and tables of "Beyond the Top 10k" from the downloaded data.

Usage:
    python run.py <experiment>
    python run.py list
    python run.py all

This script never queries BigQuery: it reads the query results downloaded once by `python download.py`
(in downloads/) and the files included in this repository, so it can be run as often as needed for free.
Experiments marked "local" need no download at all.
"""
import argparse
import csv
import os
import sys
from collections import Counter, defaultdict

ROOT = os.path.dirname(os.path.abspath(__file__))
DOWNLOADS = os.path.join(ROOT, "downloads")


# --------------------------------------------------------------------------- downloaded results

def number(v):
    """Convert numeric strings from the downloaded CSV files to int/float; keep other values."""
    for cast in (int, float):
        try:
            return cast(v)
        except ValueError:
            pass
    return v


def load(name):
    """Rows of downloads/<name>.csv, the result of queries/<name>.sql."""
    path = os.path.join(DOWNLOADS, f"{name}.csv")
    if not os.path.exists(path):
        sys.exit(f"{os.path.relpath(path, ROOT)} not found. Run `python download.py` first (once).")
    with open(path) as f:
        return [{k: number(v) for k, v in row.items()} for row in csv.DictReader(f)]


def print_rows(rows):
    if not rows:
        return
    keys = list(rows[0].keys())
    widths = [max(len(str(k)), *(len(str(r[k])) for r in rows)) for k in keys]
    print("  ".join(str(k).ljust(w) for k, w in zip(keys, widths)))
    for r in rows:
        print("  ".join(str(r[k]).ljust(w) for k, w in zip(keys, widths)))


# --------------------------------------------------------------------------- blocklist rules

LISTS = ["easylist", "easyprivacy", "whotracksme", "disconnect"]
DATES = ["2021_03_01", "2026_03_01"]


def number_of_rules(blocklist, date):
    """Number of rules in a blocklist snapshot, as in the paper (Section 5.1.3).
    EasyList/EasyPrivacy: all rules except comments, cosmetic rules, and $popup rules (not evaluated).
    WhoTracksMe/Disconnect: number of listed domains."""
    lines = open(os.path.join(ROOT, "blocklists", f"{blocklist}_{date}.{'txt' if blocklist.startswith('easy') else 'csv'}")).readlines()
    if blocklist in ("whotracksme", "disconnect"):
        return len(lines)
    rules = [line.rstrip("\n") for line in lines]
    rules = [r for r in rules if r not in ("", " ") and not r.startswith("!")]
    cosmetic = [r for r in rules if "##" in r or "#?#" in r or "#$#" in r or "$popup" in r]
    return len(rules) - len(cosmetic)


# --------------------------------------------------------------------------- experiments

def fig3(args):
    """Figure 3 (local): number of rules per blocklist."""
    print("blocklist     March 2021  March 2026")
    for name in LISTS:
        print(f"{name:12s}  {number_of_rules(name, DATES[0]):10,d}  {number_of_rules(name, DATES[1]):10,d}")


def fig7(args):
    """Figure 7: share of matched rules per blocklist on the top 10k pages and on all pages."""
    out = []
    for r in load("fig7_matched_rules"):
        total = number_of_rules(r["list"], r["date"].replace("-", "_"))
        out.append({"date": r["date"], "list": r["list"], "rules": total,
                    "matched_top_10k": r["matched_rules_top_10k"],
                    "pct_top_10k": round(r["matched_rules_top_10k"] / total * 100, 2),
                    "matched_all_pages": r["matched_rules_all_pages"],
                    "pct_all_pages": round(r["matched_rules_all_pages"] / total * 100, 2)})
    print_rows(out)


def table5(args):
    """Table 5: matched rules per blocklist in three non-overlapping tiers (March 2026)."""
    rows = load("table5_rules_per_tier")
    for r in rows:
        r["pct"] = round(r["matched_rules"] / number_of_rules(r["list"], "2026_03_01") * 100, 2)
    print_rows(rows)


def table7(args):
    """Table 7 (top 10 entities per tier) and Figure 8 (overlap of the 100 most prevalent entities)."""
    rows = load("table7_tracker_reach")
    print("Table 7: top 10 entities per tier (reach in % of pages with tracking)")
    print_rows([r for r in rows if r["position"] <= 10])
    sets = defaultdict(set)
    for r in rows:
        sets[r["tier"]].add(r["entity"])
    a, b, c = sets["top 10k"], sets["top 100k"], sets["all pages"]
    print("\nFigure 8: overlap of the 100 most prevalent entities")
    regions = {"all three": a & b & c, "top 10k and top 100k only": (a & b) - c,
               "all pages only": c - a - b, "top 10k only": a - b - c,
               "top 100k and all pages only": (b & c) - a, "top 10k and all pages only": (a & c) - b,
               "top 100k only": b - a - c}
    for name, members in regions.items():
        print(f"  {name:30s} {len(members)}")
    print(f"  top-10k entities not among the 100 most prevalent across all pages: {len(a - c)}")


def table4(args):
    """Table 4: sampling strategies, from the downloaded per-page metrics (takes a few minutes)."""
    sys.path.insert(0, os.path.join(ROOT, "scripts"))
    import sampling_strategies
    sampling_strategies.main()


def table6(args):
    """Table 6 (local): tracking-related unmatched domains per segment, from the coding sheets."""
    sheet = list(csv.DictReader(open(os.path.join(ROOT, "domains mapping", "domains sheet results.csv"))))
    coverage = {(r["segment"], r["domain"]): r
                for r in csv.DictReader(open(os.path.join(ROOT, "domains mapping", "blocklist coverage.csv")))}
    print("labels:", dict(Counter((r["segment"], r["label"]) for r in sheet)))
    for segment in ("popular", "long tail"):
        print(f"\n{segment} (100 domains)")
        rows = [r for r in sheet if r["segment"] == segment]
        groups = [("Tracker-centric", [r for r in rows if r["label"] == "tracker-centric"]),
                  ("Mixed-use", [r for r in rows if r["label"] == "mixed-use"]),
                  ("Identifier cookies", [r for r in rows
                                          if coverage.get((segment, r["domain"]), {}).get("sets identifier cookies") == "yes"])]
        for name, members in groups:
            partial = [r for r in members if coverage[(segment, r["domain"])]["coverage"] == "partial"]
            none = [r for r in members if r not in partial]
            # top 3 uncovered, grouped by company; a company's prevalence is that of its most prevalent domain
            by_company = defaultdict(list)
            for r in none:
                company = r["company"].split(" (")[0].split(",")[0].strip()
                for suffix in (" Inc.", " Ltd.", " LLC", " GmbH", " Co.", " B.V.", " S.A.", " Ltd", " Inc", " Online"):
                    company = company.removesuffix(suffix)
                if not company or company.lower().startswith(("unclear", "unknown")) or company == "SS":
                    company = r["domain"]
                by_company[company].append(float(r["prevalence (%)"]))
            top = sorted(by_company.items(), key=lambda kv: -max(kv[1]))[:3]
            top_str = ", ".join(f"{c}{'*' if len(p) > 1 else ''} ({max(p):.2f})" for c, p in top)
            print(f"  {name:18s} none {len(none):2d}  partial {len(partial):2d}  top 3 uncovered: {top_str}")


def survey(args):
    """Table 1 (local): summary of the 50 surveyed papers, from the coding sheet."""
    sys.path.insert(0, os.path.join(ROOT, "scripts"))
    import survey_summary
    survey_summary.main()


QUERY_ONLY = {
    "fig1": ("fig1_pages_with_tracking", "Figure 1: pages with tracking"),
    "fig2": ("fig2_tracking_requests_per_list", "Figure 2: tracking requests per blocklist"),
    "fig4": ("fig4_pages_with_tracking_per_tier", "Figure 4: pages with tracking per tier"),
    "fig5": ("fig5_pages_with_tracking_per_list_and_tier", "Figure 5: pages with tracking per blocklist and tier"),
    "fig6": ("fig6_tracking_density_per_tier", "Figure 6: tracking density per tier"),
    "table3": ("table3_identifier_cookies", "Table 3: blocklists vs. identifier cookies"),
}
EXPERIMENTS = {
    "fig3": (fig3, "Figure 3: number of rules per blocklist (local)"),
    "fig7": (fig7, "Figure 7: matched rules per blocklist and tier"),
    "table4": (table4, "Table 4: sampling strategies"),
    "table5": (table5, "Table 5: matched rules per tier"),
    "table6": (table6, "Table 6: unmatched domains (local)"),
    "table7": (table7, "Table 7 and Figure 8: tracker reach"),
    "survey": (survey, "Table 1: survey summary (local)"),
}


ORDER = ["fig1", "fig2", "fig3", "fig4", "fig5", "fig6", "table3", "table4", "fig7", "table5", "table6",
         "table7", "survey"]


def run(name, args):
    if name in QUERY_ONLY:
        print_rows(load(QUERY_ONLY[name][0]))
    else:
        EXPERIMENTS[name][0](args)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("experiment", help="experiment to run, 'all', or 'list'")
    args = parser.parse_args()
    descriptions = {name: d for name, (_, d) in {**QUERY_ONLY, **EXPERIMENTS}.items()}
    if args.experiment == "list":
        for name in ORDER:
            print(f"{name:8s} {descriptions[name]}")
    elif args.experiment == "all":
        for name in ORDER:
            print(f"\n===== {descriptions[name]} =====")
            run(name, args)
    elif args.experiment in descriptions:
        run(args.experiment, args)
    else:
        parser.error(f"unknown experiment {args.experiment!r}; see 'python run.py list'")


if __name__ == "__main__":
    main()
