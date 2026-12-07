# Editorial log — 2026-12-07 (Mon)

Cadence: 1 article per run (Mon/Wed/Fri). GROWTH.md Current plan: CVE-record cluster + SSRF depth follow-ups, depth over coverage.

## Topic selection
Shortlist:
1. [ssrf-depth] IMDSv2 hop limit (HttpPutResponseHopLimit) for containers + SDK fallback — PICKED. First SSRF depth follow-up; SSRF post is pos 3. No INDEX row covers IMDS.
2. [cluster] pip-audit vs Dependabot vs osv-scanner on one requirements.txt (from 12-04 log) — deferred: cluster already dense with OSV/GHSA posts this week (cannibalization risk).
3. [spec] OSV-Scanner JSON output fields (from 12-04 log) — deferred for the same reason.

## Information gain (top results for "imdsv2 hop limit containers": AWS IMDS options page, Tenable blog 2023-08-08, Datadog/Trend Micro rule pages, IBM support note)
1. Real-kernel lab: hop limits 1/2/3 x host / container / nested container, showing hop >= routed hops + 1 and that hop 2 fails for nested containers. None of the top results test it.
2. botocore 1.44.19 source + run: token read timeout (1 s, 1 attempt) is treated like 403 -> silent IMDSv1 fallback when HttpTokens=optional; so hop 1 + optional blocks nothing. SDK reference only lists 403/404/405 as fallback triggers. Tenable mentions "delay" but has no test.
3. Field mapping table from the EC2 API model (RunInstances, launch template default 1, ModifyInstanceMetadataOptions, account defaults with -1 no-preference, HttpTokensEnforced, AMI ImdsSupport, IAM condition key) + the AMI/account precedence trap.
4. Workload decision table incl. hostNetwork edge case and TCP-retransmit modelling gotcha.

## Original artifacts (run in this session)
- `netlab.sh` (ip netns: imds / root host / ctr / nested, veth, ip_forward=1) + `ttl_imds.py` (fake IMDS, IP_TTL = hop limit on PUT socket, connection closed after token) + `probe.sh` (curl PUT + tokenless GET per namespace). Output pasted in the post verbatim.
- `sdk_in_ctr.py`: botocore.session.get_session().get_credentials() inside ctr ns; 5-row matrix (1.06 s v1 fallback; 1.01 s none; 0.05/0.06 s v2; MetadataRetrievalError with V1_DISABLED).
- `run_matrix.py` against loopback stub: 403 -> instant v1 fallback (0.0 s) when optional; no creds when required.
- botocore EC2 service-2.json query for MetadataOptions members, enums and ranges.
- Gotcha found while building: resetting TTL after send let TCP retransmit deliver the token (first version showed 200 everywhere). Fixed by keeping TTL for the whole connection; disclosed in post.

## Fact-check table
claim | verbatim / value | source | date | scope
---|---|---|---|---
default PUT hop limit 1 | "By default, the response to PUT requests has a response hop limit (time to live) of 1 at the IP protocol level." | docs.aws.amazon.com/AWSEC2/latest/UserGuide/configuring-instance-metadata-service.md | fetched 2026-12-07 (stored 11-10) | EC2
XFF rejected | "PUT requests are rejected if they contain an X-Forwarded-For header." | same | | EC2
token instance-bound | "The token is not valid on other EC2 instances" | same | |
TTL header max | "up to a maximum of six hours (21,600 seconds)" | same | |
range 1-64 | "minimum of 1 and a maximum of 64" | configuring-instance-metadata-options.html | stored 12-06 |
AMI v2.0 -> hop 2 | "the instance metadata version is automatically set to IMDSv2 and the hop limit is set to 2" | same | |
account defaults not retroactive | "Account-level default values do not affect existing instances." | same | |
container extra hop + SDK fallback | "If the IMDSv2 call receives no response, some AWS SDKs retry the call and, if still unsuccessful, use IMDSv1." / "going to the container is considered an additional network hop" | instancedata-data-retrieval.md | stored 11-16 |
versioned path 403 | "Issuing PUT requests to any version-specific path ... results in the metadata service returning 403 Forbidden errors. This behavior is intended." | same | |
router/NAT drop | "...open router, layer 3 firewall, VPN, tunnel, or NAT device, the packet containing the response will be discarded..." | AWS Security Blog 2019-11-19 | |
vast majority SSRF | "this combination protects against the vast majority of SSRF vulnerabilities" | same | |
SDK fallback setting | ec2_metadata_v1_disabled default false; fallback on 403/404/405; Kotlin/Rust "Does not use IMDSv1 fallback" | sdkref feature-imds-credentials | stored 10-16 |
EKS hop 1 | "requiring the instance to use IMDSv2 only and updating the hop count to 1" + warning quote | eks best-practices IAM | 12-07 |
EKS hop 2 / eksctl | "EKS adds support IMDSv2 by enabling both v1 and v2 and changing the hop limit to 2 on nodes provisioned by eksctl or with the official CloudFormation templates." | same | |
AL2023 | "require IMDSv2-only and your default hop limit will be set to 2" | linux/al2023/ug/imdsv2.md | stored 09-29 |
metrics, condition keys, enforcement | MetadataNoToken / MetadataNoTokenRejected / ec2:MetadataHttpPutResponseHopLimit | instance-metadata-transition-to-version-2.md | stored 11-18 |
botocore timeout/attempts | metadata_service_timeout=1, metadata_service_num_attempts=1; ReadTimeoutError -> return None | botocore 1.44.19 configprovider.py, utils.py | run 12-07 |
API model | launch template "Default: 1"; account "-1 to indicate no preference"; AMI v2.0 + account no-preference -> required, account V1/V2 -> optional | botocore data/ec2/2016-11-15 | 12-07 |

Qualified: lab hop counts (model, not EC2); hostNetwork not blocked (inference). Removed: none. NOT VERIFIED claims: none kept (ECS awsvpc behaviour deliberately not covered).

## Build / QC
- Hugo 0.171.1 fails on this theme (.Site.Data removed) — use 0.152.2 extended (logged in SOURCES.md). Build clean, 985 pages; all /posts/ links in new post and SSRF post resolve.
- First cover (Bob Brewer zlMHJOdGCdE containers) showed Hapag-Lloyd/Florens/TAL logos -> replaced with pl6My-v7gnE (patch panel).
- Second cover (pl6My-v7gnE) had a NorthC data-centre logo top right; cropped cover.jpg to (0,330)-(1180,1067) and resized to 1600x999 to remove it (Unsplash License allows modification). imageAlt rewritten from the actual image.
- Links out: SSRF parent, workload identity, NetworkPolicy default-deny, hub (vulnerability-prioritization-workflow), cve-problemtypes-cweid. Link in: SSRF explainer hardening section.

## Next-session candidates
1. [ssrf-depth] GCP and Azure metadata protections in depth: Metadata-Flavor / Metadata:true headers, X-Forwarded-For rejection, GKE Workload Identity metadata server and Azure IMDS proxy behaviour | how-to | engineers hardening multi-cloud fetchers after reading the SSRF post | cloud.google.com compute metadata docs, GKE workload identity docs, learn.microsoft.com Azure IMDS docs, Azure SDK source | must not repeat ssrf-explained..., imdsv2-hop-limit-... | per-cloud header/proxy table + runnable lab showing which headers each SDK sends; links both SSRF posts.
2. [ssrf-depth] SSRF allowlist URL parsing pitfalls in Python: urllib.parse vs requests vs httpx on userinfo, backslashes, IPv6 zone IDs and decimal IPs | guide | the SSRF post's "URL filtering keeps failing" section is high-intent | CPython urllib docs + source, requests/urllib3/httpx source at tags, WHATWG URL spec, OWASP SSRF cheat sheet | must not repeat ssrf-explained... | run a differential parser test over ~30 crafted URLs and publish the disagreement table.
3. [cve-record] CVE ID reservation vs publication: RESERVED IDs, how long they stay reserved, and what scanners do with IDs that have no record yet | explainer | engineers see vendor advisories citing CVE IDs that 404 on cve.org | CVE program rules, cve-schema, cvelistV5 (count IDs referenced in advisories but absent), CVE Services API docs | must not repeat cve-record-states-published-rejected-and-disputed..., cvelistv5-delta-json... | measure the gap between ID mention and datePublished on real data.
