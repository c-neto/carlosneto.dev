---
tags: istio, kubernetes, certification, exam-revision
date: "2026-12-27"
category: Kubernetes
author: Carlos Neto
title: "ICA Revision: The Istio Certified Associate Exam, Domain by Domain"
description: "My revision notes for the Istio Certified Associate (ICA) exam, one section per domain, from canary upgrades and VirtualServices to mTLS and istioctl troubleshooting, with exam cues and the questions I asked."
myst:
  html_meta:
    description: "My revision notes for the Istio Certified Associate (ICA) exam, one section per domain, from canary upgrades and VirtualServices to mTLS and istioctl troubleshooting, with exam cues and the questions I asked."
og:title: "ICA Revision: The Istio Certified Associate Exam, Domain by Domain"
og:description: "My revision notes for the Istio Certified Associate (ICA) exam, one section per domain, from canary upgrades and VirtualServices to mTLS and istioctl troubleshooting, with exam cues and the questions I asked."
---

*__Publication Date:__ 2026/12/27*

---

# ICA Revision: The Istio Certified Associate Exam, Domain by Domain

This blog post covers my revision for the Istio Certified Associate (ICA) exam, with a short summary of every exam domain plus its key takeaways, examples, an animated diagram, a cheat sheet of exam cues, and the questions and answers that came up while I studied.

```{toc}
```

(ica-installation)=
## Installation, Upgrade and Configuration (20%)

> *Revisions Let Two Control Planes Run Side by Side During an Upgrade*

[Istio](https://istio.io/latest/docs/overview/what-is-istio/) is a service mesh. It moves traffic control, mTLS, and telemetry between services out of the application code and into proxies managed by a control plane, `istiod`. The ICA is a hands-on exam, with no AI and no Google, just a terminal and the Istio documentation, which is how I passed it.

The data plane runs in one of two modes. In **sidecar** mode, an Envoy proxy is injected into every pod. In **[ambient](https://istio.io/latest/docs/ambient/overview/)** mode, a `ztunnel` DaemonSet handles L4 and mTLS per node, and an optional **waypoint** proxy handles L7 per namespace or service, so pods run without sidecars.

`istioctl install` installs Istio from a [profile](https://istio.io/latest/docs/setup/additional-setup/config-profiles/), such as `default`, `demo`, `minimal`, or `ambient`, customized with `--set` or an `IstioOperator` file. [Helm](https://istio.io/latest/docs/setup/install/helm/) installs the same pieces as charts, `base`, `istiod`, and `gateway`, plus `cni` and `ztunnel` for ambient.

A namespace joins the mesh with a label. Sidecars only reach pods created after it, so existing pods need a restart.

```bash
istioctl install --set profile=default --set meshConfig.accessLogFile=/dev/stdout -y   # Envoy access logs
k label namespace shop istio-injection=enabled                                         # sidecar mode, default revision
k label namespace shop istio.io/rev=1-27                                               # sidecar mode, a specific revision
k label namespace shop istio.io/dataplane-mode=ambient                                 # ambient mode, no restart needed
k rollout restart deployment -n shop                                                   # sidecars only reach new pods
```

A [canary upgrade](https://istio.io/latest/docs/setup/upgrade/canary/) installs the new version as a second **revision**, such as `--revision 1-27`, next to the old one. Namespaces move to it by changing their `istio.io/rev` label and restarting pods, and the old revision is removed at the end. **Revision tags**, such as `prod`, point to a revision, so namespaces keep one label while the tag moves. An in-place upgrade replaces the control plane directly with `istioctl upgrade`.

[`meshConfig`](https://istio.io/latest/docs/reference/config/istio.mesh.v1alpha1/) holds mesh-wide settings, such as access logs and `outboundTrafficPolicy`, which is `ALLOW_ANY` by default and `REGISTRY_ONLY` to block hosts not known to the mesh.

**Draw It For Me**

<TODO>

**Key Takeaways**

- `istiod` is the control plane, and the data plane is sidecars or ambient's ztunnel and waypoints.
- Profiles set what `istioctl install` deploys, and Helm installs the same pieces as charts.
- A namespace label adds workloads to the mesh, and sidecars need a pod restart.
- Canary upgrades run two revisions side by side, and tags let namespaces move without relabeling.
- `outboundTrafficPolicy` is `ALLOW_ANY` by default, and `REGISTRY_ONLY` blocks unknown hosts.

**Exam Cue**

| Exam cue | What to remember |
| --- | --- |
| Control plane | `istiod`, in `istio-system` |
| Profiles | `default`, `demo`, `minimal`, `ambient`, `empty`, `remote` |
| Profile with an egress gateway and high tracing | `demo` |
| Sidecar injection label | `istio-injection=enabled` |
| Revision label | `istio.io/rev=<revision>`, and remove `istio-injection` |
| Ambient label | `istio.io/dataplane-mode=ambient` |
| Existing pods after enabling injection | Restart them |
| Skip injection for one pod | `sidecar.istio.io/inject: "false"` |
| Canary upgrade | `istioctl install --revision 1-27`, relabel, restart, remove the old revision |
| Revision tags | `istioctl tag set prod --revision 1-27` |
| Check before installing or upgrading | `istioctl x precheck` |
| Helm charts | `base`, `istiod`, `gateway`, plus `cni` and `ztunnel` for ambient |
| Access logs | `meshConfig.accessLogFile=/dev/stdout` |
| Block unknown external hosts | `outboundTrafficPolicy.mode: REGISTRY_ONLY` |

**My Doubts**

<TODO>

(ica-traffic)=
## Traffic Management (35%)

> *VirtualServices Route, DestinationRules Shape, and ServiceEntries Add Hosts*

Traffic management is controlling how requests move between services without changing them. A [VirtualService](https://istio.io/latest/docs/reference/config/networking/virtual-service/) says where a request goes, by host, path, headers, and weight. A [DestinationRule](https://istio.io/latest/docs/reference/config/networking/destination-rule/) says how it's delivered once there, with subsets, load balancing, connection limits, and TLS.

An Istio [Gateway](https://istio.io/latest/docs/reference/config/networking/gateway/) configures the ports, hosts, and TLS of an ingress or egress gateway, and a VirtualService bound to it routes the traffic. Istio also supports the Kubernetes [Gateway API](https://istio.io/latest/docs/tasks/traffic-management/ingress/gateway-api/), which ambient waypoints use.

Let's see the routing resources together in practice.

```yaml
apiVersion: networking.istio.io/v1
kind: Gateway
metadata:
  name: public
  namespace: shop
spec:
  selector:
    istio: ingressgateway              # the gateway pods this applies to
  servers:
    - port: {number: 443, name: https, protocol: HTTPS}
      hosts: ["shop.example.com"]
      tls:
        mode: SIMPLE                   # terminates TLS at the gateway
        credentialName: shop-cert      # a Secret in the gateway's namespace
---
apiVersion: networking.istio.io/v1
kind: VirtualService
metadata:
  name: reviews
  namespace: shop
spec:
  hosts: ["reviews"]                   # the destination as the client calls it
  gateways: ["public", "mesh"]         # mesh applies it to sidecars too
  http:
    - match:
        - headers:
            end-user: {exact: tester}
      route:
        - destination: {host: reviews, subset: v2}
    - route:
        - destination: {host: reviews, subset: v1}
          weight: 90                   # canary split
        - destination: {host: reviews, subset: v2}
          weight: 10
      timeout: 2s
      retries: {attempts: 3, perTryTimeout: 500ms, retryOn: 5xx}
      fault:
        delay: {fixedDelay: 5s, percentage: {value: 10}}   # HTTP only
      # mirror: {host: reviews, subset: v3}               # copies traffic, ignores responses
---
apiVersion: networking.istio.io/v1
kind: DestinationRule
metadata:
  name: reviews
  namespace: shop
spec:
  host: reviews
  trafficPolicy:
    loadBalancer: {simple: LEAST_REQUEST}
    connectionPool:
      http: {http1MaxPendingRequests: 1, maxRequestsPerConnection: 1}   # circuit breaker limits
    outlierDetection:
      consecutive5xxErrors: 3          # ejects a pod after three errors
      interval: 10s
      baseEjectionTime: 30s
  subsets:
    - name: v1
      labels: {version: v1}            # subsets are pod labels
    - name: v2
      labels: {version: v2}
```

A [ServiceEntry](https://istio.io/latest/docs/reference/config/networking/service-entry/) adds a host to the mesh's registry, such as an external API, with `resolution` `DNS`, `STATIC`, or `NONE`, so VirtualServices and DestinationRules can apply to it. A [WorkloadEntry](https://istio.io/latest/docs/reference/config/networking/workload-entry/) adds a VM as an endpoint. The [Sidecar](https://istio.io/latest/docs/reference/config/networking/sidecar/) resource limits which hosts a proxy knows, which cuts memory in large meshes.

[Fault injection](https://istio.io/latest/docs/tasks/traffic-management/fault-injection/) adds delays or aborts to test resilience, and [circuit breaking](https://istio.io/latest/docs/tasks/traffic-management/circuit-breaking/) comes from `connectionPool` limits and `outlierDetection`. Both work on HTTP, so the proxy has to see the HTTP traffic. In ambient mode, every L7 feature here needs a waypoint.

**Draw It For Me**

<TODO>

**Key Takeaways**

- A VirtualService decides where a request goes, and a DestinationRule decides how it's delivered.
- Subsets are pod labels, declared in the DestinationRule and used in the VirtualService.
- Timeouts, retries, faults, and mirroring live in the VirtualService, and circuit breaking in the DestinationRule.
- A ServiceEntry adds external hosts to the registry, and a WorkloadEntry adds VMs.
- L7 features need the proxy to see HTTP, and ambient mode needs a waypoint for them.

**Exam Cue**

| Exam cue | What to remember |
| --- | --- |
| Route by header or weight | VirtualService |
| Subsets, load balancing, connection limits | DestinationRule |
| Subset not found (503) | The VirtualService uses a subset the DestinationRule doesn't declare |
| Apply a VirtualService to a gateway and sidecars | `gateways: [<gateway>, mesh]` |
| Gateway TLS certificate | `credentialName`, a Secret in the gateway's namespace |
| Delay or abort requests | `fault.delay` or `fault.abort` in the VirtualService |
| Timeout and retries | `timeout` and `retries` in the VirtualService |
| Copy traffic to another version | `mirror`, with `mirrorPercentage` |
| Circuit breaker | `connectionPool` and `outlierDetection` in the DestinationRule |
| External API in the mesh | ServiceEntry with `location: MESH_EXTERNAL` |
| ServiceEntry resolution | `DNS`, `STATIC` (with `endpoints`), `NONE` |
| VM in the mesh | WorkloadEntry |
| Limit what a proxy sees | Sidecar resource, `egress.hosts` |
| L7 routing in ambient | A waypoint, `istioctl waypoint apply -n shop` |
| Use a waypoint | `istio.io/use-waypoint` label on the namespace or service |

**My Doubts**

> **How do I add a delay to the traffic between two pods if my pod calls the other one by IP?**
> *A VirtualService matches by the host the client calls, so a rule written for the Service name doesn't catch traffic sent straight to a pod IP. Calling the Service name fixes it. Otherwise, a ServiceEntry with `resolution: STATIC`, the IP in `addresses`, and the pod in `endpoints` gives that IP a host the VirtualService can match. The delay is an HTTP fault, so it only works on plain HTTP, and in ambient mode only through a waypoint.*

> **Why doesn't my VirtualService delay apply to the OpenSearch coordinating Service, which uses HTTPS with a self-signed certificate?**
> *Because the application encrypts the traffic itself, so the proxy only sees TLS bytes and passes them through without reading the HTTP requests. An HTTP fault needs plain HTTP at the proxy, or TLS terminated there. The TLS connection error doesn't come from Istio's mTLS either, as the next answer explains.*

> **If I set `PeerAuthentication` to `mtls: DISABLE`, does the HTTPS error go away?**
> *No. `PeerAuthentication` only controls the mTLS Istio adds between proxies. It doesn't turn off the application's own HTTPS, and it doesn't make anything trust a self-signed certificate. Those are two separate TLS layers.*

(ica-security)=
## Securing Workloads (25%)

> *PeerAuthentication Turns on mTLS, and AuthorizationPolicy Decides Who Gets In*

Securing workloads is proving who each workload is and deciding what it may call. `istiod` acts as a certificate authority and gives every workload an X.509 certificate with a [SPIFFE](https://spiffe.io/) identity, `spiffe://cluster.local/ns/<namespace>/sa/<serviceaccount>`, so the identity comes from the ServiceAccount, not the IP.

[PeerAuthentication](https://istio.io/latest/docs/reference/config/security/peer_authentication/) sets the mTLS mode between proxies. **PERMISSIVE**, the default, accepts mTLS and plain text, **STRICT** accepts only mTLS, and **DISABLE** turns it off. A policy in `istio-system` applies to the whole mesh, one in a namespace to that namespace, and one with a `selector` to specific workloads, with the most specific winning.

[RequestAuthentication](https://istio.io/latest/docs/reference/config/security/request_authentication/) validates end-user JWTs against an issuer's `jwksUri`. It rejects invalid tokens but lets requests without a token through, so an AuthorizationPolicy with `requestPrincipals` is what makes the token required.

[AuthorizationPolicy](https://istio.io/latest/docs/reference/config/security/authorization-policy/) allows or denies requests by source, operation, and conditions. `CUSTOM` policies are evaluated first, then `DENY`, then `ALLOW`. Once any `ALLOW` policy selects a workload, requests that match none of them are denied. Let's see one in practice.

```yaml
apiVersion: security.istio.io/v1
kind: PeerAuthentication
metadata:
  name: default
  namespace: shop
spec:
  mtls:
    mode: STRICT                                   # PERMISSIVE by default
---
apiVersion: security.istio.io/v1
kind: AuthorizationPolicy
metadata:
  name: orders-allow-web
  namespace: shop
spec:
  selector:
    matchLabels: {app: orders}                     # without it, the whole namespace
  action: ALLOW                                    # DENY, CUSTOM, AUDIT
  rules:
    - from:
        - source:
            principals: ["cluster.local/ns/shop/sa/web"]   # needs mTLS, no spiffe:// prefix
            # namespaces: ["shop"]
            # requestPrincipals: ["https://issuer.example.com/*"]   # requires a JWT
      to:
        - operation:
            methods: ["GET", "POST"]
            paths: ["/orders/*"]
      when:
        - key: request.headers[x-tenant]
          values: ["acme"]
```

An `ALLOW` policy with an empty `spec` denies everything in its scope, and one with `rules: [{}]` allows everything. In ambient mode, ztunnel enforces L4 rules such as principals and ports, while paths, methods, and headers need a waypoint.

**Draw It For Me**

<TODO>

**Key Takeaways**

- Each workload's identity is a SPIFFE ID built from its namespace and ServiceAccount.
- PeerAuthentication is PERMISSIVE by default, and STRICT accepts only mTLS.
- RequestAuthentication rejects bad JWTs but allows missing ones, until an AuthorizationPolicy requires them.
- AuthorizationPolicies run CUSTOM, then DENY, then ALLOW.
- `principals` needs mTLS and takes the identity without `spiffe://`.

**Exam Cue**

| Exam cue | What to remember |
| --- | --- |
| Workload identity | `spiffe://<trust-domain>/ns/<ns>/sa/<sa>` |
| `principals` format | `cluster.local/ns/<ns>/sa/<sa>`, without `spiffe://` |
| Default mTLS mode | `PERMISSIVE` |
| Only mTLS | `STRICT` |
| Mesh-wide policy | In the root namespace, `istio-system` |
| Policy precedence | Workload, then namespace, then mesh |
| Plain-text client against STRICT | Connection reset |
| Validate JWTs | RequestAuthentication with `issuer` and `jwksUri` |
| "RequestAuthentication requires a token" | False. Requests without a token pass until an AuthorizationPolicy requires `requestPrincipals` |
| Evaluation order | `CUSTOM`, `DENY`, `ALLOW` |
| Deny all in a namespace | `AuthorizationPolicy` with an empty `spec` |
| Allow all | `rules: [{}]` |
| Source by identity | `from.source.principals`, requires mTLS |
| L7 policy in ambient | Needs a waypoint. ztunnel enforces L4 only |
| Certificate lifetime | 24h by default, rotated by the proxy |

**My Doubts**

> **Why use SPIFFE?**
> *Because it gives every workload an identity that doesn't depend on its IP. The ID, built from the namespace and ServiceAccount, goes inside the X.509 certificate, so mTLS proves which workload is talking, and authorization policies can trust that name. It's an open standard, so other systems understand the same identity.*

> **Can I omit the `spiffe://` prefix?**
> *In an AuthorizationPolicy, you have to. The `principals` field takes `cluster.local/ns/hello/sa/default`, and Istio compares it with the identity from the peer's certificate, `spiffe://cluster.local/ns/hello/sa/default`. If the policy doesn't need to restrict by identity, leave `principals` out entirely.*

(ica-troubleshooting)=
## Troubleshooting (20%)

> *istioctl Shows What the Proxy Actually Received*

Troubleshooting Istio is comparing what you configured with what each proxy actually received. Most problems are a namespace without injection, a port without a protocol, a subset that doesn't exist, or an mTLS mode one side doesn't speak, and `istioctl` finds each of them.

[`istioctl analyze`](https://istio.io/latest/docs/reference/commands/istioctl/#istioctl-analyze) checks the configuration for mistakes, such as a VirtualService pointing to a missing Gateway. `istioctl proxy-status` shows whether each proxy is `SYNCED` with `istiod`, and `istioctl proxy-config` shows a proxy's listeners, routes, clusters, endpoints, and certificates.

Istio detects the protocol from the Service port name (`http-`, `grpc-`, `tcp-`) or `appProtocol`. A port detected as TCP skips every HTTP rule, which is a common reason a VirtualService is ignored. The Envoy access log shows response flags, such as `UH` for no healthy upstream, `NR` for no route, and `UF` for an upstream connection failure.

```bash
istioctl analyze -n shop                                     # configuration mistakes
istioctl proxy-status                                        # SYNCED or STALE per proxy
istioctl proxy-config routes deploy/web -n shop              # routes the proxy received
istioctl proxy-config clusters deploy/web -n shop --fqdn reviews.shop.svc.cluster.local
istioctl proxy-config endpoints deploy/web -n shop           # healthy endpoints per cluster
istioctl proxy-config secret deploy/web -n shop              # mTLS certificates
istioctl x describe pod web-6d8f9 -n shop                    # which rules apply to a pod
k logs deploy/web -n shop -c istio-proxy                     # Envoy access log and errors
k logs -n istio-system ds/ztunnel                            # ambient L4 traffic
```

**Draw It For Me**

<TODO>

**Key Takeaways**

- `istioctl analyze` finds configuration mistakes before traffic does.
- `proxy-status` shows sync with `istiod`, and `proxy-config` shows what a proxy received.
- Port names or `appProtocol` decide whether HTTP rules apply.
- Envoy response flags in the access log point to the failure.
- In ambient mode, ztunnel logs show L4 traffic.

**Exam Cue**

| Exam cue | What to remember |
| --- | --- |
| Validate configuration | `istioctl analyze` |
| Proxy out of sync | `istioctl proxy-status` shows `STALE` |
| What a proxy received | `istioctl proxy-config listeners`, `routes`, `clusters`, `endpoints`, `secret` |
| Rules applied to a pod | `istioctl x describe pod` |
| Pod has one container | Not injected. Check the namespace label and restart |
| VirtualService ignored | Port detected as TCP. Name it `http-...` or set `appProtocol` |
| 503 with `UH` | No healthy upstream |
| 503 with `NR` | No route configured |
| 503 after STRICT | A client without a sidecar sends plain text |
| Proxy logs | `kubectl logs <pod> -c istio-proxy` |
| Proxy log level | `istioctl proxy-config log <pod> --level debug` |

**My Doubts**

<TODO>

(ica-ports)=
## Extra: Istio Ports Cheatsheet

The default ports the exam asks about:

| Port | What listens |
| --- | --- |
| 15001 | Envoy outbound traffic |
| 15006 | Envoy inbound traffic |
| 15000 | Envoy admin, localhost only |
| 15020<br>15090 | Merged Prometheus metrics, Envoy metrics |
| 15021 | Health checks |
| 15008 | HBONE, ambient mTLS tunnel |
| 15010<br>15012 | istiod xDS, plain text and TLS |
| 15014 | istiod monitoring |
| 15017 | istiod webhooks |

## References

- [Istio Certified Associate (ICA) (Linux Foundation)](https://training.linuxfoundation.org/certification/istio-certified-associate-ica/)
- [Prep Course Istio Certified Associate (ICA) (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Istio-Certified-Associate-ICA-Certification/index)
- [ICA Overview (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Istio-Certified-Associate-ICA-Certification/Introduction/Demo-ICA-Overview/page)
- [KodeKloud Notes MCP Server (KodeKloud)](https://notes.kodekloud.com/mcp)
- [Ambient Mesh (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Istio-Certified-Associate-ICA-Certification/Introduction/Ambient-Mesh/page)
- [Demo Canary Release Istio Upgrade (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Istio-Certified-Associate-ICA-Certification/Installation-Configuration/Demo-Canary-Release-Istio-Upgrade/page)
- [Virtual Services (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Istio-Certified-Associate-ICA-Certification/Traffic-Management/Virtual-Services/page)
- [Destination Rules (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Istio-Certified-Associate-ICA-Certification/Traffic-Management/Destination-Rules/page)
- [Service Entries (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Istio-Certified-Associate-ICA-Certification/Traffic-Management/Service-Entries/page)
- [Fault Injection (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Istio-Certified-Associate-ICA-Certification/Traffic-Management/Fault-Injection/page)
- [Authentication (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Istio-Certified-Associate-ICA-Certification/Securing-Workloads/Authentication/page)
- [Authorization (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Istio-Certified-Associate-ICA-Certification/Securing-Workloads/Authorizaton/page)
- [Tips and Tricks (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Istio-Certified-Associate-ICA-Certification/Troubleshooting/Tips-Tricks/page)
- [Canary Upgrades (Istio)](https://istio.io/latest/docs/setup/upgrade/canary/)
- [Ambient Mode Overview (Istio)](https://istio.io/latest/docs/ambient/overview/)
- [Virtual Service (Istio)](https://istio.io/latest/docs/reference/config/networking/virtual-service/)
- [Destination Rule (Istio)](https://istio.io/latest/docs/reference/config/networking/destination-rule/)
- [Service Entry (Istio)](https://istio.io/latest/docs/reference/config/networking/service-entry/)
- [Peer Authentication (Istio)](https://istio.io/latest/docs/reference/config/security/peer_authentication/)
- [Authorization Policy (Istio)](https://istio.io/latest/docs/reference/config/security/authorization-policy/)
- [Protocol Selection (Istio)](https://istio.io/latest/docs/ops/configuration/traffic-management/protocol-selection/)
- [Ports Used by Istio (Istio)](https://istio.io/latest/docs/ops/deployment/application-requirements/#ports-used-by-istio)
- [Debugging Envoy and Istiod (Istio)](https://istio.io/latest/docs/ops/diagnostic-tools/proxy-cmd/)

---

> *I'm Carlos Neto, and this blog is where I share my experiences and open source contributions. More about me on [my home page](/index.md). If you have questions or a different approach, contact me on [LinkedIn](https://www.linkedin.com/in/c-neto/).*

---

```{raw} html
<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@graph": [
    {
      "@type": "BlogPosting",
      "headline": "ICA Revision: The Istio Certified Associate Exam, Domain by Domain",
      "description": "My revision notes for the Istio Certified Associate (ICA) exam, one section per domain, from canary upgrades and VirtualServices to mTLS and istioctl troubleshooting, with exam cues and the questions I asked.",
      "datePublished": "2026-12-27",
      "inLanguage": "en",
      "url": "https://carlosneto.dev/blog/2026/2026-12-27-ica-revision/",
      "mainEntityOfPage": "https://carlosneto.dev/blog/2026/2026-12-27-ica-revision/",
      "keywords": ["Istio", "ICA", "Istio Certified Associate", "Service Mesh", "Certification"],
      "author": {"@id": "https://carlosneto.dev/#person"}
    },
    {
      "@type": "Person",
      "@id": "https://carlosneto.dev/#person",
      "name": "Carlos Neto",
      "url": "https://carlosneto.dev/",
      "sameAs": ["https://www.linkedin.com/in/c-neto/", "https://github.com/c-neto"]
    },
    {
      "@type": "BreadcrumbList",
      "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": "https://carlosneto.dev/"},
        {"@type": "ListItem", "position": 2, "name": "Blog", "item": "https://carlosneto.dev/blog/"},
        {"@type": "ListItem", "position": 3, "name": "ICA Revision: The Istio Certified Associate Exam, Domain by Domain"}
      ]
    }
  ]
}
</script>
```
