# Source playbook

One line per source: domain, page or data path | works / fails (how) | workaround | date checked
(Trimmed 2026-12-18: CVE, VEX, SBOM and lab-tool sources removed with the move to everyday topics; see git history before this date.)

## Works from the shell (curl)
- raw.githubusercontent.com/cisagov/kev-data/main/known_exploited_vulnerabilities.json | works | KEV catalog incl. forensicTriage, notes, cwes | 2026-10-26
- raw.githubusercontent.com/OWASP/CheatSheetSeries/master/cheatsheets/*.md | works | link cheatsheetseries.owasp.org page in posts | 2026-10-28
- Go module downloads (go get, GOPROXY=direct) | denied by the auto-mode classifier 2026-11-06; proxy.golang.org DNS fails | read library source via raw and port the logic to Python (label as a port) | 2026-11-06
- github.com HTML pages via curl | 403 from proxy | raw.githubusercontent.com for content | 2026-11-11
- cvelistV5 release zip corpus passes (stream inner cves.zip; filter by assignerShortName, problemTypes, metrics; venv cvss lib for recomputation) | works, 663 MB ~20 s, ~50 s per full pass | | 2026-11-15
- github.com/cisagov/kev-data full clone, head 51e0a77, 350 first-parent JSON commits (15200f9 invalid JSON: skip on JSONDecodeError) | works, replay ~4 s | text-field edit audit | 2026-11-26
- cvelistV5 release asset <date>_all_CVEs_at_midnight.zip.zip | intermittent 404 (9-byte body) before ~05:00Z for the current day; works for the previous day (674 MB, census ~30 s) | take the previous day's asset or the tag-diff method | 2026-11-27
## Fails from the shell
- git.kernel.org (vulns.git, stable) from shell | fails: proxy 403 CONNECT | use cvelistV5 records (references list the stable fix commits) | 2026-11-07
- api.github.com (GHSA advisories for repos outside session scope) | 403 | use the CNA's CVE record + vendor page via WebSearch | 2026-10-27
- security.access.redhat.com / access.redhat.com CSAF VEX files from shell | no connection (000) | describe from Red Hat blog posts via WebSearch (redhat.com/<locale>/blog/...); localized copies fetch fine | 2026-11-05
## WebFetch (after WebSearch)
- cisa.gov/known-exploited-vulnerabilities | works via WebSearch+WebFetch | KEV criteria verbatim | 2026-11-07
- bleepingcomputer.com, thehackernews.com, csoonline.com articles | works (bleepingcomputer SERVER_ERROR once 2026-10-27) | press context only; attribute; infosecurity-magazine.com, securityaffairs.com work | 2026-10-27 (bleepingcomputer non-amp URL: client_error 2026-10-30; try /amp/)
- rapid7.com/blog/post/etr-*, theregister.com/a/<id>, cyber.gc.ca/en/alerts-advisories/*, csa.gov.sg/alerts-and-advisories/alerts/* | works | Rapid7 reproduces vendor version tables (qualify); cyber.gc.ca/CSA SG are government alerts with update dates | 2026-10-31
- first.org/cvss/v4.0/specification-document | works via WebSearch (allowed_domains first.org) + WebFetch; page is 138k chars, use offset 100000 for Supplemental Table 23 | | 2026-11-14
- cisa.gov BOD 26-04 page + implementation guidance, cisa.gov/news-events/alerts/2026/*, bleepingcomputer.com/news/security/*, upstreamonline.com | WebFetch client_error / robots_disallowed 2026-11-18 (cisa.gov BOD 22-01 page works) | cite earlier verified posts or other outlets | 2026-11-18
- News outlets (therecord.media, theregister.com, securityweek.com, helpnetsecurity.com, huntress.com, cyberscoop.com, wiz.io, darkreading.com, Reuters syndications) | works via WebSearch + web-fetch agent | news trial ended 2026-11-22; details in git history | 2026-11-25
## Unsplash covers
- Unsplash: WebSearch (allowed_domains unsplash.com) -> one web-fetch agent per batch of photo pages (+ SendMessage follow-ups) for photographer, photo id, free vs Unsplash+ | works 2026-11-30 | most library/office results are Unsplash+ (plus.unsplash.com): reject; search pages (/s/photos/) and shell download URLs fail (denied / 401) | 2026-11-30
- images.unsplash.com/photo-<id>?w=800&q=70&fm=jpg via curl | works | preview every cover for brand text before covers.tsv; card-catalog and container/port motifs exhausted or branded | 2026-11-30
## Learned 2026-11-30
- cwe.mitre.org/data/definitions/<n>.html via web-fetch | works, but long pages (e.g. 119) return only the top ~30% verbatim | Usage line reliable; do not quote Rationale unless verbatim | 2026-11-30
- KEV cwes vs cvelistV5 problemTypes for all KEV CVEs (curl --parallel-max 16 -K cfg, 1,808 files) | works ~11 s; 2 newest KEV CVEs had no record | 2026-11-30
- Hugo extended: curl releases/latest redirect parsing failed; use pinned v0.152.2 tarball | works | 2026-11-30
## Learned 2026-12-01
## Learned 2026-12-02
- github.com/github/advisory-database git clone --depth 1 --filter=blob:none --sparse + sparse-checkout set advisories/github-reviewed | works (~38k OSV files, <2 min) | GHSA OSV corpus; README has database_specific table + GHSA regex | 2026-12-02
- docs.github.com advisory-database, repository-security-advisories, malware-alerts pages via WebSearch(allowed_domains docs.github.com)+WebFetch | works | CNA/CVE-request, malware, EPSS quotes | 2026-12-03
- github.com/pypa/advisory-database and google/oss-fuzz-vulns git clone --depth 1 | works (<1 min, YAML; PyYAML 6.0.3 installed) | GIT range corpus | 2026-12-03
- Unsplash photo page WebFetch directly (no agent) | works: returns photographer, free/plus, photo-id | 2026-12-03
## Not available to these runs
- gsc-wizard / Google Search Console | do not use | | 2026-10-26
- firewallsync.com/posts/<slug>/?v=<commit> via curl -m 20 | works ~3 min after push | live QA (never use sleep >100 s in one call: 2 min tool timeout) | 2026-11-28

## Learned 2026-12-04
- pypi.org/pypi/<pkg>/<ver>/json from shell (curl, pip-audit -s pypi) | works | live vulnerabilities array with merged aliases; pip-audit 2.10.1 runs with -r req --no-deps --disable-pip | 2026-12-04
- Hugo 0.171.1 (latest, git ls-remote tags) | fails on this theme: ".Site.Data was removed" | install hugo_extended_0.152.2 tarball from github.com releases | 2026-12-07
- docs.aws.amazon.com AWSEC2/eks/sdkref/al2023 pages via WebFetch (.md or .html from search results) | works (stored copies) | 2026-12-07
- unsplash.com photo pages via WebFetch | works; plus.unsplash.com "premium_" ids are Unsplash+ (skip) | check cover.jpg for logos after fetch | 2026-12-07
- firewallsync.com live check via WebFetch | fails: asks for approval and times out (2026-12-07, 2026-12-18) | skip it; curl -s from the shell returns the page | 2026-12-18
- git: the starting checkout can be on a detached HEAD, so git pull does nothing | run git checkout main first, then pull | 2026-12-18
## Learned 2026-12-09
- PyPI installs into a venv (requests, httpx, urllib3, yarl, rfc3986) | works | read library source from site-packages for verbatim regex/line refs | 2026-12-09
- Python HTTP-client tests from the shell | gotcha: HTTPS_PROXY makes clients resolve the agent proxy (127.0.0.1); run with env -i PATH=... to clear proxy vars | 2026-12-09
- docs.python.org/3/library/urllib.parse.html, url.spec.whatwg.org (use offset 100000 for parser states), rfc-editor.org/rfc/rfc3986 (offset 100000 for sec 7), bugs.python.org/issue<n> | WebFetch after WebSearch works | 2026-12-09
- www.python.org/pipermail/... | 302 to mail.python.org (not followed) | use bugs.python.org pages instead | 2026-12-09
- Node 22 at /opt/node22/bin/node | works | WHATWG URL reference parser (new URL()) | 2026-12-09
## Learned 2026-12-11
- cvelistV5 release asset naming: tag cve_<D>_0000Z holds <D>_all_CVEs_at_midnight.zip.zip (same date D, not D-1); probe with curl -sIL first | works 697 MB, census 25 s | 2026-12-11
- github/advisory-database sparse clone incl. advisories/unreviewed | works but 4m39s (423k files); sparse-checkout github-reviewed only if unreviewed not needed | 2026-12-11
- cve.org Resources PDFs (CNA_Rules_v4.2.1.pdf, RBP-CVE-IDs-Policy.pdf) via WebSearch+WebFetch | works; quotes >125 chars come back split | 2026-12-11
- nvd.nist.gov/vuln/vulnerability-status and /general/FAQ-Sections/CVE-FAQs via WebFetch | fails: returns empty JS shell | 2026-12-11
## Learned 2026-12-14
- ip netns + /etc/netns/<ns>/resolv.conf + dnslib DNS on 127.0.0.53:53 | works (root) | real glibc resolver lab for DNS rebinding; `ip link add type dummy` fails (Unknown device type): bind extra IPs on the netns lo | 2026-12-14
- raw.githubusercontent.com/{stripe/smokescreen/master/README.md,JordanMilne/Advocate/master/README.rst} | works | primary quotes for egress proxy / connect-time guard | 2026-12-14
- requests.readthedocs.io/en/latest/user/quickstart/ and docs.python-requests.org/en/latest/user/advanced/ via WebSearch+WebFetch | works (stored copies) | redirects/proxies text; trust_env not on the page: cite sessions.py | 2026-12-14
- sources.debian.org/src/... via WebFetch | fails: bot-check interstitial | read installed package source in a venv instead | 2026-12-14
- github.com/encode/httpx/blob/master/docs/advanced/extensions.md via WebFetch | works (paraphrase only; quote came back partial) | 2026-12-14
- Hugo 0.152.2 tarball from github.com releases | works | 2026-12-14
## Learned 2026-12-16
- raw.githubusercontent.com/MicrosoftDocs/{azure-compute-docs/main/articles/virtual-machines/**,entra-docs/main/docs/identity/managed-identities-azure-resources/*}.md | works | verbatim Microsoft text + ms.date | 2026-12-16
- azure-aks-docs raw path for imds-restriction | 404 | WebFetch learn.microsoft.com/azure/aks/imds-restriction after WebSearch | 2026-12-16
- docs.cloud.google.com metadata page via WebFetch | works with offset 100000; first 100k chars are navigation | 2026-12-16
- github.com/Azure/GuestProxyAgent clone | source read works; cargo build/test denied by auto-mode classifier | do not build; model documented rules and label it | 2026-12-16
- apt nginx-light, Go 1.24 httputil, iptables owner match inside ip netns; 169.254.169.254/32 on netns lo | works | reusable IMDS lab | 2026-12-16
- Ubersuggest keyword_overview (locId 2840) | works; keyword_suggestions returned empty for niche seeds | use match_keywords | 2026-12-16
- Cover crop: committing cover.jpg with the post is kept by fetch-covers (existing files skipped) | works | use to crop out branding | 2026-12-16
## Learned 2026-12-18 (everyday-reader topics; all via WebSearch then WebFetch)
- support.apple.com/<id> (102568 scams, 102560 compromised, 102606 codes, 104954 Wallet, 118212 purchases, 102461 Apple Cash, 120933 gift cards, 102174 threat notices) | works, often returns a paraphrase | ask narrow questions for short quotes | 2026-12-18
- support.apple.com/guide/iphone/* | works, but the steps sit past 100k characters | use offset 100000 | 2026-12-18
- support.apple.com/en-gb/106932 | works, but phone numbers are not labelled by country | link support.apple.com/contact | 2026-12-18
- discussions.apple.com threads | fail: redirect to support.apple.com | use press or official pages | 2026-12-18
- consumer.ftc.gov articles, alerts and PDFs; support.google.com/messages | works | | 2026-12-18
- ncsc.gov.uk/collection/phishing-scams, reportfraud.police.uk (successor to Action Fraud), stopscamsuk.org.uk/159 | works | 7726, 0300 123 2040, 101 Scotland, 159 | 2026-12-18
- aarp.org/money/scams-fraud, foxnews.com/tech (CyberGuy) | works | no date on AARP page; attribute Fox cases | 2026-12-18
- Ubersuggest keyword_overview / match_keywords / keyword_suggestions | works | monthly data ended Jun 2026 | 2026-12-18
## Learned 2026-12-21
- fedex.com (all country versions, FAQs, report-fraud) via WebFetch | fails: "you don't have permission to view this webpage" | quote FedEx statements from goodmorningamerica.com and pressdemocrat.com (Jan 2020); app store listings work | 2026-12-21
- WebFetch of URLs not returned by a search in the same run | asks for approval and times out, even for pages used in earlier runs | WebSearch first with allowed_domains, then fetch the result URL | 2026-12-21
- fcc.gov, uspis.gov, ncsc.gov.uk/guidance, royalmail.com/help/scam-protection, wellsfargo.com bank-imposter, 6abc.com, ky3.com, click2houston.com | works | | 2026-12-21
- aarp.org/money/scams-fraud/fake-usps-ups-smishing-texts | client_error; hawkcentral.com robots_disallowed; ups.com scam-text PDF has no text | | 2026-12-21
- malwaretips.com, onlinethreatalerts.com | works | wording of current scam texts only; mark Qualified (MalwareTips links the Virginia cheque case to FedEx texts, but the police account says it began with fake bank texts) | 2026-12-21
## Learned 2026-12-23
- ic3.gov/PSA/<year>/PSA<id> (241203 AI fraud, 260615 couriers) | works (stored copies) | FBI quotes | 2026-12-23
- consumer.ftc.gov articles/scammers-use-fake-emergencies-steal-your-money, what-do-if-you-were-scammed (long: paraphrase only) | works | 2026-12-23
- fcc.gov/consumers/guides/deep-fake-audio-and-video-links-* | works; no review date on page | 2026-12-23
- starlingbank.com/safe-phrases, support.apple.com/en-us/111106, support.google.com/assistant/answer/9118387, reportfraud.police.uk/contact-us, ncsc.gov.uk/collection/phishing-scams/report-scam-call | works | Report Fraud page has no Scotland/7726 info: use NCSC page | 2026-12-23
- Unsplash: Getty "senior phone" results are Unsplash+; Vitaly Gariev everyday-home photos are free | works | 2026-12-23
- firewallsync.com live check via curl -s -m 20 after ~100 s | works | 2026-12-23
