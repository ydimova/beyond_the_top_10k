# Codebook for classifying domains as having tracking capabilities

We use this codebook to label the 200 most prevalent long-tail domains that none of the four blocklists cover (Section 6.2 in our paper). We perform the coding with 2 coder independently, without the coders looking at each other's results during labelling or cross-checking whether any similar domains (belonging to the same company) are blocked by any of the blocklists.


## Categories

| # | Category | Examples |
|---|---|---|
| 1 | **Hosting & CDN** | Hosting providers, generic CDNs, certificate authorities, DNS and network infrastructure |
| 2 | **Other** | Malware, typosquatting, parked or spam domains, cryptomining |
| 3 | **User-content platforms** | Platforms where users publish or share content: blogs, video, music, images, games |
| 4 | **Software with marketing** | CRM, email marketing, customer engagement, booking platforms with marketing tools, chat with visitor tracking |
| 5 | **Tracking, ads & analytics** | Advertising, ad networks, affiliate marketing, web analytics, audience measurement, session recording, conversion tracking |
| 6 | **Unclear** | The use of the domain and its company can't be identified |
| 7 | **Website features** | Website builders, e-commerce integrations, platform/software builders, chat widgets, reviews, fonts, consent banners, security |

**For the results presented in our paper:** category 5 counts as *tracker-centric*, category 4 as *mixed-use*, and all others as *non-tracking*.

## Step 1: Search for domain use and company of domain

1. Visit `https://<domain>` and note where you land.
2. Look at the domain name itself (e.g. `smartsuppchat.com` → Smartsupp's chat).
3. Search the web for the domain in quotes. Look for help pages or developer documentation that tell customers to embed a script from this domain. Also search for "domain + analytics" to check whether any pages related to tracking and analytics pop up, this search specifically allows us to reveal domains belonging to the "Software with marketing" category. 

Then decide:
- **Use is obvious:** the domain clearly serves one product. Classify **that product**.
- **Use is not obvious:** find the parent company (via the landing page, search results, or the company's "About" or imprint page) and look at **all products and services** listed on its homepage (menus such as "Products", "Services", "Solutions"). Classify **the company**. 
- **Neither the use nor the company can be found:** category **6 (Unclear)**. Stop.

## Step 2: Decision tree

Answer the questions in order about the product (or, in the fallback case, the company). **Stop at the first "yes".**

1. **Is the domain malicious, deceptive, or not a real service?** (malware, typosquatting, parked, spam, cryptomining)
   → **2 Other**
2. **Is the main purpose advertising, analytics, or tracking?** (the product or the company's core business is ads, ad networks, affiliate marketing, web analytics, audience measurement, session recording, conversion tracking based on the information listed on the webpage)
   → **5 Tracking, ads & analytics**
3. **Does it advertise marketing or analytics features for website visitors, as part of a broader product?** (CRM, email marketing, customer engagement, chat or pop-up tools with visitor analytics, booking platforms or website builders with marketing tools). Assign this category only when the company’s own website mentions tracking, analytics, or similar features. If only third-party sources (e.g., forums or anti-malware sites) describe the domain as a tracker and the company website is not obvious, note this in the justification and mark the domain for discussion.
   → **4 Software with marketing**
4. **Is it a platform where users publish or share their own content?** (blogging, video, music, image or game platforms)
   → **3 User-content platforms**
5. **Does it add functionality to websites?** (website builders, e-commerce integrations, platform builders, chat or review widgets, fonts, consent banners, security, all without marketing or analytics features)
   → **7 Website features**
6. **Is it generic infrastructure?** (hosting, CDN not tied to one product, certificates, DNS)
   → **1 Hosting & CDN**
7. **None of the above**
   → **6 Unclear**, and mark the domain for discussion.

## Rules for unclear cases

- **CDN or asset domains of a product:** a CDN that serves one product gets that product's category, not *Hosting & CDN*. For example, the CDN of a website builder is **7**, and the CDN of a chat widget with visitor tracking is **4**.
- **Marketing or analytics features:** if the product advertises marketing or analytics features for website visitors, it is category **4**, regardless of what kind of analytics it is (e.g. statistics for site owners vs. behaviour-based marketing). 
- **Not sure between two categories:** pick the one the decision tree reaches first, and mark the domain for discussion.

## Coding sheet columns

| Column | What to fill in |
|---|---|
| `company` | Company name, "Unclear" is not to be found |
| `company_url` | Homepage you used, `none` when the visit was not successful, "Unclear" is not to be found |
| `tracking_products` | The company's products related to tracking or marketing, or `none` |
| `category` | Hosting & CDN or Tracking, ads & analytics or User-content platforms or Software with marketing or Website features or Other or Unclear |
| `discuss` | `1` if unsure |

## Agreement

Both coders label all domains independently. We report agreement (%) and Cohen's κ on the seven categories and on the derived tracker-centric / mixed-use / non-tracking labels, before discussing disagreements. Disagreements are resolved by discussion.
