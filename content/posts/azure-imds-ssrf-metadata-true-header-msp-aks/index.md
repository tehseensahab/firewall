+++
title = "Azure IMDS SSRF: What Metadata:true Blocks and Misses"
date = 2026-12-16T04:42:00Z
tags = ["azure imds", "ssrf", "managed identity", "metadata security protocol", "aks", "azure", "cloud security"]
categories = ["cloud-security"]
summary = "Azure IMDS has no session token like AWS IMDSv2. Its SSRF defence is two header rules. We ran five HTTP clients, six reverse proxy setups and the Azure SDK against a local endpoint that applies those rules, then worked through the controls that cover the gaps: proxy bypass, local firewall rules, AKS IMDS restriction and Metadata Security Protocol."
description = "Azure IMDS rejects requests without Metadata: true or with X-Forwarded-For. See which SSRF paths that stops in lab tests, and what to add: MSP, AKS, iptables."
author = "Craig Leslie"
imageAlt = "Closed ticket window with a small arched opening behind a diagonal metal grille, set in a worn red wall, with a dark metal gate blurred in the foreground"
imageCredit = "Photo by [Seyed Amir Mohammad Tabatabaee](https://unsplash.com/photos/closed-ticket-booth-with-a-metal-grate-and-weathered-wall-TM-ohSX10Sc) on Unsplash"
takeaways = [
  "Azure IMDS relies on two request rules: the Metadata: true header must be present and X-Forwarded-For must be absent. In our lab that stopped every SSRF where the attacker controlled only the URL, including redirects.",
  "It did not stop SSRF where the attacker can add a header. requests, urllib, curl -L and Node fetch also carried a custom Metadata header across a redirect to 169.254.169.254.",
  "Reverse proxy defaults decide the outcome. nginx with a bare proxy_pass and Go's ReverseProxy using Rewrite forwarded the header and returned the lab token. Versions that set X-Forwarded-For were rejected.",
  "azure-identity 1.27.1 sent its token requests through HTTP_PROXY in our test. Put 169.254.169.254 and 168.63.129.16 in NO_PROXY on every Azure VM.",
  "Metadata Security Protocol adds per-process authorization, but a rule scoped to one token resource only restricts that resource if defaultAccess is Deny. Microsoft's own pages disagree on whether MSP is GA or preview."
]

[[faq]]
q = "What is Azure IMDS?"
a = "The Azure Instance Metadata Service is an HTTP endpoint at 169.254.169.254 that a virtual machine can call to read its own configuration and to get access tokens for its managed identities. It is reachable only from inside the VM. Microsoft describes the API as unauthenticated and open to all processes on the VM."

[[faq]]
q = "Does Azure have an equivalent of AWS IMDSv2?"
a = "Not a direct one. IMDSv2 makes the client fetch a session token with a PUT request first. Azure IMDS uses a fixed header, Metadata: true, and rejects requests that contain X-Forwarded-For. Metadata Security Protocol goes in a different direction: an agent inside the VM identifies the calling process and signs the requests it authorizes."

[[faq]]
q = "Why does Azure IMDS return 400 Bad Request?"
a = "The documented causes are a missing Metadata: true header, reported as 'Required metadata header not specified', or a missing format parameter when querying a leaf node. A 400 without the header is not always an attack: in our test, DefaultAzureCredential in azure-identity 1.27.1 deliberately sent one probe without the header before its real token request."

[[faq]]
q = "Can I turn off Azure IMDS?"
a = "This article does not cover a switch that removes IMDS from a VM. What Microsoft documents is limiting who can reach it: local firewall rules per process or user, Metadata Security Protocol in Enforce mode with an allow list, and, on AKS, the IMDS restriction preview that blocks pods that are not on the host network."
+++

**Short answer:** Azure IMDS blocks an SSRF request if it lacks the `Metadata: true` header or contains `X-Forwarded-For`. That stops bugs where the attacker controls only a URL. It does not stop bugs where the attacker can set a header, or where your own proxy passes one through. For those you need a second control: a per-user firewall rule, AKS IMDS restriction, or Metadata Security Protocol (MSP).

We tested those rules with common HTTP clients, reverse proxies and the Azure SDK for Python. The endpoint was a local emulator that applies Microsoft's documented rules, not a live Azure VM.

## What Azure IMDS checks on each request

IMDS lives at `169.254.169.254` and speaks plain HTTP. [Microsoft's documentation](https://learn.microsoft.com/en-us/azure/virtual-machines/instance-metadata-service) sets two conditions. Requests:

- "**Must** contain the header `Metadata: true`"
- "Must **not** contain an `X-Forwarded-For` header"

Anything that fails either one is rejected. The same page is direct about what this is not: "The API is unauthenticated and open to all processes on the VM."

The path attackers want is `/metadata/identity/oauth2/token`, which returns access tokens for the VM's managed identities. The [token documentation](https://learn.microsoft.com/en-us/entra/identity/managed-identities-azure-resources/how-to-use-vm-token) calls the header "a mitigation against server side request forgery (SSRF) attacks" and warns that all code on a virtual machine can request tokens "for any managed identities available on it".

The three large clouds made different choices here:

| | AWS IMDSv2 | Azure IMDS | Google Cloud |
|---|---|---|---|
| Required header | Session token | `Metadata: true` | `Metadata-Flavor: Google` |
| Is the value secret? | Yes, fetched with a `PUT` | No, fixed string | No, fixed string |
| Rejects `X-Forwarded-For` | On the token `PUT` | Yes | Yes |
| Network limit | Response hop limit | None in the IMDS request rules | Not covered here |

So an SSRF that can add one fixed header is enough on Azure, while IMDSv2 also needs control of the method and a second request. Our [IMDSv2 hop limit tests](/posts/imdsv2-hop-limit-containers-httpputresponsehoplimit-sdk-fallback/) cover the AWS side.

## Lab: which SSRF paths get through

The emulator listened on `169.254.169.254:80` inside a Linux network namespace and applied only the two header rules. A second server on `198.51.100.7` played the attacker and answered with a 307 redirect to the token path. This is the part that matters:

```python
def do_GET(self):
    if self.headers.get("X-Forwarded-For") is not None:
        return self.out(400, {"error": "X-Forwarded-For present"})
    if (self.headers.get("Metadata") or "").lower() != "true":
        return self.out(400, {"error": "Required metadata header not specified"})
    if "/oauth2/token" in self.path:
        return self.out(200, {"access_token": "LAB-TOKEN", ...})
```

We ran it on 16 December 2026 with requests 2.34.2, httpx 0.29.0, Python 3.13.18 `urllib`, curl 8.5.0 and Node 22.23.5 `fetch`:

| What the attacker controls | requests | httpx | urllib | curl | Node fetch |
|---|---|---|---|---|---|
| URL only | 400 | 400 | 400 | 400 | 400 |
| URL that redirects to IMDS | 400 | 400 (following) | 400 | 400 (`-L`) | 400 |
| URL and headers | **token** | **token** | **token** | **token** | **token** |
| Headers, then a redirect from a public host | **token** | 307 returned | **token** | **token** (`-L`) | **token** |
| Line break inside a header value | client error | client error | client error | **token** (`-H`) | client error |

Three things stand out.

**The header rule works for the most common bug.** A link preview or image fetcher that accepts a URL and nothing else got 400 from every client, redirect or not.

**Redirects keep custom headers.** In row four, the request starts at a public host that would pass a URL allowlist check on the first hop. `requests`, `urllib`, `curl -L` and Node `fetch` all carried `Metadata: true` to the new host. httpx returned the 307 because it does not follow redirects by default. With `follow_redirects=True` it also returned the token.

This is the webhook case. If your product lets customers define custom headers for outgoing webhooks, the header rule protects nothing.

**Header injection mostly fails in the client.** The Python libraries and Node refuse a line break in a header value. The curl command line did not, so check any code that builds `curl -H` arguments from user input.

## Your reverse proxy may decide the result

The `X-Forwarded-For` rule exists to catch open proxies. It only helps if the proxy adds that header. We sent `Metadata: true` through six configurations that had `169.254.169.254` as the upstream:

| Proxy configuration | Result |
|---|---|
| Go `httputil.NewSingleHostReverseProxy` | 400, `X-Forwarded-For` present |
| Go `ReverseProxy` with `Rewrite` and `SetURL` | **token** |
| Go `Rewrite`, `SetURL` and `SetXForwarded` | 400, `X-Forwarded-For` present |
| nginx 1.24.0, `proxy_pass` only | **token** |
| nginx with `X-Forwarded-For $proxy_add_x_forwarded_for` | 400, `X-Forwarded-For` present |
| nginx with `proxy_set_header Metadata ""` | 400, header missing |

The Go result is easy to miss in a refactor. The older `Director` style adds `X-Forwarded-For` for you. `Rewrite` does not unless you call `SetXForwarded()`. A service that moves from one to the other loses an IMDS protection nobody knew it had.

If you run any proxy where the caller can influence the upstream, strip the header explicitly and do not depend on `X-Forwarded-For`:

```nginx
location / {
    proxy_set_header Metadata "";
    proxy_set_header Metadata-Flavor "";
    proxy_set_header X-aws-ec2-metadata-token "";
    proxy_pass http://upstream;
}
```

We ran these three directives in nginx and confirmed that none of the headers reached the upstream. The second and third cover Google Cloud and AWS.

## The SDK sends IMDS calls through HTTP_PROXY

Microsoft says IMDS "is **not** intended to be used behind a proxy" and that "you still must override any default client proxy settings". We checked whether the SDK does that for you.

With `HTTP_PROXY=http://127.0.0.1:3128` set, azure-identity 1.27.1 sent every IMDS request to the proxy:

```text
== HTTP_PROXY
ManagedIdentityCredential LAB-TOKEN
DefaultAzureCredential LAB-TOKEN
forward proxy saw:
GET http://169.254.169.254/metadata/identity/oauth2/token?api-version=2018-02-01&resource=https://vault.azure.net HTTP/1.1
GET http://169.254.169.254/metadata/identity/oauth2/token?api-version=2018-02-01&resource=https://vault.azure.net HTTP/1.1
GET http://169.254.169.254/metadata/identity/oauth2/token?api-version=2018-02-01&resource=https://vault.azure.net HTTP/1.1
```

IMDS is plain HTTP, so a proxy in that position can read the token in the response. With a proxy on another machine, the request may fail, or it may reach *that* machine's IMDS and return its identity. We did not test a remote proxy.

Setting the bypass fixed it. The proxy log was empty with:

```bash
export NO_PROXY=169.254.169.254,168.63.129.16
```

The second address is WireServer, the platform endpoint that the Azure VM agent uses. Microsoft's MSP guidance asks for both to bypass every proxy.

### Do not alert on every headerless request

`DefaultAzureCredential` made two calls. The first had no `Metadata` header and got a 400. The second had it and got the token. The first is a deliberate probe to find out whether IMDS exists.

A detection rule that treats "IMDS request without the header" as SSRF will therefore fire on normal SDK startup. The probe's `User-Agent` began with `azsdk-python-identity/`, which helps triage, but an attacker who controls headers can copy it. Look at which process made the call instead.

## Control 1: limit IMDS to the users that need it

For a VM, Microsoft suggests a local firewall rule on the IMDS endpoint, "only allowing the specific process(es) to access". On Linux, `iptables` can match on the user that owns the socket. Here uid 1001 is the service that needs tokens:

```bash
IP=169.254.169.254
iptables -A OUTPUT -d $IP -p tcp --dport 80 -m owner --uid-owner 0 -j ACCEPT
iptables -A OUTPUT -d $IP -p tcp --dport 80 -m owner --uid-owner 1001 -j ACCEPT
iptables -A OUTPUT -d $IP -p tcp --dport 80 -j REJECT
```

Before the rules, uids 0, 1001 and 1002 all got 200. After them:

```text
uid 0 -> 200 (curl exit 0)
uid 1001 -> 200 (curl exit 0)
uid 1002 -> 000 (curl exit 7)
```

This works against a fully controlled request because it never looks at headers. It has three limits:

- Root can remove it.
- `OUTPUT` rules do not cover traffic forwarded from containers with their own network namespace.
- It does nothing if the vulnerable service is the one allowed to call IMDS.

The third point leads to a design choice. Put the code that fetches untrusted URLs in a separate process, under its own user, with no IMDS access.

## Control 2: block pods with AKS IMDS restriction

On AKS, pods can reach the node's IMDS endpoint unless something blocks them. [IMDS restriction](https://learn.microsoft.com/en-us/azure/aks/imds-restriction) adds that block with node-level iptables rules:

```bash
az aks update \
  --resource-group myResourceGroup \
  --name myAKSCluster \
  --enable-imds-restriction
```

Read the conditions before you plan around it. These come from the version of the page last updated in May 2025:

- **It is a preview feature.** It needs the `aks-preview` CLI extension and the `IMDSRestrictionPreview` feature flag.
- **Existing nodes are not covered at once.** You must reimage them with `az aks upgrade --node-image-only`.
- **Host network pods keep access.** Anything with `hostNetwork: true` is outside the control.
- **Windows node pools are not supported.**
- **Several add-ons are incompatible.** The list includes Container Insights, Azure Policy, application routing, Flux and Dapr. Enabling the restriction on a cluster that uses an unsupported add-on returns an error.

Pods that need Azure access should use Microsoft Entra Workload ID, so they no longer depend on the node's identity. Our [workload identity explainer](/posts/what-is-workload-identity-and-why-should-you-stop-using-static-cloud-keys/) covers that model.

## Control 3: Metadata Security Protocol

[MSP](https://learn.microsoft.com/azure/virtual-machines/metadata-security-protocol/overview) changes who IMDS trusts. A Guest Proxy Agent in the VM intercepts metadata requests with eBPF, identifies the calling process, checks it against an allow list and signs approved requests. In `Enforce` mode IMDS rejects anything unsigned with a 401. If the agent is down, access fails closed.

### Is it GA or preview?

Microsoft's pages disagree. The [announcement of 19 November 2025](https://techcommunity.microsoft.com/blog/azurecompute/introducing-metadata-security-protocol-msp-elevating-platform-security-for-azure/4471204) declares general availability. The overview page, dated 10 August 2026, says "MSP is in preview", needs the `Microsoft.Compute/ProxyAgentPreview` feature registered, and is available only in supported regions. Confirm the status for your subscription before you commit to it.

That page also lists RHEL 9+, Rocky Linux 9+, SUSE 15 SP4+, ephemeral disks and Azure Backup as not supported.

### The defaultAccess trap

Suppose a web app needs Key Vault tokens and nothing else. You write one privilege for the token path with `resource=https://vault.azure.net` and assign it to the app. Whether that blocks a token for Azure Resource Manager (ARM) depends on `defaultAccess`.

The [documentation](https://learn.microsoft.com/en-us/azure/virtual-machines/metadata-security-protocol/advanced-configuration) explains why. With query parameters, the default applies unless a rule matches the path *and* every listed parameter. A request for a different resource matches no rule, so `Allow` lets it through.

We modelled the documented rules in a short Python script. This is our model, not Microsoft's agent:

```python
def allowed(profile, url, caller):
    u = urlsplit(url)
    path, query = u.path.lower(), {k.lower(): v.lower() for k, v in parse_qsl(u.query)}
    r = profile["rules"]
    hit = {p["name"] for p in r["privileges"]
           if path.startswith(p["path"].lower())
           and all(query.get(k.lower()) == v.lower()
                   for k, v in p.get("queryParameters", {}).items())}
    if not hit:                               # no privilege defined for this request
        return profile["defaultAccess"].lower() == "allow"
    who = {i["name"] for i in r["identities"]
           if all(caller.get(k) == v for k, v in i.items() if k != "name")}
    roles = {x["role"] for x in r["roleAssignments"] if who & set(x["identities"])}
    return any(x["name"] in roles and hit & set(x["privileges"]) for x in r["roles"])
```

| Profile | App: vault token | App: ARM token | Other process: vault | Other process: ARM | Other process: `/instance` |
|---|---|---|---|---|---|
| `Allow`, path only | allow | allow | deny | deny | allow |
| `Allow`, path and resource | allow | **allow** | deny | **allow** | allow |
| `Deny`, path only | allow | allow | deny | deny | deny |
| `Deny`, path and resource | allow | deny | deny | deny | deny |

Row two is the trap. Adding the resource made the profile look stricter and left ARM tokens open to every process on the VM. Only row four does what the author meant:

```json
{
  "defaultAccess": "Deny",
  "mode": "Audit",
  "rules": {
    "privileges": [{
      "name": "VaultToken",
      "path": "/metadata/identity/oauth2/token",
      "queryParameters": { "resource": "https://vault.azure.net" }
    }],
    "roles": [{ "name": "App", "privileges": ["VaultToken"] }],
    "identities": [{ "name": "WebApp", "exePath": "/opt/webapp/server" }],
    "roleAssignments": [{ "role": "App", "identities": ["WebApp"] }]
  }
}
```

Keep `mode` at `Audit` until the log is clean. `Deny` also blocks extensions, monitoring agents and anything else you forgot to list. On Linux the log is `/var/lib/azure-proxy-agent/ProxyAgent.Connection.log`.

Two more details matter when you write identities:

- For interpreted programs, `exePath` is the runtime. A rule for `/usr/bin/python3` covers every Python script on the VM. Microsoft recommends a dedicated user account per application.
- MSP identifies the process, not the intent. If the SSRF bug is in the app you authorized, the app's own request gets signed. The resource limit in row four is what reduces the damage.

## Which control stops which case

| Case | Header rules | Per-user firewall | AKS restriction | MSP, `Enforce` and `Deny` |
|---|---|---|---|---|
| SSRF, URL only | Yes | Yes, if the user is not allowed | Yes, non-host-network pods | Yes |
| SSRF with headers, process has no IMDS need | No | Yes | Yes, non-host-network pods | Yes |
| SSRF with headers, process is allowed IMDS | No | No | Not applicable | Only outside its allowed paths and resources |
| Code execution as another user on the VM | No | Yes, unless root | Not applicable | Yes, unless it can act as an allowed identity |

The MSP and AKS columns are derived from the documentation. We did not test them on Azure.

A sensible order of work:

1. Set `NO_PROXY` for both addresses on every VM image.
2. Strip `Metadata` at proxies, and refuse it in user-defined webhook headers.
3. Disable redirects, or re-validate each hop. Our [DNS rebinding guide](/posts/dns-rebinding-ssrf-python-pin-ip-requests-httpx/) has a connect-time guard that covers redirects too.
4. Move URL-fetching code to a user with no IMDS access, and add the firewall rule.
5. Reduce the managed identity's roles. This is the only step that helps when every other one fails.
6. Trial MSP in `Audit` mode, or AKS IMDS restriction in a test cluster.

App Service and Functions use a different endpoint. Apps there must send `X-IDENTITY-HEADER` with the value of the `IDENTITY_HEADER` environment variable, which [the platform rotates](https://learn.microsoft.com/en-us/azure/app-service/overview-managed-identity). That value is not a fixed public string, so header control alone is not enough. An attacker also has to read the environment variable.

## If a token was taken

Removing a role from the identity does not take effect right away. Microsoft says the managed identity back end keeps a cache per resource URI "for around 24 hours", and that "it isn't possible to force a managed identity's token to be refreshed before its expiry". Plan to contain at the target, for example with Key Vault network rules, as well as at the identity.

For the wider set of SSRF defences, start with our [SSRF prevention guide](/posts/ssrf-explained-how-server-side-request-forgery-works-and-how-to-prevent-it/). If the bug came from a dependency, the [vulnerability prioritization workflow](/posts/vulnerability-prioritization-workflow-cve-record-to-patch-ticket/) shows how to rank the CVE.

## Limits of this article

- The IMDS endpoint was an emulator of two documented rules. Real IMDS may apply checks we did not model, and its exact error for `X-Forwarded-For` may differ from ours.
- Only the Python Azure SDK was tested for proxy behaviour. Other languages may differ.
- We read the [Guest Proxy Agent source](https://github.com/Azure/GuestProxyAgent) at commit `f396f8d` to confirm that privilege paths match as prefixes. We did not run the agent.
- A [2023 CyberCX write-up](https://cybercx.com.au/blog/azure-ssrf-metadata) reported that `/metadata/v1/instanceinfo` answered without the header. We could not check whether that is still true.

## Sources and verification

| Important claim | Source | Status |
|---|---|---|
| `Metadata: true` required, `X-Forwarded-For` rejected; unauthenticated and open to all processes; not for use behind a proxy; 400 causes | [Azure Instance Metadata Service](https://learn.microsoft.com/en-us/azure/virtual-machines/instance-metadata-service) | Verified (quoted) |
| Header is an SSRF mitigation; all code on the VM can request tokens | [Use managed identities on a VM](https://learn.microsoft.com/en-us/entra/identity/managed-identities-azure-resources/how-to-use-vm-token) | Verified (quoted) |
| Client, proxy, SDK and iptables results | Lab run, 16 December 2026 | Verified against an emulator (our test) |
| Google Cloud requires `Metadata-Flavor: Google` and rejects `X-Forwarded-For` | [View and query VM metadata](https://docs.cloud.google.com/compute/docs/metadata/querying-metadata) | Verified |
| AKS IMDS restriction: preview, reimage step, host network exception, add-on and Windows limits | [AKS IMDS restriction](https://learn.microsoft.com/en-us/azure/aks/imds-restriction) | Verified (page dated 30 May 2025) |
| MSP modes, 401 for unsigned requests, log path | [MSP configuration](https://learn.microsoft.com/en-us/azure/virtual-machines/metadata-security-protocol/configuration) | Verified (page dated 10 August 2026) |
| MSP `defaultAccess` and query parameter rules, identity fields | [MSP advanced configuration](https://learn.microsoft.com/en-us/azure/virtual-machines/metadata-security-protocol/advanced-configuration) | Verified; results table is our model |
| MSP release status | [Announcement](https://techcommunity.microsoft.com/blog/azurecompute/introducing-metadata-security-protocol-msp-elevating-platform-security-for-azure/4471204) says GA, [overview](https://learn.microsoft.com/azure/virtual-machines/metadata-security-protocol/overview) says preview | Qualified: sources conflict |
| `IDENTITY_HEADER` is rotated by the platform | [App Service managed identities](https://learn.microsoft.com/en-us/azure/app-service/overview-managed-identity) | Verified (quoted) |
| Cache of around 24 hours; no forced refresh | [Managed identities FAQ](https://learn.microsoft.com/en-us/entra/identity/managed-identities-azure-resources/managed-identities-faq) | Verified (quoted) |
| `/metadata/v1/instanceinfo` without a header | [CyberCX, May 2023](https://cybercx.com.au/blog/azure-ssrf-metadata) | Qualified: not retested |
