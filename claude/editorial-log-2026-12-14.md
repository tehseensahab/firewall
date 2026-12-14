# Editorial log — 2026-12-14 (Mon)

Run: 1 article (Mon/Wed/Fri cadence). Current plan: CVE-record cluster + SSRF depth; no generic head terms.

## Article
- Slug: dns-rebinding-ssrf-python-pin-ip-requests-httpx
- Title: DNS Rebinding SSRF in Python: Pin the IP in requests, httpx (59 chars)
- Category: appsec | Byline: John Marshall (previous post: Craig Leslie)
- Primary keyword: dns rebinding ssrf python. Secondary: requests pin ip / server_hostname assert_hostname, httpx sni_hostname, ssrf proxy trust_env, ssrf redirects requests.
- Tag: [ssrf-depth]. Parent: ssrf-explained (link to and from). Also links python-url-parsing-ssrf (to and from) and imdsv2-hop-limit.

## Topic selection
Shortlist from 2026-12-11 candidates:
1. [ssrf-depth] DNS rebinding pinning in Python — CHOSEN: strongest runnable artifact, extends both top-3 SSRF post and the Dec 9 post (whose safe_get was HTTP-only tested).
2. [ssrf-depth] GCP/Azure metadata header protections — deferred (good; mostly doc/source reading, weaker lab artifact).
3. [cve-record] CVE dateUpdated churn census — deferred to keep alternation (Wed).

## Information gain vs top results (WebSearch "DNS rebinding SSRF Python requests pin resolved IP")
Top results: joshua.hu Python rebinding post, techearl.com dns-rebinding-ssrf, Advocate README, pypi httpx-secure / ssrfguard.
- joshua.hu: pins via IP-in-URL + server_hostname adapter; no proxies/trust_env, no IPv6, no tests, helpers undefined.
- techearl: urllib3 example; proxies not mentioned; redirects not discussed; nothing run.
This article adds:
1. A real rebinding resolver (dnslib, TTL 0, alternating answers) in a netns, with server logs proving where each request landed (SNI, Host, address).
2. HTTP(S)_PROXY findings: proxy re-resolves (naive -> METADATA-SECRET); pinned HTTPS + HTTPS_PROXY fails TLS because init_poolmanager kwargs never reach proxy_manager_for (source-confirmed).
3. Redirect behaviour measured for requests (followed to 169.254.169.254) vs httpx 0.29 (302 returned).
4. A connect-time urllib3 guard tested against rebind, redirect, redirect-to-rebinding-name, AAAA ::1, explicit and env proxies.
5. Python 3.13 ipaddress gap: 64:ff9b::a9fe:a9fe is_global True; guard unwraps NAT64 + IPv4-mapped.
6. Comparison table of four approaches.

## Original artifact (run this session)
Scratchpad lab: servers.py (dnslib DNS 127.0.0.53, HTTP/HTTPS on 198.51.100.7 and 169.254.169.254 bound on netns loopback, logging forward proxy 127.0.0.1:3128), mkcerts.py (lab CA, cert for rebind.lab/stable.lab), tests.py (T1-T7), guard.py + test_guard.py.
Command: `ip netns exec lab env -i PATH=/usr/bin:/bin python tests.py` and `... LAB=1 python test_guard.py`.
Versions: Python 3.13.18, requests 2.34.2, urllib3 2.8.0, httpx 0.29.0, httpcore 1.0.9.
Key outputs (verbatim excerpts in post): T1 attempts 2-3 METADATA-SECRET from 169.254.169.254; T2/T5 200 PUBLIC with sni rebind.lab; T2b/T5b hostname mismatch errors; T3a2 proxy_resolved 169.254.169.254; T3b CONNECT 198.51.100.7:443 + CERTIFICATE_VERIFY_FAILED; T4a 200 ... METADATA-SECRET via redirect; T4b 302; T6a InvalidURL '::1:80'; guard: "blocked: rebind.lab resolves to ['169.254.169.254']", proxies -> InvalidURL.
Note: dummy netdev type unsupported in sandbox; extra addresses bound to netns lo instead.

## Fact-check table
claim | verbatim / value | source | date | scope
- second lookup bypass | "A second, unchecked DNS lookup between validation and connection can bypass these checks" | raw OWASP SSRF cheat sheet md | fetched 2026-12-14 | general
- preserve hostname | "connects to the validated IP while preserving the original hostname for the HTTP `Host` header, TLS Server Name Indication (SNI), and certificate verification" | same | 2026-12-14
- OWASP redirects | "don't forget to disable the support for redirection in the web client used" | same | 2026-12-14
- requests redirects | "By default Requests will perform location redirection for all verbs except HEAD." | requests.readthedocs.io quickstart (WebFetch) | stored copy 2026-12-13
- requests env proxies | http_proxy/https_proxy/no_proxy/all_proxy used when no proxies passed (paraphrase returned) | docs.python-requests.org advanced | 2026-12-13 copy
- trust_env default | `self.trust_env = True` sessions.py:492 | installed 2.34.2
- DEFAULT_REDIRECT_LIMIT: int = 30 | models.py:104 | 2.34.2
- proxy_manager_for builds manager with **proxy_kwargs only; init_poolmanager **pool_kwargs -> PoolManager | adapters.py:269-302 | 2.34.2
- httpx follow_redirects: bool = False (_client.py:197), DEFAULT_MAX_REDIRECTS = 20 (_config.py:248) | 0.29.0
- httpcore sni_hostname -> "server_hostname": sni_hostname or origin host | httpcore/_sync/connection.py:107,150 | 1.0.9
- httpx sni_hostname doc | "The server's hostname, which is used to confirm the hostname supplied by the SSL certificate." (as returned) | github encode/httpx docs/advanced/extensions.md | stored copy 2026-10-09
- urllib3 _new_conn -> create_connection((self._dns_host, self.port)...) | connection.py:233-244 | 2.8.0
- Advocate | "Advocate is no longer maintained..."; "Advocate gets around this by only using one socket.getaddrinfo call for both verification and connecting the socket." | raw README.rst | 2026-12-14
- Smokescreen | "It also resolves each domain name that is requested, and ensures that it is a publicly routable IP address and not an internal IP address." | raw README.md | 2026-12-14
- is_global values | 64:ff9b::a9fe:a9fe True; others False | local run Python 3.13.18 | 2026-12-14
- fd00:ec2::254 AWS IPv6 IMDS | already verified in imdsv2 post (2026-12-07) | internal
Removed/qualified: NAT64 translation of link-local embedded addresses -> qualified as network-specific. No claim made about Python resolver caching. httpcore network_backend guard -> stated as not built/tested.
Claims: 17 verified, 1 qualified, 0 removed.

## Internal links
To: ssrf-explained (parent), python-url-parsing-ssrf, imdsv2-hop-limit.
From: ssrf-explained (rebinding paragraph in "Case 2"), python-url-parsing-ssrf ("Resolve once, connect to that IP" bullet).

## Hero
Unsplash RtciG_1RdhU (photo-1773517459098-5211082374a4), Dave Meckler, free licence; old telephone switchboard, no logos (previewed). First pick lFLdnvIkgYI (railway switch) was already in covers.tsv.

## Next-session candidates
1. [cve-record] CVE record dateUpdated churn: which post-publication edits change a record (CNA vs ADP) and how scanners should re-ingest | explainer | engineers see "modified" records with no visible change | cve-schema, cvelistV5 deltaLog + git history, cisagov/vulnrichment history | must not repeat cvelistv5-delta-json, cve-adp-containers, cve-id-reserved | diff census of one month of updates classified by container/field (CNA affected vs ADP SSVC vs references only) with a re-ingest decision table.
2. [ssrf-depth] GCP and Azure metadata protections: Metadata-Flavor / Metadata:true, X-Forwarded-For rejection, GKE metadata server, Azure IMDS | how-to | multi-cloud fetcher hardening | cloud.google.com compute metadata docs, GKE Workload Identity docs, learn.microsoft.com Azure IMDS, google-auth / azure-identity source | must not repeat ssrf-explained, imdsv2-hop-limit, python-url-parsing-ssrf, dns-rebinding-ssrf-python | per-cloud header/proxy table + which headers each SDK sends (source at tags) + which SSRF primitives each blocks.
3. [ssrf-depth] Node.js SSRF: pin the IP with undici/axios custom lookup (dns.lookup hook), redirects and HTTP_PROXY | how-to | Node fetchers (link previews, webhooks) | nodejs.org dns/http docs, undici Agent connect docs, OWASP SSRF cheat sheet, ssrf-req-filter/request-filtering-agent READMEs | must not repeat dns-rebinding-ssrf-python | rerun the same netns rebinding lab against undici fetch, axios and got; record which re-resolve, which honour env proxies (NODE_USE_ENV_PROXY), and redirect defaults.
