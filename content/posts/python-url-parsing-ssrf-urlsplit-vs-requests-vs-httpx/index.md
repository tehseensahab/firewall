+++
title = "Python URL Parsing SSRF: urlsplit vs requests vs httpx"
date = 2026-12-09T04:40:00Z
tags = ["ssrf", "python", "requests", "httpx", "urllib3", "url parsing", "appsec", "cloud security"]
categories = ["appsec"]
summary = "We ran 31 crafted URLs through urllib.parse.urlsplit and recorded the host that requests, httpx and urlopen actually tried to resolve. Backslashes split them: urlsplit sees example.com, requests connects to 169.254.169.254. Here is the full table and a parse-once fetch pattern that rejects every disagreement."
description = "Python URL parsing SSRF: urlsplit and requests read http://169.254.169.254\\@example.com as different hosts. 31-URL differential test, fixes and safe code."
author = "John Marshall"
imageAlt = "Two white road signs in Thai and English on one frame, the upper arrow pointing left to Haad Rin and the lower arrow pointing right to Ko Pha Ngan, in front of utility poles tangled with cables and palm trees"
imageCredit = "Photo by [Iggy Love](https://unsplash.com/photos/ezO56IzCU-k) on Unsplash"
takeaways = [
  "urllib.parse.urlsplit and the parser inside requests (urllib3.util.parse_url) disagree on backslashes. For http://169.254.169.254\\@example.com/ urlsplit returns the hostname example.com, while requests 2.34.2 connects to 169.254.169.254.",
  "A suffix allowlist built on urlsplit is bypassed outright by http://169.254.169.254\\.example.com/: urlsplit's hostname ends in .example.com, and requests connects to 169.254.169.254. Rejecting userinfo does not help, because there is no @ in the URL.",
  "httpx 0.29.0 agrees with urlsplit on backslashes but disagrees elsewhere: it normalises ideographic full stops (U+3002) to dots and connects to 169.254.169.254, rejects octal IPv4 that requests resolves, and accepts port 65616.",
  "Validating the resolved IP address, as our SSRF explainer's vet_url() does, rejected all 31 crafted URLs. String allowlists and prefix deny lists on the hostname are what fail.",
  "The durable fix is to reject anything that could be read two ways (backslash, whitespace, control characters, non-ASCII, userinfo, IP literals), require two parsers to agree on the host, then connect to the validated IP with redirects off."
]

[[faq]]
q = "Why does requests read a different host than urllib.parse?"
a = "requests parses URLs with urllib3.util.parse_url, whose authority pattern stops at a backslash as well as at /, ? and #. urllib.parse.urlsplit only stops at /, ? and #, so it keeps the backslash inside the authority. For http://169.254.169.254\\@example.com/ that makes urlsplit treat 169.254.169.254\\ as a username and example.com as the host, while urllib3 takes 169.254.169.254 as the host and the rest as path."

[[faq]]
q = "Is this a vulnerability in Python or in requests?"
a = "Neither project treats it as one. When the backslash behaviour was reported to CPython in 2020 (bpo-40338), the issue was closed as not a bug with the note that the stdlib is not considered vulnerable. The Python documentation states that urlsplit and urlparse do not perform validation. The bug is in application code that validates with one parser and fetches with another."

[[faq]]
q = "Does using httpx instead of requests fix URL parser SSRF?"
a = "No. In our test httpx agreed with urlsplit on the backslash cases, but disagreed with it on seven other inputs, including normalising 169。254。169。254 (ideographic full stops) to 169.254.169.254 before connecting. Switching clients moves the disagreements rather than removing them."

[[faq]]
q = "What is the safest way to validate a user-supplied URL in Python?"
a = "Where possible, do not accept a URL at all: accept an identifier and build the URL server-side. Where you must accept one, reject characters and forms that parsers read differently, check that two parsers agree on the host, resolve the host once, reject non-public addresses, and connect to the validated IP with redirects disabled. Back that with an egress proxy or firewall rule."
+++

**Short answer:** `urllib.parse.urlsplit()` and the parser inside `requests` disagree about backslashes. Given `http://169.254.169.254\@example.com/`, `urlsplit` reports the host as `example.com`, and `requests` connects to `169.254.169.254`. If your SSRF check validates with `urlsplit` and fetches with `requests`, the check and the connection are about different machines.

We ran 31 crafted URLs through `urlsplit`, `requests`, `httpx` and `urllib.request.urlopen` and recorded the host each HTTP client actually tried to resolve. The results, the reasons behind each disagreement and a parse-once fetch function that rejected all 31 are below.

This is a follow-up to our [SSRF explainer](/posts/ssrf-explained-how-server-side-request-forgery-works-and-how-to-prevent-it/), which lists parser disagreement as one of four reasons URL filters fail. That article says what the gap is. This one measures it for the Python libraries most services actually use.

## Versions tested and method

- CPython 3.13.18 for the full test. `urlsplit` results were also checked on 3.11.18 and 3.12.3 (Ubuntu build) and were identical for all 33 inputs.
- `requests` 2.34.2, `urllib3` 2.8.0, `httpx` 0.29.0, installed from PyPI into a clean virtual environment on 9 December 2026.
- Node.js 22.23.5's `URL` class as a reference implementation of the [WHATWG URL Standard](https://url.spec.whatwg.org/), the parser browsers follow.

For each URL we recorded `urlsplit(url).hostname`. To see where each client would really connect, we replaced `socket.getaddrinfo` with a function that records the host and port it is asked for and then raises, so no packet leaves the machine. All three clients resolve through `socket.getaddrinfo` before opening a connection, so the recorded value is the host each would have connected to. Proxy environment variables were cleared, because an `HTTPS_PROXY` makes clients resolve the proxy instead.

```python
import socket, requests, httpx

class Captured(Exception):
    pass

def fake_getaddrinfo(host, port, *args, **kwargs):
    raise Captured(f"{host}:{port}")   # record what the client asked for

socket.getaddrinfo = fake_getaddrinfo

def connect_target(fetch):
    try:
        fetch()
    except Exception as e:
        while e is not None:               # clients wrap the error; unwrap it
            if isinstance(e, Captured):
                return str(e)
            e = e.__cause__ or e.__context__
        return "REJECT"

url = "http://169.254.169.254\\@example.com/"
print(connect_target(lambda: requests.get(url, allow_redirects=False)))
print(connect_target(lambda: httpx.get(url)))
```

Output on our run:

```text
169.254.169.254:80
example.com:80
```

The corpus had 31 crafted URLs, all aimed at the AWS, GCP and Azure metadata address `169.254.169.254` or at link-local IPv6, plus two control URLs that should pass. The test script and corpus are illustrative of the method; the tables below are the actual results.

## Where the parsers disagree

Of the 31 crafted URLs, the host `urlsplit` returned differed from the host `requests` tried to reach in 8 cases, and from the host `httpx` tried to reach in 7. `requests` and `httpx` disagreed with each other in 8. The rest were read the same way by every Python parser, which is a separate problem we cover below.

| URL (shortened) | `urlsplit().hostname` | `requests.get` resolves | `httpx.get` resolves | WHATWG (Node 22) |
|---|---|---|---|---|
| `http://169.254.169.254\@example.com/` | `example.com` | `169.254.169.254` | `example.com` | `169.254.169.254` |
| `http://example.com\@169.254.169.254/` | `169.254.169.254` | `example.com` | `169.254.169.254` | `example.com` |
| `http://169.254.169.254\.example.com/` | `169.254.169.254\.example.com` | `169.254.169.254` | `169.254.169.254\.example.com` | `169.254.169.254` |
| `" http://169.254.169.254/"` (leading space) | `169.254.169.254` | `169.254.169.254` | rejected | `169.254.169.254` |
| `http://169.254.169<TAB>.254/` | `169.254.169.254` | rejected | rejected | `169.254.169.254` |
| `http://example.com<LF>.169.254.169.254/` | `example.com.169.254.169.254` | rejected | rejected | rejected |
| `http://0251.0376.0251.0376/` (octal) | `0251.0376.0251.0376` | `0251.0376.0251.0376` | rejected | `169.254.169.254` |
| `http://169。254。169。254/` (U+3002) | `169。254。169。254` | rejected | `169.254.169.254` | `169.254.169.254` |
| `http://１６９.254.169.254/` (fullwidth digits) | `１６９.254.169.254` | rejected | rejected | `169.254.169.254` |
| `http://[fe80::1%eth0]/` | `fe80::1%eth0` | `fe80::1%25eth0` | `fe80::1%eth0` | rejected |
| `http://example.com:65616/` | `.port` raises `ValueError` | rejected | `example.com`, port 65616 | rejected |

"Rejected" means the library raised before resolving anything (`InvalidURL`, `UnsupportedProtocol` or `ValueError`). The full output includes `urlopen` and `urllib3.util.parse_url`; we cite them where they matter.

Three things stand out.

**Backslashes split the Python ecosystem in two.** `requests` follows what browsers do; `urlsplit` and `httpx` do not. Neither choice is wrong in isolation. The danger is mixing them.

**httpx is not a safer drop-in.** It avoids the backslash split with `urlsplit`, but it is the only Python client in the test that connected to the metadata address from the ideographic-full-stop URL, and the only one that accepted an out-of-range port.

**The same string can be "rejected" and "connected".** For the tab case, `urlsplit` silently removes the tab and returns a clean `169.254.169.254`, while both clients refuse the URL. That is harmless here, but it shows that `urlsplit`'s output is not a canonical form of the input: it is what is left after cleaning.

## Why each disagreement happens

### Backslash: where the authority ends

[RFC 3986](https://www.rfc-editor.org/rfc/rfc3986) defines `authority = [ userinfo "@" ] host [ ":" port ]` and says the authority "is terminated by the next slash ("/"), question mark ("?"), or number sign ("#") character". A backslash is not allowed in `userinfo` at all, so `http://169.254.169.254\@example.com/` is not a valid URI under that grammar.

Parsers have to do something with it anyway:

- CPython's `urlsplit` looks only for `/`, `?` and `#` to end the network location (the `_splitnetloc` loop in `Lib/urllib/parse.py` iterates over `'/?#'`). The backslash stays inside the authority. Everything before the last `@` becomes userinfo, so the username is `169.254.169.254\` and the host is `example.com`.
- `urllib3`'s URI pattern (in `urllib3/util/url.py`, version 2.8.0) is `(?://([^\\/?#]*))?`: the authority stops at a backslash too. `requests` calls `urllib3.util.parse_url` in `PreparedRequest.prepare_url`, so the host is `169.254.169.254` and `\@example.com/` becomes path.
- The WHATWG URL Standard treats a backslash in a special-scheme URL (`http`, `https` and a few others) as a slash. Its authority state ends the authority when "url is special and c is U+005C (\)", and flags it as the `invalid-reverse-solidus` validation error: "The URL has a special scheme and it uses U+005C (\) instead of U+002F (/)."

So `urllib3` and browsers agree, and `urlsplit` and `httpx` (whose authority pattern is `[^/?#]*`) agree. CPython was asked to change this in 2020. In [bpo-40338](https://bugs.python.org/issue40338), "[Security] urllib and anti-slash (\) in the hostname", the report noted that "urlparse() currently accepts "\" in the netloc". It was closed as not a bug: "We consider that the stdlib is not vulnerable, so I close the issue."

The [OWASP SSRF Prevention Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Server_Side_Request_Forgery_Prevention_Cheat_Sheet.html) uses the same shape of string as its example of parser disagreement and concludes: "Reject a URL whose host is not read identically by every parser in play, rather than reconciling the readings."

### Whitespace and control characters: cleaning, not rejecting

The [`urllib.parse` documentation](https://docs.python.org/3/library/urllib.parse.html) says: "leading C0 control and space characters are stripped from the URL. `\n`, `\r` and tab `\t` characters are removed from the URL at any position." It records the tab and newline change in 3.10 and the leading-character change in 3.12.

Both changes started as security reports:

- [CVE-2022-0391](https://www.cve.org/CVERecord?id=CVE-2022-0391): `urlparse` "does not sanitize input and allows characters like '\r' and '\n' in the URL path", affecting versions before 3.10.0b1, 3.9.5, 3.8.11, 3.7.11 and 3.6.14.
- [CVE-2023-24329](https://www.cve.org/CVERecord?id=CVE-2023-24329): urllib.parse "before 3.11.4 allows attackers to bypass blocklisting methods by supplying a URL that starts with blank characters."

`requests` does its own cleaning: `prepare_url` calls `url.lstrip()` before parsing, which is why the leading-space case reached `169.254.169.254` through `requests` but was rejected by `httpx`. On a patched CPython, these cases no longer slip past a `urlsplit` check. They do show that your validator and your client may see different strings, so a check written against one is not automatically valid for the other.

### Bracketed hosts

`http://[169.254.169.254]/` raised `ValueError` in `urlsplit` on all three Python versions we tried. That is the fix for [CVE-2024-11168](https://www.cve.org/CVERecord?id=CVE-2024-11168): urlsplit and urlparse "improperly validated bracketed hosts (`[]`), allowing hosts that weren't IPv6 or IPvFuture", which "potentially enabled SSRF if a URL is processed by more than one URL parser." The CNA record lists affected ranges up to 3.9.21, 3.10.16 and 3.11.4, and 3.12.0a1 to 3.12.0b1. If you read those ranges in tooling, our guide to [CVE affected `lessThan` and `versionType`](/posts/cve-affected-versions-lessthan-defaultstatus-versiontype/) explains how to evaluate them, and [deduplicating PYSEC, GHSA and CVE IDs](/posts/pysec-vs-ghsa-vs-cve-dedupe-pip-audit-before-kev-epss/) covers how a Python scanner reports the same fix.

### Unicode dots and digits

`httpx` encodes hostnames with the `idna` package (`idna.encode(host.lower())` in `httpx/_urlparse.py`). In our run that turned `169。254。169。254` into `169.254.169.254`. The WHATWG parser does the same. `urlsplit` returns the string unchanged, and `requests` rejected it. Python's own `socket.getaddrinfo` also resolved the ideographic-dot form to `169.254.169.254` when we called it directly. A check that compares hostname strings misses this; a check that resolves first does not.

### Numeric IPv4 forms

`2852039166`, `0xa9.0xfe.0xa9.0xfe`, `0251.0376.0251.0376` and `169.254.43518` all reached `getaddrinfo` as strings in `requests`, and the C resolver turned each into `169.254.169.254`. `httpx` passed all but the octal form through. RFC 3986 section 7.4 describes these formats and recommends converting IP literals to numeric form before filtering, rather than checking the string's prefix or suffix. The WHATWG IPv4 parser also accepts hex (`0x`) and octal (leading `0`) parts.

## Which validators actually fail

A disagreement only matters if a validator approves one host and the client connects to another. We ran three validator styles over the same 31 URLs and compared each approval with where `requests` and `httpx` connected. Hostnames were resolved through the real resolver, except that `example.com` and `api.example.com` were mapped to a public test address so the controls could pass.

| Validator | Crafted URLs it approved that reached an internal address via `requests` | Same, via `httpx` |
|---|---|---|
| Suffix allowlist on `urlsplit().hostname` (`== "example.com"` or `.endswith(".example.com")`) | 2: `backslash-at`, `backslash-path` | 0 |
| Prefix deny list on `urlsplit().hostname` (`127.`, `10.`, `169.254.`, ...) | 6: decimal, hex, octal, IPv4-mapped (2 forms), `backslash-at` | 6: decimal, hex, IPv4-mapped (2 forms), raw zone ID, ideographic dots |
| `vet_url()` from our SSRF explainer (rejects userinfo, resolves, requires `is_global` on every address) | 0 | 0 |

The worst case is the second backslash form. `http://169.254.169.254\.example.com/` contains no `@`, so a "reject credentials" check does nothing. `urlsplit` returns `169.254.169.254\.example.com`, which passes `.endswith(".example.com")`, and `requests` connects to `169.254.169.254`. Any allowlist of partner domains that trusts `urlsplit` and fetches with `requests` is open to it.

The resolving validator survived every case, for two reasons. Its userinfo check catches the `@` forms, and the oddly shaped hosts that remain either fail to resolve or resolve to the address the client will use. That is good news for anyone who already copied it, but it is not a guarantee: it still resolves the name once and lets the client resolve it again, which leaves the DNS rebinding gap described in the parent article. The next section closes that too.

## A parse-once, connect-to-what-you-checked pattern

The approach below applies OWASP's rule literally: reject anything two parsers might read differently, then connect to the exact address you validated. It assumes Python 3.10 or later and urllib3 2.x, and it is a starting point to adapt, not a drop-in library.

```python
import ipaddress
import socket
from urllib.parse import urlsplit

import urllib3

ALLOWED_SCHEMES = {"https": 443, "http": 80}
FORBIDDEN = set("\\\t\r\n ")  # backslash, tab, CR, LF, space


def _is_public(raw: str) -> bool:
    ip = ipaddress.ip_address(raw.split("%", 1)[0])
    if ip.version == 6 and ip.ipv4_mapped:
        ip = ip.ipv4_mapped
    return ip.is_global


def parse_strict(url: str):
    """Return (scheme, host, port, target) or raise ValueError."""
    if not url.isascii() or FORBIDDEN & set(url):
        raise ValueError("forbidden character in URL")
    a = urlsplit(url)
    b = urllib3.util.parse_url(url)  # the parser requests and urllib3 connect with
    if a.scheme not in ALLOWED_SCHEMES:
        raise ValueError("scheme not allowed")
    if a.username is not None or a.password is not None or b.auth:
        raise ValueError("userinfo not allowed")
    host = (a.hostname or "").lower()
    if not host or host != (b.host or "").lower().strip("[]"):
        raise ValueError("parsers disagree on host")
    labels = host.split(".")
    if not all(l and len(l) < 64 and l.replace("-", "").isalnum() for l in labels) \
            or labels[-1].isdigit():
        raise ValueError("host must be a DNS name, not an IP literal or numeric form")
    try:
        socket.inet_aton(host)  # true for 2852039166, 0xa9.0xfe.0xa9.0xfe, 169.254.43518
    except OSError:
        pass
    else:
        raise ValueError("numeric IPv4 form not allowed")
    port = a.port or ALLOWED_SCHEMES[a.scheme]
    if port != ALLOWED_SCHEMES[a.scheme]:
        raise ValueError("port not allowed")
    target = (a.path or "/") + (f"?{a.query}" if a.query else "")
    return a.scheme, host, port, target


def safe_get(url: str, *, timeout: float = 5.0):
    scheme, host, port, target = parse_strict(url)
    addrs = sorted({i[4][0] for i in socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)})
    if not all(_is_public(a) for a in addrs):
        raise ValueError(f"{host} resolves to a non-public address")
    ip = addrs[0]
    # Connect to the validated IP; keep the name for Host, SNI and certificate checks.
    if scheme == "https":
        pool = urllib3.HTTPSConnectionPool(ip, port, server_hostname=host,
                                           assert_hostname=host, cert_reqs="CERT_REQUIRED",
                                           timeout=timeout, retries=False)
    else:
        pool = urllib3.HTTPConnectionPool(ip, port, timeout=timeout, retries=False)
    return pool.request("GET", target, headers={"Host": host}, redirect=False)
```

What each part is for:

- **Forbidden characters and ASCII only.** Backslash, whitespace and control characters cover every backslash, tab, newline and leading-space row in the table. Requiring ASCII removes the Unicode dot and digit cases. If you need internationalised domain names, accept them as punycode (`xn--...`) instead.
- **Two parsers must agree.** Comparing `urlsplit` with `urllib3.util.parse_url` is the check that catches cases we did not think to test. Add `httpx.URL` to the comparison if `httpx` is anywhere in your fetch path.
- **No IP literals.** A webhook or link-preview target almost never needs to be an IP address. Refusing them removes every alternate-notation trick, including the forms `socket.inet_aton` accepts.
- **Resolve once, connect to that IP.** This is what closes DNS rebinding: there is no second lookup for an attacker to answer differently. `server_hostname` and `assert_hostname` keep TLS SNI and certificate checks tied to the original name, the pattern OWASP describes as connecting "to the validated IP while preserving the original hostname". Our [DNS rebinding follow-up](/posts/dns-rebinding-ssrf-python-pin-ip-requests-httpx/) tests this over HTTPS against a rebinding resolver and shows why `trust_env=False` matters.
- **No redirects, no retries.** A redirect would be a new, unchecked URL. `retries=False` stops urllib3 from silently retrying elsewhere.

We ran `parse_strict` over the full corpus. It accepted the two control URLs, plus a third control with an `@` and a `%40` in the query string (`?email=a%40b.com&next=x@y`), and rejected all 31 crafted URLs:

```text
accepts: ['control-http', 'control-https-path', 'control-email-query']
5  userinfo not allowed
9  forbidden character in URL
12 host must be a DNS name, not an IP literal or numeric form
2  parsers disagree on host
1  numeric IPv4 form not allowed
1  An IPv4 address cannot be in brackets
1  Failed to parse: http://example.com:65616/
```

We also ran `safe_get` over plain HTTP against a local test server, with a test hostname pinned to `127.0.0.1` and the public-address check switched off for that one call. The server saw `Host: webhook.example.net`, a `/redir` path returned its `302` to `http://169.254.169.254/` without the client following it, and with the public-address check back on the same call raised `webhook.example.net resolves to a non-public address`. We did not run the HTTPS branch against a real certificate, so treat that part as illustrative.

## Common mistakes

- **Validating with one library and fetching with another.** This is the whole bug class. If you must use two, make the second one's parse part of the validation.
- **Passing the original URL string to the client after validating it.** Rebuild the request from the parts you checked. OWASP's cheat sheet warns that carrying the user's path or query through "hands the next component something it has to parse again".
- **Trusting `urlsplit` output as normalised.** It strips some characters and passes others through untouched. The documentation says plainly that `urlsplit()` "does not perform validation" and recommends that users "code defensively".
- **Checking `is_private` instead of `is_global`.** Covered in the [parent article](/posts/ssrf-explained-how-server-side-request-forgery-works-and-how-to-prevent-it/): `100.64.0.0/10` is neither private nor global.
- **Treating the client swap as a fix.** Moving from `requests` to `httpx` changed which inputs were dangerous in our test. It did not reduce them to zero.
- **Forgetting `urlopen`.** `urllib.request.urlopen` does not strip userinfo for HTTP; in our run it passed `example.com@169.254.169.254` to the resolver as a hostname. That fails rather than reaching the metadata service, but it is one more reading of the same string.

## Limits of this article

- The results are for the exact versions listed. Parsers change: CPython has tightened `urlsplit` several times through CVE fixes, and `httpx` and `urllib3` are actively developed. Re-run the comparison when you upgrade.
- We tested 31 inputs, not every possible URL. A clean result on our corpus does not prove two parsers always agree, which is why the pattern above checks agreement at runtime instead of relying on a list.
- `fe80::` zone-ID and trailing-dot results depend on the resolver and network configuration. Trailing-dot `169.254.169.254.` failed to resolve in our environment; on other systems it may behave differently.
- Application checks are one layer. On AWS, also require IMDSv2 and set the [IMDSv2 hop limit](/posts/imdsv2-hop-limit-containers-httpputresponsehoplimit-sdk-fallback/) deliberately, and route outbound fetches through an egress proxy or firewall that applies the same address rules.

## Sources and verification

| Important claim | Source | Status |
|---|---|---|
| urlsplit returns `example.com` and requests connects to `169.254.169.254` for `http://169.254.169.254\@example.com/`; the full disagreement table | Our test run, CPython 3.13.18, requests 2.34.2, urllib3 2.8.0, httpx 0.29.0, 9 Dec 2026 | Verified (run) |
| RFC 3986 authority grammar and terminators; section 7.4 numeric IPv4 forms | [RFC 3986](https://www.rfc-editor.org/rfc/rfc3986) | Verified |
| WHATWG treats `\` as `/` for special schemes; `invalid-reverse-solidus` error; hex and octal IPv4 parts | [WHATWG URL Standard](https://url.spec.whatwg.org/) | Verified |
| urlsplit does not validate; strips leading C0/space and removes tab/CR/LF; 3.10 and 3.12 changes | [Python urllib.parse documentation](https://docs.python.org/3/library/urllib.parse.html) | Verified |
| urllib3 authority pattern stops at backslash; requests uses parse_url and lstrip | urllib3 2.8.0 `util/url.py`, requests 2.34.2 `models.py` (installed source) | Verified |
| httpx encodes hosts with `idna.encode` | httpx 0.29.0 `_urlparse.py` (installed source) | Verified |
| Backslash netloc report closed as not a bug | [bpo-40338](https://bugs.python.org/issue40338) | Verified |
| CVE-2022-0391, CVE-2023-24329, CVE-2024-11168 descriptions and affected ranges | CVE records in [cvelistV5](https://github.com/CVEProject/cvelistV5) | Verified |
| Reject parser disagreement; connect to the validated IP while keeping the hostname for SNI | [OWASP SSRF Prevention Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Server_Side_Request_Forgery_Prevention_Cheat_Sheet.html) | Verified |
| Parser-differential SSRF as a technique across languages | Orange Tsai, [A New Era of SSRF](https://cheatsheetseries.owasp.org/assets/Server_Side_Request_Forgery_Prevention_Cheat_Sheet_Orange_Tsai_Talk.pdf), Black Hat USA 2017 | Context |
