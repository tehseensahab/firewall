# FirewallSync Growth Log

One entry per week, newest on top. Each entry records the data, what we changed and the plan for the next week. Read the previous entry before writing a new one and score its plan.

**Data window:** Thu–Wed, the 7 days ending 2 days before the Friday review (because of Search Console lag). Source: GSC, web search, property `sc-domain:firewallsync.com`.
**Index sample (same 8 URLs every week):** homepage, ssrf-explained, cisa-kev-json-feed, cve-record-states, epss-data-feed-columns, verify-signed-container-images, the-api-key-mistakes, plus the newest post from that week.

## Current plan (read by the publishing runs)
- Cadence: Mon/Wed/Fri, 1 deep article per run (from Dec 7). Refresh an existing post when no topic passes the quality gates.
- Priority (discovery pivot, Jan 1): get new posts crawled. Before each new post, add internal links to the uncrawled posts from pages Google crawled recently, and earn at least one external link (e.g. Medium) per new post. Depth and originality still matter more than coverage.
- Topics: CVE-record cluster and SSRF depth follow-ups (the only posts still showing in the top 3). No generic head-term explainers.

---

## Week 12 — Dec 24–30, 2026 (reviewed Fri Jan 1)

The log has no Dec 25 review, so Dec 17–23 has no entry of its own. It is the comparison week here and is backfilled in History. The index comparison is against Dec 18.

### Scorecard
| Metric | This week | Last week (Dec 17–23) | Change |
|---|---|---|---|
| Clicks | 0 | 0 | 0 |
| Impressions | 2 | 0 | +2 |
| Avg position | 1.0 | — (no impressions) | n/a (2 impressions: not meaningful) |
| Posts published | 3 | 3 | 0 |
| Posts refreshed | 0 | 0 | 0 |
| Index sample: indexed | 1 of 8 | 1 of 8 (Dec 18) | 0 |
| Newest 8 posts: crawled | 1 of 8 | 0 of 6 (Dec 18) | +1 |

Posts published: Report Scam Text Messages (`report-scam-text-messages`, Dec 25), DMV Scam Text (`dmv-scam-text`, Dec 28), Is ChatGPT Safe? (`is-chatgpt-safe`, Dec 30). Comparison week: Scam Text From Apple (Dec 18), FedEx Scam Text (Dec 21), AI Scam Calls (Dec 23). No `lastmod` in the window (S3 Block Public Access got `lastmod` Dec 31, after it).

### Index check
| URL | Status | Last crawl | vs Dec 18 |
|---|---|---|---|
| / | Indexed | Jan 1 | same |
| ssrf-explained | Crawled – currently not indexed | Dec 6 | same |
| cisa-kev-json-feed | Crawled – currently not indexed | Oct 26 | same |
| cve-record-states | Crawled – currently not indexed | Nov 30 | same |
| epss-data-feed-columns | Crawled – currently not indexed | Oct 16 | same |
| verify-signed-container-images | Crawled – currently not indexed | Nov 30 | same |
| the-api-key-mistakes | Crawled – currently not indexed | Oct 30 | same |
| is-chatgpt-safe (newest, Dec 30) | URL is unknown to Google | never | new |

Discovery check (the 8 newest posts before this week): IMDSv2 hop limit (Dec 7) **crawled Jan 1, not indexed**; its only referring page is a Medium copy of the post. Still "URL is unknown to Google": Python URL parsing (Dec 9), CVE ID Reserved (Dec 11), DNS rebinding (Dec 14), Azure IMDS (Dec 16), Scam Text From Apple (Dec 18), FedEx (Dec 21), AI scam calls (Dec 23). Extra: the CSP post (impression this week) was crawled Jan 1, not indexed; `/tags/access-control/` is "Crawled – currently not indexed", last crawled Oct 4 (before tag pages went noindex).

Sitemaps: sitemap.xml 225 URLs, read Dec 31, 0 errors. **news-sitemap.xml 0 URLs, 1 error**, read Dec 27 (was 6 URLs, 0 errors). Interpretation: the template lists only posts from the last 2 days, and on Dec 27 there were none, so Google read an empty file.

### Top pages
| Page | Impressions | Clicks | Position |
|---|---|---|---|
| / | 2 (last week 0) | 0 | 1.0 |
| CSP strict nonce policy | 1 (0) | 0 | 5.0 |
| /tags/ | 1 (0) | 0 | 2.0 |
| /tags/access-control/ | 1 (0) | 0 | 3.0 |
| /tags/supply-chain/ | 1 (0) | 0 | 4.0 |

Page rows add up to 6 but the property total is 2 (GSC counts by page and by property differently). Impressions fell on Dec 25 and Dec 29. The query report is empty; Google hides low-volume queries.

### Working
- Homepage indexed and recrawled Jan 1; main sitemap read Dec 31 with 0 errors.
- Cadence held: 3 everyday-reader posts, on plan (items 4–6 of 12).
- First new post crawled since Dec 7 (IMDSv2). Interpretation: its only referrer is the Medium copy, which suggests external links help discovery. One case only.

### Not working
- Index sample flat at 1 of 8 for three weeks; no old post came back.
- 7 of the 8 newest posts plus this week's 3 are still unknown to Google, including everyday-reader posts 10–14 days old. Interpretation: the switch to everyday topics has not changed crawling; discovery is the bottleneck.
- news-sitemap.xml shows an error when it is empty between posts.

### Changes made this week
- 3 posts published (above), each linked from earlier scam posts (git log Dec 25, 28, 30).
- No technical changes in the window. Just after it: S3 Block Public Access refresh (Dec 31, #4) and Is ChatGPT Safe for Confidential Information (Jan 1).
- Comparison week (Dec 17–23): IndexNow for Bing (Dec 17), refreshes of symmetric vs asymmetric and data minimization (#1, #2), author bio updates (#3), 3 posts.

### Score last week's plan (Week 11)
1. 3 posts in Dec 17–23 (Apple, FedEx, AI scam calls): **done**. Result: none crawled yet.
2. At least 3 of 8 newest crawled: **not done**. 1 of 8 (IMDSv2).
3. Owner requests indexing for 5 URLs: **not done / no record**. Scam Text From Apple is still unknown to Google, which suggests no request was made.
4. At least 2 of 8 indexed: **not done**. 1 of 8.
5. Owner records Pages report totals: **not done** (no figures recorded).

### Plan for next week (score these on Jan 8)
1. Internal links: link each of the 10 uncrawled posts from at least 2 pages Google crawled in the last 30 days (homepage, CSP post, IMDSv2 post, the-api-key-mistakes). Target: 10 of 10 by Jan 6.
2. External links: one external page (Medium or Flipboard) linking to each new post (Jan 4, Jan 6) and to 3 of the older uncrawled posts. Target: 5 links, logged in the editorial logs.
3. Owner: GSC → URL Inspection → Request indexing for Scam Text From Apple, FedEx, AI scam calls, DMV and Is ChatGPT Safe. Target: 5 requested by Jan 6.
4. Fix the empty news sitemap (e.g. widen it to 7 days, or drop it from robots.txt and GSC). Target: no sitemap errors by Jan 8.
5. Discovery check on the 10 uncrawled posts. Target: at least 3 of 10 crawled; index sample at least 2 of 8.

### Pivot triggers
- Fix-only (index sample 2 of 8 or lower after 3 weeks from Dec 4): **fired** (1 of 8 on Jan 1). It says "no new posts", which changes cadence, so it was not applied; see owner decision 1.
- Discovery (fewer than 3 of the 8 newest crawled by Jan 1): **fired** (1 of 8). **Pivot applied: discovery** — "Current plan" priority now puts internal and external links first. Cadence unchanged.
- New: at least 3 of 10 crawled but none indexed by Jan 15 → treat it as a quality judgement, not discovery; stop link pushes and review post depth.
- New: still 0–1 of 10 crawled by Jan 15 after items 1–2 → owner decides on pausing new posts until discovery improves.
- Indexed count rising → hold 3 posts a week; only increase volume after impressions are above 150/week for 2 weeks in a row. Not fired.

### Decision needed (owner)
1. The fix-only trigger has fired and says "no new posts"; the everyday-reader plan (DAILY.md) says Mon/Wed/Fri to Jan 13, then Wednesdays. Which wins? The discovery trigger also says links "before more posts". Until you decide, publishing continues on DAILY.md.
2. Still open from Dec 18: "Current plan" still lists CVE-record and SSRF topics, replaced by the Dec 16 decision. OK to rewrite that line?
3. Carry-over owner actions from Week 11 (Request indexing, Pages report totals) are still undone; they can only be done in the GSC web UI.

---

## Week 11 — Dec 10–16, 2026 (reviewed Fri Dec 18)

The log has no Dec 11 review, so Dec 3–9 has no entry of its own. It is the comparison week here and is backfilled in History. The index comparison is against Dec 4.

### Scorecard
| Metric | This week | Last week (Dec 3–9) | Change |
|---|---|---|---|
| Clicks | 0 | 0 | 0 |
| Impressions | 2 | 3 | -1 |
| Avg position | 1.5 | 6.0 | -4.5 (better, but only 2 impressions: not meaningful) |
| Posts published | 3 | 7 | -4 |
| Posts refreshed | 0 | 0 | 0 |
| Index sample: indexed | 1 of 8 | 2 of 7 (Dec 4) | -1 (SSRF explainer dropped) |

Posts published: CVE ID Reserved (`cve-id-reserved-meaning-time-to-publish-cve-services-api`, Dec 11), DNS Rebinding SSRF in Python (`dns-rebinding-ssrf-python-pin-ip-requests-httpx`, Dec 14), Azure IMDS SSRF (`azure-imds-ssrf-metadata-true-header-msp-aks`, Dec 16). Posts have no `lastmod` field, so refreshes were checked in the git log: only link, title and email-markup edits.

### Index check
| URL | Status | Last crawl | vs Dec 4 |
|---|---|---|---|
| / | Indexed | Dec 13 | same |
| ssrf-explained | Crawled – currently not indexed | Dec 6 | **lost** |
| cisa-kev-json-feed | Crawled – currently not indexed | Oct 26 | same |
| cve-record-states | Crawled – currently not indexed | Nov 30 | same |
| epss-data-feed-columns | Crawled – currently not indexed | Oct 16 | same |
| verify-signed-container-images | Crawled – currently not indexed | Nov 30 | same |
| the-api-key-mistakes | Crawled – currently not indexed | Oct 30 | same |
| azure-imds-ssrf (newest, Dec 16) | URL is unknown to Google | never | new |

**New finding: all 6 posts published since Dec 7 are "URL is unknown to Google"** (extra check: IMDSv2 hop limit Dec 7, Python URL parsing Dec 9, CVE ID Reserved Dec 11, DNS rebinding Dec 14, Azure IMDS Dec 16, Scam Text From Apple Dec 18). All 6 are in the live sitemap and linked from the homepage.

Sitemaps: sitemap.xml 219 URLs, read Dec 16, 0 errors. news-sitemap.xml 6 URLs, last read Nov 29, 0 errors.

### Top pages
| Page | Impressions | Clicks | Position |
|---|---|---|---|
| / | 2 (last week 2) | 0 | 1.5 |

No other page had impressions. Four posts with 1 impression each last week had none: data minimization, REST API checklist, OAuth tokens, SSRF explainer. The query report is empty; Google hides low-volume queries. Both impressions came on Dec 14.

### Working
- The homepage is indexed and was recrawled on Dec 13.
- The main sitemap was read on Dec 16 with no errors; the sampled pages show no robots, fetch or canonical problem.
- The lower cadence held: 3 posts, all with original lab or dataset work according to the editorial logs.

### Not working
- No sampled post is indexed any more; only the homepage is.
- Google has not crawled any of the 6 newest posts. Interpretation: the problem has widened from "crawled but rejected" to "not crawled at all", which fits low crawl demand for the site. The newest posts may simply be too recent, but Dec 7 and 9 are not.
- Interpretation: quality gates on new posts cannot show a result while those posts are not crawled, so this week says nothing about whether deeper posts work.

### Changes made this week
- 3 posts published (above), with links to and from related posts.
- Dec 16: technical fixes (commit 2503757; see the entry below).
- Dec 16, owner decisions: new posts switch to everyday readers (12 posts, Mon/Wed/Fri, Dec 18–Jan 13, then Wednesdays); old technical posts stay live with no noindex, pruning or redirects. Plan: project doc `claude/everyday-readers-plan-2026-12.md`.
- Just after the window: IndexNow for Bing (Dec 17) and the first everyday-reader post (Dec 18).

### Score last week's plan (Week 10)
1. 3 deep posts on Dec 7, 9 and 11: **partly**. All 3 went out with original work logged, but they run to about 3,000–3,450 words (raw count, including code and tables) against the 1,800–2,800 gate.
2. No further index losses: **not done**. The SSRF explainer dropped out; no post came back.
3. Owner notes the site-wide "Crawled – currently not indexed" count: **not done** (no figure recorded here).
4. Owner decision on pruning: **done**. Decided Dec 16: leave the posts as they are.
5. Tag and category pages: **done**. Tag pages are noindex and out of the sitemap (Dec 16).

### Plan for next week (score these on Dec 25)
1. Publish the planned posts: FedEx scam text (Dec 21) and AI scam calls (Dec 23). Target: 3 posts in the Dec 17–23 window, including Dec 18.
2. Discovery check on the 6 posts listed above plus the 2 new ones. Target: at least 3 of 8 crawled (now 0 of 6).
3. Owner: in GSC, URL Inspection → Request indexing for the homepage, SSRF explainer, Scam Text From Apple and the 2 new posts. Target: all 5 requested by Dec 23.
4. Index check on the same sample. Target: at least 2 of 8 indexed.
5. Owner: from the GSC Pages report, record the totals for "Indexed", "Crawled – currently not indexed" and "Discovered – currently not indexed". Target: 3 numbers in the next entry.

### Pivot triggers
- Index sample still at 2 of 8 or lower after 3 weeks (counted from Dec 4, due **Dec 25**) → fix-only mode: no new posts; refresh instead. Status: week 2 of 3, **not fired**, now at 1 of 8.
- Indexed count rising → hold 3 posts a week, and only increase volume after impressions are above 150/week for 2 weeks in a row. Status: not fired.
- New: fewer than 3 of the 8 newest posts crawled by Jan 1 → treat discovery as the main problem and put effort into internal links and earning external links before more posts.

### Decision needed (owner)
1. By Dec 25: if the sample is still at 2 of 8 or lower, the fix-only trigger fires and says "no new posts". That conflicts with the everyday-reader plan running to Jan 13. Which one wins?
2. "Current plan" above still lists CVE-record and SSRF topics, which the Dec 16 decision replaced. The review did not change it because no trigger fired. OK to rewrite it to match? (The publishing runs already follow the new plan through DAILY.md.)

---

## IndexNow (Bing) — Dec 17, 2026 (commit 383ab6f)
- Added the key file, `scripts/indexnow.py` and the workflow `indexnow.yml`. It runs after content pushes and after the daily rebuild, and sends changed pages plus posts dated in the last 2 days. Publishing runs don't need to do anything.
- First run submitted 2 URLs: HTTP 202 (received, key validation pending). Older posts have not been submitted; run the workflow by hand with `all` ticked to send the whole sitemap.
- Owner: confirm firewallsync.com is in Bing Webmaster Tools. No effect on Google.

---

## Technical fixes — Dec 16, 2026 (Ubersuggest audit, score 72, commit 2503757)
- Cloudflare email obfuscation was replacing purls and `module@version` strings with "[email protected]" for crawlers on 18 posts (mostly the VEX/CSAF/OSV cluster). Fixed with `email_off` comments in baseof.html. Watch whether these posts return to the index.
- Sitemap listed 286 noindex tag pages (286 of 505 URLs). Removed; it now has 219 URLs. Tag pages stay noindex on purpose. Tags used by one post are no longer linked (286 → 97 linked tag pages).
- New `seoTitle` field: all titles are 30–60 characters, H1s unchanged.
- Two Kubernetes admission-policy slugs shortened with 301s (neither was indexed).
- Expanded Contact, Advertise, Topics and Fundamentals pages.

---

## Week 10 — Nov 26–Dec 2, 2026 (reviewed Fri Dec 4)

### Scorecard
| Metric | This week | Last week | Change |
|---|---|---|---|
| Clicks | 0 | 0 | 0 |
| Impressions | 13 | 5 | +8 |
| Avg position | 23.0 | 1.8 | worse (new pages entered at 60–70) |
| Posts published | 21 | 21 | — |
| Index sample: indexed | 2 of 7 | — | first check |

### Index check (the key finding)
| URL | Status | Last crawl |
|---|---|---|
| / | Indexed | Nov 30 |
| ssrf-explained | Indexed | Oct 15 |
| cisa-kev-json-feed | Crawled – currently not indexed | Oct 26 |
| cve-record-states | Crawled – currently not indexed | Nov 30 |
| epss-data-feed-columns | Crawled – currently not indexed | Oct 16 |
| verify-signed-container-images | Crawled – currently not indexed | Nov 30 |
| the-api-key-mistakes | Crawled – currently not indexed | Oct 30 |

Sitemaps are healthy: sitemap.xml has 381 URLs (read Nov 22) and news-sitemap.xml 6 (read Nov 29), with 0 errors. Robots and canonical settings are fine. Google is crawling the pages and choosing not to index them, which points to a site-level quality or volume judgement, not a technical fault.

### History (backfilled Dec 4)
| Week (Thu–Wed) | Impressions | Clicks | Posts published |
|---|---|---|---|
| Sep 24–30 | 10 | 0 | 6 (+3 earlier) |
| Oct 1–7 | 177 | 0 | 24 |
| Oct 8–14 | 190 | 0 | 22 |
| Oct 15–21 | 451 | 1 | 12 |
| Oct 22–28 | 350 | 1 | 18 |
| Oct 29–Nov 4 | 13 | 0 | 20 |
| Nov 5–11 | 4 | 0 | 21 |
| Nov 12–18 | 3 | 0 | 21 |
| Nov 19–25 | 5 | 0 | 21 |
| Nov 26–Dec 2 | 13 | 0 | 21 |
| Dec 3–9 (no review, backfilled Dec 18) | 3 | 0 | 7 |
| Dec 10–16 | 2 | 0 | 3 |
| Dec 17–23 (no review, backfilled Jan 1) | 0 | 0 | 3 |
| Dec 24–30 | 2 | 0 | 3 |

Impressions peaked at 451 in the week of Oct 15–21. They dropped by about 97% from Oct 26, and the drop matches the last crawl dates of the deindexed posts. Publishing about 20 posts a week (194 in 10 weeks) did not bring them back.

### Working
- The posts that still rank sit in the top 3: CVE record states (pos 2), SSRF explainer (pos 3) and the homepage (pos 3.7).
- Crawling, sitemaps and canonicals are healthy.

### Not working
- High volume: 194 posts on a 10-week-old site, many of them timely, news or overlapping explainers.
- Most posts are excluded from the index, so new posts mostly add more unindexed URLs.
- The hacking-news trial (Nov 8–22) shows no impressions gain in the data.

### Changes made this week
- Publishing cut from 2 posts/day (14/week) to Mon/Wed/Fri, 1 post per run (3/week), from Dec 7.
- New quality gates: an information-gain check against the top 3–5 results, at least one original artifact (code that was run or data that was computed), 1,800–2,800 words, and a refresh of an existing post when no topic passes.
- Topic focus: the CVE-record cluster and SSRF depth follow-ups.

### Plan for next week (score these on Dec 11)
1. Publish 3 deep posts on Dec 7, 9 and 11. Target: all 3 pass every gate.
2. Index check on the same 8 URLs. Target: no further losses. Stretch: one previously deindexed post indexed again.
3. Owner: in GSC, Pages report → "Crawled – currently not indexed" → note the total count here, so the sample check has a site-wide figure to compare against.
4. Owner decision: prune or consolidate. Candidates: hacking-news trial posts, timely CVE posts older than 30 days with no impressions, and explainers that overlap each other. Options: merge with 301 redirects, add noindex, or leave as they are.
5. Check whether tag and category pages (part of the 381 sitemap URLs) should be noindexed. (Done Dec 16: tag pages are noindex and out of the sitemap; category pages stay indexable.)

### Pivot triggers
- Index sample still at 2 of 8 or lower after 3 weeks → move to fix-only mode: no new posts; prune and refresh instead.
- Indexed count rising → hold 3 posts a week, and only increase volume after impressions are above 150/week for 2 weeks in a row.
