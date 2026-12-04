# FirewallSync Growth Log

One entry per week, newest on top. Each entry records the data, what we changed and the plan for the next week. Read the previous entry before writing a new one and score its plan.

**Data window:** Thu–Wed, the 7 days ending 2 days before the Friday review (because of Search Console lag). Source: GSC, web search, property `sc-domain:firewallsync.com`.
**Index sample (same 8 URLs every week):** homepage, ssrf-explained, cisa-kev-json-feed, cve-record-states, epss-data-feed-columns, verify-signed-container-images, the-api-key-mistakes, plus the newest post from that week.

## Current plan (read by the publishing runs)
- Cadence: Mon/Wed/Fri, 1 deep article per run (from Dec 7). Refresh an existing post when no topic passes the quality gates.
- Priority: get pages back into Google's index. Depth and originality matter more than coverage.
- Topics: CVE-record cluster and SSRF depth follow-ups (the only posts still showing in the top 3). No generic head-term explainers.
- Decision pending (owner): prune or consolidate thin and overlapping posts (see Week 10).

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
5. Check whether tag and category pages (part of the 381 sitemap URLs) should be noindexed.

### Pivot triggers
- Index sample still at 2 of 8 or lower after 3 weeks → move to fix-only mode: no new posts; prune and refresh instead.
- Indexed count rising → hold 3 posts a week, and only increase volume after impressions are above 150/week for 2 weeks in a row.
