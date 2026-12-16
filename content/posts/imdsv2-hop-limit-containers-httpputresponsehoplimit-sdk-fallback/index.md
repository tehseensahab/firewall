+++
title = "IMDSv2 Hop Limit: 1 vs 2 for Containers, SDK Fallback Tested"
date = 2026-12-07T04:50:00Z
tags = ["imdsv2", "aws", "ec2", "ssrf", "containers", "eks", "instance metadata", "cloud security"]
categories = ["cloud-security"]
summary = "HttpPutResponseHopLimit sets the IP TTL of the IMDSv2 token response, so it decides which network namespaces on an EC2 instance can get a token. We reproduced the TTL behaviour on a Linux lab with real kernel forwarding and ran botocore 1.44.19 against it: with hop limit 1 and IMDSv1 still allowed, a containerised SDK waits one second and then quietly uses IMDSv1. Here is the mechanism, the test, every API field that sets the limit, and a decision table by workload."
description = "IMDSv2 hop limit sets the token response TTL. At 1, containers get no token and botocore falls back to IMDSv1 after 1s; at 2, nested containers still fail."
author = "Craig Leslie"
imageAlt = "Loops of blue and orange network cables in front of a rack-mounted switch, mostly out of focus"
imageCredit = "Photo by [Dimitri Karastelev](https://unsplash.com/photos/pl6My-v7gnE) on Unsplash"
takeaways = [
  "HttpPutResponseHopLimit is the IP time-to-live of the response to PUT /latest/api/token. AWS sets it to 1 by default and accepts 1 to 64. Each routed hop on the instance, such as the bridge into a Docker or pod network namespace, uses one.",
  "In our Linux lab with real kernel forwarding, a token request succeeded from the host at hop limit 1, from a container only at 2 or more, and from a container inside a container only at 3. Plain IMDSv1 GETs worked everywhere because the hop limit only applies to the token response.",
  "botocore 1.44.19 treats a token request that times out (default 1 second, 1 attempt) like a 403: it falls back to IMDSv1 unless ec2_metadata_v1_disabled is set. So hop limit 1 with HttpTokens=optional does not stop a container getting credentials. It only adds a one-second delay.",
  "Hop limit 1 blocks containers only when HttpTokens=required. That is the EKS guidance for nodes whose pods use IRSA or EKS Pod Identity. Pods with hostNetwork share the node's network namespace and are not blocked.",
  "The limit can be set in RunInstances, launch templates, ModifyInstanceMetadataOptions, the per-Region account defaults (where -1 means no preference) and indirectly through an AMI with ImdsSupport v2.0, which gives required plus a hop limit of 2."
]

[[faq]]
q = "What is the IMDSv2 hop limit?"
a = "It is the HttpPutResponseHopLimit instance metadata option. AWS describes it as the number of network hops the PUT response that carries the IMDSv2 session token is allowed to make, and documents the default as a response hop limit (time to live) of 1 at the IP level. Valid values are 1 to 64. It only affects the token response, not ordinary IMDSv1 GET responses."
[[faq]]
q = "Should I set the IMDSv2 hop limit to 1 or 2 for containers?"
a = "Use 2 if containers on a bridge or pod network need the instance role, which is what the Amazon Linux 2023 AMI default and the EKS guidance for pods that need IMDS both do. Use 1 with HttpTokens=required if containers should not reach the node role at all, for example EKS nodes whose pods use IRSA or EKS Pod Identity. Hop limit 1 does not protect anything while IMDSv1 is still allowed, because SDKs fall back to it."
[[faq]]
q = "Why does the AWS SDK take one second to get credentials inside a container?"
a = "With hop limit 1, the token response is discarded before it reaches the container's network namespace, so the SDK's PUT request times out. botocore's default metadata timeout is 1 second with 1 attempt. After the timeout it falls back to an IMDSv1 GET, which succeeds if HttpTokens is optional. Raising the hop limit to 2 removed the delay in our test (0.05 seconds)."
[[faq]]
q = "Does the IMDSv2 hop limit stop SSRF?"
a = "Not by itself. The PUT and header requirement is what stops most SSRF bugs, because they rarely let the attacker choose the method and headers. The hop limit adds a network boundary: with hop limit 1 and IMDSv2 required, even a request the attacker fully controls cannot get a token from inside a container network namespace. An SSRF bug in a process on the host network still can, if it can send a PUT with the TTL header."
+++

**Short answer:** `HttpPutResponseHopLimit` is the IP time-to-live (TTL) of the response to the IMDSv2 token request. AWS sets it to 1 by default, so the token only reaches processes in the instance's own network namespace. A container on a bridge or pod network is one routed hop away and needs 2, and a container nested inside another needs 3. The catch most guides skip: if IMDSv1 is still allowed, hop limit 1 blocks nothing. In our test, botocore 1.44.19 inside a container waited one second for the token, then fetched the role credentials over IMDSv1 without logging an error.

This is a follow-up to our [SSRF explainer](/posts/ssrf-explained-how-server-side-request-forgery-works-and-how-to-prevent-it/), which recommends requiring IMDSv2. Here we go one level down: what the hop limit actually counts, what happened when we tested it with real Linux packet forwarding, and which value to use for each kind of workload.

## What the hop limit counts

The [EC2 User Guide](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/configuring-instance-metadata-service.html) is specific: "By default, the response to `PUT` requests has a response hop limit (time to live) of `1` at the IP protocol level." The [options page](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/configuring-instance-metadata-options.html) gives the range: "You can set the hop limit to a minimum of `1` and a maximum of `64`."

TTL is the IP header field that every router decrements by one. A packet whose TTL would reach zero is discarded. When the Instance Metadata Service (IMDS) answers a token request with TTL 1, the answer reaches the instance's network stack and can be delivered to a local socket. It cannot be routed any further.

AWS's [original 2019 announcement](https://aws.amazon.com/blogs/security/defense-in-depth-open-firewalls-reverse-proxies-ssrf-vulnerabilities-ec2-instance-metadata-service/) explains why the limit exists. If an instance "has been misconfigured as an open router, layer 3 firewall, VPN, tunnel, or NAT device, the packet containing the response will be discarded on its way out of the instance, preventing transport to the attacker."

Containers trip the same rule. A Docker bridge network or a Kubernetes pod network is a separate network namespace that the host routes into, and that routing step costs one TTL. AWS's [considerations list](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/instancedata-data-retrieval.html) says so directly: "if the hop limit is 1 in a container environment, the call might not receive a response at all because going to the container is considered an additional network hop."

Three details are easy to miss:

- **Only the token response is limited.** The documentation ties the hop limit to `PUT` responses. Ordinary IMDSv1 `GET` responses are not affected, which is why a container with hop limit 1 can still read metadata whenever IMDSv1 is allowed.
- **`X-Forwarded-For` is a separate check.** "`PUT` requests are rejected if they contain an X-Forwarded-For header." This catches layer 7 proxies, which answer from the instance itself and so stay within the hop limit.
- **The token is bound to the instance.** "The token is not valid on other EC2 instances." Leaking a token off the instance gains an attacker nothing. The goal is to stop it being issued to the wrong caller on the instance.

## Testing it: real TTL decrement in a Linux lab

We can't run EC2 from our publishing environment, so we built the smallest faithful model. The Linux kernel does the TTL decrement. A 31-line Python server plays IMDS.

**Setup (run on 7 December 2026, Linux 6.18, Python 3.13):**

- Three network namespaces connected by veth pairs. `imds` holds `169.254.169.254`. The root namespace plays the EC2 host and routes between them. `ctr` is a container one routed hop away. `nested` sits behind `ctr`, one more routed hop away, like Docker-in-Docker or a kind cluster on a CI runner.
- The fake IMDS sets `IP_TTL` to the configured hop limit on the socket that answers `PUT /latest/api/token` and closes that connection after sending the token. `GET` responses use the default TTL of 64. With `HTTP_TOKENS=required`, a `GET` without a token gets 401, as AWS documents.

The core of the server is this handler (lab code, not AWS code):

```python
# Python 3.13, http.server. Model of the token endpoint only.
def do_PUT(self):
    self.connection.setsockopt(socket.IPPROTO_IP, socket.IP_TTL, HOP_LIMIT)
    if self.headers.get("X-Forwarded-For"):
        return self._send(403)
    self.close_connection = True   # keep the TTL for the whole response
    self._send(200, TOKEN)
```

Each probe ran `curl -X PUT .../latest/api/token` followed by a tokenless `curl .../latest/meta-data/iam/security-credentials/` from each namespace via `ip netns exec`, with a 2-second timeout (`000` means no response). Here is the real output:

```text
$ for h in 1 2 3; do ./probe.sh $h; done
hop_limit=1 | host process (0 fwd hops)  | PUT token: 200 | v1 GET: 200
hop_limit=1 | container (1 fwd hop)      | PUT token: 000 | v1 GET: 200
hop_limit=1 | nested ctr (2 fwd hops)    | PUT token: 000 | v1 GET: 200
hop_limit=2 | host process (0 fwd hops)  | PUT token: 200 | v1 GET: 200
hop_limit=2 | container (1 fwd hop)      | PUT token: 200 | v1 GET: 200
hop_limit=2 | nested ctr (2 fwd hops)    | PUT token: 000 | v1 GET: 200
hop_limit=3 | host process (0 fwd hops)  | PUT token: 200 | v1 GET: 200
hop_limit=3 | container (1 fwd hop)      | PUT token: 200 | v1 GET: 200
hop_limit=3 | nested ctr (2 fwd hops)    | PUT token: 200 | v1 GET: 200
```

The rule this shows: a caller needs a hop limit of at least **routed hops + 1**. Hop limit 2, which the Amazon Linux 2023 AMI sets by default, is enough for one layer of containers and not for two.

One modelling note matters for anyone reproducing this. Our first server version set the TTL, sent the response, then reset the TTL to 64. Containers received the token anyway: the TTL-1 segment was dropped, and TCP retransmitted it with the restored TTL. The final version keeps the TTL for the whole connection. We don't know how AWS's implementation handles the TCP handshake and retransmits internally. Treat the lab as a model of the documented behaviour, not a copy of IMDS.

## What the SDK does when the token never arrives

A dropped token response doesn't produce an error. The client just waits. What happens next depends on the SDK.

We read the IMDS client in botocore 1.44.19, the library under boto3 and the AWS CLI. In `IMDSFetcher._fetch_metadata_token` (`botocore/utils.py`), a `ReadTimeoutError` on the token request returns `None`, exactly like a 403, 404 or 405 response. A `None` token then leads to a plain `GET`, unless `ec2_metadata_v1_disabled` is set. The defaults in `configprovider.py` are `metadata_service_timeout` = 1 second and `metadata_service_num_attempts` = 1 (environment variables `AWS_METADATA_SERVICE_TIMEOUT` and `AWS_METADATA_SERVICE_NUM_ATTEMPTS`).

The [AWS SDKs and Tools reference](https://docs.aws.amazon.com/sdkref/latest/guide/feature-imds-credentials.html) describes fallback only "due to a non-retryable condition (HTTP error codes 403, 404, 405)". The EC2 guide is closer to what the code does: "If the IMDSv2 call receives no response, some AWS SDKs retry the call and, if still unsuccessful, use IMDSv1."

We ran an unmodified `botocore.session.get_session().get_credentials()` inside the `ctr` namespace against the lab IMDS, with no proxy settings and an empty AWS config:

```text
hop=1 HttpTokens=optional v1_disabled=false | botocore 1.44.19 | creds:ASIALAB | 1.06s
hop=1 HttpTokens=required v1_disabled=false | botocore 1.44.19 | NO CREDENTIALS | 1.01s
hop=2 HttpTokens=optional v1_disabled=false | botocore 1.44.19 | creds:ASIALAB | 0.05s
hop=2 HttpTokens=required v1_disabled=false | botocore 1.44.19 | creds:ASIALAB | 0.06s
hop=1 HttpTokens=optional v1_disabled=true  | botocore 1.44.19 | MetadataRetrievalError | 1.01s
```

A second run against a loopback stub (no TTL involved) added the 403 case. When the token request got a 403, the kind of response a proxy-added `X-Forwarded-For` header triggers, botocore fell back to IMDSv1 immediately (0.0 s) and got credentials when `HttpTokens` was optional. It got none when `HttpTokens` was required.

Reading the two tables together:

1. **Hop limit 1 with IMDSv1 allowed only slows a container down.** The credentials still arrive, over IMDSv1, after a one-second pause on each fresh credential lookup. Your `MetadataNoToken` CloudWatch metric counts these calls, which is a useful way to find them.
2. **Hop limit 1 blocks a container only when `HttpTokens=required`.** Then the tokenless fallback gets a 401 and the SDK finds no credentials.
3. **`AWS_EC2_METADATA_V1_DISABLED=true` makes failures visible.** Without it, a hop-limit problem shows up as slow startups, not as errors. With it, botocore raises `MetadataRetrievalError` with the message "Unable to retrieve token for use in IMDSv2 call and IMDSv1 has been disabled".

These results apply to botocore. The SDK reference says the Kotlin and Rust SDKs do "not use IMDSv1 fallback", so they fail outright where botocore falls back. Check your own SDK's IMDS client before you rely on either behaviour.

## Where the hop limit is set

We pulled these fields and their documented ranges from the EC2 API model bundled with botocore 1.44.19 (`data/ec2/2016-11-15`). This matters because the same setting has different defaults and a different "unset" value depending on where you set it.

| Where | Field | Values and default (from the API model or EC2 guide) |
|---|---|---|
| `RunInstances` | `MetadataOptions.HttpPutResponseHopLimit` | 1 to 64 |
| Launch template | `MetadataOptions.HttpPutResponseHopLimit` | 1 to 64, "Default: 1" |
| Existing instance | `ModifyInstanceMetadataOptions` `HttpPutResponseHopLimit` | 1 to 64. If omitted, "the existing state is maintained" |
| Account default (per Region) | `ModifyInstanceMetadataDefaults` `HttpPutResponseHopLimit` | 1 to 64, or `-1` for "no preference". Does not affect existing instances |
| Account enforcement | `ModifyInstanceMetadataDefaults` `HttpTokensEnforced` | `enabled`: launches without `HttpTokens=required` fail |
| AMI | `ImdsSupport = v2.0` | Instance gets IMDSv2 required "and the hop limit is set to 2" |
| IAM or SCP | `ec2:MetadataHttpPutResponseHopLimit` condition key | Denies `RunInstances` or `ModifyInstanceMetadataOptions` calls that don't match |
| Terraform | `metadata_options { http_put_response_hop_limit }` | Shown in the EKS best-practices guide |

Two precedence rules from the API documentation are worth knowing. If the AMI has `ImdsSupport` set to `v2.0` and the account default is `no-preference`, `HttpTokens` defaults to `required`. If the AMI is `v2.0` but the account default is set to V1 or V2, it defaults to `optional`. An account default can therefore weaken what an Amazon Linux 2023 AMI would otherwise give you.

To audit the current state (illustrative, not run here because we have no AWS account in this environment):

```bash
# AWS CLI v2. Lists instance ID, HttpTokens and hop limit for one Region.
aws ec2 describe-instances \
  --query 'Reservations[].Instances[].[InstanceId,MetadataOptions.HttpTokens,MetadataOptions.HttpPutResponseHopLimit]' \
  --output text

# Account-level defaults for the current Region
aws ec2 get-instance-metadata-defaults
```

## Which hop limit for which workload

| Workload on the instance | Needs the instance role from inside a container? | Setting | Why |
|---|---|---|---|
| Processes on the host only, no containers | n/a | `required`, hop limit 1 | Nothing needs a forwarded hop. Hop limit 1 also covers the router, NAT and VPN misconfiguration case. |
| Docker bridge or similar, containers use the instance role | Yes | `required`, hop limit 2 | One routed hop. This matches the Amazon Linux 2023 AMI default. |
| EKS node, pods use IRSA or EKS Pod Identity, no pod needs IMDS | No | `required`, hop limit 1 | The [EKS best practices guide](https://docs.aws.amazon.com/eks/latest/best-practices/identity-and-access-management.html) recommends this to stop pods inheriting the node role. |
| EKS node, some pods need IMDS | Yes | `required`, hop limit 2 | Also in the EKS guide. It notes that nodes from eksctl or the official CloudFormation templates enable v1 and v2 with hop limit 2, so check that `HttpTokens` really is `required`. |
| Containers inside containers (Docker-in-Docker, kind, nested CI runners) | Yes | Avoid if you can. Otherwise hop limit 3 | Our lab needed 3 for two routed hops. Passing configuration in, as AWS suggests, is usually better than widening the limit. |
| Instance acting as reverse proxy, NAT, VPN or router | No | `required`, hop limit 1 | The original design case. The `X-Forwarded-For` check covers layer 7 proxies. |

The EKS guide carries a warning worth repeating: "Blocking access to instance metadata will prevent pods that do not use IRSA or EKS Pod Identities from inheriting the role assigned to the worker node." The same guide says not to turn IMDS off entirely, because components such as the node termination handler rely on it. For moving workloads off node credentials, see our guide to [workload identity instead of static cloud keys](/posts/what-is-workload-identity-and-why-should-you-stop-using-static-cloud-keys/).

## Edge cases and common mistakes

- **`hostNetwork` pods and `docker run --network host` are not blocked by hop limit 1.** They share the host's network namespace, so in our lab terms they are the "host process" row: zero routed hops. This follows from how the TTL works rather than from an AWS statement. If a pod needs host networking, the hop limit does nothing to stop it reaching the node role. Use IAM scoping, and a [default-deny NetworkPolicy](/posts/kubernetes-networkpolicy-default-deny-safe-rollout/) where your CNI enforces it for the pods that are not on the host network.
- **Setting hop limit 1 and leaving `HttpTokens=optional`.** As the SDK test shows, containers then reach credentials over IMDSv1 with a one-second delay. The hop limit only protects anything once v1 is off.
- **Diagnosing slow container startups as "network flakiness".** A consistent one-second pause before the first AWS call in a container is a strong hint the token PUT is being dropped. Setting `AWS_EC2_METADATA_V1_DISABLED=true` in a test environment turns the pause into an explicit error.
- **Raising the limit to 64 "to be safe".** The range allows it, but every extra hop widens which namespaces, and potentially which routed networks, can obtain a token. Use the smallest value your deepest legitimate caller needs.
- **Forgetting the IPv6 endpoint.** On Nitro instances in IPv6 subnets IMDS also answers at `[fd00:ec2::254]`. Egress rules that block only `169.254.169.254` miss it.
- **PUT to a version path.** Token requests must go to `/latest/api/token`. AWS says a `PUT` to a versioned path such as `/2021-03-23/api/token` returns 403 "and this behavior is intended". A client that, like botocore, treats a 403 on the token request as a cue to fall back will then run on IMDSv1 without any error.

## Where this fits in SSRF defence

The hop limit is the network half of IMDSv2's design. The application half is the method and header requirement. AWS's analysis "found that this combination protects against the vast majority of SSRF vulnerabilities", because most SSRF bugs let an attacker choose the URL but not the method or headers.

The hop limit adds a boundary that holds even against a fully controlled request. In our lab, a raw `curl -X PUT` with the correct header got no token from the container namespace at hop limit 1. So for a pod that should never act as the node, `required` plus hop limit 1 holds up even if an SSRF bug lets the attacker set the method and headers.

It does not fix the SSRF bug, and it does nothing for a vulnerable process on the host network. The layered controls in the [SSRF prevention guide](/posts/ssrf-explained-how-server-side-request-forgery-works-and-how-to-prevent-it/) still apply: validate resolved addresses, disable redirects, and block link-local egress. For the Azure equivalent, which has no hop limit setting, see [what the `Metadata: true` header blocks and misses](/posts/azure-imds-ssrf-metadata-true-header-msp-aks/).

If you track SSRF in your dependencies, those CVE records are classified as CWE-918. Our guide to [reading `problemTypes` and `cweId` from CVE JSON](/posts/cve-problemtypes-cweid-cwe-from-cve-json/) shows how to filter for it, and the [vulnerability prioritization workflow](/posts/vulnerability-prioritization-workflow-cve-record-to-patch-ticket/) covers how to rank what you find. An SSRF CVE in a service running on a node with IMDSv1 enabled deserves a higher priority than the same CVE behind `required` and hop limit 1.

## Limits of this article

- The lab models IMDS with a Python server and real Linux forwarding. It is not EC2. We did not test against a live instance, ECS task networking modes or specific CNI plugins, so check the hop count for your own network path.
- The SDK results are for botocore 1.44.19 and its default timeout and attempt settings. Other SDKs and older botocore versions may behave differently.
- Defaults quoted here come from the EC2 User Guide and API model as published in late 2026. Check `get-instance-metadata-defaults` in each Region rather than assuming.

## Sources and verification

| Important claim | Source | Status |
|---|---|---|
| PUT response hop limit (TTL) defaults to 1; PUT with `X-Forwarded-For` is rejected; token is instance-specific; TTL header up to 21,600 s | [EC2 User Guide: Use the IMDS](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/configuring-instance-metadata-service.html) | Verified |
| Hop limit range 1 to 64; AMI `ImdsSupport v2.0` sets IMDSv2 and hop limit 2; account defaults don't affect existing instances | [EC2 User Guide: IMDS options](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/configuring-instance-metadata-options.html) | Verified |
| Container is an extra hop; SDKs may retry then use IMDSv1; versioned token path returns 403 | [EC2 User Guide: access considerations](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/instancedata-data-retrieval.html) | Verified |
| TTL 1 discards the response on routers, NAT and VPN devices; PUT plus token stops "the vast majority" of SSRF | [AWS Security Blog, 19 Nov 2019](https://aws.amazon.com/blogs/security/defense-in-depth-open-firewalls-reverse-proxies-ssrf-vulnerabilities-ec2-instance-metadata-service/) | Verified |
| `ec2_metadata_v1_disabled` defaults to false; fallback on 403/404/405; Kotlin and Rust have no v1 fallback | [AWS SDKs and Tools reference: IMDS credential provider](https://docs.aws.amazon.com/sdkref/latest/guide/feature-imds-credentials.html) | Verified |
| EKS: hop limit 1 plus required to block pods; hop limit 2 when pods need IMDS; eksctl and CloudFormation nodes enable v1 and v2 with hop limit 2 | [Amazon EKS Best Practices: IAM](https://docs.aws.amazon.com/eks/latest/best-practices/identity-and-access-management.html) | Verified |
| AL2023 AMIs require IMDSv2 with hop limit 2 by default | [Amazon Linux 2023 User Guide: IMDSv2](https://docs.aws.amazon.com/linux/al2023/ug/imdsv2.html) | Verified |
| `MetadataNoToken`, `MetadataNoTokenRejected`, condition keys, account enforcement | [EC2 User Guide: transition to IMDSv2](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/instance-metadata-transition-to-version-2.html) | Verified |
| botocore falls back on token read timeout; 1 s timeout, 1 attempt | botocore 1.44.19 `utils.py`, read and run by us | Verified (our test) |
| Field ranges, launch template default 1, account `-1` = no preference, AMI and account precedence | EC2 API model in botocore 1.44.19 (`data/ec2/2016-11-15/service-2.json`) | Verified |
| Hop counts needed per namespace depth | Our Linux netns lab, 7 Dec 2026 | Qualified (model, not EC2) |
| `hostNetwork` pods are not blocked by hop limit 1 | Inference from TTL behaviour and lab "host" row | Qualified |
