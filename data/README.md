# data/

- `httparchive_totals.csv`: number of desktop root pages and of unique (page, request URL) pairs in HTTP Archive (`httparchive.crawl.pages` and `httparchive.crawl.requests`) for the first and last snapshot. These are the denominators of Figures 1 and 2. The request totals are included because counting all HTTP Archive requests processes several hundred GB per snapshot; the page totals are also recomputed by `queries/fig1_pages_with_tracking.sql`.
