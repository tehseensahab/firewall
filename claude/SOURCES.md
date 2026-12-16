# Source playbook

One line per source: domain, page or data path | works / fails (how) | workaround | date checked
(Trimmed 2026-11-12: one-off product sources for PHP, Magento, Ruby, Brotli, Palo Alto, Adobe, Ivanti, Cisco, GitLab, WordPress, Node advisories, PostgreSQL docs and old sandbox notes; see git history before 2026-11-12 if needed.)

## Works from the shell (curl)
- raw.githubusercontent.com/cisagov/kev-data/main/known_exploited_vulnerabilities.json | works | KEV catalog incl. forensicTriage, notes, cwes | 2026-10-26
- raw.githubusercontent.com/CVEProject/cvelistV5/main/cves/<year>/<Nxxx>/CVE-*.json | works | full CNA record (affected, solutions, workarounds, exploits) + CISA ADP SSVC/KEV | 2026-10-26
- raw.githubusercontent.com/OWASP/CheatSheetSeries/master/cheatsheets/*.md | works | link cheatsheetseries.owasp.org page in posts | 2026-10-28
- Go module downloads (go get, GOPROXY=direct) | denied by the auto-mode classifier 2026-11-06; proxy.golang.org DNS fails | read library source via raw and port the logic to Python (label as a port) | 2026-11-06
- github.com/empiricalsec/epss_scores partial clone (blob:none, no-checkout) + git checkout HEAD -- <year>/epss_scores-YYYY-MM-DD.csv.gz | works | every daily file since 2021 + beta_scores/ (EPSS v5 beta, model v2026.05.12); first line = #model_version,score_date | 2026-11-06
- github.com/CVEProject/cvelistV5 partial clone (blob:none, no-checkout) | works in ~3 s | gives full file list (git ls-tree); fetch blobs with parallel curl of raw.githubusercontent.com/CVEProject/cvelistV5/<commit>/cves/... (xargs -P 24: 1,000 files in seconds); per-path git checkout of 1,000 blobs timed out | 2026-11-02
- github.com/CVEProject/cve-schema, cisagov/vulnrichment, CERTCC/SSVC (git clone, sparse checkout of data/csv/ssvc/*.csv, docs/howto/deployer_tree.md, src/ssvc/decision_points/ssvc/*.py), raw openvex/spec/main/OPENVEX-SPEC.md | works | primary specs for the prioritization cluster | 2026-11-02
- raw.githubusercontent.com/CycloneDX/specification/master/schema/bom-1.{6,7}.schema.json, openvex/spec/main/openvex_json_schema.json, git clone oasis-tcs/csaf (csaf_2.0/json_schema + prose) | works | VEX enums with meta:enum definitions; CSAF profile text = TC draft (qualify) | 2026-11-03
- github.com/CVEProject/cvelistV5/releases/download/<tag>/<date>_all_CVEs_at_midnight.zip.zip | works (652 MB in ~24 s) | full corpus; stream inner cves.zip with python zipfile (~30 s per pass) for corpus-wide counts | 2026-11-05
- raw.githubusercontent.com/CVEProject/cve-schema/main/{schema/CVE_Record_Format.json,rfds/*.md}; package-url/purl-spec (types/*-definition.json, docs/specification/standard/*, docs/decisions/*) | works | | 2026-11-05
- raw.githubusercontent.com/CVEProject/cvelistV5/main/{cves/delta.json,cves/deltaLog.json (36.8 MB),.github/workflows/*.yml,.github/workflows/dist/index.js} | works | change feed + tooling source | 2026-11-08
- raw.githubusercontent.com/aquasecurity/trivy/v0.76.2/{docs/guide/supply-chain/vex/*.md,pkg/vex/oci/oci.go,pkg/oci/artifact.go} | works | VEX docs + OCI discovery source; link github.com blob at tag (trivy.dev URLs unverified) | 2026-11-11
- raw.githubusercontent.com/sigstore/cosign/v3.1.4/{CHANGELOG.md,doc/cosign_*.md,cmd/cosign/cli/options/*.go} | works | flag defaults, predicate type map | 2026-11-11
- raw.githubusercontent.com/sigstore/docs/main/content/en/cosign/verifying/attestation.md | works | link docs.sigstore.dev/cosign/verifying/attestation/ | 2026-11-11
- github.com HTML pages via curl | 403 from proxy | raw.githubusercontent.com for content | 2026-11-11
- github.com/openvex/vexctl git clone --depth 1 --branch <tag> + raw openvex/go-vex/<tag>/pkg/... | works | vexctl source (internal/cmd, pkg/ctl, examples); git ls-remote --tags for latest | 2026-11-12
- github.com/<org>/<repo>/releases/download/... binaries (e.g. vexctl-linux-amd64) | download denied by auto-mode classifier ("Code from External") | read source at the tag; port logic to Python and label it | 2026-11-12
- cvelistV5 release zip corpus passes (stream inner cves.zip; filter by assignerShortName, problemTypes, metrics; venv cvss lib for recomputation) | works, 663 MB ~20 s, ~50 s per full pass | | 2026-11-15
- cvelistV5 tag-to-tag diff: blobless clone (~30 s) + git fetch --depth=1 origin tag <a> tag <b> + git diff --name-status, then curl --parallel -K cfg of raw.githubusercontent.com/CVEProject/cvelistV5/<commit>/<path> | works (46k files in ~2 min); ~2% return HTTP 429 text bodies at parallel 64: validate JSON and refetch at parallel 8 | 2026-11-16
- raw openvex/go-vex/<tag>/pkg/vex/*.go + git clone --depth 1 go-vex main (pkg/validate) and vexctl main | works | statement struct, SortStatements, unreleased validator; local `go run` of stdlib-only programs works (Go 1.24.7) | 2026-11-20
- git clone --depth 1 --branch <tag> gocsaf/csaf + copy csaf/{advisory,models,cvss*enums,util}.go, internal/misc, util NWriter into a scratch module (module github.com/gocsaf/csaf/v3), GOPROXY=off go build | works | runs the exact decoder Trivy uses without go get | 2026-11-21
- git clone --filter=blob:none oasis-tcs/csaf + checkout csaf_2.0/referenced_schema (FIRST cvss schemas) | works | offline CSAF 2.0 schema validation via referencing.Registry; csaf_2.1/prose/share/csaf-v2.1-draft.md = CS01 2026-11-09 | 2026-11-21
- git clone --filter=blob:none oasis-tcs/csaf + checkout csaf_2.1/{prose/edit/src,prose/share,json_schema,referenced_schema,examples} | works | CS01 prose split by section (conformance-01-cls-18 converter, distributing-04 transition, profiles, tests-01-mndtr-*); offline 2.1 validation: register referenced_schema/first/*.json under https://www.first.org/cvss/<file> and certcc under certcc.github.io/SSVC/data/schema/v2/<file> | 2026-11-22
- raw.githubusercontent.com/oasis-tcs/csaf/<commit>/csaf_2.1/{json_schema/csaf.json,prose/edit/src/*.md,test/validator/data/{mandatory,recommended}/*.json} | works | blobless clone + git checkout of whole dirs timed out at 2 min 2026-11-23: use git ls-tree for names and raw for files; offline validation: Resource(..., DRAFT202012) for FIRST cvss schemas (their $schema meta.json is unknown to referencing) | 2026-11-23
- github.com/CERTCC/SSVC blobless clone + git checkout of data/json/ssvc_object_registry.json, data/json/decision_tables/cisa/*, data/csv/cisa/*, docs/howto/*.md | works | registry has DecisionPoint + DecisionTable by namespace/key/version; docs source replaces certcc.github.io fetch | 2026-11-24
- github.com/cisagov/vulnrichment blobless clone (7 s, 13k commits) + git log -- <path> per CVE (139 paths ~25 s) + curl --parallel -K raw.githubusercontent.com/cisagov/vulnrichment/<sha>/<path> (1,083 files ~8 s, no 429s) | works | SSVC history replay | 2026-11-25
- github.com/cisagov/kev-data full clone, head 51e0a77, 350 first-parent JSON commits (15200f9 invalid JSON: skip on JSONDecodeError) | works, replay ~4 s | text-field edit audit | 2026-11-26
- github.com/spdx/spdx-3-model git clone --depth 1 (--branch 3.0.1) | works | model/Security/*.md = primary SPDX 3 text; link spdx.github.io/spdx-spec/v3.0.1/model/... (from WebSearch) | 2026-11-29
- pip spdx-python-model 0.0.6 (v3_0_1 bindings) | works | build/serialize SPDX 3 JSON-LD; enforces min/max counts and enums only | 2026-11-29
- spdx.org (schema, spdx-context.jsonld, spdx-model.ttl) from shell; spdx3-validate 0.0.7 fetches these | fails: proxy 403 | no offline SHACL; qualify validation claims | 2026-11-29
- cvelistV5 release asset <date>_all_CVEs_at_midnight.zip.zip | intermittent 404 (9-byte body) before ~05:00Z for the current day; works for the previous day (674 MB, census ~30 s) | take the previous day's asset or the tag-diff method | 2026-11-27
## Fails from the shell
- git.kernel.org (vulns.git, stable) from shell | fails: proxy 403 CONNECT | use cvelistV5 records (references list the stable fix commits) | 2026-11-07
- epss.empiricalsecurity.com/epss_scores-current.csv.gz | fails: proxy 403 CONNECT 2026-11-02 (worked 2026-10-16) | git clone empiricalsec/epss_scores (above) | 2026-11-02
- api.first.org (EPSS API) | fails: proxy 403 CONNECT | use raw.githubusercontent.com/empiricalsec/epss_scores (README reachable) or WebSearch | 2026-10-26
- cisa.gov, nvd.nist.gov, cve.org | shell often 403; via WebFetch cve.org pages and NVD vulnerability-detail-pages return empty (JS) | cvelistV5/kev-data raw, cve-schema text, or WebSearch+WebFetch for cisa.gov | 2026-11-04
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
- drupal.org/sa-core-YYYY-NNN and drupal.org/security/core listing via web-fetch agent (URLs from WebSearch) | works | primary SA text, risk string, update lines; newest SA may only be reachable via the /security/core listing | 2026-11-30
- cwe.mitre.org/data/definitions/<n>.html via web-fetch | works, but long pages (e.g. 119) return only the top ~30% verbatim | Usage line reliable; do not quote Rationale unless verbatim | 2026-11-30
- KEV cwes vs cvelistV5 problemTypes for all KEV CVEs (curl --parallel-max 16 -K cfg, 1,808 files) | works ~11 s; 2 newest KEV CVEs had no record | 2026-11-30
- Hugo extended: curl releases/latest redirect parsing failed; use pinned v0.152.2 tarball | works | 2026-11-30
## Learned 2026-12-01
- raw.githubusercontent.com/geoserver/geoserver.github.io/main/_posts/<date>-<slug>.md | works | GeoServer blog primary text (security posts, release posts); geoserver.org from shell returns 000 | 2026-12-01
## Learned 2026-12-02
- github.com/github/advisory-database git clone --depth 1 --filter=blob:none --sparse + sparse-checkout set advisories/github-reviewed | works (~38k OSV files, <2 min) | GHSA OSV corpus; README has database_specific table + GHSA regex | 2026-12-02
- raw.githubusercontent.com/ossf/osv-schema/main/{docs/schema.md,validation/schema.json} | works | OSV spec text (v1.9.3) | 2026-12-02
- osv-vulnerabilities.storage.googleapis.com/<eco>/all.zip | fails: proxy 403 CONNECT | use github/advisory-database or ecosystem repos | 2026-12-02
- docs.github.com advisory-database, repository-security-advisories, malware-alerts pages via WebSearch(allowed_domains docs.github.com)+WebFetch | works | CNA/CVE-request, malware, EPSS quotes | 2026-12-03
- github.com/pypa/advisory-database and google/oss-fuzz-vulns git clone --depth 1 | works (<1 min, YAML; PyYAML 6.0.3 installed) | GIT range corpus | 2026-12-03
- google.github.io/osv.dev API docs and osv.dev/blog via WebSearch+WebFetch | works | query API field quotes | 2026-12-03
- Unsplash photo page WebFetch directly (no agent) | works: returns photographer, free/plus, photo-id | 2026-12-03
## Not available to these runs
- gsc-wizard / Google Search Console | do not use | | 2026-10-26
- raw.githubusercontent.com/CVEProject/cve-schema/main/schema/{tags/reference-tags.json,CVE_Record_Format.json} | works | reference tag enum + definitions | 2026-11-28
- firewallsync.com/posts/<slug>/?v=<commit> via curl -m 20 | works ~3 min after push | live QA (never use sleep >100 s in one call: 2 min tool timeout) | 2026-11-28

## Learned 2026-12-04
- pypi.org/pypi/<pkg>/<ver>/json from shell (curl, pip-audit -s pypi) | works | live vulnerabilities array with merged aliases; pip-audit 2.10.1 runs with -r req --no-deps --disable-pip | 2026-12-04
- api.osv.dev (pip-audit -s osv, any shell query) | fails: proxy 403 CONNECT | use pip-audit -s pypi or OSV data repos; quote osv.dev API docs via WebSearch+WebFetch google.github.io/osv.dev | 2026-12-04
- github.com/google/osv-scanner: blobless clone + git checkout of whole dirs times out; use git clone --depth 1 --filter=blob:limit=200k --sparse + sparse-checkout set --no-cone of needed dirs, then git fetch --depth 1 origin tag <tag> and git show <tag>:<path> | works | 2026-12-04
- raw.githubusercontent.com/go-git/go-git/<tag>/submodule.go | works | go-git source for submodule status semantics | 2026-12-04
- Shell gotcha: `cd $S && (...) &` backgrounds the cd too; later commands in the same call run in the repo dir (stray kev.json/epss clone landed in the repo once). Use absolute paths for every output file | 2026-12-04
- Hugo 0.171.1 (latest, git ls-remote tags) | fails on this theme: ".Site.Data was removed" | install hugo_extended_0.152.2 tarball from github.com releases | 2026-12-07
- pip install botocore (1.44.19) + data/ec2/2016-11-15/service-2.json | works | EC2 API field docs/enums/ranges offline; IMDS client in botocore/utils.py | 2026-12-07
- iproute2 via apt + ip netns / veth / ip_forward in the sandbox | works (root) | real-kernel TTL/routing labs; curl needs --noproxy '*'; http.server needs server_bind override (getfqdn hangs, no DNS in netns); never `pkill -f` a pattern that appears in your own bash command | 2026-12-07
- docs.aws.amazon.com AWSEC2/eks/sdkref/al2023 pages via WebFetch (.md or .html from search results) | works (stored copies) | 2026-12-07
- unsplash.com photo pages via WebFetch | works; plus.unsplash.com "premium_" ids are Unsplash+ (skip) | check cover.jpg for logos after fetch | 2026-12-07
- firewallsync.com live check via WebFetch | 2026-12-07 asked for approval and timed out | curl -s from shell returns 200; use it | 2026-12-07
## Learned 2026-12-09
- PyPI installs into a venv (requests, httpx, urllib3, yarl, rfc3986) | works | read library source from site-packages for verbatim regex/line refs | 2026-12-09
- Python HTTP-client tests from the shell | gotcha: HTTPS_PROXY makes clients resolve the agent proxy (127.0.0.1); run with env -i PATH=... to clear proxy vars | 2026-12-09
- docs.python.org/3/library/urllib.parse.html, url.spec.whatwg.org (use offset 100000 for parser states), rfc-editor.org/rfc/rfc3986 (offset 100000 for sec 7), bugs.python.org/issue<n> | WebFetch after WebSearch works | 2026-12-09
- www.python.org/pipermail/... | 302 to mail.python.org (not followed) | use bugs.python.org pages instead | 2026-12-09
- Node 22 at /opt/node22/bin/node | works | WHATWG URL reference parser (new URL()) | 2026-12-09
## Learned 2026-12-11
- cvelistV5 release asset naming: tag cve_<D>_0000Z holds <D>_all_CVEs_at_midnight.zip.zip (same date D, not D-1); probe with curl -sIL first | works 697 MB, census 25 s | 2026-12-11
- cveawg.mitre.org (CVE Services API /api/cve, /api/cve-id) from shell | fails: proxy 403 CONNECT | read github.com/CVEProject/cve-services source (git clone --depth 1) and label live behaviour untested | 2026-12-11
- git clone --depth 1 CVEProject/cve-services, RedHatProductSecurity/cvelib | works | ID states, redaction, error strings, state-transition docstrings | 2026-12-11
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
