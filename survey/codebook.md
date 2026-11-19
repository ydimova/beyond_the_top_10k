# Survey Codebook

Codebook for the survey of blocklist use in web privacy measurement research (Section 2 of the paper).

**Input**: 
 - coding_sheet.csv: one row per paper that mentions at least one of the four blocklists. These papers were selected beforehand by an automated keyword search (keyword_search.py) over the full text of every paper in the corpus, for EasyList, EasyPrivacy, WhoTracksMe, and Disconnect. The search ignores case and allows spaces, hyphens, and dots (e.g., “Easy List” or “WhoTracks.me”).
- keyword_contexts_by_paper.txt: every keyword match from the search, with the surrounding text, grouped by paper. Most cases where a list is only mentioned (e.g., in related work, or “users were disconnected”) can be decided from this file alone; open the PDF when a match is in the methodology section or the context is unclear.

## Stage 1: Is one of the blocklists used as part of the study?
First, we assess column G-list use: whether the study actually uses the blocklist as part of the methodology instead of only mentioning the list as related work. 

Use keyword_contexts_by_paper.txt and for each paper code: 
- **used**: if at least one of the four lists is applied in the paper's own methodology, meaning it is used to:
    (a) label requests, scripts, or domains as tracking or advertising
    (b) block content during a crawl or experiment
    (c) provide ground truth for training a classifier
    (d) serve as a baseline or reference when evaluating a tool or technique
    (e) filter or select data for analysis
    If the list is used through a derived list (e.g. AdBlockPlus uses Easylist), then also mark as **used**.
- **mentioned**: the lists appear only in related work, background, discussion, limitations, or future work
- **not mentioned**: the match does not refer to a blocklist at all (for example "users were disconnected")

When unsure, mark as **used** and relabel after reading the paper PDF if necessary.

### Stage 2: Does the paper perform a large-scale measurement study?
In this stage, we consider only the papers which used a blocklist as marked in stage 1, and determine whether the study performs a large-scale analysis.

For each paper where list_use=used code: 
- **1** only if the two conditions hold:
    1. The data analysed with the blocklist come from automated visits to live websites, either by the authors or from an existing crawl dataset (for example HTTP Archive). Studies performed with real user data do not fall under this requirement.
    2. The sample covers many independent websites. Restricting the sample by topic or audience is fine (e.g., news websites, websites aimed at children). Measuring one kind of page on a small number of services is not (e.g., the landing or result pages of search engines, or the login pages of a few platforms).
- **0** otherwise. Examples of `0`: studies of real-user traffic, synthetic or locally hosted test pages, mobile apps, and user studies.

## Stage 3: Get details on large-scale measurement

For each list where list_use=used and large_scale=1, fill in the details:

| Code | Attribute | Values | How to code |
|---|---|---|---|
| EL | Uses EasyList | `1` / `0` | `1` if EasyList meets the list_use `used` definition. |
| EP | Uses EasyPrivacy | `1` / `0` | Same as EL, for EasyPrivacy. |
| Disc | Uses Disconnect | `1` / `0` | Same as EL, for Disconnect. |
| WTM | Uses WhoTracksMe | `1` / `0` | Same as EL, for WhoTracksMe. |
| list | Popularity list used | `alexa`, `tranco`, `crux`, `umbrella`, `httparchive`, `curated`, `multiple` | Where the website list came from. `curated` = selected by topic, region, or by hand. For `multiple`, say which in the justification. |
| nb websites | Number of websites included in the study | integer | Distinct pages in the main measurement that uses the blocklist. If there are several crawls, use the largest one that a blocklist is applied to. |
| sampling | How the number of websites is sampled from the list | `top-n`, `random`, `stratified`, `curated` | `top-n` = the n highest-ranked sites. `random` = random sample from a ranked list. `stratified` = sampled across rank buckets. |
| interaction with page | Interaction with page | `1` / `0` | `1` if the crawler acts on the page to trigger content or behaviour: clicking, filling in forms, logging in, playing media, or interacting with consent banners. `0` for passive page loads, including waiting. Scrolling or mouse movement only to load lazy content or avoid bot detection counts as `0`. |
| inner pages visited | Inner pages visited | `1` / `0` | `1` if the crawler visits at least one page per site besides the landing page. |
| location specific | Specific location | `1` / `0` | `1` if the study deliberately ties the measurement to a country or region, through the vantage point (VPN, proxies, distributed crawlers) or a region-defined set of websites, and the region is part of the research question. `0` if the location is not relevant to the research questions. |

Then, fill in what the blocklist is used for in **list purpose** . This can be a subset of the paper's overall research. For example, a paper about a new browser attack may use EasyList only to show how many affected scripts are trackers; code that use, not the attack itself.

| Value | Meaning |
|---|---|
| `detect` | Detect tracking resources or ads|
| `ground-truth` | Labels for training a classifier |
| `eval` | Reference for evaluating the accuracy of a tool |
| `evasion` | Measuring evasion of existing protections |
| `regional` | Baseline for regional filter lists |
| `other` | Describe in the justification |

Finally, fill in in **benefit** with whether our dataset would be applicable for the study (or part of the study) for which the blocklists were used. 

- **full** the blocklist-dependent analysis could be reproduced or extended (for example to the long tail or to other lists) with our dataset. 
- **full with extra data** when the analysis with the blocklist could be reproduced, but only in combination with extracting additional data from HTTPArchive e.g. response bodies, scripts, HTTP headers etc. 
- **partial** our dataset could still provide a meaningful part of a main result, such as a large-scale baseline, ground-truth labels at larger scale, a longitudinal comparison, or a cross-list comparison.
- **none** the core research question cannot be answered because the measurement either interacts with pages, visits inner pages, is bound to a specific location which is essential to answer the research questions, or the research objectives fall outside of the scope of our dataset.


Special cases:

- **D1: Content blockers.** If a paper uses a named content blocker (e.g. uBlock Origin, Adblock Plus) in its default configuration, code the lists that blocker enabled by default at the time as used (EasyList and EasyPrivacy for uBlock Origin, and for Adblock Plus with its privacy list enabled). Browser-integrated protections can also count (e.g. Disconnect is used by Firefox ITP and Edge Privacy protections)
- **D2: Ambiguous interaction.** If it is unclear whether an action counts as interaction under **interaction with page**, code `0` and flag the paper for discussion.
- **D3: Missing information.** If the paper does not report an attribute, code `na`. Do not infer it from the paper's artifact or from other papers by the same authors.
- **D4: Several measurements.** If a paper reports several measurements, code the one in which the blocklist is used. If there are several of those, code the largest.


## Procedure and agreement

1. **Calibration:** metrics to be used in the codebook are discussed and decided through a discussion with all authors. 
2. **Independent coding:** each coder codes E2 for all papers in the sheet, E3 for papers coded `used`, and Stage 3 for papers they included.
3. **Agreement:** `agreement.py` computes percent agreement and Cohen's κ for E2, inclusion, A2–A5, and A9–A11. It computes weighted κ for A15 and exact-match agreement for A7.
4. **Reconciliation:** disagreements are resolved by discussion. If that doesn't settle them, a third author decides. The paper reports agreement **before** reconciliation.
