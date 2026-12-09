# Editorial log — 2026-12-09 (Wed)

Cadence: 1 article per run (Mon/Wed/Fri). GROWTH.md Current plan: CVE-record cluster + SSRF depth follow-ups; depth over coverage. DAILY.md already says 3 runs/week, 1 article per run.

## Topic selection
Shortlist (from 12-07 candidates):
1. [ssrf-depth] Python URL parser differential (urlsplit vs requests vs httpx) — PICKED. Fully reproducible in this sandbox; produces original data; extends SSRF post's "parser disagreement" bullet.
2. [ssrf-depth] GCP/Azure metadata header protections — deferred: no way to run a GCP/Azure lab here, so the original-work gate would rest on docs only.
3. [cve-record] CVE ID reservation vs publication — deferred: needs a reservation-date data source (cve.org API 403 from shell); kept as candidate.

## Information gain (top results for "python urlparse vs requests ssrf": Sonar "URL parsing differentials" blog (multi-language, 2022), Snyk "URL confusion" blog, OWASP SSRF cheat sheet, bpo pages)
1. A measured 31-URL matrix of the host each Python client actually resolves (getaddrinfo capture), on named current versions (CPython 3.13.18, requests 2.34.2, urllib3 2.8.0, httpx 0.29.0) plus WHATWG reference. None of the top results tests requests vs httpx vs urlsplit side by side.
2. Finding not in the top results: http://169.254.169.254\.example.com/ (no @) bypasses a urlsplit suffix allowlist when fetching with requests; a userinfo check does not stop it. And httpx is not a safe swap (U+3002 dots normalised to 169.254.169.254; octal rejected; port 65616 accepted).
3. Validator-style outcome table (suffix allowlist / prefix deny list / resolving vet_url) with counts, and a parse-once + IP-pinned urllib3 fetch that rejected all 31 crafted URLs while passing 3 controls; HTTP pinning run against a local server.
4. Version-scoped CPython CVE history (CVE-2022-0391, CVE-2023-24329, CVE-2024-11168) tied to the specific rows they affect.

## Original work (run in this session)
- difftest.py: venv on CPython 3.13.18; socket.getaddrinfo patched to record host:port and raise (no traffic); proxy env cleared with env -i (HTTPS_PROXY otherwise makes clients resolve 127.0.0.1 proxy — caught and rerun). Output excerpt: backslash-at -> urlsplit example.com:None | requests 169.254.169.254:80 | httpx example.com:80.
- Counts (31 crafted): urlsplit vs requests 8, urlsplit vs httpx 7, requests vs httpx 8.
- e2e.py: suffix allowlist bypass via requests 2 (backslash-at, backslash-path), via httpx 0; prefix deny-list bypass 6/6; vet_url 0/0.
- urlsplit identical across 3.11.18, 3.12.3 (Ubuntu), 3.13.18 for all 33 inputs.
- Node 22.23.5 new URL() as WHATWG reference.
- safe_fetch.py parse_strict: accepts 3 controls, rejects 31 (5 userinfo, 9 forbidden char, 12 non-DNS host, 2 disagreement, 1 numeric IPv4, 1 bracket, 1 port parse). Initial version let hex-ip through (labels alnum) — fixed with socket.inet_aton check; rerun. safe_get over HTTP to local server: Host header preserved, 302 not followed, non-public check raises. HTTPS branch NOT run (labelled illustrative).

## Fact-check
claim | verbatim / value | source | date | scope
- RFC 3986 authority | "authority = [ userinfo "@" ] host [ ":" port ]"; authority "is terminated by the next slash ("/"), question mark ("?"), or number sign ("#") character" | rfc-editor.org/rfc/rfc3986 | 2005 | Verified
- RFC 3986 7.4 numeric forms | "a single number (without dots) is interpreted as a 32-bit quantity"; recommends converting to numeric before filtering | same | Verified (paraphrased in post)
- WHATWG backslash | "The URL has a special scheme and it uses U+005C (\) instead of U+002F (/)."; authority state ends on "url is special and c is U+005C (\)" | url.spec.whatwg.org | fetched 2026-12-09 | Verified
- Python docs | "The urlsplit() and urlparse() APIs do not perform validation of inputs."; "leading C0 control and space characters are stripped from the URL. \n, \r and tab \t characters are removed from the URL at any position."; Changed 3.10 / 3.12 | docs.python.org/3/library/urllib.parse.html | Verified
- urllib3 2.8.0 _URI_RE authority "(?://([^\\/?#]*))?" | installed source | Verified
- requests 2.34.2 prepare_url: url.lstrip(); parse_url(url) | installed source models.py L498/L509 | Verified
- httpx 0.29.0 idna.encode(host.lower()) | _urlparse.py L390; authority "[^/?#]*" | Verified
- bpo-40338 | "urlparse() currently accepts "\" in the netloc"; "We consider that the stdlib is not vulnerable, so I close the issue." | bugs.python.org/issue40338 | 2020 | Verified
- CVE-2022-0391 | "does not sanitize input and allows characters like '\r' and '\n' in the URL path"; before 3.10.0b1, 3.9.5, 3.8.11, 3.7.11, 3.6.14 | cvelistV5 raw | Verified
- CVE-2023-24329 | "before 3.11.4 allows attackers to bypass blocklisting methods by supplying a URL that starts with blank characters." | cvelistV5 raw | Verified
- CVE-2024-11168 | "improperly validated bracketed hosts ([]), allowing hosts that weren't IPv6 or IPvFuture"; ranges <3.9.21, 3.10.0-<3.10.16, 3.11.0-<3.11.4, 3.12.0a1-<3.12.0b1 | cvelistV5 raw | Verified
- OWASP | "Reject a URL whose host is not read identically by every parser in play, rather than reconciling the readings."; "connects to the validated IP while preserving the original hostname"; "hands the next component something it has to parse again" | OWASP CheatSheetSeries master raw | Verified
- Orange Tsai talk | context only | OWASP-hosted PDF (search result) | Context
Removed/qualified: trailing-dot behaviour (resolver-dependent; failed to resolve in sandbox) -> stated as environment-dependent. "Every HTTP client resolves via getaddrinfo" narrowed to "all three clients".

## Internal links
Out: ssrf-explained (parent, x2), imdsv2-hop-limit (ssrf-depth), cve-affected-versions-lessthan (cluster), pysec-vs-ghsa-vs-cve (cluster).
In: ssrf-explained "Why URL filtering keeps failing" item 4 -> new post.

## Next-session candidates
1. [ssrf-depth] GCP and Azure metadata protections: Metadata-Flavor / Metadata:true, X-Forwarded-For rejection, GKE metadata server, Azure IMDS | how-to | multi-cloud fetcher hardening after the SSRF post | cloud.google.com compute metadata docs, GKE Workload Identity docs, learn.microsoft.com Azure IMDS, google-auth / azure-identity source | must not repeat ssrf-explained, imdsv2-hop-limit, python-url-parsing-ssrf | per-cloud header/proxy table + which headers each SDK sends (read from source at tags) + which SSRF primitives (URL-only vs header control) each blocks.
2. [ssrf-depth] DNS rebinding defence in Python: pinning the validated IP with urllib3/requests/httpx transports (and an egress proxy such as Smokescreen) | how-to | the new post's safe_get is HTTP-tested only; engineers need HTTPS + requests Session adapter patterns | urllib3 docs (server_hostname/assert_hostname), httpx transport docs, OWASP SSRF cheat sheet, stripe/smokescreen README | must not repeat python-url-parsing-ssrf, ssrf-explained | local TLS lab with a self-signed CA proving SNI + cert check against a pinned IP, plus a rebinding simulation (resolver returns public then 127.0.0.1).
3. [cve-record] CVE ID reservation vs publication: RESERVED IDs, gaps between advisory mention and datePublished | explainer | vendor advisories cite CVE IDs that 404 on cve.org | CVE program rules, cve-schema, cvelistV5 delta history, CVE Services API docs | must not repeat cve-record-states..., cvelistv5-delta-json... | measured gap between first reference in a vendor/GHSA advisory and datePublished on real data.
