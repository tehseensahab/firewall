+++
title = "DNS Rebinding SSRF in Python: Pin the IP in requests, httpx"
date = 2026-12-14T04:45:00Z
tags = ["ssrf", "dns rebinding", "python", "requests", "httpx", "urllib3", "appsec", "cloud security"]
categories = ["appsec"]
summary = "We ran a real DNS rebinding server with TTL 0 against Python HTTP clients. Check-then-fetch with requests reached the fake metadata service on every alternate attempt. Pinning the IP fixed that, until a proxy variable or a redirect was involved. Here are the results and a connect-time guard that held in every test."
description = "DNS rebinding SSRF in Python: requests re-resolves after your check. Lab results for requests 2.34 and httpx 0.29, plus a connect-time guard that blocks it."
author = "John Marshall"
imageAlt = "Black-and-white close-up of an old wooden telephone switchboard: two panels of numbered jack sockets, with worn fabric-covered patch cords rising from below and plugged into scattered jacks, one cord frayed"
imageCredit = "Photo by [Dave Meckler](https://unsplash.com/photos/RtciG_1RdhU) on Unsplash"
takeaways = [
  "Check-then-fetch does not survive DNS rebinding. With a lab DNS server alternating a public address and 169.254.169.254 at TTL 0, a validator that resolved the name and then called requests.get(url) reached the fake metadata service on every request where the second lookup returned the internal address.",
  "Pinning works when the client connects to the address you checked. Putting the validated IP in the URL and setting server_hostname and assert_hostname (requests/urllib3) or the sni_hostname extension (httpx) kept SNI and certificate checks on the real name and never reached the internal server.",
  "An HTTP(S)_PROXY variable undoes the check. With HTTP_PROXY set, the proxy did its own DNS lookup and fetched from 169.254.169.254. With HTTPS_PROXY set, a pinned requests call failed TLS because the adapter's server_hostname is not passed to requests' proxy pools. Set trust_env=False.",
  "requests follows redirects by default and does not re-run your validator. A 302 from an approved host to http://169.254.169.254/ was followed and returned the metadata body. httpx 0.29 does not follow redirects unless you ask.",
  "Validating inside urllib3's connection setup closes all of these at once: one getaddrinfo call, every answer checked, connect only to a checked address. It blocked the rebind, the redirect, the IPv6 loopback answer and the proxy path in our lab."
]

[[faq]]
q = "What is DNS rebinding in an SSRF context?"
a = "It is a time-of-check to time-of-use gap. Your code resolves a hostname, sees a public address and approves the URL. The HTTP client then resolves the same name again. An attacker who controls the DNS zone answers the second lookup with an internal address, such as 169.254.169.254, and the request goes there. Short or zero TTLs make the second answer differ from the first."

[[faq]]
q = "Does setting verify=True or using HTTPS stop DNS rebinding?"
a = "Not by itself. TLS proves the server holds a certificate for the name, so it stops a rebind to an HTTPS service that cannot present one. It does nothing for plain HTTP targets, and cloud metadata services are plain HTTP. In our lab the rebinding request that reached the fake metadata service was an http:// URL."

[[faq]]
q = "How do I pin the IP address in Python requests and keep certificate checks?"
a = "Resolve and validate the name, put the validated IP in the URL, send the original name in the Host header, and mount an HTTPAdapter whose init_poolmanager sets server_hostname and assert_hostname to the original name. In our test with requests 2.34.2 and urllib3 2.8.0, the server saw SNI and Host set to the real name and a wrong name failed certificate verification. Disable redirects and set trust_env=False, or proxies bypass it."

[[faq]]
q = "Is there a library that does this for me?"
a = "Advocate implemented connect-time validation for requests, but its README now says it is no longer maintained. Newer packages exist; review how each one connects before trusting it, and test it against a rebinding resolver like the one in this article. An egress proxy that checks the resolved address, such as Stripe's Smokescreen, moves the check out of the application entirely."
+++

**Short answer:** if your SSRF defence resolves a hostname, checks the address and then hands the URL to `requests` or `httpx`, the client resolves the name again and an attacker's DNS server can answer differently the second time. The fix is to connect to the exact address you checked. In Python that means either pinning the IP per request (with `server_hostname`/`assert_hostname` in urllib3 or `sni_hostname` in httpx) or validating inside urllib3's connection setup so every socket, including redirects and retries, goes through one check.

We built a rebinding DNS server and tested both approaches against `requests` 2.34.2, `urllib3` 2.8.0 and `httpx` 0.29.0 on Python 3.13. Pinning worked. It also broke, quietly, as soon as a proxy environment variable or a redirect was involved. The results and a guard that held in every case are below.

This is a follow-up to our [SSRF explainer](/posts/ssrf-explained-how-server-side-request-forgery-works-and-how-to-prevent-it/), which names DNS that changes between check and use as one of the reasons URL filters fail, and to our [Python URL parsing SSRF test](/posts/python-url-parsing-ssrf-urlsplit-vs-requests-vs-httpx/), whose `safe_get()` pins the IP but was only exercised over plain HTTP.

## The gap in one paragraph

A typical check looks like this: parse the URL, call `socket.getaddrinfo()` on the host, reject private, loopback and link-local answers, then call `requests.get(url)`. That last call starts from the URL string, so urllib3 calls `getaddrinfo()` again when it opens the socket (`urllib3/connection.py`, `_new_conn()` → `create_connection((self._dns_host, self.port), ...)` in 2.8.0). Nothing ties the second answer to the first. OWASP's SSRF cheat sheet states the consequence directly: "A second, unchecked DNS lookup between validation and connection can bypass these checks."

## The lab

Everything ran inside a Linux network namespace so the system resolver could be pointed at a test DNS server without touching the host:

- **DNS** on `127.0.0.53:53` (dnslib), wired in through `/etc/netns/lab/resolv.conf`. For `rebind.lab` it answers A queries alternately with `198.51.100.7` and `169.254.169.254`, TTL 0. `stable.lab` always answers `198.51.100.7`. `v6.lab` has only an AAAA record, `::1`.
- **Two web servers**, HTTP on port 80 and HTTPS on port 443, bound to `198.51.100.7` (plays the public site) and `169.254.169.254` (plays the metadata service and returns `METADATA-SECRET`). Each logs the local address, the TLS SNI name and the `Host` header. The certificate covers `rebind.lab` and `stable.lab` and is signed by a throwaway lab CA.
- **A forward proxy** on `127.0.0.1:3128` that, like most real proxies, resolves the target name itself and logs what it did.
- **Clients** run with `env -i` so no stray proxy variables leak in, except where a test sets them deliberately.

One simplification: `198.51.100.7` is in TEST-NET-2, which Python's `ipaddress` correctly treats as non-global. The lab validator therefore uses a deny list (`169.254.0.0/16`, `127.0.0.0/8`, `::1`) instead of `is_global`. The production policy is shown later.

The setup, for anyone reproducing it (run as root; the namespace has only a loopback interface):

```bash
ip netns add lab
ip netns exec lab ip link set lo up
ip netns exec lab ip addr add 198.51.100.7/32 dev lo
ip netns exec lab ip addr add 169.254.169.254/32 dev lo
mkdir -p /etc/netns/lab && echo "nameserver 127.0.0.53" > /etc/netns/lab/resolv.conf
ip netns exec lab python servers.py lab.log &          # DNS, web servers, proxy
ip netns exec lab env -i PATH=/usr/bin:/bin python tests.py
```

## Result 1: check-then-fetch loses to rebinding

The naive validator:

```python
def naive(url):
    host = urlsplit(url).hostname
    ips = {ai[4][0] for ai in socket.getaddrinfo(host, None, type=socket.SOCK_STREAM)}
    if not all(allowed(i) for i in ips):
        raise ValueError(f"blocked {ips}")
    return requests.get(url, timeout=3).text.strip()
```

Three calls to `naive("http://rebind.lab/latest/meta-data/")`, with the server log under each:

```text
### T1 naive check-then-fetch, attempt 1
result: ValueError: blocked {'169.254.169.254'}
### T1 naive check-then-fetch, attempt 2
result: METADATA-SECRET
  server-log: {"server": "169.254.169.254", "tls": false, "host": "rebind.lab", "path": "/latest/meta-data/"}
### T1 naive check-then-fetch, attempt 3
result: METADATA-SECRET
  server-log: {"server": "169.254.169.254", "tls": false, "host": "rebind.lab", "path": "/latest/meta-data/"}
```

Attempt 1 happened to validate against the internal answer and was blocked. Attempts 2 and 3 validated against `198.51.100.7`, then `requests` looked the name up again, got `169.254.169.254`, and returned the secret. A real attacker does not need alternation this neat: retrying until the timing lands is enough, and TTL 0 makes resolvers ask again.

Note that this was plain HTTP, which is how instance metadata services are served. HTTPS would not have saved it, because there is no certificate check on an `http://` URL.

## Result 2: pinning the IP works, with TLS intact

The fix OWASP describes is to connect to the validated IP "while preserving the original hostname for the HTTP `Host` header, TLS Server Name Indication (SNI), and certificate verification". In `requests` that takes a small adapter, because the pool needs to know the real name:

```python
class PinnedTLSAdapter(HTTPAdapter):
    def __init__(self, hostname, **kw):
        self.hostname = hostname
        super().__init__(**kw)

    def init_poolmanager(self, *a, **kw):
        kw["server_hostname"] = self.hostname   # SNI
        kw["assert_hostname"] = self.hostname   # certificate name check
        super().init_poolmanager(*a, **kw)

def pinned_requests(url, session=None):
    p = urlsplit(url)
    port = p.port or (443 if p.scheme == "https" else 80)
    infos = socket.getaddrinfo(p.hostname, port, type=socket.SOCK_STREAM)
    if not all(allowed(i[4][0]) for i in infos):
        raise ValueError("blocked")
    ip = infos[0][4][0]
    netloc = f"[{ip}]" if ":" in ip else ip       # IPv6 needs brackets
    if p.port:
        netloc += f":{p.port}"
    s = session or requests.Session()
    if p.scheme == "https":
        s.mount(f"https://{netloc}", PinnedTLSAdapter(p.hostname))
    return s.get(p._replace(netloc=netloc).geturl(), headers={"Host": p.hostname},
                 allow_redirects=False, timeout=3, verify=CA)
```

Against `https://rebind.lab/latest/meta-data/`, the internal answer was blocked at validation, and the public answer was used for the connection with the real name everywhere it matters:

```text
### T2 pinned IP + server_hostname/assert_hostname over HTTPS, attempt 1
result: 200 PUBLIC
  server-log: {"server": "198.51.100.7", "tls": true, "sni": "rebind.lab", "host": "rebind.lab"}
### T2 ... attempt 2
result: ValueError: blocked 169.254.169.254
### T2b pinned, cert name mismatch (assert_hostname=wrong)
result: SSLError: ... CertificateError("hostname 'wrong.lab' doesn't match ...
```

The `httpx` equivalent needs no adapter. httpx documents a `sni_hostname` request extension for exactly this case: "The server's hostname, which is used to confirm the hostname supplied by the SSL certificate." In httpcore 1.0.9 the value is passed straight through as `server_hostname` to the TLS handshake (`httpcore/_sync/connection.py`).

```python
with httpx.Client(verify=CA, trust_env=False) as c:
    r = c.get(f"https://{ip}/latest/meta-data/",
              headers={"Host": host},
              extensions={"sni_hostname": host})
```

```text
### T5 httpx pinned IP + sni_hostname, attempt 1
result: 200 PUBLIC
  server-log: {"server": "198.51.100.7", "tls": true, "sni": "rebind.lab", "host": "rebind.lab"}
### T5 ... attempt 2
result: ValueError: blocked
### T5b httpx pinned, sni_hostname=wrong.lab (cert check)
result: ConnectError: [SSL: CERTIFICATE_VERIFY_FAILED] ... Hostname mismatch, certificate is not valid for 'wrong.lab'.
```

So far so good. The problems start with the parts of the client you did not touch.

## Where pinning breaks

### Proxy environment variables

`requests.Session` has `trust_env = True` by default (`requests/sessions.py`), and the requests documentation says that when no `proxies` argument is given it uses the `http_proxy`, `https_proxy`, `no_proxy` and `all_proxy` environment variables. Containers and CI runners often have these set. We set them and re-ran:

| Test | What happened |
|---|---|
| Naive check-then-fetch, `HTTP_PROXY` set | Proxy received `GET http://rebind.lab/latest/meta-data/`, resolved the name itself to `169.254.169.254`, and returned `METADATA-SECRET` |
| Pinned `https://` (IP in URL), `HTTPS_PROXY` set | Proxy received `CONNECT 198.51.100.7:443`; TLS then **failed** with `CERTIFICATE_VERIFY_FAILED` |
| Pinned `http://` (IP in URL), `HTTP_PROXY` set | Proxy fetched `http://198.51.100.7/p`; worked, because the IP travelled in the URL |
| Pinned `https://`, `HTTPS_PROXY` set, `trust_env=False` | Direct connection, SNI `stable.lab`, `200` |

The first row is the important one: through a proxy, your validator and the proxy are two different resolvers. Your check is irrelevant.

The second row is a quieter bug. It fails closed, but it means the pinned code breaks the day someone adds a corporate proxy. The cause is in `requests/adapters.py`: the keyword arguments given to `init_poolmanager()` build `self.poolmanager` only. Proxied requests go through `proxy_manager_for(proxy)`, which builds a separate manager that never receives `server_hostname` or `assert_hostname`, so certificate verification runs against the IP address.

**Fix:** set `session.trust_env = False` (or `httpx.Client(trust_env=False)`) for any client that fetches user-supplied URLs. If outbound traffic must go through a proxy, the proxy has to enforce the destination policy, because it is the component that resolves the name.

### Redirects

The requests quickstart is explicit: "By default Requests will perform location redirection for all verbs except HEAD." The default limit is 30 (`DEFAULT_REDIRECT_LIMIT` in `requests/models.py`). Your validator runs once, on the first URL.

```text
### T4a requests.get default redirects, URL validated once
result: 200 http://169.254.169.254/latest/meta-data/ METADATA-SECRET
  server-log: {"server": "198.51.100.7", "host": "stable.lab", "path": "/redirect-meta"}
  server-log: {"server": "169.254.169.254", "host": "169.254.169.254", "path": "/latest/meta-data/"}
### T4b httpx.get default redirects
result: 302 next=http://169.254.169.254/latest/meta-data/
```

httpx 0.29.0 defaults to `follow_redirects=False` (`httpx/_client.py`), so it returned the `302` and stopped. Both pinned helpers above pass `allow_redirects=False` or rely on that default. If you need redirects, each hop is a new URL and must go through the full validate-and-pin path again, which is where hand-rolled loops tend to slip.

### IPv6 answers and literals

Two small traps showed up. First, an IPv6 address must be bracketed when you put it back into a URL; `requests.get("http://::1:80/")` raised `InvalidURL: Failed to parse: '::1:80' is not a valid host or port`. Second, validate every address `getaddrinfo()` returns, A and AAAA, not just the first. `v6.lab` had only an AAAA record pointing at `::1`; a validator that only looked at IPv4 answers would have had nothing to reject.

### Multiple answers

`getaddrinfo()` can return several addresses. If you check them all but connect to one, connect to one you checked. If any answer is internal, reject the whole name: a mixed answer set is a strong signal that someone is playing games, and a client with fallback logic may try the next address on a connection error.

## The connect-time guard: validate where the socket opens

Pinning patches each request. The alternative is to move the check to the only place every connection passes through. In urllib3 2.x that is `HTTPConnection._new_conn()`. Override it, resolve once, check every answer, and connect only to an address you checked. Redirects, retries and new pooled connections all go through it automatically, and because the URL keeps its hostname, SNI and certificate verification need no special handling.

This is the approach Advocate took for `requests` ("Advocate gets around this by only using one `socket.getaddrinfo` call for both verification and connecting the socket"); its README now says it "is no longer maintained". The version below is ours, written against urllib3 2.8.0 and requests 2.34.2. It relies on urllib3 internals (`_new_conn`, `_dns_host`, `pool_classes_by_scheme`), so pin those versions and re-run the tests when you upgrade.

```python
import ipaddress
import socket

import requests
from requests.adapters import HTTPAdapter
from urllib3.connection import HTTPConnection, HTTPSConnection
from urllib3.connectionpool import HTTPConnectionPool, HTTPSConnectionPool
from urllib3.exceptions import NewConnectionError

_NAT64 = ipaddress.ip_network("64:ff9b::/96")


def is_allowed(raw: str) -> bool:
    ip = ipaddress.ip_address(raw.split("%", 1)[0])
    if ip.version == 6 and ip.ipv4_mapped:
        ip = ip.ipv4_mapped
    if ip.version == 6 and ip in _NAT64:           # well-known NAT64 prefix embeds IPv4
        ip = ipaddress.ip_address(int(ip) & 0xFFFFFFFF)
    return ip.is_global and not ip.is_multicast


class _GuardMixin:
    def _new_conn(self) -> socket.socket:
        host = self._dns_host.rstrip(".")
        try:
            infos = socket.getaddrinfo(host, self.port, 0, socket.SOCK_STREAM)
        except socket.gaierror as e:
            raise NewConnectionError(self, f"cannot resolve {host}: {e}") from e
        bad = [i[4][0] for i in infos if not is_allowed(i[4][0])]
        if bad:                                     # fail closed if ANY answer is internal
            raise NewConnectionError(self, f"blocked: {host} resolves to {bad}")
        last = None
        for family, socktype, proto, _, addr in infos:
            sock = socket.socket(family, socktype, proto)
            for opt in self.socket_options or ():
                sock.setsockopt(*opt)
            if isinstance(self.timeout, (int, float)):
                sock.settimeout(self.timeout)
            try:
                sock.connect(addr)                  # the address we just checked
                return sock
            except OSError as e:
                last = e
                sock.close()
        raise NewConnectionError(self, f"connect to {host} failed: {last}")


class GuardedHTTPConnection(_GuardMixin, HTTPConnection): pass
class GuardedHTTPSConnection(_GuardMixin, HTTPSConnection): pass
class _GuardedHTTPPool(HTTPConnectionPool): ConnectionCls = GuardedHTTPConnection
class _GuardedHTTPSPool(HTTPSConnectionPool): ConnectionCls = GuardedHTTPSConnection


class GuardedAdapter(HTTPAdapter):
    def init_poolmanager(self, *args, **kwargs):
        super().init_poolmanager(*args, **kwargs)
        self.poolmanager.pool_classes_by_scheme = {
            "http": _GuardedHTTPPool, "https": _GuardedHTTPSPool}

    def proxy_manager_for(self, proxy, **proxy_kwargs):
        raise requests.exceptions.InvalidURL("proxies are disabled for guarded fetches")


def guarded_session(max_redirects: int = 3) -> requests.Session:
    s = requests.Session()
    s.trust_env = False                 # ignore HTTP(S)_PROXY, NO_PROXY and .netrc
    s.max_redirects = max_redirects
    adapter = GuardedAdapter(max_retries=0)
    s.mount("http://", adapter)
    s.mount("https://", adapter)
    return s
```

`proxy_manager_for` is overridden because the guard would otherwise check the proxy's address, not the destination's. With `trust_env=False` only an explicit `proxies=` argument can reach it, and refusing that is safer than silently skipping the check.

We ran the guard (with the lab deny list swapped in for `is_global`) against the same servers, with `HTTPS_PROXY` set in the environment throughout:

| Test | Result |
|---|---|
| `https://rebind.lab/...`, 4 attempts | `200 PUBLIC` (SNI `rebind.lab`), blocked, `200 PUBLIC`, blocked. Error: `blocked: rebind.lab resolves to ['169.254.169.254']` |
| `http://stable.lab/redirect-meta` (302 to `169.254.169.254`) | First hop served; redirect hop blocked at connect |
| `http://stable.lab/redirect-name` (302 to `rebind.lab`), 2 attempts | Followed to the public answer once; blocked when the hop resolved internal |
| `http://v6.lab/` (AAAA `::1` only) | Blocked |
| Explicit `proxies={"https": ...}` | `InvalidURL: proxies are disabled for guarded fetches` |
| `HTTPS_PROXY` in env | Ignored; direct connection, `200` |

The production `is_allowed()` returned `True` only for a genuinely public address among the ones we tried: `93.184.215.14` passed; `169.254.169.254`, `::ffff:169.254.169.254`, `fd00:ec2::254` (the AWS IMDS IPv6 endpoint), `10.0.0.5`, `100.64.0.1`, `224.0.0.1`, `0.0.0.0`, `198.51.100.7` and `64:ff9b::a9fe:a9fe` were all refused.

That last one needs the explicit NAT64 step. On Python 3.13.18, `ipaddress.ip_address("64:ff9b::a9fe:a9fe").is_global` is `True`, even though the address embeds `169.254.169.254` under the well-known NAT64 prefix from [RFC 6052](https://www.rfc-editor.org/rfc/rfc6052). Whether a given NAT64 gateway would translate it is network-specific; refusing it costs nothing.

### httpx

httpx has no equivalent of `pool_classes_by_scheme` in its public API. For httpx, keep `follow_redirects=False` (the default), `trust_env=False`, and pin per request with `sni_hostname` as shown above, running the full validation again for any redirect you choose to follow. httpcore accepts a custom `network_backend`, which is where a connect-time guard would go, but we did not build or test that here.

## Choosing an approach

| Approach | Rebinding | Redirects | Env proxies | TLS name checks | Maintenance |
|---|---|---|---|---|---|
| Validate, then `requests.get(url)` | Fails | Fails (followed by default) | Fails (proxy resolves) | Normal | Low, but broken |
| Pin IP per request (requests adapter / httpx `sni_hostname`) | Holds | Only if each hop is re-pinned | Only with `trust_env=False` | Holds (tested) | Per-call code |
| Connect-time guard (urllib3 `_new_conn`) | Holds | Holds | Holds (env ignored, explicit refused) | Unchanged | Tied to urllib3 internals |
| Egress proxy that checks resolved IPs (e.g. Smokescreen) | Holds at the proxy | Holds at the proxy | It *is* the proxy | Unchanged | Separate service |

Stripe's Smokescreen README describes the proxy option: it "resolves each domain name that is requested, and ensures that it is a publicly routable IP address and not an internal IP address." That moves the decision to the component that actually connects, and it covers every language in your fleet. If you take that route, the application must send the hostname to the proxy and not resolve it locally first, otherwise you are back to two resolvers.

None of these replace network controls. Blocking the metadata address at the host firewall and requiring session tokens (IMDSv2 on AWS, with the [hop limit set for your container layout](/posts/imdsv2-hop-limit-containers-httpputresponsehoplimit-sdk-fallback/)) still limit what a missed SSRF can reach.

## Common mistakes

- **Treating HTTPS as the defence.** Certificate verification blocks a rebind to an HTTPS host that cannot present the right certificate. Metadata services are plain HTTP.
- **Validating the URL and fetching the URL.** Any code path that hands the original hostname to a client after the check reintroduces the second lookup.
- **Leaving `trust_env` on.** One `HTTPS_PROXY` in a Dockerfile turns your validator into decoration or, with pinning, into broken TLS.
- **Re-validating redirects with a different function.** Use the same validate-and-pin path for every hop, or let a connect-time guard do it.
- **Checking only the first address, or only IPv4.** Check every `getaddrinfo()` answer, and fail the whole name if any is internal.
- **Trusting `is_global` alone for IPv6.** Unwrap IPv4-mapped and NAT64-prefixed addresses first.
- **Caching the validation result by hostname.** A cached "approved" verdict outlives a TTL 0 record. Cache by address if you must cache.

## Limits of this article

- The lab used one resolver configuration (glibc via `resolv.conf`, no local cache such as nscd or systemd-resolved). A caching resolver that ignores TTL 0 can make rebinding harder to trigger, which hides the bug in tests rather than fixing it.
- Versions tested: Python 3.13.18, requests 2.34.2, urllib3 2.8.0, httpx 0.29.0, httpcore 1.0.9. The connect-time guard uses urllib3 internals that may change.
- We did not test HTTP/2, SOCKS proxies, Happy Eyeballs behaviour, async clients (`httpx.AsyncClient`, aiohttp), or `urllib.request`.
- Lab addresses (`198.51.100.7`, `169.254.169.254` on loopback) stand in for real hosts. The deny list used in the lab is narrower than the production `is_allowed()` policy, which we ran separately on a list of sample addresses.

## Sources and verification

| Important claim | Source | Status |
|---|---|---|
| A second unchecked lookup between validation and connection bypasses the check; connect to the validated IP keeping Host, SNI and certificate checks on the original name | [OWASP SSRF Prevention Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Server_Side_Request_Forgery_Prevention_Cheat_Sheet.html) | Verified (quoted) |
| Check-then-fetch reached the internal server; pinned requests and httpx did not | Lab run, 2026-12-14, results above | Verified (our test) |
| requests follows redirects for all verbs except HEAD by default | [requests quickstart: Redirection and History](https://requests.readthedocs.io/en/latest/user/quickstart/#redirection-and-history) | Verified (quoted) |
| requests uses `http_proxy`/`https_proxy`/`no_proxy`/`all_proxy` when no proxies are passed | [requests advanced usage: Proxies](https://docs.python-requests.org/en/latest/user/advanced/#proxies) | Verified |
| `trust_env = True` default; `DEFAULT_REDIRECT_LIMIT = 30`; `init_poolmanager` kwargs not passed to `proxy_manager_for` | [requests source](https://github.com/psf/requests/tree/main/src/requests) (`sessions.py`, `models.py`, `adapters.py`, 2.34.2 as installed) | Verified (source read) |
| httpx `follow_redirects=False` default, `DEFAULT_MAX_REDIRECTS = 20` | [httpx source](https://github.com/encode/httpx/tree/master/httpx) (`_client.py`, `_config.py`, 0.29.0 as installed) | Verified (source read) |
| `sni_hostname` extension confirms the certificate hostname when connecting to an IP | [httpx docs: Extensions](https://github.com/encode/httpx/blob/master/docs/advanced/extensions.md) | Verified |
| Advocate uses one `getaddrinfo` call for verification and connection; no longer maintained | [Advocate README](https://github.com/JordanMilne/Advocate) | Verified (quoted) |
| Smokescreen resolves each requested name and refuses non-public addresses | [stripe/smokescreen README](https://github.com/stripe/smokescreen) | Verified (quoted) |
| `64:ff9b::a9fe:a9fe` reports `is_global == True` on Python 3.13.18 | Our run of `ipaddress`; prefix defined in [RFC 6052](https://www.rfc-editor.org/rfc/rfc6052) | Verified (our test) |
| Whether a NAT64 gateway would translate a link-local embedded address | Network-specific | Qualified |
