"""Table 1: summary of the surveyed papers (Section 2), computed from survey/coding sheet results.csv.

Included papers use at least one of the four blocklists in their own analysis (list_use = used), apply it
in a large-scale measurement (large_scale = 1), and study a website sample drawn from a popularity list or
crawl dataset rather than a curated set of websites.
"""
import csv
import os
import re
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHEET = os.path.join(ROOT, "survey", "coding sheet results.csv")
# sample sizes that are not a plain count in the sheet
SIZE_OVERRIDES = {"SP-021": 28257}  # 1,000 websites per TLD for 31 European + 3 generic TLDs


def yes(v):
    return v.strip().lower() in ("1", "yes")


def source(v):
    v = v.strip().lower()
    if "similarweb" in v or "curated" in v:
        return "curated"
    for k in ("tranco", "alexa", "crux", "httparchive", "multiple"):
        if k in v:
            return k
    return v


def size(pid, v):
    if pid in SIZE_OVERRIDES:
        return SIZE_OVERRIDES[pid]
    v = v.strip().lower().replace(" ", "").replace(",", "")
    m = re.fullmatch(r"(\d+(?:\.\d+)?)([km]?)", v)
    return int(float(m.group(1)) * {"": 1, "k": 1_000, "m": 1_000_000}[m.group(2)]) if m else None


def sampling(v):
    v = v.strip().lower()
    return v if v in ("top-n", "random", "stratified", "curated") else "top-n"


def main():
    rows = list(csv.DictReader(open(SHEET)))
    used = [r for r in rows if r["list_use"].strip() == "used"]
    large = [r for r in used if r["large_scale"].strip() == "1"]
    inc = [r for r in large if source(r["list"]) != "curated"]
    n = len(inc)
    pct = lambda k: f"{k} ({k / n * 100:.0f}%)"

    print(f"papers coded: {len(rows)}; use a blocklist: {len(used)}; large-scale: {len(large)}; "
          f"curated samples excluded: {len(large) - n}; included: {n}\n")
    lists = {l: sum(yes(r[l]) for r in inc) for l in ("EL", "EP", "Disc", "WTM")}
    print(f"EasyList / EasyPrivacy:            {pct(lists['EL'])} / {pct(lists['EP'])}")
    print(f"Disconnect / WhoTracksMe:          {pct(lists['Disc'])} / {pct(lists['WTM'])}")
    print(f"EasyList and EasyPrivacy combined: {pct(sum(yes(r['EL']) and yes(r['EP']) for r in inc))}")
    src = Counter(source(r["list"]) for r in inc)
    print("Tranco / Alexa / CrUX / HTTP Archive / multiple: "
          + " / ".join(str(src[k]) for k in ("tranco", "alexa", "crux", "httparchive", "multiple")))
    sizes = [size(r["paper_id"], r["nb websites"]) for r in inc]
    buckets = Counter("<=10k" if s <= 10_000 else "10k-100k" if s <= 100_000 else ">100k" for s in sizes if s)
    print(f"<=10k / 10k-100k / >100k websites: {buckets['<=10k']} / {buckets['10k-100k']} / {buckets['>100k']}")
    samp = Counter(sampling(r["sampling"]) for r in inc)
    print("top-n / random / stratified / curated subset: "
          + " / ".join(str(samp[k]) for k in ("top-n", "random", "stratified", "curated")))
    print(f"Interaction with pages:            {pct(sum(yes(r['interaction with page']) for r in inc))}")
    print(f"Inner pages visited:               {pct(sum(yes(r['inner pages visited']) for r in inc))}")
    print(f"Specific location:                 {pct(sum(yes(r['location specific']) for r in inc))}")
    ben = Counter(r["benefit"].strip().lower() for r in inc)
    could = ben["full"] + ben["full with extra data"] + ben["partial"]
    print(f"Benefit full / full with extra data / partial / none: "
          f"{ben['full']} / {ben['full with extra data']} / {ben['partial']} / {ben['none']} "
          f"(could benefit: {pct(could)})")


if __name__ == "__main__":
    main()
