# Editorial log — 2026-12-16 (Wed)

Run: 1 article (weekly Wed cadence from 2026-12-15). Current plan: CVE-record cluster + SSRF depth.

## Article
- Slug: azure-imds-ssrf-metadata-true-header-msp-aks | cloud-security | Craig Leslie (previous: John Marshall) | [ssrf-depth]
- Title: Azure IMDS SSRF: What Metadata:true Blocks and Misses (53 chars); description 158 chars
- Parent: ssrf-explained (linked both ways); imdsv2-hop-limit linked both ways.

## Keyword data (Ubersuggest, US, 14 calls)
keyword | volume | SD | trend | intent
- azure imds (PRIMARY) | 90 | 34 | rising/stable: Sep-Nov 2026 = 90/140/90 vs 12-month average about 80; Nov 2026 = Nov 2025 (90) | Navigational
- azure instance metadata service | 50 | 30 | no data after Sep 2026 | Navigational
- 169.254.169.254 | 390 | 31 | stable | none given
- metadata.google.internal 40/31 declining; gke metadata server 30/28 stable; gcp metadata server 20/13 declining; nodejs ssrf 10/18; cve modified date 0/12; cve json 10/22; aks workload identity 90/43
- keyword_suggestions returned nothing for the seeds tried.

## Shortlist
1. Cloud metadata protections, narrowed to Azure: CHOSEN (demand plus a runnable lab).
2. Node.js SSRF pinning: volume 10. Held.
3. CVE dateUpdated churn: volume 0 for the phrase checked. Held.

## Information gain vs top results (Microsoft IMDS docs, MSP announcement, CyberCX 2023, Tenable 2023)
1. Measured client matrix (5 clients x 5 attacker capabilities), incl. custom Metadata header surviving cross-host redirects.
2. Proxy matrix: Go Director vs Rewrite, nginx defaults; which add X-Forwarded-For.
3. azure-identity 1.27.1 honours HTTP_PROXY for IMDS; DefaultAzureCredential headerless probe (false-positive source).
4. MSP defaultAccess Allow + queryParameters leaves other resources open (modelled).
5. Microsoft pages conflict on MSP GA vs preview.

## Original artifact
Lab in netns: imds.py (emulator of the two documented rules), ext.py (307), fwdproxy.py, rp.go (Go 1.24.7), nginx 1.24.0, t_prim.py, t_sdk.py, fw.sh (iptables owner match), msp_model.py (own model, NOT Microsoft's agent).
Versions: requests 2.34.2, httpx 0.29.0, Python 3.13.18, curl 8.5.0, Node 22.23.5, azure-identity 1.27.1, msal 1.40.0.
NOT DONE: compiling/running Microsoft's GuestProxyAgent test suite was denied by the auto-mode classifier. Article says the agent was not run.

## Fact-check table
claim | verbatim / value | source | date
- header rules | "**Must** contain the header `Metadata: true`"; "Must **not** contain an `X-Forwarded-For` header" | raw azure-compute-docs instance-metadata-service.md | ms.date 2025-07-29
- unauthenticated | "The API is unauthenticated and open to all processes on the VM." | same
- proxies | "IMDS is **not** intended to be used behind a proxy"; "you still must override any default client proxy settings" | same
- firewall | "only allowing the specific process(es) to access" | same
- 400 | "Missing `Metadata: true` header or missing parameter `format=json` when querying a leaf node" | same
- SSRF purpose | "mitigation against server side request forgery (SSRF) attacks" | how-to-use-vm-token | copy 2026-12-12
- all code can get tokens | "All code/scripts running on a virtual machine can request and retrieve tokens for any managed identities available on it." | same
- MSP preview | "MSP is in preview, requires the `Microsoft.Compute/ProxyAgentPreview` preview feature" | MSP overview | 2026-08-10
- MSP GA | "General Availability (GA) of Metadata Security Protocol (MSP)" | techcommunity 4471204 | 2025-11-19 -> CONFLICT, qualified
- Enforce | "Unsigned requests are rejected with a `401` status code." | MSP configuration | 2026-08-10
- defaultAccess + query | "Does any rule match this path + every specified query parameter in the rule is present + matches in the request?" | MSP advanced-configuration | 2026-08-10
- prefix path match | `actual_path.starts_with(&self.path)` | GuestProxyAgent key.rs @ f396f8d | 2026-12-09
- AKS | "non host network pods are unable to access the IMDS endpoint"; "Windows node pools aren't currently supported"; unsupported add-ons "results in an error" | aks/imds-restriction | 2025-05-30
- App Service | "A header that can help mitigate server-side request forgery (SSRF) attacks. The platform rotates the value." | overview-managed-identity | copy 2026-12-14
- token cache | "for around 24 hours"; "it isn't possible to force a managed identity's token to be refreshed before its expiry" | managed-identities-faq
- GCP | Metadata-Flavor: Google required; X-Forwarded-For rejected (paraphrase returned) | querying-metadata | copy 2026-12-14
- /metadata/v1/instanceinfo without header | CyberCX 2023-05-15 | QUALIFIED, not retested
Claims: 15 verified, 2 qualified, 0 removed.

## Next-session candidates
1. [ssrf-depth] "169.254.169.254: What Answers, and What Each Cloud Requires" | reference | primary: 169.254.169.254 (390/mo, SD 31, stable) | engineers see the address in logs, WAF alerts and firewall rules | EC2, Azure, GCP metadata docs; RFC 3927; botocore/google-auth source | must not repeat azure-imds-ssrf, imdsv2-hop-limit, ssrf-explained | gain: log-triage table (User-Agent and path per SDK captured in a lab), ECS 169.254.170.2 and WireServer neighbours, expected vs suspicious calls. Check cannibalization with ssrf-explained first.
2. [ssrf-depth] "GKE Metadata Server: What Pods Can Still Read" | how-to | primary: gke metadata server (30/mo, SD 28, stable) | Workload Identity rollout | GKE Workload Identity docs, GCE metadata docs, google-auth source | must not repeat azure-imds-ssrf | gain: google-auth header and proxy behaviour measured with the same lab; hostNetwork exceptions.
3. [cve-record] CVE record dateUpdated churn: which post-publication edits matter to scanners | explainer | "cve modified date" 0/mo, "cve json" 10/mo SD 22: find a better phrase first | cve-schema, cvelistV5 history, vulnrichment | must not repeat cvelistv5-delta-json, cve-adp-containers, cve-id-reserved | gain: one-month census of updates by container and field, with a re-ingest table.
