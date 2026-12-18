---
tags: cilium, ebpf, certification
date: "2026-12-17"
category: Kubernetes
author: Carlos Neto
title: "CCA Revision: The Cilium Certified Associate Exam, Domain by Domain"
description: "My revision notes for the Cilium Certified Associate (CCA) exam, one section per domain, from architecture and policy to Cluster Mesh and BGP, with exam cues and the questions I asked."
myst:
  html_meta:
    description: "My revision notes for the Cilium Certified Associate (CCA) exam, one section per domain, from architecture and policy to Cluster Mesh and BGP, with exam cues and the questions I asked."
og:title: "CCA Revision: The Cilium Certified Associate Exam, Domain by Domain"
og:description: "My revision notes for the Cilium Certified Associate (CCA) exam, one section per domain, from architecture and policy to Cluster Mesh and BGP, with exam cues and the questions I asked."
---

*__Publication Date:__ 2026/12/17*

---

# CCA Revision: The Cilium Certified Associate Exam, Domain by Domain

This blog post covers my revision of the eight Cilium Certified Associate (CCA) exam domains, each with an animated summary, a table of the exam cues worth memorizing, and the questions that came up while studying, ending with the Cilium commands and ports worth knowing.

__Table of Contents:__
- [Architecture - 20%](#cca-architecture)
- [Network Policy - 18%](#cca-network-policy)
- [Service Mesh - 16%](#cca-service-mesh)
- [Network Observability - 10%](#cca-network-observability)
- [Installation and Configuration - 10%](#cca-installation)
- [Cluster Mesh - 10%](#cca-cluster-mesh)
- [eBPF - 10%](#cca-ebpf)
- [BGP and External Networking - 6%](#cca-bgp)
- [Extra: Commands and Ports](#cca-commands)
- [Extra: Annotations and Labels](#cca-annotations)

(cca-architecture)=
## Architecture: The Agent Programs the Kernel, and Identity Replaces the IP

Cilium is a CNI plugin that implements the Kubernetes [network model](https://kubernetes.io/docs/concepts/services-networking/#the-kubernetes-network-model) with eBPF, running networking, security, and observability inside the kernel. Its policies follow pod identities instead of IPs, which keeps them fast at scale. It also brings kube-proxy replacement, L7 policies, Hubble, a sidecarless service mesh, Gateway API, encryption, BGP, and Cluster Mesh.

The agent is a DaemonSet, one pod per node. It watches the kube-apiserver, loads eBPF programs, writes BPF maps, assigns pod IPs and identities, configures Envoy over xDS, and hosts the Hubble server. Each agent publishes its node, pods, and identities as CRDs (`CiliumNode`, `CiliumEndpoint`, `CiliumIdentity`), and the other agents read them to learn where every pod lives and which identity it has. An optional etcd kvstore can hold this data instead. The operator is a Deployment (two replicas by default) for cluster-wide work such as IPAM, identity cleanup, CRDs, and Cluster Mesh, and stays out of the traffic path. eBPF handles L3/L4 and Envoy only L7, running as the `cilium-envoy` DaemonSet ([the default](https://github.com/cilium/cilium/blob/main/install/kubernetes/cilium/values.yaml)) or inside the agent, never per pod.

Each node gets a slice of the Pod CIDR and assigns IPs to its own pods. In the default cluster-pool mode, the operator splits the slices and records them in `CiliumNode`. In kubernetes (host-scope) mode, kube-controller-manager does it (`--allocate-node-cidrs`) and writes `Node.spec.podCIDR`. Other modes include multi-pool, CRD-backed, AWS ENI, and Azure. The IPAM mode shouldn't change on a running cluster.

The [routing mode](https://docs.cilium.io/en/stable/network/concepts/routing/) decides how a packet crosses nodes. The default tunnel mode wraps the pod's packet in another one between node IPs, so the network only needs to know the nodes. VXLAN uses UDP 8472 and Geneve uses UDP 6081, and the roughly 50 bytes of overhead lower the MTU. Native routing (`routingMode: native` plus `ipv4NativeRoutingCIDR`) skips the envelope and `cilium_vxlan`, though eBPF still does DNAT, conntrack, and policy. The network then needs routes to the pod ranges, from static routes, BGP, or `autoDirectNodeRoutes` on a shared L2 network.

[BIG TCP](https://docs.cilium.io/en/stable/operations/performance/tuning/) lets the network stack build larger GSO (transmit) and GRO (receive) packets, so the stack runs fewer times for the same data. It doesn't need a bigger MTU, because the large packets only exist inside the host. It does need kernel 5.19 for IPv6 or 6.3 for IPv4, a supported NIC driver (mlx4, mlx5, or ice), eBPF host routing, kube-proxy replacement, eBPF masquerading, and no tunneling or encryption. `enableIPv6BIGTCP` or `enableIPv4BIGTCP` turns it on, and the pods have to restart.

Cilium runs alongside kube-proxy by default (`kubeProxyReplacement: false`). [Replacing kube-proxy](https://docs.cilium.io/en/stable/network/kubernetes/kubeproxy-free/) takes `kubeProxyReplacement: true`, `k8sServiceHost` and `k8sServicePort` (without kube-proxy, Cilium has no other way to find the kube-apiserver), and deleting the kube-proxy DaemonSet and ConfigMap. `cilium-dbg status` then shows `KubeProxyReplacement: True`, and Services become eBPF hash lookups instead of iptables' sequential rules. For more on how Services and kube-proxy work, see [Back to Basics: How Kubernetes Services Work](/blog/2026/2026-12-13-kubernetes-services.md).

An **endpoint** is a pod, with its own IP and ID (`cilium endpoint list`). An **identity** is a number per set of labels that also takes the namespace, service account, and cluster into account (`cilium identity list`). Pods with the same labels share an identity, so a new pod brings a new IP but an existing identity. No policy changes, and only a new ipcache entry appears.

In the packet walk, the pod's packet leaves through the veth pair (`eth0` in the pod, `lxc...` on the node), with the default route pointing to `cilium_host`. eBPF on the lxc DNATs the Service IP to a pod IP, records it in conntrack, and finds that pod's node and identity in `cilium_ipcache`. For another node, the packet goes out through `cilium_vxlan` and `eth0`, and on arrival eBPF unwraps it, checks policy, and finds the pod's lxc in `cilium_lxc`. On the way back, conntrack on the source node reverses the NAT. I needed a whole post to follow this path. For more details, see [Cilium: A Deep Dive into Packet Flow in Kubernetes](/blog/2026/2026-12-10-cilium-packet-flow.md).

```{animation} /_static/2026/2026-12-17/cca-revision-architecture/
Animated revision of the Architecture domain across two nodes. The cilium-agent DaemonSet watches the kube-apiserver and loads eBPF on each node, with one cilium-envoy per node for L7. The operator splits the Pod CIDR and records each node's slice in CiliumNode. The agent gives each pod an IP and an identity from its labels, and shares them through CRDs by default or an optional etcd kvstore. A second pod with the same labels gets the same identity and only adds an ipcache entry. A packet from the frontend pod reaches lxc, where eBPF swaps the Service IP for the backend pod IP, notes it in conntrack, and finds Node 2 in cilium_ipcache. In tunnel mode, cilium_vxlan wraps it in UDP 8472 and Node 2 unwraps it, checks policy by identity, and finds the pod in cilium_lxc. In native routing, the packet crosses without an envelope and the network needs routes to the Pod CIDRs. kubeProxyReplacement true lets eBPF replace kube-proxy with hash lookups. Finally, BIG TCP builds larger GSO and GRO packets inside the host, which needs native routing, kube-proxy replacement, eBPF masquerading, and no encryption
```

**Key Takeaways**

- The agent, a DaemonSet, loads eBPF on every node. The operator, a Deployment, splits the Pod CIDR into `CiliumNode` slices, and one `cilium-envoy` per node handles L7.
- Pods with the same labels share an identity, so policy follows labels instead of IPs.
- On the way out, eBPF on the lxc does the Service DNAT, records it in conntrack, and finds the destination node and identity in `cilium_ipcache`.
- Tunnel mode wraps the packet in VXLAN on UDP 8472, while native routing sends it as is and needs routes to the Pod CIDRs.
- `kubeProxyReplacement: true` moves Services from iptables to eBPF hash lookups.

**Exam Cue**

| Exam cue | What to remember |
| --- | --- |
| Who loads the eBPF programs | The agent, a DaemonSet. The operator is a Deployment |
| L3/L4 versus L7 | eBPF handles L3/L4, Envoy handles L7, with one Envoy per node |
| Default IPAM | cluster-pool, run by the operator, recorded in `CiliumNode` |
| Default routing | VXLAN tunnel on UDP 8472. Geneve uses 6081. Native routing needs routes in the network |
| `kubeProxyReplacement` default | `false`. Replacing kube-proxy requires `k8sServiceHost` and `k8sServicePort` |
| Where identity comes from | Labels, not the IP |
| `cilium_lxc` versus `cilium_ipcache` | `cilium_lxc` says how to reach a local pod. `cilium_ipcache` says which node an IP lives on and its identity |
| No CNI installed | Pods get no IP and nodes stay `NotReady` |
| Where Envoy runs | The `cilium-envoy` DaemonSet by default, or embedded in the agent. Never one per pod |
| Who talks to the Kubernetes etcd | Only the kube-apiserver. The agent watches the kube-apiserver, and only reads an etcd of its own (kvstore or Cluster Mesh) when one is configured |
| Endpoint versus identity | An endpoint is a pod (`cilium endpoint list`). An identity is a number per label set (`cilium identity list`) |
| Tunnel overhead | About 50 bytes per packet, which lowers the MTU |
| Native routing settings | `routingMode: native` and `ipv4NativeRoutingCIDR`. `autoDirectNodeRoutes` on a shared L2 network |
| BPF maps after a restart | Pinned under `/sys/fs/bpf`. They survive an agent restart, not a node reboot |
| Agent down | Existing traffic keeps flowing. New pods get no network and policy changes aren't applied |
| Operator down | Networking keeps working, but a new node gets no Pod CIDR range |
| What the agent does | Loads eBPF, gives pods IPs from its node's range, allocates identities, and publishes its state to the data store |
| Data store | CRDs by default. An etcd kvstore is optional |
| BIG TCP | Larger GSO and GRO packets inside the host. No MTU change. Kernel 5.19 (IPv6) or 6.3 (IPv4), no tunnel or encryption |

**My Doubts**

> **Does Cilium compete with Istio?**
> *Only at the service mesh layer. Istio isn't a CNI, so it can run on top of Cilium.*

> **Does kube-proxy resolve DNS?**
> *No. kube-proxy only makes a ClusterIP reach a pod. CoreDNS resolves names, and the kubelet points the pod's `/etc/resolv.conf` at CoreDNS.*

> **Does the agent read the Kubernetes etcd?**
> *No. It watches the kube-apiserver, and only the kube-apiserver talks to that etcd. The agent connects to an etcd of its own only when one is configured, either the optional kvstore or the clustermesh-apiserver's.*

> **Do BPF maps live on disk, and do they survive a reboot?**
> *They live in kernel memory, pinned under `/sys/fs/bpf`, a pseudo filesystem like `/proc`. They survive an agent restart but not a reboot, and the agent rebuilds them from the kube-apiserver when it starts.*

> **If the agent goes down, does networking stop?**
> *Existing traffic keeps flowing, because programs and maps stay in the kernel. New pods get no network, and policy changes aren't applied. The operator keeps a taint on a node until its agent is ready, so pods don't land there without networking.*

> **Do I need the operator if the agent already runs everywhere?**
> *Yes, for what no single node should decide alone, such as splitting IP ranges, cleaning up identities, and Cluster Mesh. The operator gives each node a range, and the agent gives each pod its IP. If the operator goes down, networking continues, but a new node gets no range.*

> **What is the agent responsible for? Does it assign IPs and publish to the kvstore?**
> *Yes to both. The agent gives each pod an IP from its node's range, loads the eBPF programs, allocates identities, and publishes its node, endpoints, and identities to the data store. That store is the CRDs by default, and an etcd kvstore only when one is configured. Splitting the ranges between nodes and cleaning up identities is the operator's job.*

> **Is an endpoint the same as an EndpointSlice?**
> *No. An EndpointSlice lists the pods behind a Service. A CiliumEndpoint exists for every pod and holds its identity and policy state.*

> **Does the identity decide where the packet goes?**
> *No. Routing uses the IP to decide where it goes, and policy uses the identity to decide whether it may pass. eBPF does both.*

> **In tunnel mode, why doesn't the lxc wrap the packet itself?**
> *eBPF on the lxc picks the destination and writes the node IP in the skb metadata, which never leaves the node. `cilium_vxlan` then builds the envelope with the kernel's tunnel code.*

> **Why is the envelope UDP if the application uses TCP?**
> *The pod's TCP travels intact inside UDP and still guarantees delivery. TCP inside TCP would make both layers retransmit at the same time.*

> **Is conntrack part of TCP, or skb metadata?**
> *Neither. It's a BPF map on the node that tracks TCP, UDP, and ICMP. eBPF on the lxc creates the entry on the way out, and eBPF on `cilium_vxlan` reads it on the way back.*

> **Does BIG TCP need a bigger MTU?**
> *No. The large packets only exist inside the host, and what goes on the wire still fits the normal MTU. It needs a recent kernel (5.19 for IPv6, 6.3 for IPv4), a supported NIC driver, kube-proxy replacement, eBPF host routing and masquerading, and no tunnel or encryption.*

(cca-network-policy)=
## Network Policy: Only Cilium's Own Policies Reach L7, DNS, and Deny Rules

By default, every pod talks to every pod, and policy is opt-in. A pod that no policy selects stays open. Once a policy selects it in one direction, ingress or egress, only what the policy allows passes in that direction. That's the `default` enforcement mode (`policyEnforcementMode`). `always` enforces policy on every endpoint even when no policy selects it, and `never` turns enforcement off.

There are three kinds of policy. The native NetworkPolicy is namespaced and limited to L3/L4, matching pod labels, namespaces, CIDRs, and ports. The CiliumNetworkPolicy (CNP) is also namespaced and adds L7 (HTTP, Kafka, DNS), FQDNs, entities, and deny rules. The CiliumClusterwideNetworkPolicy (CCNP) works like a CNP for the whole cluster and has no namespace in its metadata. The native policy has no L7, no DNS-based rule, no service account selector, no explicit deny, and no cluster scope, and it only supports TCP, UDP, and SCTP. It's simple on purpose, so any CNI can implement it. Cilium enforces it normally, but adds nothing to it.

This CNP protects a `backend` pod. It only accepts `GET` requests from the frontend, and it can resolve and reach one external API.

```yaml
apiVersion: cilium.io/v2
kind: CiliumNetworkPolicy
metadata:
  name: backend
  namespace: shop
spec:
  endpointSelector:
    matchLabels:
      app: backend
  ingress:
    - fromEndpoints:
        - matchLabels:
            app: frontend
      toPorts:
        - ports:
            - port: "80"
              protocol: TCP
          rules:
            http:
              - method: GET
                path: "/api/.*"
  egress:
    - toEndpoints:
        - matchLabels:
            "k8s:io.kubernetes.pod.namespace": kube-system
            "k8s:k8s-app": kube-dns
      toPorts:
        - ports:
            - port: "53"
              protocol: ANY
          rules:
            dns:
              - matchPattern: "*.example.com"
    - toFQDNs:
        - matchName: api.example.com
      toPorts:
        - ports:
            - port: "443"
              protocol: TCP
```

`endpointSelector` picks the pods the policy protects, like `podSelector` in the native policy. The ingress rule lets pods labeled `app: frontend` reach port 80, and its selector only sees the `shop` namespace. The `http` block inside `toPorts` turns it into an L7 rule, so Envoy lets `GET /api/...` through and answers anything else with a 403. No proxy starts for the policy. The agent sends the port's traffic to the Envoy that already runs on the node, and the L7 proxy is on by default (`l7Proxy: true`). L7 rules always sit inside `toPorts`, which is why every L7 rule needs a port. Besides `fromEndpoints` and `toEndpoints`, L3 rules can use `toServices`, `toCIDR` and `toCIDRSet` (with `except`), and `fromEntities` and `toEntities`, and `endPort` turns a port into a range.

Once a policy has an egress rule, it blocks every egress connection it doesn't allow, DNS included. So the first rule allows kube-dns on port 53 with `protocol: ANY`, and its `dns` rule lets Cilium see which IPs come back for `*.example.com`. `toFQDNs` depends on that. Resolving a name doesn't grant access, though, so the second rule allows `api.example.com` on port 443. The `k8s:` prefix is the label source. A key without a prefix matches any source (`any:`), so the prefix is optional, and any Kubernetes label can take it, such as `k8s:something.else: mateus`. The quotes are optional too, since YAML only splits a key on a colon followed by a space. `matchExpressions` with `operator: In` matches several namespaces.

```yaml
apiVersion: cilium.io/v2
kind: CiliumClusterwideNetworkPolicy
metadata:
  name: db-no-world
spec:
  endpointSelector:
    matchLabels:
      app: db
  ingress:
    - fromEntities:
        - all
  ingressDeny:
    - fromEntities:
        - world
```

A CCNP has no namespace in its metadata, so it selects `app: db` pods in every namespace. `ingress` allows every entity and `ingressDeny` blocks `world`, so traffic from outside the cluster is dropped even though `all` includes it, because deny always wins. Entities name places with no pod labels. `world` is everything outside the cluster, the same as `0.0.0.0/0`. `host` is the local node, and `remote-node` is any other node, including nodes of connected clusters, both with their host-network pods. `cluster` covers the local cluster's endpoints, `kube-apiserver` the API server, and `all` every known cluster plus `world`.

The agent turns all these selectors into identities and writes a policy map per endpoint (identity plus port), which eBPF checks on every packet. When a rule is L7, the map sends the traffic to the node's Envoy.

Policy audit mode evaluates the policies without dropping anything. In Hubble, what would have been denied shows up as `AUDITED`. It's a setting of Cilium or of an endpoint, not a field of the policy. For the whole cluster, set `policyAuditMode: true` in Helm and restart. For a single endpoint, run `cilium-dbg endpoint config <id> PolicyAuditMode=Enabled`, with no restart.

One cue from my notes turned out to be backwards when checked against the [Cilium documentation](https://docs.cilium.io/en/stable/security/policy/layer3/). In a native NetworkPolicy, `ingress: [{}]` allows all ingress. In a CNP, the same empty rule (`ingress: - {}`) puts the endpoint into default deny and allows nothing. The docs use `egress: - {}` as their default-deny example. Allowing all ingress in a CNP takes `fromEndpoints: [{}]`, which matches every pod in the policy's namespace.

```{animation} /_static/2026/2026-12-17/cca-revision-network-policy/
Animated revision of the Network Policy domain, with the policy YAML on the left, pods on the right, and hubble observe output at the bottom. In the default enforcement mode, policy is opt-in, so with no policy frontend and other both reach backend. A CiliumNetworkPolicy selects backend and allows only app=frontend, so the other pod is DROPPED. The agent turns labels into identities and writes a policy map for backend. An L7 rule on port 80 sends HTTP to the node's Envoy, where GET /api passes and POST gets a 403. An egress policy on frontend allows kube-dns on port 53 with a DNS rule, then reaches api.example.com through toFQDNs on port 443. A CiliumClusterwideNetworkPolicy with ingressDeny shows that deny wins and has no namespace. Another one allows all entities and denies world, so traffic from outside the cluster is dropped. Finally, audit mode lets the other pod through and Hubble marks the flow as AUDITED
```

**Key Takeaways**

- A pod with no policy accepts everything. Once a policy selects it, whatever the policy doesn't allow is dropped.
- The agent turns labels into identities and writes a policy map per endpoint, which eBPF checks on every packet.
- An L7 rule sends the port's traffic to Envoy, which blocks with an HTTP 403 instead of a timeout.
- An egress policy has to allow kube-dns on port 53, and `toFQDNs` only works with a DNS rule.
- Deny rules win over allow rules, and audit mode only marks would-be drops as `AUDITED`.

**Exam Cue**

| Exam cue | What to remember |
| --- | --- |
| Empty ingress rule | `ingress: [{}]` allows everything in a native NetworkPolicy. `ingress: - {}` in a CNP means default deny |
| `fromEndpoints: [{}]` | Every pod in the policy's namespace, not the whole cluster |
| L7 rules | Only in CNP and CCNP, and always with a port |
| Deny versus allow | Deny wins. A CCNP has no namespace |
| L3/L4 block versus L7 block | A timeout (`DROPPED`) versus an HTTP 403 |
| `telnet` says "connection refused" | The network let it through. A hang means it was blocked |
| `kubectl get cnp` | Shows a `VALID` column |
| Audit mode | Protects nothing |
| Pod selected by no policy | Everything is allowed |
| Native NetworkPolicy limits | No L7, FQDN, deny, or cluster scope. TCP, UDP, and SCTP only |
| Egress policy and DNS | Any egress rule blocks DNS too. Allow kube-dns on port 53 with `protocol: ANY` |
| `toFQDNs` | Needs an L7 `dns` rule to learn the IPs, plus its own rule with a port |
| Selecting another namespace | `"k8s:io.kubernetes.pod.namespace": <ns>`, or `matchExpressions` with `operator: In` |
| Entities | `world` (outside, `0.0.0.0/0`), `host` (local node), `remote-node` (other nodes), `cluster`, `kube-apiserver`, `all` (everything, `world` included) |
| Audit mode for the cluster or one endpoint | `policyAuditMode: true` and a restart, or `cilium-dbg endpoint config <id> PolicyAuditMode=Enabled` |
| Enforcement modes | `default` (deny starts when a policy selects the pod, per direction), `always`, `never` |
| Ingress rule in `default` mode | The selected pods go into default deny for ingress. Egress stays open |
| L7 rule and Envoy | No new proxy. Traffic goes to the node's Envoy, and `l7Proxy` is `true` by default |
| `k8s:` prefix | The label source. Without one, `any:`. `k8s:something.else: mateus` is valid |

**My Doubts**

> **Can a CNP combine a service account and an L7 rule?**
> *Yes. The service account goes into the "who", with the label `io.cilium.k8s.policy.serviceaccount` in `fromEndpoints`, and the L7 rule goes into the "what", with `rules` inside `toPorts`.*

> **If Cilium is the CNI, can I still use the native NetworkPolicy?**
> *Yes, and Cilium enforces it with the same eBPF and the same identities. It still has no L7, DNS, or service account rules, because those fields don't exist in it. Both are enforced by identity in Cilium, so what separates them is what each one lets you write.*

> **How does Calico compare?**
> *Calico also has an agent per node (Felix) that watches the kube-apiserver, but its default iptables data plane turns labels into lists of IPs. With 100 frontend pods, Calico keeps 100 IPs in the rule on every node, while Cilium keeps one entry (identity X can reach the backend). A new pod only adds an ipcache entry.*

> **Can I run Cilium without Envoy?**
> *Yes, with `l7Proxy: false`, but you lose L7 policy, Ingress, and Gateway API.*

> **What about L7 policy over HTTPS?**
> *Envoy can't see encrypted HTTP. Without interception, only L4 and the SNI are left. With TLS interception (`terminatingTLS` plus `originatingTLS`), Envoy terminates and re-originates TLS. The terminating side faces the pod, with a certificate signed by a CA the pod has to trust, and the originating side faces the real server, validated with public CAs. I don't expect this one on the exam.*

> **Can a CNP label take the `k8s:` prefix, and is it mandatory?**
> *It can, and it isn't mandatory. The prefix is the label source, and the docs list `k8s`, `reserved`, and `unspec`. A key without a prefix defaults to `any`, which matches every source. A key like `k8s:something.else: mateus` is valid and only matches the Kubernetes label `something.else=mateus`. YAML doesn't need quotes for it either.*

> **Who is kube-dns?**
> *It's the historical name of the cluster DNS Service and label. CoreDNS runs there today, and it kept the `k8s-app: kube-dns` label.*

> **Where does audit mode record what it would have denied?**
> *eBPF emits a verdict event to the Hubble server inside the agent. It sits in an in-memory buffer, so keeping it means exporting it. Envoy plays no part in this.*

> **In `default` mode, what happens when I create an ingress rule?**
> *The pods it selects go into default deny for ingress, so only what the rule allows gets in. Egress stays open until a rule with an egress section selects them.*

> **Does an L7 policy deploy an Envoy? Does it have to be enabled first?**
> *No new Envoy starts. The agent programs eBPF to send that port's traffic to the Envoy already on the node, the `cilium-envoy` DaemonSet on new installations, which applies the HTTP rules. The L7 proxy is on by default (`l7Proxy: true`), so it only needs attention if someone turned it off.*

> **Why use each entity?**
> *`world` for anything outside the cluster, such as denying the internet to a database. `host` for the node the pod runs on, including the host-network pods there. `remote-node` for the other nodes and their host-network pods. `all` for everything, for example next to a deny rule, like the CCNP above.*

(cca-service-mesh)=
## Service Mesh: One Envoy per Node Replaces the Sidecar

A **service mesh** is an infrastructure layer for traffic management, security, and observability that doesn't touch app code. It usually has proxies in the traffic path plus a control plane that configures them, like istiod in Istio. Istio, Linkerd, and Consul are examples. The classic model is a sidecar, one proxy per pod. It costs resources in every pod, an extra network hop, startup races, and config spread across every pod. Cilium is sidecarless. L3/L4 stays in eBPF with no extra hop, and L7 goes to one Envoy per node, only for the traffic that needs it. A sidecar still makes sense for fine-grained L7 control per pod, and Cilium can run alongside another mesh, such as Cilium as the CNI with Istio on top.

Cilium can also be the [Ingress controller](https://docs.cilium.io/en/stable/network/servicemesh/ingress/). It's enabled with `ingressController.enabled: true`, the class is `cilium` (with `ingressController.default: true` it also takes Ingresses with no class), and it requires Cilium to handle NodePorts through kube-proxy replacement. In dedicated mode, each Ingress gets its own LoadBalancer Service (`cilium-ingress-<name>` in the Ingress namespace). In shared mode, one Service, `cilium-ingress` in kube-system, serves every Ingress, and Envoy separates the traffic by the `Host` header. `ingressController.loadbalancerMode` sets the default mode, and an Ingress can override it with the `ingress.cilium.io/loadbalancer-mode` annotation. All Ingress traffic goes through Envoy. An Ingress terminates TLS from its `tls` section, and the `ingress.cilium.io/tls-passthrough` annotation passes TLS through to the backend instead. Other `ingress.cilium.io/*` annotations set the Service type, NodePorts, request timeouts, and HTTPS redirects.

[Gateway API](https://docs.cilium.io/en/stable/network/servicemesh/gateway-api/gateway-api/) is the successor to Ingress. It has more match types and protocols, needs no annotations, and splits the work into roles. The infra team owns the GatewayClass, which in Cilium is `cilium` (controller `io.cilium/gateway-controller`). The cluster operator owns the Gateway, with its listeners, ports, and `allowedRoutes` (`Same`, `All`, or `Selector`, with `Same` as the default). Developers own HTTPRoute, GRPCRoute, and TCPRoute, attached to a Gateway through `parentRefs`. Cilium's Gateway API needs `gatewayAPI.enabled: true`, the Gateway API CRDs installed first, and `kubeProxyReplacement: true`. Each Gateway gets a LoadBalancer Service named `cilium-gateway-<name>`. TLS ends at the Gateway too. A listener with `protocol: HTTPS` and `tls.certificateRefs` pointing at a Secret terminates it, and an HTTPRoute attached to that listener routes the decrypted requests. A TLSRoute is for passthrough, where Envoy routes by SNI and the backend terminates TLS. Cilium supports HTTPRoute, GRPCRoute, TLSRoute, TCPRoute, and UDPRoute, and the last two depend on their optional CRDs. Gateway API configures Cilium through its own fields, and `spec.infrastructure.annotations` passes annotations to the Service it creates.

This is the part I needed a separate post to understand. The Gateway or Ingress Service has no selector, only a placeholder endpoint. It's just the entry point, an external load balancer plus a NodePort. The operator generates a CiliumEnvoyConfig. The agent uses it to program eBPF so that whatever arrives at that NodePort goes to the local Envoy, and to send the routes to Envoy over xDS. There's no proxy Deployment, unlike Istio, NGINX, and Envoy Gateway. For more details, see [Cilium Gateway API: How an External Request Reaches a Pod](/blog/2026/2026-12-14-cilium-gateway-api.md).

Policies have two checkpoints in this path. From outside to the Gateway, the policy allows `world`. From the Gateway to the backend, Envoy opens a new connection with the identity `reserved:ingress`, and that's what the backend sees, not the client. If the backend has a policy, it has to allow `reserved:ingress`.

Beyond Ingress and Gateway API, Cilium's [L7 traffic management](https://docs.cilium.io/en/stable/network/servicemesh/) covers load balancing, path rewriting, circuit breaking, and traffic shifting through Envoy. gRPC depends on that L7 load balancing, because it sends every request over one long-lived HTTP/2 connection, and L4 load balancing only picks a backend per connection. Cilium handles it with a GRPCRoute, or by sending a Service's traffic to Envoy with the Beta annotation `service.cilium.io/lb-l7: enabled` (plus `loadBalancer.l7.backend=envoy`). Fault injection and API throttling aren't in the docs' feature list.

Pod-to-pod traffic is plain text by default. Cilium's transparent encryption only covers traffic between nodes, since on the same node anyone who can read it is already root. With IPsec, the key is yours, in the `cilium-ipsec-keys` Secret in kube-system, and rotating it is your job (`cilium-dbg encrypt status` checks it). With [WireGuard](https://docs.cilium.io/en/stable/security/network/encryption-wireguard/), Cilium generates and distributes the keys, using the `cilium_wg0` interface and UDP 51871 (`cilium-dbg status | grep Encryption` checks it). By default, WireGuard only encrypts traffic between Cilium-managed pods on different nodes. `encryption.nodeEncryption: true`, still Beta, adds node-to-node, pod-to-node, and node-to-pod traffic, and control-plane nodes opt out of it by default. Either one is enabled with `encryption.enabled: true`, `encryption.type: ipsec` or `wireguard`, and a restart. In tunnel mode, the packet ends up wrapped twice, in VXLAN and in WireGuard.

The docs don't say when to pick each, but they list the differences. [IPsec](https://docs.cilium.io/en/stable/security/network/encryption-ipsec/) isn't supported on clusters or Cluster Meshes with more than 65535 nodes, decrypts on a single CPU core per tunnel, doesn't work with host policies, and needs manual key rotation, with key IDs from 1 to 15. WireGuard manages its own keys, can also encrypt node traffic, and is the only option for strict ingress mode. `cilium encryption status` shows the state from the CLI.

[Mutual authentication](https://docs.cilium.io/en/stable/network/servicemesh/mutual-authentication/mutual-authentication/), which the docs still mark as Beta, proves who is on the other side, while IPsec or WireGuard still does the encryption. SPIFFE is the identity standard and SPIRE is the implementation. SPIRE runs `spire-server` (a StatefulSet that issues SVIDs, X.509 certificates with a SPIFFE ID) and `spire-agent` (a DaemonSet), in the `cilium-spire` namespace. The Cilium agent does the handshake, not the pod or Envoy. When eBPF sees a policy that requires authentication and doesn't find the identity pair in the auth table, it drops the first packet and notifies the agent. The agents on both nodes authenticate each other with SVIDs over TCP 4250, and the next packets pass. It's enabled with `authentication.mutual.spire.enabled: true` (plus the optional `install.enabled`), and a CNP with `authentication.mode: required` asks for it, in a single direction.

```{animation} /_static/2026/2026-12-17/cca-revision-service-mesh/
Animated revision of the Service Mesh domain. First, a sidecar mesh with a proxy in every pod is compared with Cilium, where eBPF handles L3/L4 and one Envoy per node handles L7. Then Ingress dedicated mode gives each Ingress its own cilium-ingress load balancer, while shared mode uses one cilium-ingress Service in kube-system and splits traffic by Host. An Ingress terminates TLS from its tls section or passes it through with an annotation. With Gateway API, the GatewayClass, Gateway, and HTTPRoute belong to different roles. Gateway API needs gatewayAPI.enabled, its CRDs, and kube-proxy replacement, and an HTTPS listener ends TLS while a TLSRoute passes it through. The operator creates a LoadBalancer Service with no selector plus a CiliumEnvoyConfig. The agent sends the NodePort to the local Envoy and pushes routes over xDS. A client request reaches Envoy, which opens a new connection to the backend pod, so the backend sees reserved:ingress. Envoy also balances each gRPC request, through a GRPCRoute or the lb-l7 annotation, since gRPC sends every request over one HTTP/2 connection. Transparent encryption with IPsec or WireGuard covers pod traffic between nodes, and same-node traffic stays plain text. Finally, with mTLS, the first packet drops while the agents authenticate with SPIRE SVIDs over TCP 4250, and then traffic flows
```

**Key Takeaways**

- Cilium replaces the per-pod sidecar with eBPF for L3/L4 and one Envoy per node for L7.
- Ingress dedicated mode gives each Ingress its own load balancer, and shared mode uses one `cilium-ingress` Service split by `Host`.
- A Gateway becomes a LoadBalancer Service with no selector plus a CiliumEnvoyConfig, and the backend sees `reserved:ingress`.
- IPsec and WireGuard only encrypt traffic between nodes.
- With mutual authentication, the first packet drops while the agents authenticate each other with SPIRE SVIDs.

**Exam Cue**

| Exam cue | What to remember |
| --- | --- |
| Sidecar versus Cilium | One proxy per pod versus eBPF plus one Envoy per node |
| Ingress modes | dedicated (one load balancer per Ingress) versus shared (one load balancer). Class `cilium` |
| Gateway API roles | GatewayClass for infra, Gateway for the cluster operator, Routes for developers, linked by `parentRefs` and `allowedRoutes` |
| Identity behind an Ingress or Gateway | `reserved:ingress`, not `world` |
| IPsec versus WireGuard | Your key in `cilium-ipsec-keys` versus Cilium's keys on `cilium_wg0`, UDP 51871 |
| Traffic on the same node | Not encrypted |
| mTLS | SPIFFE and SPIRE, SVIDs, handshake by the agent, auth table, `authentication.mode: required` |
| Enabling mTLS | Only applies where a policy requires it |
| Enabling the Ingress controller | `ingressController.enabled: true`, with kube-proxy replacement |
| Ingress with no class | Taken by Cilium with `ingressController.default: true` |
| Gateway API requirements | `gatewayAPI.enabled: true`, the Gateway API CRDs first, and `kubeProxyReplacement: true` |
| Gateway Service | `cilium-gateway-<name>`, a LoadBalancer with no selector |
| `allowedRoutes` default | `Same`. The others are `All` and `Selector` |
| What the operator generates for a Gateway | A CiliumEnvoyConfig |
| Enabling encryption | `encryption.enabled: true` and `encryption.type: ipsec` or `wireguard`, then a restart |
| SPIRE components | `spire-server` StatefulSet and `spire-agent` DaemonSet in `cilium-spire` |
| First packet under `required` auth | Dropped while the agents authenticate |
| TLS termination with Gateway API | HTTPS listener with `tls.certificateRefs`, plus an HTTPRoute. TLSRoute means passthrough |
| TLS with Ingress | The `tls` section terminates it. `ingress.cilium.io/tls-passthrough` passes it through |
| Ingress versus Gateway API | Both use the node's Envoy and a LoadBalancer Service. Ingress relies on annotations, Gateway API on its own fields |
| L7 features out of the box | Load balancing (gRPC included), path rewriting, circuit breaking, traffic shifting. No fault injection or throttling |
| gRPC load balancing for a Service | `service.cilium.io/lb-l7: enabled` (Beta), with `loadBalancer.l7.backend=envoy` |
| WireGuard coverage | Pods on different nodes by default. `encryption.nodeEncryption: true` (Beta) adds node-to-node, pod-to-node, and node-to-pod |
| IPsec limits | 65535 nodes per cluster or mesh, one CPU core per tunnel for decryption, manual key rotation, no host policies |
| Checking encryption | `cilium encryption status` or `cilium-dbg encrypt status` |
| SPIFFE versus SPIRE | SPIFFE is the standard (SPIFFE ID, SVID). SPIRE is the implementation that issues them |
| Mutual authentication port | TCP 4250 |

**My Doubts**

> **When I create a Gateway, does a Deployment start to receive the traffic?**
> *No. A LoadBalancer Service with no selector is created, and the Envoy on each node receives the traffic.*

> **If the Service has no selector, how does the packet know where to go?**
> *The destination isn't in the Service. From the CiliumEnvoyConfig, the agent has already programmed eBPF (the detour to Envoy) and Envoy (the routes). Envoy reads the `Host` header, matches the HTTPRoute, and opens a new connection to a pod behind the application's Service, which does have a selector.*

> **Does the AWS load balancer end up with no targets?**
> *Not with the instance target type. There, the targets are the nodes on the NodePort, and they all pass the health check. With the ip target type it breaks, because the controller would pick up the placeholder endpoint.*

> **Are all nodes exposed?**
> *All of them answer on the NodePort, but on AWS they sit in private subnets, with a security group that only lets the load balancer in.*

> **Is the CiliumEnvoyConfig read at request time?**
> *No. The agent reads it ahead of time, whenever it changes, and there's one per Gateway. Backend pods can change without touching it.*

> **What goes over xDS?**
> *Only L7 configuration, meaning listeners, routes, clusters and backends, HTTP rules, and TLS certificates. L3/L4 stays in the BPF maps.*

> **Does Envoy keep its configuration on disk?**
> *No, only in memory. When Envoy restarts, it gets everything again from the agent. When the agent restarts in DaemonSet mode, Envoy keeps its last configuration. In embedded mode, both go down together, which is why the DaemonSet became the default.*

> **Why does the Gateway need kube-proxy replacement?**
> *Because only Cilium's eBPF knows how to send the NodePort of a Service with no selector to Envoy. The docs list `kubeProxyReplacement=true` as a prerequisite.*

> **Does encryption happen between the pod and the node?**
> *Not between a pod and its own node. From the pod to `eth0` the traffic is plain text, and encryption only applies when it leaves for another node.*

> **What does `authentication.mode: required` add to transparent encryption?**
> *Encryption hides the content, but the source identity still comes from the IP and the ipcache. With `required`, the agents check the SVIDs of those identities before the traffic is allowed.*

> **Where is the SPIRE root CA?**
> *The spire-server creates its own CA and distributes the trust bundle (the `spire-bundle` ConfigMap). Using a company CA takes the UpstreamAuthority plugin. I don't expect this one on the exam either.*

> **Two clusters with 5001 nodes each, IPsec or WireGuard?**
> *Both fit, because IPsec's limit is 65535 nodes per cluster or Cluster Mesh, and 2 × 5001 is 10002. The docs don't pick one. WireGuard generates and distributes its own keys and can also encrypt node traffic. IPsec takes a key you create and rotate, lets you choose the algorithm, and decrypts on one CPU core per tunnel. At that size, what separates them is IPsec's single-core decryption per tunnel and manual key rotation, against WireGuard's automatic keys.*

> **Does WireGuard encrypt pod-to-pod? And node-to-pod?**
> *Pod-to-pod across nodes, yes, by default. Pod-to-pod on the same node, no. Node-to-pod, pod-to-node, and node-to-node only with `encryption.nodeEncryption: true`, which is Beta.*

> **Which of these works out of the box in Cilium's service mesh, L7 load balancing for gRPC, API throttling, or fault injection?**
> *L7 load balancing for gRPC. gRPC keeps one HTTP/2 connection open for many requests, and L4 load balancing picks a backend per connection, so Envoy has to balance per request. A GRPCRoute does it, and so does `service.cilium.io/lb-l7: enabled` on a Service (Beta). The docs don't list API throttling or fault injection among Cilium's features.*

> **How is TLS terminated with Cilium's Gateway API, with an HTTPRoute or a TLSRoute?**
> *An HTTPRoute. The Gateway's HTTPS listener terminates TLS with the certificate from `certificateRefs`, and the HTTPRoute routes the decrypted requests. A TLSRoute is for passthrough, when the backend terminates TLS and Envoy only routes by SNI.*

> **What do Gateway API and Ingress have in common? Do both work at L7, and are both configured through annotations?**
> *Both are served by the Envoy on each node behind a LoadBalancer Service, both terminate TLS, both need Cilium to handle NodePorts, and the backend sees `reserved:ingress` in both. Both route HTTP at L7, and Gateway API also routes TLS, TCP, and UDP. Annotations are the Ingress way, with `ingress.cilium.io/*` for things like `loadbalancer-mode` and `tls-passthrough`. Gateway API puts that in its own fields and passes annotations to its Service through `spec.infrastructure.annotations`.*

> **SPIFFE or SPIRE?**
> *SPIFFE is the specification, which defines the SPIFFE ID and the SVID certificate. SPIRE is the software that implements it, with `spire-server` issuing SVIDs and `spire-agent` on each node handing them to the Cilium agent.*

(cca-network-observability)=
## Network Observability: Hubble Shows Each Flow, and Prometheus Counts Them

[Hubble](https://docs.cilium.io/en/stable/observability/hubble/) uses eBPF to record flows in real time. It shows who talks to whom, the verdict (forwarded or dropped, and by which policy), DNS, and, when an L7 rule exists, the HTTP method, path, status code, and latency.

The Hubble server is part of the agent process, not a separate container or subprocess, on gRPC port 4244 on each node, and it only sees its own node. Flows sit in an in-memory ring buffer, 4095 per node by default. Hubble Relay is an optional Deployment that connects to every server through the `hubble-peer` Service and gives a cluster-wide view without storing anything. Hubble UI is a Deployment with the service map, and it talks to Relay. The `hubble` CLI runs on your machine and also talks to Relay. `cilium hubble port-forward` exposes Relay on local port 4245, and `cilium hubble ui` opens the UI on port 12000. `hubble.enabled` is already `true`, and `hubble.relay.enabled` and `hubble.ui.enabled` add the rest (`cilium hubble enable` deploys Relay too, and `--ui` adds the UI), along with the `hubble-peer`, `hubble-relay`, and `hubble-ui` Services. Relay and the UI shouldn't be exposed to the internet.

`hubble observe` filters with `--pod`, `--from-pod`, `--to-pod`, `--port`, `--protocol`, `--verdict DROPPED`, and `-t policy-verdict`, and `-f` follows in real time. The verdicts are FORWARDED, DROPPED, AUDIT, REDIRECTED, ERROR, TRACED, and TRANSLATED. Without an L7 rule, only L3/L4 shows up (SYN, SYN-ACK, ACK). With a policy, lines like `policy-verdict ... INGRESS DENIED` with `DROPPED`, or `INGRESS ALLOWED`, appear. With an HTTP rule, `http-request GET` and `http-response 200` show up, and an L7 block is a 403.

Those HTTP details only exist when the traffic goes through Envoy. Older Cilium versions turned that on with the pod annotation `policy.cilium.io/proxy-visibility`, for example `"<Ingress/80/TCP/HTTP>,<Egress/53/UDP/DNS>"`, but the [v1.15 visibility docs](https://docs.cilium.io/en/v1.15/observability/visibility/) already say it's no longer supported. The [current way](https://docs.cilium.io/en/stable/observability/visibility/) is a CNP with an L7 rule, which needs the L7 proxy enabled. `rules: http: [{}]` on a port allows every request and still shows each one in `hubble observe -t l7`. The policy also puts the pod in default deny for anything else in that direction, so it has to allow the rest of the pod's traffic too.

Metrics are a separate path. Cilium only exports them, and your own Prometheus, such as kube-prometheus-stack, scrapes them. Nothing is enabled by default. `prometheus.enabled` covers the agent (port 9962) and `operator.prometheus.enabled` covers the operator (9963). `hubble.metrics.enabled` takes a list of metric families (dns, drop, tcp, flow, icmp, http) on port 9965, with items that contain `:` or `;` in quotes. Metrics go from each agent straight to Prometheus, without passing through Relay.

```{animation} /_static/2026/2026-12-17/cca-revision-observability/
Animated revision of the Network Observability domain, with two nodes, the cluster components, your machine, Prometheus, and the hubble observe output. eBPF emits an event per flow, and the Hubble server inside each agent keeps the recent flows in a 4095-entry ring buffer. Hubble Relay finds every server through hubble-peer and pulls their flows over gRPC. hubble.relay.enabled and hubble.ui.enabled, or cilium hubble enable --ui, deploy them. The hubble CLI reaches Relay through port-forward on 4245, and the UI opens on 12000. hubble observe shows each flow with its verdict, and HTTP requests and responses only appear when a CNP has an L7 rule, since the proxy-visibility annotation is gone. Finally, Prometheus scrapes each agent directly on ports such as 9962 and 9965 and feeds Grafana, without going through Relay
```

**Key Takeaways**

- eBPF emits an event per flow, and the Hubble server inside each agent keeps the recent ones in a 4095-entry ring buffer.
- Hubble Relay pulls flows from every node through `hubble-peer`, and the CLI (port 4245) and UI (port 12000) read from Relay.
- HTTP details only show up in flows when an L7 rule exists.
- Prometheus scrapes each agent directly, on ports such as 9962 and 9965, without going through Relay.

**Exam Cue**

| Exam cue | What to remember |
| --- | --- |
| Hubble server | Inside the agent, port 4244, one node only |
| Relay | Aggregates every node, on port 4245, which is also the local port of `cilium hubble port-forward` |
| UI | Port 12000, and it depends on Relay for the cluster view |
| Metric versus flow | A metric is an aggregate number for Prometheus. A flow is each conversation, in Hubble |
| HTTP in the flows | Only with an L7 rule |
| L7 visibility annotation | `policy.cilium.io/proxy-visibility` on the pod, no longer supported. A CNP with `http: [{}]` replaces it |
| Ring buffer | 4095 flows per node by default, in memory |
| Hubble Helm values | `hubble.enabled` (already on), `hubble.relay.enabled`, `hubble.ui.enabled` |
| How Relay finds the servers | The `hubble-peer` Service |
| Verdicts | FORWARDED, DROPPED, AUDIT, REDIRECTED, ERROR, TRACED, TRANSLATED |
| `hubble observe` filters | `--from-pod`, `--to-pod`, `--verdict DROPPED`, `-t policy-verdict`, and `-f` to follow |
| Metrics ports | Agent 9962, operator 9963, Hubble 9965 |
| Metrics path | From each agent straight to Prometheus, not through Relay |
| Metrics by default | Nothing enabled, and Cilium doesn't install Prometheus |
| `cilium hubble enable` | Deploys Relay by default. `--ui` adds the UI |
| Hubble without Cilium | No. The server is embedded in the agent. Chaining mode on another CNI still runs the agent |

**My Doubts**

> **Is the Hubble server a Deployment?**
> *No, it's part of the agent. Relay is the Deployment.*

> **Does the agent push flows to Relay?**
> *No. Relay pulls them from the servers over gRPC, as protobuf.*

> **Does Relay store flows on disk?**
> *No. It forwards them in real time, and the servers keep only the recent ones in memory. History means exporting them.*

> **Why do I need Relay if I already have metrics?**
> *A metric says that something is wrong, such as a rising rate of 500 errors. A flow says what went wrong, such as frontend to backend on port 80, DROPPED, denied by policy. Relay joins the flows from every node in one `hubble observe` and feeds the UI.*

> **Does eBPF store the flows?**
> *No. It emits events into a ring buffer in the kernel. The agent reads them, enriches them with pod and identity information, and the Hubble server serves them. Envoy only adds the L7 details.*

> **Does Cilium install Prometheus and Grafana?**
> *No. It only exposes the metrics endpoints.*

> **Can Hubble be used without Cilium as the CNI?**
> *Not without the Cilium agent, because the Hubble server is embedded in it and reads its eBPF events. Cilium doesn't have to be the only CNI, though. In [chaining mode](https://docs.cilium.io/en/stable/installation/cni-chaining/), it runs on top of another plugin and attaches eBPF to that plugin's devices for L3/L4 visibility and policy.*

(cca-installation)=
## Installation and Configuration: The CLI and Helm Install the Same Chart

A default installation creates everything in kube-system. That includes the `cilium` DaemonSet (the agent) and the `cilium-envoy` DaemonSet (L7), each with one pod per node, and the `cilium-operator` Deployment, with replicas for high availability. It also creates the `cilium-config` ConfigMap (agent options) and `cilium-envoy-config` (the Envoy bootstrap), plus one ServiceAccount per component with its ClusterRoles and ClusterRoleBindings. Then come the CRDs, such as CiliumNetworkPolicy, CiliumClusterwideNetworkPolicy, CiliumEndpoint, CiliumNode, and CiliumIdentity.

`cilium install` uses the current kubeconfig context, so it's worth checking which cluster that is first. `cilium status --wait` waits until everything is OK, `cilium install --dry-run` prints the YAML without applying it, and `cilium uninstall` removes it. To customize the installation, use `--helm-set key=value` or `--values values.yaml`. The CLI renders the Helm chart internally, without needing Helm installed. With Helm itself, it's `helm repo add cilium https://helm.cilium.io`, `helm show values cilium/cilium > values.yaml`, and `helm install cilium cilium/cilium -n kube-system -f values.yaml`. `helm get manifest cilium -n kube-system` checks the result. That path fits GitOps.

There are two tools named `cilium`. The local CLI installs Cilium, shows the overall status, and runs `cilium connectivity test`. Inside the agent pod, `cilium-dbg` (formerly `cilium`) is a client of the agent's local API. It's for detailed debugging of that node, with `cilium-dbg status`, `endpoint list`, `identity list`, `service list`, and `bpf lb list`. The binary that runs the agent is `cilium-agent`.

`cilium config view` shows the `cilium-config` ConfigMap. `cilium config set debug true` changes the ConfigMap and restarts the pods, since the agent only reads its configuration at startup. Debug mode shouldn't stay on in production.

```{animation} /_static/2026/2026-12-17/cca-revision-installation/
Animated revision of the Installation and Configuration domain, with a terminal on the left and the kube-system namespace on the right. cilium install uses the current kubeconfig context and renders the cilium/cilium Helm chart. It creates the cilium and cilium-envoy DaemonSets, the cilium-operator Deployment, the cilium-config and cilium-envoy-config ConfigMaps, the ServiceAccounts and RBAC, and the CRDs. Helm installs the same chart from helm.cilium.io. cilium status --wait reports OK and cilium connectivity test checks the datapath. Inside the agent pod, cilium-dbg talks to the local agent API and reports KubeProxyReplacement True. Finally, cilium config set debug true edits cilium-config and restarts the agents
```

**Key Takeaways**

- `cilium install` uses the current kubeconfig context and renders the same `cilium/cilium` Helm chart that Helm installs.
- A default install puts the agent and Envoy DaemonSets, the operator Deployment, `cilium-config`, RBAC, and the CRDs in kube-system.
- `cilium status --wait` and `cilium connectivity test` check the cluster from outside, and `cilium-dbg` debugs one node from inside the agent pod.
- `cilium config set` edits `cilium-config` and restarts the agents.

**Exam Cue**

| Exam cue | What to remember |
| --- | --- |
| Agent, Envoy, and operator | The agent and Envoy are DaemonSets, the operator is a Deployment, all in kube-system |
| Main ConfigMap | `cilium-config` |
| Which cluster the CLI targets | The current kubeconfig context |
| `--wait` and `--dry-run` | `cilium status --wait` and `cilium install --dry-run` |
| CLI versus Helm | The same chart. Repo `helm.cilium.io`, chart `cilium/cilium`, `helm show values` |
| `cilium config set` | Restarts the agents |
| Debugging one node | `cilium-dbg` inside the agent pod |
| Cilium CRDs | CiliumNetworkPolicy, CiliumClusterwideNetworkPolicy, CiliumEndpoint, CiliumNode, CiliumIdentity |
| Customizing a CLI install | `--helm-set key=value` or `--values values.yaml` |
| Helm install | `helm install cilium cilium/cilium -n kube-system -f values.yaml` |
| Checking the datapath | `cilium connectivity test` |
| Reading the config | `cilium config view` shows `cilium-config` |
| `cilium-dbg` | Formerly `cilium` inside the pod. A client of the local agent API |
| Agent binary | `cilium-agent` |

**My Doubts**

> **Are Helm and `cilium install` different things?**
> *They're different commands, but `cilium install` generates its manifests from the Helm chart, which is why its flag is called `--helm-set`. An option such as native routing goes in as `--helm-set routingMode=native` or through `--values values.yaml`.*

> **What is `cilium-dbg` for if I already have the CLI?**
> *The CLI sees the cluster from outside. `cilium-dbg` sees one node from inside, with its maps, identities, IPs, policy, and kube-proxy replacement status.*

> **Does `cilium-dbg` start the agent?**
> *No, it's only a client. If it can't connect, the agent on that node is down.*

> **If kube-proxy was replaced, does `cilium-dbg` stop connecting?**
> *No, it always connects. The `KubeProxyReplacement` line in `cilium-dbg status` tells you whether the replacement is on.*

(cca-cluster-mesh)=
## Cluster Mesh: Every Pair of Clusters Needs Its Own Connection

Cluster Mesh joins several clusters into one network, with pod-to-pod traffic across clusters, load balancing and failover between clusters through global Services, and policies that know the source cluster. It has four prerequisites. All clusters use the same routing mode, either all tunnel or all native, and their Pod CIDRs don't overlap. The nodes of each cluster reach the nodes of the others, and every cluster has a unique `cluster.name` and `cluster.id`.

`cilium clustermesh enable` runs in each cluster, for example with `--service-type LoadBalancer`. It creates the `clustermesh-apiserver` Deployment and Service in kube-system, on port 2379, which the Helm chart exposes as a NodePort on 32379 by default. Inside it runs an etcd that belongs to the mesh, not the Kubernetes one, an API server that copies the cluster's Services, identities, and nodes into that etcd, and KVStoreMesh. Then `cilium clustermesh connect` runs once per pair of clusters and covers both directions, and `cilium clustermesh status` checks the result. Connections don't chain, so a full mesh of n clusters needs n × (n − 1) / 2 connects. Three clusters need 3, four need 6, and five need 10.

KVStoreMesh, enabled by default, copies the remote clusters' data into the local etcd, so each agent reads only the local copy, with fewer connections and less load. The agent still reads its own cluster's data from the kube-apiserver.

By default, a Service only uses local pods. To make it a [global Service](https://docs.cilium.io/en/stable/network/clustermesh/global-services/), create an identical Service (same name, namespace, and ports) in each cluster with the annotation `service.cilium.io/global: "true"`, which enables cross-cluster load balancing and failover. `service.cilium.io/shared: "false"` stops a cluster from advertising its own pods while it keeps using the remote ones, and the default is `"true"`. [`service.cilium.io/affinity`](https://docs.cilium.io/en/stable/network/clustermesh/affinity/) sets a preference, `none` by default. `local` keeps traffic in the cluster and only leaves when the local pods fail, and `remote` prefers the other clusters and only uses local pods when no remote one is available, which helps during maintenance. When the local cluster has the Service but no healthy pods behind it, all the traffic goes to the remote clusters, as long as the local Service exists with the same annotation. Remote backends only show up in the BPF maps (`cilium-dbg service list`), not in the EndpointSlices.

A policy only applies in the cluster where it was created, so the same rule in every cluster means applying the file in each one. To filter by source cluster, use the label `io.cilium.k8s.policy.cluster: <cluster.name>`. The agent puts that label on the identity, without a webhook, so it doesn't show up in `kubectl get pod --show-labels`.

```{animation} /_static/2026/2026-12-17/cca-revision-cluster-mesh/
Animated revision of the Cluster Mesh domain with three clusters, each with a clustermesh-apiserver, a cilium-agent, a client, and a Service echo. The clusters need one routing mode, non-overlapping Pod CIDRs, reachable nodes, and a unique name and ID. cilium clustermesh enable deploys clustermesh-apiserver with its own etcd on port 2379 in each cluster, which the Helm chart exposes as NodePort 32379 by default. cilium clustermesh connect runs once per pair, so three clusters need three connects. KVStoreMesh copies remote data into the local etcd for the agent. The global annotation makes the Service balance across clusters, affinity local fails over to cluster-2 only when the local pods are gone while remote prefers the other clusters, and shared false on cluster-2 hides its pods while cluster-2 still reaches cluster-1. Finally, a policy with io.cilium.k8s.policy.cluster allows clients from cluster-2 and denies clients from cluster-3
```

**Key Takeaways**

- Every cluster needs the same routing mode, non-overlapping Pod CIDRs, reachable nodes, and a unique name and ID.
- `cilium clustermesh enable` deploys a `clustermesh-apiserver` with its own etcd on port 2379 in each cluster.
- `cilium clustermesh connect` runs once per pair, so three clusters need three connects.
- `service.cilium.io/global: "true"` balances a Service across clusters, `affinity: local` fails over only when the local pods are gone, and `shared: "false"` hides a cluster's pods from the others.
- The `io.cilium.k8s.policy.cluster` label lets a policy allow or deny clients by source cluster.

**Exam Cue**

| Exam cue | What to remember |
| --- | --- |
| Prerequisites | Same routing mode, non-overlapping Pod CIDRs, reachable nodes, unique name and ID |
| `enable` versus `connect` | `enable` in each cluster, `connect` once per pair |
| `clustermesh-apiserver` | A Deployment on port 2379, with its own etcd. KVStoreMesh is on by default |
| Annotations | `global` turns it on, `shared` advertises the local pods or not, `affinity` sets `local`, `remote`, or `none` |
| `shared: "false"` | Controls who sees your pods, not which pods you see |
| Policy across clusters | `io.cilium.k8s.policy.cluster` |
| Connects for n clusters | n × (n − 1) / 2. Three clusters need 3, four need 6 |
| Do connections chain | No. Each pair needs its own connect |
| `clustermesh-apiserver` Service | LoadBalancer or NodePort, as long as the other clusters reach it |
| Default Service scope | Local pods only |
| Global Service | Same name, namespace, and ports in each cluster, plus `service.cilium.io/global: "true"` |
| Failover | Comes with `global`. `affinity` only sets the preference |
| Remote backends | In the BPF maps (`cilium-dbg service list`), not in EndpointSlices |
| Policies across clusters | They don't replicate. Apply them in each cluster |
| Traffic only to the remote cluster | No healthy local pods (failover), or `affinity: remote` while remote pods exist |
| `clustermesh-apiserver` ports | 2379, exposed as NodePort 32379 by default in Helm |

**My Doubts**

> **Does every cluster have its own clustermesh-apiserver?**
> *Yes, with its own etcd, to publish its own data.*

> **Does it have to be a LoadBalancer?**
> *No. A NodePort works, as long as the other clusters reach the address.*

> **Do I configure the other clusters' addresses by hand?**
> *No. `connect` does it, in the `cilium-clustermesh` Secret. With Helm, it's `clustermesh.config.clusters`.*

> **Is there a right order, from A to B?**
> *No. One connect covers both directions.*

> **If cluster 1 connects to cluster 2 and to cluster 3, does cluster 2 see cluster 3?**
> *No. Each cluster reads directly from each remote one, so cluster 2 needs its own connect with cluster 3. That's why the count grows with the number of pairs, not as a factorial.*

> **Is the clustermesh component a DaemonSet?**
> *No, it's a Deployment. The only DaemonSet is the agent, which already existed.*

> **Does the agent read the mesh etcd and write it into eBPF?**
> *Yes, but only the remote data. That means the ipcache with remote IPs and identities, and the Service maps with remote backends.*

> **Is a global Service a normal Service?**
> *Yes. Only the annotation is Cilium's.*

> **With `shared: "false"` on cluster B, does B only reach its own pods?**
> *It's the opposite. B still reaches A's pods, but A no longer sees B's pods.*

> **Is there a failover annotation?**
> *No. Failover comes with `global`, and `affinity` only sets the preference.*

> **When does traffic to a global Service only reach the remote cluster?**
> *When the local cluster has no healthy pods for it. The Service then fails over to the remote backends, as long as it also exists locally with `service.cilium.io/global: "true"`. With `service.cilium.io/affinity: "remote"`, traffic goes to the remote clusters even with local pods running, and only falls back to them when no remote pod is available. `shared: "false"` doesn't do this, because it only hides the local pods from the other clusters.*

(cca-ebpf)=
## eBPF: The Verifier Lets Cilium Program the Kernel Without a Kernel Module

The kernel sits between applications and hardware. Applications run in user space and ask the kernel for services through system calls, and the kernel, in kernel space, talks to the hardware through drivers. eBPF runs small programs inside the kernel without changing the kernel source or loading a module. You write the program in restricted C (or Rust, or bpftrace) and compile it to eBPF bytecode. When it loads, the kernel's verifier checks that it always terminates, only touches valid memory, and only calls the helpers it's allowed to. The JIT then compiles it to native code, and the program attaches to a hook and runs on every event there. Programs share data with user space through BPF maps, and both can be loaded and swapped without a reboot. Loading needs privileges (root or `CAP_BPF`), and nothing skips the verifier.

A kernel module (`.ko`, loaded with `insmod` or `modprobe`) runs with full privileges and nobody checks it first. A bug in it can crash the machine, and it has to be rebuilt for each kernel version. eBPF gives similar reach with the verifier in front, and with no rebuilds or reboots.

Cilium uses three kinds of hook. XDP is the earliest, inside the network card driver before the network stack, and it only sees ingress traffic, which makes it a good fit for DDoS protection and fast drops. Native XDP needs driver support, generic XDP works with any card but runs later, and offloaded XDP runs on a SmartNIC. TC runs after the kernel builds the skb, in both directions, and it's Cilium's main hook, on `lxc`, `eth0`, `cilium_vxlan`, and `cilium_host`. Socket hooks act at `connect()`, so with kube-proxy replacement a Service can be translated before a packet even exists.

iptables evaluates its rules in sequence and rebuilds the list on every change. eBPF keeps its state in hash maps, many of them per CPU, with near-constant lookups and cheap updates. With a few Services the two look alike, and the gap shows at scale. In Cilium, eBPF does the forwarding, the Service load balancing in place of kube-proxy, NAT, policy, and observability. Identity is a Cilium idea, though. eBPF only provides the hooks and the maps.

The original BPF from 1992 filtered and captured packets for tools like tcpdump, without blocking them. eBPF (Linux 3.18, around 2014) added maps, the verifier, and new hooks. Soon after, Linux 4.1 let it attach to kprobes, which turned it into a general tool for tracing (bpftrace), security (Tetragon, Falco), and profiling (Parca). This was another domain I needed a whole post for. For more details, see [eBPF: Superpowers for the Linux Kernel](/blog/2026/2026-12-16-ebpf.md).

An eBPF program can't call any kernel function it wants. It calls helper functions, and these are some of the ones Cilium's datapath uses.

| Helper | What it does | How Cilium uses it |
| --- | --- | --- |
| [`bpf_map_lookup_elem()`](https://docs.ebpf.io/linux/helper-function/bpf_map_lookup_elem/) | Looks up a key in a BPF map | Reads Services, endpoints, policies, and connection tracking, which all live in maps |
| [`bpf_redirect()`](https://docs.ebpf.io/linux/helper-function/bpf_redirect/)<br>[`bpf_redirect_peer()`](https://docs.ebpf.io/linux/helper-function/bpf_redirect_peer/) | Sends the packet to another network interface | Delivers a packet straight to a pod's interface |
| [`bpf_skb_store_bytes()`](https://docs.ebpf.io/linux/helper-function/bpf_skb_store_bytes/)<br>[`bpf_l3_csum_replace()`](https://docs.ebpf.io/linux/helper-function/bpf_l3_csum_replace/)<br>[`bpf_l4_csum_replace()`](https://docs.ebpf.io/linux/helper-function/bpf_l4_csum_replace/) | Rewrites bytes in the packet and fixes its checksums | Changes addresses for NAT and Service traffic in tc |
| [`bpf_tail_call()`](https://docs.ebpf.io/linux/helper-function/bpf_tail_call/) | Jumps to another eBPF program and never returns | Splits the datapath into smaller programs |
| [`bpf_perf_event_output()`](https://docs.ebpf.io/linux/helper-function/bpf_perf_event_output/) | Sends an event to user space | Sends drop and debug events, which `cilium-dbg monitor` reads |

```{animation} /_static/2026/2026-12-17/cca-revision-ebpf/
Animated revision of the eBPF domain, with user space, kernel space, and hardware stacked from top to bottom. An application calls the kernel through system calls, and the kernel drives the network card. An eBPF program is compiled to bytecode, checked by the verifier, compiled by the JIT, and attached to the TC hook. A kernel module skips the verifier, can crash the machine, and needs a rebuild per kernel. A packet from the network card meets the XDP hook in the driver, then the TC hook, then the socket hook at connect(). BPF maps connect both worlds, with the cilium-agent writing them, the programs reading them, and Envoy reading ipcache. Programs reach the kernel through helper functions, such as bpf_map_lookup_elem, bpf_redirect, bpf_tail_call, and bpf_perf_event_output. Finally, iptables walks its rules one by one while an eBPF map answers with one hash lookup
```

**Key Takeaways**

- An eBPF program is compiled to bytecode, checked by the verifier, compiled by the JIT, and attached to a kernel hook.
- A kernel module skips the verifier, can crash the machine, and needs a rebuild for each kernel.
- XDP runs in the driver on ingress only, TC runs in both directions, and socket hooks act at `connect()`.
- BPF maps connect the agent in user space with the programs in the kernel.
- iptables walks its rules in order, while an eBPF map answers with one hash lookup.

**Exam Cue**

| Exam cue | What to remember |
| --- | --- |
| Safety, speed, and the bridge to user space | The verifier, the JIT, and BPF maps |
| Reboot or kernel rebuild | Neither is needed |
| "eBPF runs arbitrary code in the kernel" | False. The code is verified and sandboxed |
| XDP | In the network card driver, before the network stack, ingress only |
| iptables versus eBPF | A linear list versus a hash lookup. The gap shows at scale |
| L3/L4 versus L7 in eBPF | eBPF handles L3/L4. L7 goes to Envoy, and DNS to the agent's DNS proxy |
| Kernel module versus eBPF | A module runs unchecked and needs a rebuild per kernel. eBPF is verified and needs neither |
| Loading a program | Needs root or `CAP_BPF`. Nothing skips the verifier |
| Loops | Only bounded loops pass the verifier |
| TC hook | After the skb exists, in both directions. Cilium's main hook |
| Socket hook | Translates a Service at `connect()` with kube-proxy replacement |
| New Service or policy | Only map updates. A new pod gets a program on its lxc |
| Envoy and eBPF | Envoy runs in user space and only reads the ipcache map |
| History | BPF in 1992 for tcpdump. eBPF in Linux 3.18. kprobes in Linux 4.1 |

**My Doubts**

> **Can I run any program in the kernel?**
> *No. eBPF is for small, specific logic, such as filtering, counting, redirecting, or recording. A program has to finish every time, has a size limit, can only call helpers, and can't open files or use the network the way an application does.*

> **Is the verifier a command I run?**
> *No. It's part of the kernel and runs on its own when a program loads. It doesn't test whether the program works. It only makes sure the program can't break the kernel.*

> **Does the verifier forbid every loop?**
> *Only unbounded ones. A loop with a limit is allowed.*

> **Does eBPF talk to the hardware directly?**
> *No. It runs on kernel hooks, and the closest one to the hardware is XDP, in the driver.*

> **If netfilter is already loaded, why eBPF? Is the comparison with a kernel module even fair?**
> *They're two separate comparisons. The module comparison is about putting your own logic into the kernel, such as identities or a Service map, which without eBPF would mean writing your own module. The iptables comparison is about performance, sequential lists versus hash lookups. Netfilter works like a calculator with fixed buttons, while eBPF is programmable, with an inspector checking every program first.*

> **What happens without XDP?**
> *The TC hook catches the packet, a little later and in both directions. Socket hooks sit higher up, close to the application.*

> **Does Envoy run eBPF?**
> *No, Envoy runs in user space. Cilium's Envoy only reads one map, the ipcache, through the `bpf()` syscall, to learn the source identity. Reading a map doesn't need a hook.*

> **Does every new pod or Service load a new program into the kernel?**
> *A new Service or policy only updates maps. A new pod gets a program attached to its lxc, plus map entries. Most of the time the programs stay the same and only the maps change.*

> **Why doesn't eBPF handle L7 itself?**
> *Because of the verifier's limits, such as a small stack, bounded loops, and a maximum program size. Reassembling TCP streams, parsing variable-length HTTP, and decrypting TLS are too heavy and too risky for the kernel, so Cilium hands L7 to Envoy.*

(cca-bgp)=
## BGP and External Networking: The Network Has to Learn Where an External IP Lives

By default, a pod leaving the cluster is SNATed to the IP of the node it runs on, and that IP changes when the pod moves. Cilium calls this [masquerading](https://docs.cilium.io/en/stable/network/concepts/masquerading/), and it skips destinations inside `ipv4NativeRoutingCIDR`, since that range routes pod IPs directly. The eBPF implementation (`bpf.masquerade: true`) is the most efficient and depends on the BPF NodePort feature of kube-proxy replacement. The iptables one is the legacy option that works on any kernel. [Egress Gateway](https://docs.cilium.io/en/stable/network/egress-gateway/egress-gateway/) makes selected pods always leave through a gateway node with a fixed egress IP, which helps with a firewall or a partner's allowlist. The packet goes through the tunnel to the gateway node, which does the SNAT, and on the way back the gateway reverses it and returns the packet to the pod. It needs `bpf.masquerade: true`, `kubeProxyReplacement: true`, `egressGateway.enabled: true`, and a restart. The resource is the CiliumEgressGatewayPolicy, with `selectors` for the pods, `destinationCIDRs`, and `egressGateway.nodeSelector` for the node label. Its `egressGateway.egressIP` must exist on an interface of the gateway node. `interface` is the alternative, and the two are mutually exclusive, so Cilium ignores a policy that sets both. With neither, it uses the interface of the default route and its first IP. If no node matches `nodeSelector`, the matching traffic is dropped. `cilium-dbg bpf egress list` checks it. There's no Deployment, since the agent's eBPF on the gateway node does the work.

On-premises, a LoadBalancer Service stays with its `EXTERNAL-IP` pending, because there's no cloud controller. Cilium can take MetalLB's role with [LB IPAM](https://docs.cilium.io/en/stable/network/lb-ipam/) and a CiliumLoadBalancerIPPool, which holds `blocks` (a CIDR, a start and stop range, or a single IP) and an optional `serviceSelector`. The Service stays a normal LoadBalancer, and the operator writes an IP from the pool into `EXTERNAL-IP`. Assigning the IP isn't enough, though. The network also has to learn that the IP lives in the cluster.

With native routing or LoadBalancer IPs, the router needs routes. [BGP](https://docs.cilium.io/en/stable/network/bgp-control-plane/bgp-control-plane/) is the protocol (TCP 179) the nodes use to tell the router that a pod range or a Service IP is with them, without static routes. The agent has BGP built in, enabled with `bgpControlPlane.enabled: true`. CiliumBGPClusterConfig says which nodes speak BGP and with which peer router, CiliumBGPPeerConfig holds the session details, and CiliumBGPAdvertisement says what to announce, such as the Pod CIDR and Service IPs. `cilium bgp peers` and `cilium bgp routes` check it.

[L2 Announcements](https://docs.cilium.io/en/stable/network/l2-announcements/), marked Beta in the docs, cover clients on the same local network (VLAN) as the nodes. One node answers ARP for that IP with its own MAC address. A Kubernetes Lease picks the leader per Service, and another node takes over if it fails. It needs `l2announcements.enabled: true` and kube-proxy replacement, and the resource is the CiliumL2AnnouncementPolicy, which selects Services, nodes, and interfaces. End to end, LB IPAM gives the IP, BGP or L2 brings the traffic to a node, and eBPF does the DNAT to the pod.

```{animation} /_static/2026/2026-12-17/cca-revision-bgp/
Animated revision of the BGP and External Networking domain, with two nodes, a partner firewall, a router, and LAN clients. By default, Cilium masquerades a pod's traffic to its own node's IP, with eBPF when bpf.masquerade is true or iptables otherwise, and the firewall rejects it. With Egress Gateway, the pod's traffic tunnels to node-2 and leaves with the fixed egress IP 192.0.2.10, which the firewall accepts. If no node matches the nodeSelector, the traffic is dropped. LB IPAM gives the web Service the EXTERNAL-IP 203.0.113.20 from a CiliumLoadBalancerIPPool. On the same LAN, node-2 answers ARP for that IP through an L2 announcement. Across routed networks, both nodes advertise the Pod CIDR and the Service IP to the router over BGP on TCP 179. Finally, a remote client reaches the router, the router sends the traffic to node-2, and eBPF DNATs it to the web pod
```

**Key Takeaways**

- By default, pod traffic leaves with its node's IP. Egress Gateway sends it through one node with a fixed egress IP.
- LB IPAM assigns the `EXTERNAL-IP` from a CiliumLoadBalancerIPPool, but the network still has to learn where that IP lives.
- On the same LAN, an L2 announcement answers ARP for the IP. Across routed networks, BGP advertises it on TCP 179.
- eBPF on the receiving node DNATs the traffic to the pod.

**Exam Cue**

| Exam cue | What to remember |
| --- | --- |
| SNAT versus DNAT | SNAT changes the source on the way out. DNAT changes the destination, from Service to pod |
| Egress Gateway | A fixed egress IP, CiliumEgressGatewayPolicy, and an `egressIP` that exists on the node |
| LB IPAM | CiliumLoadBalancerIPPool. Without an announcement, the IP is unreachable |
| L2 versus BGP | Same local network means L2 and ARP. A routed network means BGP |
| BGP | A protocol, not the router. Enabled with `bgpControlPlane.enabled` |
| Default pod egress | SNAT to the node IP, which changes when the pod moves |
| Egress Gateway requirements | `bpf.masquerade: true`, `kubeProxyReplacement: true`, `egressGateway.enabled: true` |
| Egress Gateway node fails | In open source, the matching traffic stops |
| Checking Egress Gateway | `cilium-dbg bpf egress list` |
| Requesting a specific IP | `lbipam.cilium.io/ips` annotation |
| BGP port and resources | TCP 179. CiliumBGPClusterConfig, CiliumBGPPeerConfig, CiliumBGPAdvertisement |
| Checking BGP | `cilium bgp peers` and `cilium bgp routes` |
| L2 announcements | One node answers ARP, picked by a Lease per Service. Needs kube-proxy replacement |
| Masquerading | SNAT to the node IP for traffic leaving the cluster, on by default. `bpf.masquerade: true` for eBPF |
| Egress Gateway NAT | SNAT, on the gateway node |
| `egressIP` and `interface` | One or the other. A policy with both is ignored. With neither, the default route's interface |

**My Doubts**

> **Where do SNAT and DNAT happen?**
> *The Service DNAT happens when the packet leaves the pod (eBPF on the lxc) or at `connect()` time (socket load balancing). Traffic from outside through a NodePort is translated on `eth0`. SNAT happens on the way out of the cluster, on `eth0`, either on the pod's node or only on the gateway node when an Egress Gateway is in use.*

> **Where does the public IP live?**
> *You configure it on an interface of the gateway node. On AWS, that's an extra private IP on the ENI plus an Elastic IP.*

> **Does all the traffic get stuck on one node?**
> *The traffic that matches the policy does. In the open source version, if the gateway node fails, that traffic stops, and high availability is an Enterprise feature.*

> **Do I have to mark the Service to use the pool?**
> *Only if the pool has a `serviceSelector`. To request a specific IP, use the `lbipam.cilium.io/ips` annotation.*

> **What does announcing the IP mean?**
> *The IP isn't on any interface. On the same network, a node answers ARP for it (L2). On another network, a node teaches the router the route (BGP).*

> **Does Egress Gateway do DNAT or SNAT?**
> *SNAT. The gateway node replaces the pod's source IP with the egress IP on the way out and reverses it on the reply.*

> **Can an Egress Gateway policy use an IP address and a network interface together?**
> *No. `egressIP` and `interface` are mutually exclusive, and Cilium ignores a policy that sets both. Set one of them, or neither, in which case Cilium picks the interface of the default route and its first IP.*

> **What is masquerading in Cilium?**
> *It's the SNAT of traffic leaving the cluster to the node's IP, because pod IPs usually aren't routable outside. It's on by default, skips destinations inside `ipv4NativeRoutingCIDR`, and runs in eBPF with `bpf.masquerade: true` or in iptables as the legacy option.*

(cca-commands)=
## Commands and Ports: The CLI Works on the Cluster, and cilium-dbg Works on One Node

Three tools show up in the exam. The `cilium` CLI runs on your machine against the current kubeconfig context, and it installs, configures, and checks the whole cluster, mostly through the Helm chart. `cilium-dbg` runs inside an agent pod, for example with `kubectl -n kube-system exec -it <cilium-pod> -c cilium-agent -- cilium-dbg status`, and it asks that agent through its API, so it only sees that node. The `hubble` CLI reads flows from every node through Relay.

| `cilium` CLI command | What it does |
| --- | --- |
| `cilium install`, `cilium upgrade`, `cilium uninstall` | Installs, upgrades, or removes Cilium with the Helm chart. `--version`, `--helm-set`, and `--values` customize it |
| `cilium status --wait` | Waits until the components are ready and summarizes their state |
| `cilium connectivity test` | Deploys test pods and checks the datapath and policies |
| `cilium config view`, `cilium config set <key> <value>` | Reads or changes `cilium-config`. `set` restarts the agents |
| `cilium hubble enable` | Enables Hubble with Relay. `--ui` adds the UI |
| `cilium hubble port-forward`, `cilium hubble ui` | Forwards Relay to local port 4245, and opens the UI on 12000 |
| `cilium clustermesh enable`, `connect`, `status` | Deploys the clustermesh-apiserver, connects a pair of clusters, and checks the mesh |
| `cilium encryption status` | Shows the transparent encryption state |
| `cilium bgp peers`, `cilium bgp routes` | Shows the BGP sessions and routes |
| `cilium sysdump` | Collects logs and state from every node into one archive |

| Command inside the agent pod | What it shows |
| --- | --- |
| `cilium-dbg status --verbose` | Agent health, `KubeProxyReplacement`, IPAM, controllers, and proxy state |
| `cilium-dbg monitor` | Live BPF events. `--type` filters by `drop`, `trace`, `policy-verdict`, `l7`, `debug`, `capture`, `agent`, or `trace-sock`, and `-v` adds detail |
| `cilium-dbg endpoint list`, `cilium-dbg identity list` | The endpoints and identities this agent knows |
| `cilium-dbg policy get` | The policy rules loaded in the agent |
| `cilium-dbg service list`, `cilium-dbg bpf lb list` | Services and their backends, remote ones included |
| `cilium-dbg bpf ct list`, `bpf ipcache list`, `bpf egress list` | Conntrack entries, IP to identity mappings, and Egress Gateway rules |
| `cilium-dbg encrypt status` | This node's encryption state |
| `cilium-dbg debuginfo` | A dump of the agent's state from its API, in Markdown |
| `cilium-health status` | Connectivity from this node to the other nodes |
| `cilium-bugtool` | An archive with this node's debugging information |

For troubleshooting, pick the command by scope. `cilium-dbg monitor --type drop` shows where packets drop on one node, and `hubble observe --verdict DROPPED` shows the same across the cluster. `cilium-dbg debuginfo` dumps one agent's state, and [`cilium sysdump`](https://docs.cilium.io/en/stable/operations/troubleshooting/) collects everything from every node, running `debuginfo` on each agent along the way.

The agent's own API has no TCP port, since `cilium-dbg` reaches it through the UNIX socket `/var/run/cilium/cilium.sock`. The other components listen on default ports, listed in the [system requirements](https://docs.cilium.io/en/stable/operations/system_requirements/) and the Helm chart.

| Port | What listens |
| --- | --- |
| 4240/TCP | `cilium-health`, the health checks between nodes |
| 4244/TCP | Hubble server, inside the agent on each node |
| 4245/TCP | Hubble Relay, and the local port of `cilium hubble port-forward` |
| 12000/TCP | The local port of `cilium hubble ui` |
| 4250/TCP | Mutual authentication between agents |
| 9879/TCP | Agent health API, on localhost only |
| 9962/TCP | Agent Prometheus metrics |
| 9963/TCP | Operator Prometheus metrics |
| 9964/TCP | Envoy Prometheus metrics |
| 9965/TCP | Hubble metrics |
| 2379/TCP | clustermesh-apiserver etcd, exposed on NodePort 32379 by default |
| 8472/UDP | VXLAN tunnel |
| 6081/UDP | Geneve tunnel |
| 51871/UDP | WireGuard |
| ESP (IP protocol 50) | IPsec |
| 179/TCP | BGP |

**My Doubts**

> **How do I see network information for troubleshooting?**
> *It depends on the scope. `cilium-dbg debuginfo` prints one agent's state from inside its pod. `cilium sysdump` runs on your machine and collects logs and state from every node into an archive, including `debuginfo` from each agent. For live traffic, `cilium-dbg monitor --type drop` covers one node and `hubble observe` the whole cluster.*

> **Which port does the agent listen on?**
> *Its API isn't on a TCP port. `cilium-dbg` uses the UNIX socket `/var/run/cilium/cilium.sock`. Over TCP, the node serves the cluster health checks on 4240, the Hubble server on 4244, and agent metrics on 9962 when they're enabled.*

> **`cilium-dbg monitor` or `hubble observe`?**
> *Both read the datapath's events. `cilium-dbg monitor` shows the raw events of one node from inside its agent pod, and `hubble observe` shows enriched flows from every node through Relay, with filters by pod, verdict, and protocol.*

(cca-annotations)=
## Annotations and Labels: Annotations Tune One Object, and Identity Labels Select Policy Peers

Annotations show up in almost every domain, so I gathered them here. An annotation changes how Cilium treats one Service, Ingress, or pod, and most of them only work after a Helm value turns the feature on. The labels in the second table come from the agent, which adds them to identities by itself, without a webhook. A policy selects peers by them even though `kubectl get pod --show-labels` doesn't list them.

| Annotation | On | What it does |
| --- | --- | --- |
| `service.cilium.io/global: "true"` | Service | Balances the Service across the Cluster Mesh clusters |
| `service.cilium.io/shared: "false"` | Service | Stops this cluster from advertising its pods to the others. The default is `"true"` |
| `service.cilium.io/affinity` | Service | `local`, `remote`, or `none` (default) for a global Service |
| `service.cilium.io/lb-l7: enabled` | Service | Sends the traffic through Envoy for per-request load balancing (Beta), with `loadBalancer.l7.backend=envoy` |
| `service.cilium.io/lb-l7-algorithm` | Service | `round_robin`, `least_request`, or `random` for that Envoy load balancing. The default comes from `loadBalancer.l7.algorithm` |
| `service.cilium.io/type` | Service | Exposes only that type (`LoadBalancer` or `NodePort`), without the other frontends it normally brings along |
| `service.cilium.io/node`, `service.cilium.io/node-selector` | Service | Exposes the Service only on nodes with a matching `service.cilium.io/node` label |
| `service.cilium.io/forwarding-mode` | Service | `dsr` or `snat` for this Service, with `bpf.lbModeAnnotation=true`. Set it when creating the Service |
| `service.cilium.io/lb-algorithm` | Service | `random` or `maglev` for this Service, with `bpf.lbAlgorithmAnnotation=true`. Set it when creating the Service |
| `service.cilium.io/src-ranges-policy` | Service | Makes `loadBalancerSourceRanges` an allow list (`allow`, the default) or a deny list (`deny`) |
| `lbipam.cilium.io/ips` | Service | Requests specific IPs from the LB IPAM pool |
| `lbipam.cilium.io/sharing-key` | Service | Services with the same key share one IP when their ports don't conflict |
| `ingress.cilium.io/loadbalancer-mode` | Ingress | `dedicated` or `shared`, overriding `ingressController.loadbalancerMode` |
| `ingress.cilium.io/tls-passthrough` | Ingress | Passes TLS through to the backend instead of terminating it in Envoy |
| `kubernetes.io/egress-bandwidth`, `kubernetes.io/ingress-bandwidth` | Pod | Rate limits such as `"10M"`, enforced by the [Bandwidth Manager](https://docs.cilium.io/en/stable/network/kubernetes/bandwidth-manager/) with `bandwidthManager.enabled=true` |
| `policy.cilium.io/proxy-visibility` | Pod | L7 visibility for Hubble, as `"<Ingress/80/TCP/HTTP>"`. No longer supported, and a CNP with an L7 rule replaces it |

| Label | What it matches in a policy |
| --- | --- |
| `k8s:io.kubernetes.pod.namespace` | The peer's namespace, in `fromEndpoints` or `toEndpoints`. It isn't allowed in a CNP's `endpointSelector` |
| `io.cilium.k8s.policy.serviceaccount` | The pod's ServiceAccount |
| `io.cilium.k8s.namespace.labels.<key>` | A label of the pod's namespace |
| `io.cilium.k8s.policy.cluster` | The source cluster in Cluster Mesh |
| `reserved:world`, `reserved:host`, `reserved:ingress`, `reserved:health` | Endpoints that aren't pods, such as traffic from outside the cluster, the node itself, Envoy in front of an Ingress or Gateway, and the health checks |

## References

- [Cilium Certified Associate (CCA) (Linux Foundation)](https://training.linuxfoundation.org/certification/cilium-certified-associate-cca/)
- [Kubernetes Networking Overview (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Cilium-Certified-Associate-CCA-Certification/Cilium-Overview/Kubernetes-Networking-Overview/page)
- [Cilium Overview (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Cilium-Certified-Associate-CCA-Certification/Cilium-Overview/Cilium-Overview/page)
- [Architecture (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Cilium-Certified-Associate-CCA-Certification/Cilium-Overview/Architecture/page)
- [eBPF Basics (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Cilium-Certified-Associate-CCA-Certification/Cilium-Overview/eBPF-Basics/page)
- [IP Address Management IPAM (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Cilium-Certified-Associate-CCA-Certification/Exploring-Cilium/IP-Address-Management-IPAM/page)
- [Routing Modes (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Cilium-Certified-Associate-CCA-Certification/Exploring-Cilium/Routing-Modes/page)
- [Kube Proxy less (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Cilium-Certified-Associate-CCA-Certification/Exploring-Cilium/Kube-Proxy-less/page)
- [Terminology (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Cilium-Certified-Associate-CCA-Certification/Exploring-Cilium/Terminology/page)
- [Packet Walk (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Cilium-Certified-Associate-CCA-Certification/Exploring-Cilium/Packet-Walk/page)
- [Cilium CLI (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Cilium-Certified-Associate-CCA-Certification/Exploring-Cilium/Cilium-CLI/page)
- [Security Introduction (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Cilium-Certified-Associate-CCA-Certification/Network-Policy/Security-Introduction/page)
- [Network Policy Limitations (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Cilium-Certified-Associate-CCA-Certification/Network-Policy/Network-Policy-Limitations/page)
- [Cilium Network Policy (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Cilium-Certified-Associate-CCA-Certification/Network-Policy/Cilium-Network-Policy/page)
- [Demo Cilium Network Policy Part 1 (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Cilium-Certified-Associate-CCA-Certification/Network-Policy/Demo-Cilium-Network-Policy-Part-1/page)
- [Demo Cilium Network Policy Part 2 (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Cilium-Certified-Associate-CCA-Certification/Network-Policy/Demo-Cilium-Network-Policy-Part-2/page)
- [Policy Audit Mode (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Cilium-Certified-Associate-CCA-Certification/Network-Policy/Policy-Audit-Mode/page)
- [What is a Service Mesh (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Cilium-Certified-Associate-CCA-Certification/Service-Mesh/What-is-a-Service-Mesh/page)
- [Cilium Service Mesh vs Others (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Cilium-Certified-Associate-CCA-Certification/Service-Mesh/Cilium-Service-Mesh-vs-Others/page)
- [Cilium Ingress (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Cilium-Certified-Associate-CCA-Certification/Service-Mesh/Cilium-Ingress/page)
- [Cilium Gateway API (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Cilium-Certified-Associate-CCA-Certification/Service-Mesh/Cilium-Gateway-API/page)
- [Network Policies with Ingress Gateway API (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Cilium-Certified-Associate-CCA-Certification/Service-Mesh/Network-Policies-with-Ingress-Gateway-API/page)
- [Cilium Encryption (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Cilium-Certified-Associate-CCA-Certification/Service-Mesh/Cilium-Encryption/page)
- [mTLS (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Cilium-Certified-Associate-CCA-Certification/Service-Mesh/mTLS/page)
- [Hubble Basics (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Cilium-Certified-Associate-CCA-Certification/Observability/Hubble-Basics/page)
- [Prometheus and Grafana Metrics (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Cilium-Certified-Associate-CCA-Certification/Observability/Prometheus-and-Grafana-Metrics/page)
- [Demo Hubble (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Cilium-Certified-Associate-CCA-Certification/Observability/Demo-Hubble/page)
- [Installation Overview (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Cilium-Certified-Associate-CCA-Certification/Installing-Configuring-Cilium/Installation-Overview/page)
- [Installation with CLI (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Cilium-Certified-Associate-CCA-Certification/Installing-Configuring-Cilium/Installation-with-CLI/page)
- [Installation with Helm (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Cilium-Certified-Associate-CCA-Certification/Installing-Configuring-Cilium/Installation-with-Helm/page)
- [Note About Cilium CLI (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Cilium-Certified-Associate-CCA-Certification/Installing-Configuring-Cilium/Note-About-Cilium-CLI/page)
- [Cluster Mesh Basics (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Cilium-Certified-Associate-CCA-Certification/Cluster-Mesh/Cluster-Mesh-Basics/page)
- [Global Service (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Cilium-Certified-Associate-CCA-Certification/Cluster-Mesh/Global-Service/page)
- [Cluster Mesh Network Policy (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Cilium-Certified-Associate-CCA-Certification/Cluster-Mesh/Cluster-Mesh-Network-Policy/page)
- [Egress Gateway (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Cilium-Certified-Associate-CCA-Certification/BGP-External-Networking/Egress-Gateway/page)
- [LoadBalancer IPAM (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Cilium-Certified-Associate-CCA-Certification/BGP-External-Networking/LoadBalancer-IPAM/page)
- [BGP (Border Gateway Protocol) (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Cilium-Certified-Associate-CCA-Certification/BGP-External-Networking/BGPBorder-Gateway-Protocol/page)
- [L2 Announcement (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Cilium-Certified-Associate-CCA-Certification/BGP-External-Networking/L2-Announcement/page)
- [Routing (Cilium)](https://docs.cilium.io/en/stable/network/concepts/routing/)
- [Kubernetes Without kube-proxy (Cilium)](https://docs.cilium.io/en/stable/network/kubernetes/kubeproxy-free/)
- [Component Overview (Cilium)](https://docs.cilium.io/en/stable/overview/component-overview/)
- [Terminology (Cilium)](https://docs.cilium.io/en/stable/gettingstarted/terminology/)
- [Tuning Guide (Cilium)](https://docs.cilium.io/en/stable/operations/performance/tuning/)
- [Policy Enforcement Modes (Cilium)](https://docs.cilium.io/en/stable/security/policy/intro/)
- [Layer 3 Policies (Cilium)](https://docs.cilium.io/en/stable/security/policy/layer3/)
- [Using Kubernetes Constructs In Policy (Cilium)](https://docs.cilium.io/en/stable/security/policy/kubernetes/)
- [Envoy (Cilium)](https://docs.cilium.io/en/stable/security/network/proxy/envoy/)
- [Kubernetes Ingress Support (Cilium)](https://docs.cilium.io/en/stable/network/servicemesh/ingress/)
- [Gateway API Support (Cilium)](https://docs.cilium.io/en/stable/network/servicemesh/gateway-api/gateway-api/)
- [Gateway API HTTPS Example (Cilium)](https://docs.cilium.io/en/stable/network/servicemesh/gateway-api/https/)
- [Service Mesh (Cilium)](https://docs.cilium.io/en/stable/network/servicemesh/)
- [Proxy Load Balancing for Kubernetes Services (Cilium)](https://docs.cilium.io/en/stable/network/servicemesh/envoy-load-balancing/)
- [IPsec Transparent Encryption (Cilium)](https://docs.cilium.io/en/stable/security/network/encryption-ipsec/)
- [WireGuard Transparent Encryption (Cilium)](https://docs.cilium.io/en/stable/security/network/encryption-wireguard/)
- [Mutual Authentication (Cilium)](https://docs.cilium.io/en/stable/network/servicemesh/mutual-authentication/mutual-authentication/)
- [Network Observability with Hubble (Cilium)](https://docs.cilium.io/en/stable/observability/hubble/)
- [Layer 7 Protocol Visibility (Cilium)](https://docs.cilium.io/en/stable/observability/visibility/)
- [Layer 7 Protocol Visibility, v1.15 (Cilium)](https://docs.cilium.io/en/v1.15/observability/visibility/)
- [Bandwidth Manager (Cilium)](https://docs.cilium.io/en/stable/network/kubernetes/bandwidth-manager/)
- [CNI Chaining (Cilium)](https://docs.cilium.io/en/stable/installation/cni-chaining/)
- [Global Services (Cilium)](https://docs.cilium.io/en/stable/network/clustermesh/global-services/)
- [Service Affinity (Cilium)](https://docs.cilium.io/en/stable/network/clustermesh/affinity/)
- [Egress Gateway (Cilium)](https://docs.cilium.io/en/stable/network/egress-gateway/egress-gateway/)
- [Masquerading (Cilium)](https://docs.cilium.io/en/stable/network/concepts/masquerading/)
- [LoadBalancer IP Address Management (Cilium)](https://docs.cilium.io/en/stable/network/lb-ipam/)
- [Cilium BGP Control Plane (Cilium)](https://docs.cilium.io/en/stable/network/bgp-control-plane/bgp-control-plane/)
- [L2 Announcements (Cilium)](https://docs.cilium.io/en/stable/network/l2-announcements/)
- [Troubleshooting (Cilium)](https://docs.cilium.io/en/stable/operations/troubleshooting/)
- [Command Reference (Cilium)](https://docs.cilium.io/en/stable/cmdref/)
- [System Requirements (Cilium)](https://docs.cilium.io/en/stable/operations/system_requirements/)
- [Helper Functions (eBPF Docs)](https://docs.ebpf.io/linux/helper-function/)
- [Helm values.yaml (Cilium GitHub)](https://github.com/cilium/cilium/blob/main/install/kubernetes/cilium/values.yaml)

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
      "headline": "CCA Revision: The Cilium Certified Associate Exam, Domain by Domain",
      "description": "My revision notes for the Cilium Certified Associate (CCA) exam, one section per domain, from architecture and policy to Cluster Mesh and BGP, with exam cues and the questions I asked.",
      "datePublished": "2026-12-17",
      "inLanguage": "en",
      "url": "https://carlosneto.dev/blog/2026/2026-12-17-cca-revision/",
      "mainEntityOfPage": "https://carlosneto.dev/blog/2026/2026-12-17-cca-revision/",
      "image": "https://carlosneto.dev/_static/2026/2026-12-17/cca-revision-architecture/step-6.webp",
      "keywords": ["Cilium", "CCA", "Cilium Certified Associate", "eBPF", "Kubernetes networking"],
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
        {"@type": "ListItem", "position": 3, "name": "CCA Revision: The Cilium Certified Associate Exam, Domain by Domain"}
      ]
    }
  ]
}
</script>
```
