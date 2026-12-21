---
tags: cilium, ebpf, certification, exam-revision
date: "2026-12-18"
category: Kubernetes
author: Carlos Neto
title: "CCA Revision: The Cilium Certified Associate Exam, Domain by Domain"
description: "My revision notes for the Cilium Certified Associate (CCA) exam, one section per domain, from eBPF and architecture to BGP and Cluster Mesh, with exam cues and the questions I asked."
myst:
  html_meta:
    description: "My revision notes for the Cilium Certified Associate (CCA) exam, one section per domain, from eBPF and architecture to BGP and Cluster Mesh, with exam cues and the questions I asked."
og:title: "CCA Revision: The Cilium Certified Associate Exam, Domain by Domain"
og:description: "My revision notes for the Cilium Certified Associate (CCA) exam, one section per domain, from eBPF and architecture to BGP and Cluster Mesh, with exam cues and the questions I asked."
---

*__Publication Date:__ 2026/12/18*

---

# CCA Revision: The Cilium Certified Associate Exam, Domain by Domain

This blog post covers my revision for the Cilium Certified Associate (CCA) exam, with a short summary of every exam domain plus its key takeaways, examples, an animated diagram, a cheat sheet of exam cues, and the questions and answers that came up while I studied.

```{toc}
```

(cca-ebpf)=
## eBPF (10%)

> *Small Programs Run Inside the Kernel When Events Happen*

eBPF (_extended Berkeley Packet Filter_) is a Linux kernel technology that lets you run custom programs in kernel space when an event hits a hook, such as a system call or a packet arriving. They run where the event happens, with no trip to user space, so they're fast. That's why Cilium runs its forwarding, load balancing, and policy in eBPF.

Programs get hooks, BPF maps to keep state and share it with user space, and helpers to get data from the kernel. Unlike patching the kernel or writing a module, a program loads without a reboot or a per-kernel rebuild, and the verifier first rejects unbounded loops and invalid memory access, so a bug can't crash the machine.

Cilium attaches most of its eBPF programs to three kinds of kernel hooks.

__[XDP](https://docs.ebpf.io/linux/program-type/BPF_PROG_TYPE_XDP/)__ (_eXpress Data Path_) runs in the network card driver, only on packets coming into the machine (_ingress only_), so Cilium can drop or forward them before the kernel spends any work on them.

__[TC](https://docs.ebpf.io/linux/program-type/BPF_PROG_TYPE_SCHED_CLS/)__ (_Traffic Control_) runs in both directions after the kernel builds the packet. It's Cilium's main hook, where it enforces policy, does NAT, and forwards pod traffic.

__[Socket hooks](https://docs.ebpf.io/linux/program-type/BPF_PROG_TYPE_CGROUP_SOCK_ADDR/)__ run when an application makes a socket system call, such as [`connect()`](https://man7.org/linux/man-pages/man2/connect.2.html) to open a connection to a Service IP. Cilium swaps that IP for a backend pod IP right there, before the first packet exists.

BPF started in 1992 to filter packets for [tcpdump](https://www.tcpdump.org/), and eBPF (Linux 3.18) added maps, the verifier, and new hooks. I needed a whole post for this domain, [eBPF: Superpowers for the Linux Kernel](/blog/2026/2026-12-16-ebpf.md).

These are some of the helpers Cilium's datapath calls.

| Helper | What it does | How Cilium uses it |
| --- | --- | --- |
| [`bpf_map_lookup_elem()`](https://docs.ebpf.io/linux/helper-function/bpf_map_lookup_elem/) | Looks up a key in a BPF map | Reads Services, endpoints, policies, and connection tracking, which all live in maps |
| [`bpf_redirect()`](https://docs.ebpf.io/linux/helper-function/bpf_redirect/)<br>[`bpf_redirect_peer()`](https://docs.ebpf.io/linux/helper-function/bpf_redirect_peer/) | Sends the packet to another network interface | Delivers a packet straight to a pod's interface |
| [`bpf_skb_store_bytes()`](https://docs.ebpf.io/linux/helper-function/bpf_skb_store_bytes/)<br>[`bpf_l3_csum_replace()`](https://docs.ebpf.io/linux/helper-function/bpf_l3_csum_replace/)<br>[`bpf_l4_csum_replace()`](https://docs.ebpf.io/linux/helper-function/bpf_l4_csum_replace/) | Rewrites bytes in the packet and fixes its checksums | Changes addresses for NAT and Service traffic in tc |
| [`bpf_tail_call()`](https://docs.ebpf.io/linux/helper-function/bpf_tail_call/) | Jumps to another eBPF program and never returns | Splits the datapath into smaller programs |
| [`bpf_perf_event_output()`](https://docs.ebpf.io/linux/helper-function/bpf_perf_event_output/) | Sends an event to user space | Sends drop and debug events, which `cilium-dbg monitor` reads |

**Draw It For Me**

```{animation} /_static/2026/2026-12-18/cca-revision-ebpf/
Animated revision of the eBPF domain, with user space, kernel space, and hardware stacked from top to bottom. An eBPF program runs in kernel space when an event hits its hook, such as a syscall or a packet arriving. You compile to bytecode, the verifier checks it, the JIT makes it native, and it attaches to a hook. Unlike a kernel module, eBPF loads with no reboot or per-kernel rebuild, and a bug can't crash the machine. XDP drops earliest in the driver, TC is Cilium's main hook both ways, and socket hooks act at connect(). BPF filtered packets for tcpdump in 1992. eBPF came in Linux 3.18 with maps, the verifier, and new hooks. BPF maps keep state for both worlds. The agent writes them, programs read them, and Envoy reads ipcache. Programs only call helpers. bpf_perf_event_output() sends the events that cilium-dbg monitor reads. A new Service or policy only updates maps. A new pod gets a program attached to its lxc. eBPF keeps L3/L4. L7 goes to Envoy and DNS to the agent's proxy, too heavy for the verifier's limits. iptables walks its rules one by one, while eBPF does one hash lookup. The gap shows at scale.
```

**Key Takeaways**

- eBPF runs custom programs in kernel space when an event hits a hook, with no trip to user space.
- Programs get hooks, BPF maps to share state with user space, and helpers to get data from the kernel.
- Unlike patching the kernel or writing a module, eBPF needs no reboot or per-kernel rebuild, and the verifier checks every program first.
- Cilium uses XDP in the driver (ingress only), TC in both directions as its main hook, and socket hooks at [`connect()`](https://man7.org/linux/man-pages/man2/connect.2.html).

**Exam Cue**

| Exam cue | What to remember |
| --- | --- |
| Safety, speed, and the bridge to user space | The verifier, the JIT, and BPF maps |
| Reboot or kernel rebuild | Neither is needed |
| "eBPF runs arbitrary code in the kernel" | False. The code is verified and sandboxed |
| XDP | eXpress Data Path. In the network card driver, before the network stack, ingress only |
| iptables versus eBPF | A linear list versus a hash lookup. The gap shows at scale |
| L3/L4 versus L7 in eBPF | eBPF handles L3/L4. L7 goes to Envoy, and DNS to the agent's DNS proxy |
| Kernel module versus eBPF | A module runs unchecked and needs a rebuild per kernel. eBPF is verified and needs neither |
| Loading a program | Needs root, or `CAP_BPF` plus `CAP_NET_ADMIN` for networking programs. Nothing skips the verifier |
| Loops | Only bounded loops pass the verifier |
| TC hook | Traffic Control. After the skb exists, in both directions. Cilium's main hook |
| Socket hook | Translates a Service at [`connect()`](https://man7.org/linux/man-pages/man2/connect.2.html) with kube-proxy replacement |
| New Service or policy | Only map updates. A new pod gets a program on its lxc |
| Envoy and eBPF | Envoy runs in user space and only reads the ipcache map |
| History | BPF in 1992 for tcpdump. eBPF in Linux 3.18. [kprobes](https://docs.ebpf.io/linux/program-type/BPF_PROG_TYPE_KPROBE/) (_kernel probes_, hooks on almost any kernel function) in Linux 4.1 |

**My Doubts**

> **Can I run any program in the kernel?**
> *No. eBPF is for small, specific logic. A program has to finish, has a size limit, and can only call helpers, so it can't open files or use the network like an application.*

> **Is the verifier a command I run?**
> *No. It's part of the kernel and runs on its own when a program loads. It doesn't test whether the program works. It only makes sure the program can't break the kernel.*

> **Does the verifier forbid every loop?**
> *Only unbounded ones. A loop with a limit is allowed.*

> **Does eBPF talk to the hardware directly?**
> *No. It runs on kernel hooks, and the closest one to the hardware is XDP, in the driver.*

> **If netfilter is already loaded, why eBPF? Is the comparison with a kernel module even fair?**
> *They're two comparisons. Against a kernel module, eBPF puts your own logic (identities, a Service map) in the kernel safely. Against iptables, it swaps sequential lists for hash lookups.*

> **What happens without XDP?**
> *The TC hook catches the packet, a little later and in both directions. Socket hooks sit higher up, close to the application.*

> **Does Envoy run eBPF?**
> *No, Envoy runs in user space. Cilium's Envoy only reads one map, the ipcache, through the `bpf()` syscall, to learn the source identity. Reading a map doesn't need a hook.*

> **Does every new pod or Service load a new program into the kernel?**
> *A new Service or policy only updates maps. A new pod gets a program attached to its lxc, plus map entries. Most of the time the programs stay the same and only the maps change.*

> **Why doesn't eBPF handle L7 itself?**
> *Because of the verifier's limits. Reassembling TCP, parsing HTTP, and decrypting TLS are too heavy for the kernel, so Cilium hands L7 to Envoy.*

(cca-architecture)=
## Architecture (20%)

> *The Agent Programs the Kernel, and Identity Replaces the IP*

Cilium is a cloud native networking solution that provides security, observability, and performance at scale, powered by eBPF kernel technology.

Cilium is more than a CNI. It provides a sidecarless [service mesh](#cca-service-mesh), replaces kube-proxy to avoid the performance cost of large iptables rule sets, enforces [L7 Network Policies](#cca-network-policy), offers network observability through [Hubble](#cca-network-observability), encrypts traffic between nodes, supports [BGP](#cca-bgp), and connects multiple clusters with [Cluster Mesh](#cca-cluster-mesh).

The Cilium main components are:

**cilium-agent:** DaemonSet that watches the kube-apiserver, loads eBPF programs and writes their maps, assigns pod IPs and identities, and hosts the Hubble server ([Network Observability](#cca-network-observability)). It also serves a [JSON API](https://docs.cilium.io/en/stable/api/) on a local unix socket, which `cilium-dbg` connects to. Agents share nodes, pods, and identities as CRDs (`CiliumNode`, `CiliumEndpoint`, `CiliumIdentity`), or in an optional etcd kvstore.

```bash
k -n kube-system get ds cilium                                                    # one agent pod per node
k -n kube-system exec ds/cilium -- cilium-dbg status | grep KubeProxyReplacement  # is kube-proxy replacement on
```

**cilium-envoy:** DaemonSet that proxies L7 traffic, such as HTTP policies, Ingress, and Gateway API, while eBPF handles L3/L4. The `cilium-agent` configures it over xDS. Envoy can also run [embedded](https://github.com/cilium/cilium/blob/main/install/kubernetes/cilium/values.yaml) in the `cilium-agent` container ([`envoy.enabled: false`](https://docs.cilium.io/en/stable/helm-reference/)), and it's optional ([`l7Proxy: false`](https://docs.cilium.io/en/stable/helm-reference/)).

```bash
k -n kube-system get ds cilium-envoy  # missing when Envoy runs embedded
```

**cilium-operator:** Deployment for cluster-wide work, such as IPAM, identity cleanup, and Cluster Mesh, and stays out of the traffic path.

```bash
k -n kube-system get deploy cilium-operator  # 2 replicas by default
```

These are the main components, and a few more come with optional features. __Hubble Relay__ collects flows from every node and __Hubble UI__ shows them, covered in [Network Observability](#cca-network-observability). The __clustermesh-apiserver__, with its own etcd, shares a cluster's Services, identities, and nodes with the other clusters, covered in [Cluster Mesh](#cca-cluster-mesh).

**IPAM** (IP Address Management) is how Cilium gives each pod an IP, and its mode can't change on a running cluster. The main modes are the default **[cluster-pool](https://docs.cilium.io/en/stable/network/concepts/ipam/cluster-pool/)**, where each node gets a [`CiliumNode`](https://docs.cilium.io/en/stable/crdlist/) object, created automatically by the agent and updated by the operator, that defines the node's pod IP range. In **[kubernetes](https://docs.cilium.io/en/stable/network/concepts/ipam/kubernetes/)** mode, kube-controller-manager assigns the range automatically in `Node.spec.podCIDR`. In **[multi-pool](https://docs.cilium.io/en/stable/network/concepts/ipam/multi-pool/)** mode, you define the [`CiliumPodIPPool`](https://docs.cilium.io/en/stable/crdlist/) objects and each pod picks one with an annotation. The cloud modes, **[AWS ENI](https://docs.cilium.io/en/stable/network/concepts/ipam/eni/)** and **[Azure](https://docs.cilium.io/en/stable/network/concepts/ipam/azure/)**, take the IPs from the provider's network.

| IPAM mode | Who allocates | Where the IPs come from | Who picks the range |
| --- | --- | --- | --- |
| cluster-pool (default) | Cilium operator | A `CiliumNode` per node, created by the agent and owned by the Node through an [`ownerReference`](https://kubernetes.io/docs/concepts/overview/working-with-objects/owners-dependents/). The range is in `spec.ipam.podCIDRs` | The operator, per node |
| kubernetes | kube-controller-manager | `Node.spec.podCIDR`, assigned automatically when kube-controller-manager runs with `--allocate-node-cidrs`. | Kubernetes, per node |
| multi-pool | Cilium operator | `CiliumPodIPPool` objects that you create, or that the operator creates if [`ipam.operator.autoCreateCiliumPodIPPools`](https://docs.cilium.io/en/stable/helm-reference/) is set | The pod, with the `ipam.cilium.io/ip-pool` annotation (the pool's name), or the pool's own selectors match the pod |
| Cloud provider (AWS ENI, Azure) | Cilium operator, through the provider's API | AWS ENI IPs from the VPC, or Azure private IPs from the VNet | The operator, from the provider's API |

Cilium has two [routing modes](https://docs.cilium.io/en/stable/network/concepts/routing/) for traffic between nodes. **[Tunnel](https://docs.cilium.io/en/stable/network/concepts/routing/#encapsulation)** mode, the default, wraps pod packets between node IPs with VXLAN (UDP 8472) or Geneve (UDP 6081), so the network only needs to know the nodes, at the cost of about 50 bytes of MTU. **[Native](https://docs.cilium.io/en/stable/network/concepts/routing/#native-routing)** routing ([`routingMode: native`](https://docs.cilium.io/en/stable/helm-reference/) plus [`ipv4NativeRoutingCIDR`](https://docs.cilium.io/en/stable/helm-reference/)) skips the envelope and its MTU cost, so the network needs routes to the pod ranges, from static routes, BGP, or [`autoDirectNodeRoutes`](https://docs.cilium.io/en/stable/helm-reference/).

**kube-proxy** is the [node component](https://kubernetes.io/docs/reference/networking/virtual-ips/) that makes a Service IP reach a pod, by default with iptables rules, and the rule list grows with every Service. Cilium runs alongside it by default, but its [kube-proxy replacement](https://docs.cilium.io/en/stable/network/kubernetes/kubeproxy-free/) moves that work to eBPF. The [socket hook](#cca-ebpf) picks the backend at [`connect()`](https://man7.org/linux/man-pages/man2/connect.2.html), and other traffic gets a hash map lookup per packet, so there's no rule list to walk. More in [Back to Basics: How Kubernetes Services Work](/blog/2026/2026-12-13-kubernetes-services.md).

Turning it on takes [`kubeProxyReplacement: true`](https://docs.cilium.io/en/stable/helm-reference/), [`k8sServiceHost`](https://docs.cilium.io/en/stable/helm-reference/) and [`k8sServicePort`](https://docs.cilium.io/en/stable/helm-reference/) (the only way left to find the kube-apiserver), and deleting the kube-proxy DaemonSet and ConfigMap. Ingress, Gateway API, L2 announcements, Egress Gateway, and eBPF masquerading all need it.

An **endpoint** is a pod with its own IP and ID (`cilium-dbg endpoint list`). An **identity** is a number per set of labels, also scoped by namespace, service account, and cluster (`cilium-dbg identity list`). A new pod with the same labels gets a new IP but the same identity, so no policy changes.

On the way out, a packet leaves the pod's `eth0` and crosses a [veth pair](https://man7.org/linux/man-pages/man4/veth.4.html) to its other end on the node, the `lxc` interface. The eBPF program on `lxc` picks the destination pod and finds which node it lives on. In tunnel mode, `cilium_vxlan` then wraps the packet in an envelope with the node IPs, and the node's `eth0` sends it over the physical network. I needed a whole post for this path, [Cilium: A Deep Dive into Packet Flow in Kubernetes](/blog/2026/2026-12-10-cilium-packet-flow.md).

**Draw It For Me**

```{animation} /_static/2026/2026-12-18/cca-revision-architecture/
Animated revision of the Architecture domain, with the control plane on top, two nodes below, and a box with what to remember. Cilium is the CNI. The cilium-agent DaemonSet watches the kube-apiserver and loads eBPF on every node. cilium-envoy, another DaemonSet, handles L7 with config from the agent over xDS. eBPF keeps L3/L4. cilium-operator, a Deployment with two replicas, does cluster-wide work and stays out of the traffic path. Optional features add Hubble Relay and UI, and the clustermesh-apiserver for Cluster Mesh. In the default cluster-pool IPAM, the operator gives each node a slice of the Pod CIDR in CiliumNode. The agent gives each pod an IP from its node's slice and an identity from its labels. A new pod with the same labels gets a new IP but the same identity, so no policy has to change. A packet leaves the pod's eth0 through a veth pair to lxc, where eBPF finds the node of its destination. In tunnel mode, the default, cilium_vxlan wraps it in UDP 8472 and the node's eth0 sends it out. On Node 2, eBPF unwraps it and checks policy by identity. Routing uses the IP, policy the identity. Native routing skips the envelope and its MTU cost, so the network needs routes to every Pod CIDR. kubeProxyReplacement=true moves Services from kube-proxy's iptables rules to eBPF hash lookups. If the agent stops, its programs and maps stay in the kernel, so existing traffic keeps flowing.
```

**Key Takeaways**

- Cilium's eBPF programs connect pods, load balance Services, and enforce policy in the kernel, with policies that follow pod identities instead of IPs.
- `cilium-agent` loads eBPF and assigns pod IPs and identities, `cilium-envoy` proxies L7 and is optional, and `cilium-operator` does cluster-wide work outside the traffic path.
- IPAM gives each node a slice of the Pod CIDR, in cluster-pool mode by default.
- Tunnel mode wraps packets in VXLAN or Geneve at an MTU cost, while native routing skips the envelope but needs routes to the pod ranges.
- [`kubeProxyReplacement: true`](https://docs.cilium.io/en/stable/helm-reference/) moves Services from iptables to eBPF hash lookups.
- On the way out, a packet goes from the pod's `eth0` to `lxc`, then `cilium_vxlan`, then the node's `eth0`.

**Exam Cue**

| Exam cue | What to remember |
| --- | --- |
| Who loads the eBPF programs | The agent, a DaemonSet. The operator is a Deployment |
| L3/L4 versus L7 | eBPF handles L3/L4, Envoy handles L7, with one Envoy per node |
| Default IPAM | cluster-pool, run by the operator, recorded in `CiliumNode` |
| Default routing | VXLAN tunnel on UDP 8472. Geneve uses 6081. Native routing needs routes in the network |
| [`kubeProxyReplacement`](https://docs.cilium.io/en/stable/helm-reference/) default | `false`. Replacing kube-proxy requires [`k8sServiceHost`](https://docs.cilium.io/en/stable/helm-reference/) and [`k8sServicePort`](https://docs.cilium.io/en/stable/helm-reference/) |
| Where identity comes from | Labels, not the IP |
| `cilium_lxc` versus `cilium_ipcache` | `cilium_lxc` says how to reach a local pod. `cilium_ipcache` says which node an IP lives on and its identity |
| No CNI installed | Pods get no IP and nodes stay `NotReady` |
| Where Envoy runs | The `cilium-envoy` DaemonSet by default, or embedded in the agent. Never one per pod |
| Who talks to the Kubernetes etcd | Only the kube-apiserver. The agent watches the kube-apiserver, and only reads an etcd of its own (kvstore or Cluster Mesh) when one is configured |
| Endpoint versus identity | An endpoint is a pod (`cilium-dbg endpoint list`). An identity is a number per label set (`cilium-dbg identity list`) |
| Tunnel overhead | About 50 bytes per packet, which lowers the MTU |
| Native routing settings | [`routingMode: native`](https://docs.cilium.io/en/stable/helm-reference/) and [`ipv4NativeRoutingCIDR`](https://docs.cilium.io/en/stable/helm-reference/). [`autoDirectNodeRoutes`](https://docs.cilium.io/en/stable/helm-reference/) on a shared L2 network |
| BPF maps after a restart | Pinned under `/sys/fs/bpf`. They survive an agent restart, not a node reboot |
| Agent down | Existing traffic keeps flowing. New pods get no network and policy changes aren't applied |
| Operator down | Networking keeps working, but a new node gets no Pod CIDR range |
| What the agent does | Loads eBPF, gives pods IPs from its node's range, allocates identities, and publishes its state to the data store |
| Data store | CRDs by default. An etcd kvstore is optional |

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
> *Existing traffic keeps flowing, because programs and maps stay in the kernel. New pods get no network and policy changes aren't applied.*

> **Do I need the operator if the agent already runs everywhere?**
> *Yes, for what no single node should decide, such as splitting IP ranges, cleaning up identities, and Cluster Mesh. If it goes down, networking continues, but a new node gets no range.*

> **What is the agent responsible for? Does it assign IPs and publish to the kvstore?**
> *Yes to both. The agent gives each pod an IP, loads the eBPF programs, allocates identities, and publishes them to the data store (CRDs by default, etcd only if configured). Splitting ranges and cleaning up identities is the operator's job.*

> **Is an endpoint the same as an EndpointSlice?**
> *No. An EndpointSlice lists the pods behind a Service. A CiliumEndpoint exists for every pod and holds its identity and policy state.*

> **Does Cilium exist without Kubernetes?**
> *Not today. The agent depends on the kube-apiserver. Only Cilium 1.9 and older documented a [Docker setup](https://docs.cilium.io/en/v1.9/gettingstarted/docker/).*

> **Can I use Cilium with Docker Swarm, Nomad, or another orchestrator?**
> *Not as a documented setup. The documentation only covers Kubernetes, with no guide for Swarm or Nomad.*

> **Does the identity decide where the packet goes?**
> *No. Routing uses the IP to decide where it goes, and policy uses the identity to decide whether it may pass. eBPF does both.*

> **In tunnel mode, why doesn't the lxc wrap the packet itself?**
> *eBPF on the lxc picks the destination and writes the node IP in the skb metadata, which never leaves the node. `cilium_vxlan` then builds the envelope with the kernel's tunnel code.*

> **Why is the envelope UDP if the application uses TCP?**
> *The pod's TCP travels intact inside UDP and still guarantees delivery. TCP inside TCP would make both layers retransmit at the same time.*

> **In multi-pool, is it the pod that chooses its pool?**
> *Yes. The pod, or its namespace, sets the `ipam.cilium.io/ip-pool` annotation with the pool's name. Without it, the pool's own selectors match the pod's labels.*

> **Is `CiliumNode` a selector that matches a label on the Node?**
> *No. The agent creates it with the node's name and an `ownerReference` to the Node, and the operator writes the IP slice into it. Nothing matches by label.*

> **Is conntrack part of TCP, or skb metadata?**
> *Neither. It's a BPF map on the node that tracks TCP, UDP, and ICMP. eBPF on the lxc creates the entry on the way out, and eBPF on `cilium_vxlan` reads it on the way back.*

(cca-installation)=
## Installation and Configuration (10%)

> *The CLI and Helm Install the Same Chart*

Cilium installs in two ways, and both use the same `cilium/cilium` Helm chart. The `cilium` CLI installs the chart as a Helm release without the `helm` binary, [detects the Kubernetes distribution](https://docs.cilium.io/en/stable/gettingstarted/k8s-install-default/) to pick its settings, and adds `cilium status` and `cilium connectivity test`. Helm gives full control over the values file and fits GitOps, with a tool such as Argo CD syncing the chart from Git.

The CLI uses the current kubeconfig context, so check which cluster that is first.

```bash
cilium install --dry-run              # print the YAML without applying it
cilium install --helm-set key=value   # or --values values.yaml
cilium status --wait                  # wait until everything is OK
cilium uninstall
```

With Helm, the flow is the usual one.

```bash
helm repo add cilium https://helm.cilium.io
helm show values cilium/cilium > values.yaml
helm install cilium cilium/cilium -n kube-system -f values.yaml
helm get manifest cilium -n kube-system   # check what was applied
```

A default installation puts its workloads in kube-system. That's the `cilium` DaemonSet (the agent), the `cilium-envoy` DaemonSet, the `cilium-operator` Deployment, the `cilium-config` ConfigMap with the agent options, and one ServiceAccount per component with its RBAC. The CRDs, such as [CiliumNetworkPolicy](https://docs.cilium.io/en/stable/network/kubernetes/policy/#ciliumnetworkpolicy), CiliumNode, and CiliumIdentity, are cluster-wide.

There are two tools named `cilium`. The local CLI installs Cilium, shows the overall status, and runs `cilium connectivity test`. Inside the agent pod, `cilium-dbg` (formerly `cilium`) asks that node's agent for details, with `status`, `endpoint list`, `identity list`, `service list`, and `bpf lb list`.

```bash
kubectl -n kube-system exec ds/cilium -- cilium-dbg status
```

`cilium config view` shows the `cilium-config` ConfigMap, and `cilium config set debug true` changes it and restarts the agents, since they only read their configuration at startup. Debug mode shouldn't stay on in production.

**Draw It For Me**

```{animation} /_static/2026/2026-12-18/cca-revision-installation/
Animated revision of the Installation and Configuration domain, with a terminal on the left and the cluster on the right. cilium install targets the current kubeconfig context and creates a Helm release without the helm binary. It puts the DaemonSets, the operator, ConfigMaps, and RBAC in kube-system. The CRDs are cluster-wide. Helm installs the same chart with full control over values.yaml, and Argo CD can sync it from Git. cilium status --wait blocks until everything is OK, and cilium connectivity test checks the datapath. Inside the agent pod, cilium-dbg, formerly cilium, asks that node's agent for the details. cilium config set edits cilium-config and restarts the agents, which only read it at startup.
```

**Key Takeaways**

- Cilium installs with the `cilium` CLI or with Helm, and both use the same `cilium/cilium` chart.
- The CLI creates a Helm release without the `helm` binary, detects the Kubernetes distribution, and installs into the current kubeconfig context.
- Helm gives full control over the values file and fits GitOps tools such as Argo CD.
- A default install puts the `cilium` and `cilium-envoy` DaemonSets, the `cilium-operator` Deployment, and `cilium-config` in kube-system, and the CRDs are cluster-wide.
- The local `cilium` CLI checks the whole cluster, while `cilium-dbg` inside the agent pod debugs one node.
- `cilium config set` edits `cilium-config` and restarts the agents, since they read it only at startup.

**Exam Cue**

| Exam cue | What to remember |
| --- | --- |
| Agent, Envoy, and operator | The agent and Envoy are DaemonSets, the operator is a Deployment, all in kube-system |
| Main ConfigMap | `cilium-config` |
| Which cluster the CLI targets | The current kubeconfig context |
| `--wait` and `--dry-run` | `cilium status --wait` and `cilium install --dry-run` |
| CLI versus Helm | The same chart, and `helm list` shows a CLI install too. Repo `helm.cilium.io`, chart `cilium/cilium`, `helm show values` |
| `cilium config set` | Restarts the agents |
| Debugging one node | `cilium-dbg` inside the agent pod |
| Cilium CRDs | [CiliumNetworkPolicy](https://docs.cilium.io/en/stable/network/kubernetes/policy/#ciliumnetworkpolicy), [CiliumClusterwideNetworkPolicy](https://docs.cilium.io/en/stable/network/kubernetes/policy/#ciliumclusterwidenetworkpolicy), CiliumEndpoint, CiliumNode, CiliumIdentity |
| Customizing a CLI install | `--helm-set key=value` or `--values values.yaml` |
| Helm install | `helm install cilium cilium/cilium -n kube-system -f values.yaml` |
| Checking the datapath | `cilium connectivity test` |
| Reading the config | `cilium config view` shows `cilium-config` |
| `cilium-dbg` | Formerly `cilium` inside the pod. It connects to the local agent's JSON API |
| Agent binary | `cilium-agent` |

**My Doubts**

> **Are Helm and `cilium install` different things?**
> *Different commands, but `cilium install` generates its manifests from the Helm chart, so options go in with `--helm-set` or `--values`.*

> **What is `cilium-dbg` for if I already have the CLI?**
> *The CLI sees the cluster from outside. `cilium-dbg` sees one node from inside, with its maps, identities, IPs, policy, and kube-proxy replacement status.*

> **Does `cilium-dbg` start the agent?**
> *No, it's only a client. If it can't connect, the agent on that node is down.*

> **If kube-proxy was replaced, does `cilium-dbg` stop connecting?**
> *No, it always connects. The `KubeProxyReplacement` line in `cilium-dbg status` tells you whether the replacement is on.*

(cca-network-policy)=
## Network Policy (18%)

> *Only Cilium's Own Policies Reach L7*

A [network policy](https://kubernetes.io/docs/concepts/services-networking/network-policies/) is a set of rules that defines which traffic can reach or leave a pod, by labels, namespaces, IP ranges, and ports. It isolates workloads, so each pod only talks to what it needs.

Kubernetes only defines the API, and the CNI enforces it. Cilium enforces the native **[NetworkPolicy](https://docs.cilium.io/en/stable/network/kubernetes/policy/#networkpolicy)**, namespaced and L3/L4 only, and the **[ClusterNetworkPolicy](https://docs.cilium.io/en/stable/network/kubernetes/policy/#kubernetes-clusternetworkpolicy)**, its cluster-scoped counterpart. It adds the **[CiliumNetworkPolicy](https://docs.cilium.io/en/stable/network/kubernetes/policy/#ciliumnetworkpolicy)** (CNP), with L7 rules for HTTP and DNS (Kafka was beta and was [removed in 1.20](https://docs.cilium.io/en/stable/operations/upgrade/)), FQDNs, entities, and deny rules, and the **[CiliumClusterwideNetworkPolicy](https://docs.cilium.io/en/stable/network/kubernetes/policy/#ciliumclusterwidenetworkpolicy)** (CCNP) for the whole cluster. All of them become identities in a per-endpoint policy map that eBPF checks on every packet.

The Helm value [`policyEnforcementMode`](https://docs.cilium.io/en/stable/helm-reference/) decides when these policies apply ([enforcement modes](https://docs.cilium.io/en/stable/security/policy/intro/#policy-enforcement-modes)). In `default`, a pod is open until a policy selects it, and then only what the policy allows passes, per direction. In `always`, every pod starts in default deny, even with no policy, so all traffic needs an explicit allow. In `never`, Cilium ignores every policy and allows all traffic.

The [CNP](https://docs.cilium.io/en/stable/network/kubernetes/policy/#ciliumnetworkpolicy) and [CCNP](https://docs.cilium.io/en/stable/network/kubernetes/policy/#ciliumclusterwidenetworkpolicy) support `ingressDeny` and `egressDeny`, unlike the native [NetworkPolicy](https://docs.cilium.io/en/stable/network/kubernetes/policy/#networkpolicy). Native policies only allow traffic, and when several of them select the same pod, it accepts everything that any of them allows. So nothing stays blocked for sure, because another policy, from another team, can allow it. A deny rule always beats an allow rule, so it's the way to write something that must hold no matter what other policies say. For example, a [CCNP](https://docs.cilium.io/en/stable/network/kubernetes/policy/#ciliumclusterwidenetworkpolicy) with an `ingressDeny` for the `world` entity keeps outside traffic away from every pod in the cluster, and no namespace's allow rule can undo it.

Let's see a [CiliumNetworkPolicy](https://docs.cilium.io/en/stable/network/kubernetes/policy/#ciliumnetworkpolicy) in practice. This one protects a `backend` pod, accepts only `GET` requests from the frontend, blocks traffic from outside the cluster, stops it from reaching the kube-apiserver, and lets it resolve and reach one external API.

```yaml
apiVersion: cilium.io/v2
kind: CiliumNetworkPolicy
metadata:
  name: backend
  namespace: shop
spec:
  endpointSelector:          # pods this policy protects
    matchLabels:
      app: backend
  ingress:
    # - {}                   # CNP default deny, NetworkPolicy allow all
    # - fromEndpoints: [{}]  # every pod in the namespace
    - fromEndpoints:         # same namespace only
        - matchLabels:
            app: frontend
      toPorts:               # L7 rules need a port
        - ports:
            - port: "80"
              protocol: TCP
          rules:
            http:            # L7, enforced by Envoy
              - method: GET  # anything else gets a 403
                path: "/api/.*"
  ingressDeny:               # deny always wins
    - fromEntities:          # named peers, no labels or IPs
        - world              # outside the cluster
        # - host             # the local node
        # - remote-node      # the other nodes
        # - cluster          # the local cluster's endpoints
        # - kube-apiserver   # the API server
        # - all              # everything, world included
  egressDeny:                # the same, for outgoing traffic
    - toEntities:
        - kube-apiserver     # the backend never calls the API server
        # - host             # the local node
  egress:                    # blocks DNS too, unless allowed
    - toEndpoints:           # allow kube-dns
        - matchLabels:
            "k8s:io.kubernetes.pod.namespace": kube-system
            "k8s:k8s-app": kube-dns
      toPorts:
        - ports:
            - port: "53"
              protocol: ANY
          rules:
            dns:             # lets toFQDNs learn the IPs
              - matchPattern: "*.example.com"
    - toFQDNs:               # resolving alone grants no access
        - matchName: api.example.com
      toPorts:
        - ports:
            - port: "443"
              protocol: TCP
```

Besides pod labels, selectors can match labels the agent adds to every identity by itself, so `kubectl get pod --show-labels` doesn't list them.

```yaml
fromEndpoints:
  - matchLabels:
      k8s:io.kubernetes.pod.namespace: shop          # the peer's namespace
      io.cilium.k8s.policy.serviceaccount: frontend  # its ServiceAccount
      io.cilium.k8s.namespace.labels.team: web       # a label of its namespace
      io.cilium.k8s.policy.cluster: cluster-2        # its cluster in Cluster Mesh
```

The namespace label isn't allowed in a [CNP](https://docs.cilium.io/en/stable/network/kubernetes/policy/#ciliumnetworkpolicy)'s `endpointSelector`. Most entities map to `reserved:` labels too, such as `reserved:world`, `reserved:host`, `reserved:health`, and `reserved:ingress` for the Envoy in front of an Ingress or Gateway.

**Draw It For Me**

```{animation} /_static/2026/2026-12-18/cca-revision-network-policy/
Animated revision of the Network Policy domain, with the policy YAML on the left, pods on the right, and hubble observe output at the bottom. A network policy decides which traffic reaches or leaves a pod. With no policy, every pod reaches backend. The CNI enforces Kubernetes policies, which only allow. Cilium adds L7, FQDNs, and deny with CNP and CCNP. In default mode a pod is open until a policy selects it. always denies with no policy, never allows all. Back in default mode, this CNP selects backend and allows only app=frontend, so other is DROPPED. The agent turns labels into identities and writes backend's policy map, which eBPF checks per packet. An L7 rule on port 80 sends HTTP to the node's Envoy. GET /api passes, and anything else gets a 403. ingressDeny with the world entity drops traffic from outside the cluster, and deny always wins. egressDeny blocks the backend from the kube-apiserver. Deny beats every allow, and native has none. An egress rule blocks DNS too, so allow kube-dns with a dns rule. toFQDNs then reaches api.example.com. Selectors can also match labels the agent adds to each identity, like namespace, ServiceAccount, cluster.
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
| Empty ingress rule | `ingress: [{}]` allows everything in a native [NetworkPolicy](https://docs.cilium.io/en/stable/network/kubernetes/policy/#networkpolicy). `ingress: - {}` in a [CNP](https://docs.cilium.io/en/stable/network/kubernetes/policy/#ciliumnetworkpolicy) means default deny |
| `fromEndpoints: [{}]` | Every pod in the policy's namespace, not the whole cluster |
| L7 rules | Only in [CNP](https://docs.cilium.io/en/stable/network/kubernetes/policy/#ciliumnetworkpolicy) and [CCNP](https://docs.cilium.io/en/stable/network/kubernetes/policy/#ciliumclusterwidenetworkpolicy), and always with a port |
| Deny versus allow | Deny wins. A [CCNP](https://docs.cilium.io/en/stable/network/kubernetes/policy/#ciliumclusterwidenetworkpolicy) has no namespace |
| L3/L4 block versus L7 block | A timeout (`DROPPED`) versus an HTTP 403 |
| `telnet` says "connection refused" | The network let it through. A hang means it was blocked |
| `kubectl get cnp` | Shows a `VALID` column |
| Audit mode | Protects nothing |
| Pod selected by no policy | Everything is allowed |
| Native [NetworkPolicy](https://docs.cilium.io/en/stable/network/kubernetes/policy/#networkpolicy) limits | No L7, FQDN, deny, or cluster scope. TCP, UDP, and SCTP only |
| `ingressDeny` and `egressDeny` | Only in [CNP](https://docs.cilium.io/en/stable/network/kubernetes/policy/#ciliumnetworkpolicy) and [CCNP](https://docs.cilium.io/en/stable/network/kubernetes/policy/#ciliumclusterwidenetworkpolicy). The native [NetworkPolicy](https://docs.cilium.io/en/stable/network/kubernetes/policy/#networkpolicy) has allow rules only |
| Egress policy and DNS | Any egress rule blocks DNS too. Allow kube-dns on port 53 with `protocol: ANY` |
| `toFQDNs` | Needs an L7 `dns` rule to learn the IPs, plus its own egress rule. The port is optional |
| Selecting another namespace | `"k8s:io.kubernetes.pod.namespace": <ns>`, or `matchExpressions` with `operator: In` |
| Entities | `world` (outside, `0.0.0.0/0`), `host` (local node), `remote-node` (other nodes), `cluster`, `kube-apiserver`, `all` (everything, `world` included) |
| Audit mode for the cluster or one endpoint | [`policyAuditMode: true`](https://github.com/cilium/cilium/blob/main/install/kubernetes/cilium/values.yaml) and a restart, or `cilium-dbg endpoint config <id> PolicyAuditMode=Enabled` |
| Enforcement modes | `default` (deny starts when a policy selects the pod, per direction), `always`, `never` |
| Ingress rule in `default` mode | The selected pods go into default deny for ingress. Egress stays open |
| L7 rule and Envoy | No new proxy. Traffic goes to the node's Envoy, and [`l7Proxy`](https://docs.cilium.io/en/stable/helm-reference/) is `true` by default |
| `k8s:` prefix | The label source. Without one, `any:`. `k8s:something.else: mateus` is valid |

**My Doubts**

> **Can a [CNP](https://docs.cilium.io/en/stable/network/kubernetes/policy/#ciliumnetworkpolicy) combine a service account and an L7 rule?**
> *Yes. The service account goes into the "who", with the label `io.cilium.k8s.policy.serviceaccount` in `fromEndpoints`, and the L7 rule goes into the "what", with `rules` inside `toPorts`.*

> **If Cilium is the CNI, can I still use the native [NetworkPolicy](https://docs.cilium.io/en/stable/network/kubernetes/policy/#networkpolicy)?**
> *Yes, and Cilium enforces it with the same eBPF and identities. It just has no L7, DNS, or service account rules, because those fields don't exist in it.*

> **How does Calico compare?**
> *Calico's iptables data plane turns labels into lists of IPs, so 100 frontend pods mean 100 IPs in an IP set on each backend node. Cilium keeps one entry (identity X can reach the backend), and a new pod only adds an ipcache entry.*

> **Can I run Cilium without Envoy?**
> *Yes, with [`l7Proxy: false`](https://docs.cilium.io/en/stable/helm-reference/), but you lose L7 policy, Ingress, and Gateway API.*

> **What about L7 policy over HTTPS?**
> *Envoy can't see encrypted HTTP, so only L4 and the SNI are left. TLS interception (`terminatingTLS` plus `originatingTLS`) makes Envoy terminate and re-originate TLS, with a CA the pod trusts. Not expected on the exam.*

> **Can a [CNP](https://docs.cilium.io/en/stable/network/kubernetes/policy/#ciliumnetworkpolicy) label take the `k8s:` prefix, and is it mandatory?**
> *It can, and it isn't mandatory. The prefix is the label source (`k8s`, `reserved`, `unspec`), and a key without one defaults to `any`, which matches every source.*

> **Who is kube-dns?**
> *It's the historical name of the cluster DNS Service and label. CoreDNS runs there today, and it kept the `k8s-app: kube-dns` label.*

> **Where does audit mode record what it would have denied?**
> *eBPF emits a verdict event to the Hubble server inside the agent. It sits in an in-memory buffer, so keeping it means exporting it. Envoy plays no part in this.*

> **In `default` mode, what happens when I create an ingress rule?**
> *The pods it selects go into default deny for ingress, so only what the rule allows gets in. Egress stays open until a rule with an egress section selects them.*

> **Does an L7 policy deploy an Envoy? Does it have to be enabled first?**
> *No new Envoy starts. The agent programs eBPF to send that port's traffic to the `cilium-envoy` already on the node. The L7 proxy is on by default ([`l7Proxy: true`](https://docs.cilium.io/en/stable/helm-reference/)).*

> **Why use each entity?**
> *`world` for anything outside the cluster, such as denying the internet to a database. `host` for the pod's own node. `remote-node` for the other nodes. `all` for everything, next to a deny rule.*

(cca-network-observability)=
## Network Observability (10%)

> *Hubble Shows Each Flow, and Prometheus Counts Them*

[Hubble](https://docs.cilium.io/en/stable/observability/hubble/) is Cilium's observability component. It uses eBPF to record every network flow in real time, showing who talks to whom, whether each flow was forwarded or dropped and by which policy, the DNS queries, and, when an L7 rule exists, the HTTP method, path, status code, and latency.

The Hubble server runs inside the agent process on gRPC port 4244 and only sees its own node, keeping flows in an in-memory ring buffer (4095 per node by default). Hubble Relay, an optional Deployment, connects to every server through the `hubble-peer` Service for a cluster-wide view, without storing anything. Hubble UI shows the service map, and both the UI and the `hubble` CLI talk to Relay.

[`hubble.enabled`](https://docs.cilium.io/en/stable/helm-reference/) is already `true`, and [`hubble.relay.enabled`](https://docs.cilium.io/en/stable/helm-reference/) and [`hubble.ui.enabled`](https://docs.cilium.io/en/stable/helm-reference/) add Relay and the UI, which shouldn't be exposed to the internet. The Cilium CLI enables and opens them too.

```bash
cilium hubble enable --ui                           # deploy Relay and the UI
cilium hubble port-forward                          # Relay on localhost:4245
cilium hubble ui                                    # UI on localhost:12000
k -n kube-system get deploy hubble-relay hubble-ui  # no hubble-server, it runs inside the agent
```

`hubble observe` reads the flows from Relay. Without an L7 rule, only L3/L4 shows up (SYN, SYN-ACK, ACK). A policy adds `policy-verdict` lines, such as `INGRESS DENIED` with `DROPPED`, and an HTTP rule adds `http-request` and `http-response`, with a 403 for an L7 block.

```bash
hubble observe --pod shop/backend -f                # follow one pod live
hubble observe --from-pod shop/frontend --port 80   # filter by source and port
hubble observe --verdict DROPPED                    # only drops
hubble observe -t policy-verdict                    # policy decisions
hubble observe -t l7                                # HTTP and DNS requests
```

The verdicts are FORWARDED, DROPPED, AUDIT, REDIRECTED, ERROR, TRACED, and TRANSLATED. AUDIT comes from policy audit mode, which evaluates [policies](#cca-network-policy) without dropping anything and marks would-be drops as `AUDITED`, so a policy can be tested before it's enforced. It's turned on cluster-wide with [`policyAuditMode: true`](https://github.com/cilium/cilium/blob/main/install/kubernetes/cilium/values.yaml) and a restart, or per endpoint with `cilium-dbg endpoint config <id> PolicyAuditMode=Enabled`.

Those HTTP details only exist when the traffic goes through Envoy. The old pod annotation `policy.cilium.io/proxy-visibility` is [no longer supported](https://docs.cilium.io/en/v1.15/observability/visibility/), and the [current way](https://docs.cilium.io/en/stable/observability/visibility/) is a [CNP](https://docs.cilium.io/en/stable/network/kubernetes/policy/#ciliumnetworkpolicy) with an L7 rule, like the one in [Network Policy](#cca-network-policy). `rules: http: [{}]` on a port allows every request and still shows each one. That policy also puts the pod in default deny for anything else in that direction, so it has to allow the rest of the pod's traffic too.

Metrics are a separate path. Cilium only exports them, and your own Prometheus, such as kube-prometheus-stack, scrapes each agent directly, without Relay. Only the operator (port 9963) and Envoy (9964) metrics are on by default. [`prometheus.enabled`](https://docs.cilium.io/en/stable/helm-reference/) adds the agent (9962), and [`hubble.metrics.enabled`](https://docs.cilium.io/en/stable/helm-reference/) takes a list of metric families (dns, drop, tcp, flow, icmp, http) on port 9965.

**Draw It For Me**

```{animation} /_static/2026/2026-12-18/cca-revision-observability/
Animated revision of the Network Observability domain, with two nodes, the cluster components, your machine, Prometheus, and the hubble observe output. Hubble is Cilium's observability. eBPF emits an event for every flow on every node, in real time. The Hubble server runs inside each agent on gRPC 4244, only sees its node, and keeps the last 4095 flows. Hubble Relay, an optional Deployment, finds every server through hubble-peer and stores nothing. The hubble CLI and the UI both read from Relay, which the Cilium CLI can enable and open on localhost. Without an L7 rule, hubble observe shows only L3/L4. A policy adds policy-verdict lines, such as DROPPED. An L7 rule in a CNP sends HTTP through Envoy, so flows show method, path, and status, with 403 for a block. Audit mode drops nothing. It marks would-be drops as AUDITED, so a policy can be tested before enforcing. Metrics are separate. Your Prometheus scrapes each node directly, with nothing going through Relay.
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
| L7 visibility annotation | `policy.cilium.io/proxy-visibility` on the pod, no longer supported. A [CNP](https://docs.cilium.io/en/stable/network/kubernetes/policy/#ciliumnetworkpolicy) with `http: [{}]` replaces it |
| Ring buffer | 4095 flows per node by default, in memory |
| Hubble Helm values | [`hubble.enabled`](https://docs.cilium.io/en/stable/helm-reference/) (already on), [`hubble.relay.enabled`](https://docs.cilium.io/en/stable/helm-reference/), [`hubble.ui.enabled`](https://docs.cilium.io/en/stable/helm-reference/) |
| How Relay finds the servers | The `hubble-peer` Service |
| Verdicts | FORWARDED, DROPPED, AUDIT, REDIRECTED, ERROR, TRACED, TRANSLATED |
| `hubble observe` filters | `--from-pod`, `--to-pod`, `--verdict DROPPED`, `-t policy-verdict`, and `-f` to follow |
| Metrics ports | Agent 9962, operator 9963, Envoy 9964, Hubble 9965 |
| Metrics path | From each agent straight to Prometheus, not through Relay |
| Metrics by default | Only the operator (9963) and Envoy (9964). Agent and Hubble metrics are off, and Cilium doesn't install Prometheus |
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
> *A metric says that something is wrong. A flow says what went wrong, such as frontend to backend on port 80, DROPPED by policy. Relay joins the flows of every node in one `hubble observe`.*

> **Does eBPF store the flows?**
> *No. It emits events into a ring buffer in the kernel. The agent reads them, enriches them with pod and identity information, and the Hubble server serves them. Envoy only adds the L7 details.*

> **Does Cilium install Prometheus and Grafana?**
> *No. It only exposes the metrics endpoints.*

> **Can Hubble be used without Cilium as the CNI?**
> *No, the Hubble server is embedded in the agent. Cilium doesn't have to be the only CNI, though. In [chaining mode](https://docs.cilium.io/en/stable/installation/cni-chaining/), it runs on top of another plugin.*

> **What does Hubble show for HTTPS traffic?**
> *Only L3/L4 and the policy verdict, plus DNS when a policy has a `dns` rule. The HTTP method, path, and status need [TLS interception](https://docs.cilium.io/en/stable/security/tls-visibility/), because Envoy only gets encrypted bytes.*

(cca-service-mesh)=
## Service Mesh (16%)

> *One Envoy per Node Replaces the Sidecar*

A **service mesh** is an infrastructure layer that adds traffic management, security, and observability between services without touching app code. It usually puts proxies in the traffic path, configured by a control plane, as in Istio or Linkerd.

The classic model is a sidecar, one proxy per pod, which costs resources in every pod and adds a network hop. Cilium is sidecarless. L3/L4 stays in eBPF, and only traffic that needs L7 goes to the node's Envoy, such as Ingress, Gateway API, and HTTP policies. Mutual authentication and encryption don't use it. A sidecar still fits fine-grained L7 control per pod, and Cilium can run as the CNI under another mesh, such as Istio.

Cilium can be the [Ingress controller](https://docs.cilium.io/en/stable/network/servicemesh/ingress/), with class `cilium`, enabled by [`ingressController.enabled: true`](https://docs.cilium.io/en/stable/helm-reference/) and kube-proxy replacement. In dedicated mode, each Ingress gets its own LoadBalancer Service, and in shared mode one `cilium-ingress` Service in kube-system serves all of them, with Envoy splitting traffic by `Host`. [`ingressController.loadbalancerMode`](https://docs.cilium.io/en/stable/helm-reference/) sets the default, and the `ingress.cilium.io/loadbalancer-mode` annotation overrides it.

An Ingress terminates TLS from its `tls` section, and the `ingress.cilium.io/tls-passthrough` annotation passes TLS to the backend instead. With [`ingressController.default: true`](https://docs.cilium.io/en/stable/helm-reference/), Cilium also takes Ingresses with no class.

[Gateway API](https://docs.cilium.io/en/stable/network/servicemesh/gateway-api/gateway-api/) is the successor to Ingress, with more match types and protocols, no annotations, and resources split by role. It needs [`gatewayAPI.enabled: true`](https://docs.cilium.io/en/stable/helm-reference/), the Gateway API CRDs installed first, and [`kubeProxyReplacement: true`](https://docs.cilium.io/en/stable/helm-reference/). Cilium supports HTTPRoute, GRPCRoute, TLSRoute, TCPRoute, and UDPRoute, the last two with their optional CRDs.

```yaml
apiVersion: gateway.networking.k8s.io/v1
kind: Gateway               # where listeners, ports, and TLS live (cluster administrator)
metadata:
  name: shop
spec:
  gatewayClassName: cilium  # which implementation runs it (infra team)
  listeners:
    - name: https
      protocol: HTTPS
      port: 443
      tls:                  # TLS ends here
        certificateRefs:    # the Secret with the certificate
          - name: shop-tls
      allowedRoutes:        # which Routes may attach
        namespaces:
          from: Same        # default, or All or Selector
---
apiVersion: gateway.networking.k8s.io/v1
kind: HTTPRoute             # where hostnames, paths, and backends live (developers)
metadata:
  name: shop
spec:
  parentRefs:               # attaches to the Gateway
    - name: shop
  hostnames: [shop.example.com]
  rules:                    # path matches
    - matches:
        - path:
            type: PathPrefix
            value: /api
      backendRefs:          # Services that get the traffic
        - name: backend
          port: 80
```

Each Gateway gets a LoadBalancer Service named `cilium-gateway-<name>`, and on-premises its IP comes from LB IPAM ([BGP and External Networking](#cca-bgp)). A TLSRoute is for passthrough instead, with Envoy routing by SNI and the backend terminating TLS.

I needed a separate post to understand what happens next. The Gateway or Ingress Service has no selector, only a placeholder endpoint. The operator generates a CiliumEnvoyConfig, and the agent programs eBPF to send what reaches that NodePort to the local Envoy, with the routes sent over xDS. There's no proxy Deployment, unlike Istio, NGINX, or Envoy Gateway. More in [Cilium Gateway API: How an External Request Reaches a Pod](/blog/2026/2026-12-14-cilium-gateway-api.md).

Policies have two checkpoints in this path. From outside to the Gateway, the policy allows `world`. From the Gateway to the backend, Envoy opens a new connection as `reserved:ingress`, so a backend with a policy has to allow that identity, not the client.

Cilium's [L7 traffic management](https://docs.cilium.io/en/stable/network/servicemesh/) also covers load balancing, path rewriting, circuit breaking, and traffic shifting through Envoy. gRPC needs it, since it sends every request over one long-lived HTTP/2 connection and L4 balancing only picks a backend per connection. A GRPCRoute handles it, or the Beta annotation `service.cilium.io/lb-l7: enabled` with [`loadBalancer.l7.backend=envoy`](https://docs.cilium.io/en/stable/helm-reference/).

Pod-to-pod traffic is plain text by default. Cilium's transparent encryption covers traffic between nodes, since on the same node anyone who can read it is already root. It's enabled with [`encryption.enabled: true`](https://docs.cilium.io/en/stable/helm-reference/), [`encryption.type: ipsec`](https://docs.cilium.io/en/stable/helm-reference/) or `wireguard`, and a restart. In tunnel mode, the packet ends up wrapped twice, in VXLAN and in WireGuard.

With [IPsec](https://docs.cilium.io/en/stable/security/network/encryption-ipsec/), the key is yours, in the `cilium-ipsec-keys` Secret, and rotating it is your job, with key IDs from 1 to 15. It decrypts on one CPU core per tunnel, doesn't work with host policies, and isn't supported above 65535 nodes. [WireGuard](https://docs.cilium.io/en/stable/security/network/encryption-wireguard/) generates and distributes its own keys, on `cilium_wg0` and UDP 51871, and is the only option for strict ingress mode.

By default, WireGuard only encrypts traffic between pods on different nodes. [`encryption.nodeEncryption: true`](https://docs.cilium.io/en/stable/helm-reference/), still Beta, adds node-to-node, pod-to-node, and node-to-pod traffic, and control-plane nodes opt out of it by default.

```bash
cilium encryption status              # from your machine
cilium-dbg encrypt status             # IPsec, inside the agent pod
cilium-dbg status | grep Encryption   # WireGuard, inside the agent pod
```

[Mutual authentication](https://docs.cilium.io/en/stable/network/servicemesh/mutual-authentication/mutual-authentication/), still Beta, proves who is on the other side, while IPsec or WireGuard does the encryption. SPIFFE is the identity standard and SPIRE the implementation, with `spire-server` (a StatefulSet that issues SVIDs, X.509 certificates with a SPIFFE ID) and `spire-agent` (a DaemonSet) in the `cilium-spire` namespace.

The Cilium agent does the handshake, not the pod or Envoy. When eBPF sees a policy that requires authentication and finds no entry for the identity pair in the auth table, it drops the first packet and notifies the agent. The agents on both nodes authenticate each other with SVIDs over TCP 4250, and the next packets pass.

It's enabled with [`authentication.mutual.spire.enabled: true`](https://docs.cilium.io/en/stable/helm-reference/), which also deploys SPIRE, since [`authentication.mutual.spire.install.enabled`](https://docs.cilium.io/en/stable/helm-reference/) is `true` by default. A [CNP](https://docs.cilium.io/en/stable/network/kubernetes/policy/#ciliumnetworkpolicy) asks for it with `authentication.mode: required`, in a single direction.

**Draw It For Me**

```{animation} /_static/2026/2026-12-18/cca-revision-service-mesh/
Animated revision of the Service Mesh domain, from the sidecar comparison to Ingress, Gateway API, encryption, and mutual authentication. A sidecar mesh puts a proxy in every pod. Cilium keeps L3/L4 in eBPF and runs one Envoy per node. Ingress uses the class cilium. Dedicated mode gives each Ingress a load balancer, and shared mode uses one. Gateway API splits roles. Infra owns the GatewayClass, admins the Gateway, and developers the HTTPRoute. Each Gateway gets a LoadBalancer Service with no selector, and the operator generates a CiliumEnvoyConfig. The agent sends the NodePort to the local Envoy in eBPF and pushes the routes over xDS. No proxy Deployment. The policy at the Gateway allows world. Envoy opens a new connection, so the backend sees reserved:ingress. Envoy also balances each request. gRPC needs that, since it sends every request over one HTTP/2 connection. Transparent encryption only covers traffic between nodes. IPsec uses your key, and WireGuard Cilium's. With mutual auth, eBPF drops the first packet while the agents check SPIRE SVIDs over TCP 4250.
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
| Enabling the Ingress controller | [`ingressController.enabled: true`](https://docs.cilium.io/en/stable/helm-reference/), with kube-proxy replacement |
| Ingress with no class | Taken by Cilium with [`ingressController.default: true`](https://docs.cilium.io/en/stable/helm-reference/) |
| Gateway API requirements | [`gatewayAPI.enabled: true`](https://docs.cilium.io/en/stable/helm-reference/), the Gateway API CRDs first, and [`kubeProxyReplacement: true`](https://docs.cilium.io/en/stable/helm-reference/) |
| Gateway Service | `cilium-gateway-<name>`, a LoadBalancer with no selector |
| `allowedRoutes` default | `Same`. The others are `All` and `Selector` |
| What the operator generates for a Gateway | A CiliumEnvoyConfig |
| Enabling encryption | [`encryption.enabled: true`](https://docs.cilium.io/en/stable/helm-reference/) and [`encryption.type: ipsec`](https://docs.cilium.io/en/stable/helm-reference/) or `wireguard`, then a restart |
| SPIRE components | `spire-server` StatefulSet and `spire-agent` DaemonSet in `cilium-spire` |
| First packet under `required` auth | Dropped while the agents authenticate |
| TLS termination with Gateway API | HTTPS listener with `tls.certificateRefs`, plus an HTTPRoute. TLSRoute means passthrough |
| TLS with Ingress | The `tls` section terminates it. `ingress.cilium.io/tls-passthrough` passes it through |
| Ingress versus Gateway API | Both use the node's Envoy and a LoadBalancer Service. Ingress relies on annotations, Gateway API on its own fields |
| L7 features out of the box | Load balancing (gRPC included), path rewriting, circuit breaking, traffic shifting. No fault injection or throttling |
| gRPC load balancing for a Service | `service.cilium.io/lb-l7: enabled` (Beta), with [`loadBalancer.l7.backend=envoy`](https://docs.cilium.io/en/stable/helm-reference/) |
| WireGuard coverage | Pods on different nodes by default. [`encryption.nodeEncryption: true`](https://docs.cilium.io/en/stable/helm-reference/) (Beta) adds node-to-node, pod-to-node, and node-to-pod |
| IPsec limits | 65535 nodes per cluster or mesh, one CPU core per tunnel for decryption, manual key rotation, no host policies |
| Checking encryption | `cilium encryption status` or `cilium-dbg encrypt status` |
| SPIFFE versus SPIRE | SPIFFE is the standard (SPIFFE ID, SVID). SPIRE is the implementation that issues them |
| Mutual authentication port | TCP 4250 |

**My Doubts**

> **When I create a Gateway, does a Deployment start to receive the traffic?**
> *No. A LoadBalancer Service with no selector is created, and the Envoy on each node receives the traffic.*

> **If the Service has no selector, how does the packet know where to go?**
> *The destination isn't in the Service. The agent already programmed the detour to Envoy, and Envoy matches the HTTPRoute by `Host` and connects to a pod behind the application's own Service.*

> **Does the AWS load balancer end up with no targets?**
> *Not with the instance target type. There, the targets are the nodes on the NodePort, and they all pass the health check. With the ip target type it breaks, because the controller would pick up the placeholder endpoint.*

> **Are all nodes exposed?**
> *All of them answer on the NodePort, but on AWS they sit in private subnets, with a security group that only lets the load balancer in.*

> **Is the CiliumEnvoyConfig read at request time?**
> *No. The agent reads it ahead of time, whenever it changes, and there's one per Gateway. Backend pods can change without touching it.*

> **What goes over xDS?**
> *Only L7 configuration, meaning listeners, routes, clusters and backends, HTTP rules, and TLS certificates. L3/L4 stays in the BPF maps.*

> **Does Envoy keep its configuration on disk?**
> *No, only in memory. When Envoy restarts, it gets everything again from the agent. In embedded mode both go down together, which is why the DaemonSet became the default.*

> **Why does the Gateway need kube-proxy replacement?**
> *Because only Cilium's eBPF knows how to send the NodePort of a Service with no selector to Envoy. The docs list [`kubeProxyReplacement=true`](https://docs.cilium.io/en/stable/helm-reference/) as a prerequisite.*

> **Does encryption happen between the pod and the node?**
> *Not between a pod and its own node. From the pod to `eth0` the traffic is plain text, and encryption only applies when it leaves for another node.*

> **What does `authentication.mode: required` add to transparent encryption?**
> *Encryption hides the content, but the source identity still comes from the IP and the ipcache. With `required`, the agents check the SVIDs of those identities before the traffic is allowed.*

> **Where is the SPIRE root CA?**
> *The spire-server creates its own CA and distributes the trust bundle (the `spire-bundle` ConfigMap). Using a company CA takes the UpstreamAuthority plugin. I don't expect this one on the exam either.*

> **Two clusters with 5001 nodes each, IPsec or WireGuard?**
> *Both fit, because IPsec's limit is 65535 nodes and 2 × 5001 is 10002. The difference is IPsec's single-core decryption per tunnel and manual key rotation, against WireGuard's automatic keys.*

> **Does WireGuard encrypt pod-to-pod? And node-to-pod?**
> *Across nodes, yes, by default. On the same node, no. Node traffic needs [`encryption.nodeEncryption: true`](https://docs.cilium.io/en/stable/helm-reference/), which is Beta.*

> **Which of these works out of the box in Cilium's service mesh, L7 load balancing for gRPC, API throttling, or fault injection?**
> *L7 load balancing for gRPC. gRPC keeps one HTTP/2 connection for many requests, so Envoy has to balance per request. The docs don't list API throttling or fault injection.*

> **How is TLS terminated with Cilium's Gateway API, with an HTTPRoute or a TLSRoute?**
> *An HTTPRoute. The Gateway's HTTPS listener terminates TLS with `certificateRefs`. A TLSRoute is for passthrough, when the backend terminates TLS.*

> **What do Gateway API and Ingress have in common? Do both work at L7, and are both configured through annotations?**
> *Both use the Envoy on each node behind a LoadBalancer Service, terminate TLS, and show `reserved:ingress` to the backend. Annotations are the Ingress way, and Gateway API uses its own fields.*

> **SPIFFE or SPIRE?**
> *SPIFFE is the specification, which defines the SPIFFE ID and the SVID certificate. SPIRE is the software that implements it, with `spire-server` issuing SVIDs and `spire-agent` on each node handing them to the Cilium agent.*

(cca-bgp)=
## BGP and External Networking (6%)

> *The Network Has to Learn Where an External IP Lives*

[BGP](https://docs.cilium.io/en/stable/network/bgp-control-plane/bgp-control-plane/) is the routing protocol routers use to tell each other which IP ranges they can reach. In Cilium, the nodes speak BGP with the network's routers over TCP 179 and announce the pod ranges and Service IPs they host, so the network learns where those IPs live without static routes.

It helps in two cases. With native routing, pod IPs travel without a tunnel, so the routers need a route to each node's pod range. On-premises, a LoadBalancer Service's IP has to be announced, or no client outside the cluster can reach it.

The agent has BGP built in, enabled with [`bgpControlPlane.enabled: true`](https://docs.cilium.io/en/stable/helm-reference/). CiliumBGPClusterConfig picks which nodes peer with which router, CiliumBGPPeerConfig holds the session details, and CiliumBGPAdvertisement says what to announce, such as the Pod CIDR or Service IPs.

```bash
cilium bgp peers    # session state with each router
cilium bgp routes   # routes in each node's BGP table
```

The Service IP itself comes from somewhere. On-premises, a LoadBalancer Service stays with its `EXTERNAL-IP` pending, because no cloud provider hands out IPs. Cilium's [LB IPAM](https://docs.cilium.io/en/stable/network/lb-ipam/) fills that role, as MetalLB would. You create a CiliumLoadBalancerIPPool with a range of IPs, the operator assigns one to each Service, and BGP announces it.

When clients sit on the same local network (VLAN) as the nodes, [L2 Announcements](https://docs.cilium.io/en/stable/network/l2-announcements/) (Beta) replace BGP. One node, picked per Service by a Kubernetes Lease, answers ARP for the Service IP with its own MAC address, and another takes over if it fails. It needs [`l2announcements.enabled: true`](https://docs.cilium.io/en/stable/helm-reference/) and kube-proxy replacement, and a CiliumL2AnnouncementPolicy picks the Services, nodes, and interfaces.

End to end, LB IPAM gives the IP, BGP or L2 brings the traffic to a node, and eBPF on that node sends it to a backend pod. Traffic going the other way, from a pod to outside the cluster, needs the opposite. Pod IPs usually aren't routable outside, so Cilium [masquerades](https://docs.cilium.io/en/stable/network/concepts/masquerading/) them by default, rewriting the source to the node's IP (SNAT). The eBPF implementation ([`bpf.masquerade: true`](https://docs.cilium.io/en/stable/helm-reference/)) needs kube-proxy replacement ([Architecture](#cca-architecture)), and iptables is the legacy fallback.

The node's IP changes when the pod moves, which breaks a firewall rule or a partner's allowlist. [Egress Gateway](https://docs.cilium.io/en/stable/network/egress-gateway/egress-gateway/) sends selected pods' traffic through a gateway node, which SNATs it to a fixed egress IP. It needs [`bpf.masquerade: true`](https://docs.cilium.io/en/stable/helm-reference/), [`kubeProxyReplacement: true`](https://docs.cilium.io/en/stable/helm-reference/), [`egressGateway.enabled: true`](https://docs.cilium.io/en/stable/helm-reference/), and a restart.

```yaml
apiVersion: cilium.io/v2
kind: CiliumEgressGatewayPolicy
metadata:
  name: backend-egress
spec:
  selectors:              # pods that use the gateway
    - podSelector:
        matchLabels:
          app: backend
  destinationCIDRs:       # only traffic to these destinations
    - 203.0.113.0/24
  egressGateway:
    nodeSelector:         # the gateway node, no match drops the traffic
      matchLabels:
        egress-gateway: "true"
    egressIP: 192.0.2.10  # must exist on that node
    # interface: eth1     # the alternative, never both
```

With neither `egressIP` nor `interface`, Cilium uses the default route's interface and its first IP. `cilium-dbg bpf egress list` shows the policies the agent applied.

**Draw It For Me**

```{animation} /_static/2026/2026-12-18/cca-revision-bgp/
Animated revision of the BGP and External Networking domain, with two nodes, a partner firewall, a router, and clients outside the cluster. BGP lets routers share which IP ranges they reach. Cilium nodes announce theirs to the router on TCP 179. BGP runs inside the agent. Three CRDs pick the peers, hold the session, and say what to announce. On-premises, no cloud gives a LoadBalancer IP, so LB IPAM assigns one from a CiliumLoadBalancerIPPool. On the same LAN, L2 announcements replace BGP. One node, picked by a Lease, answers ARP for the IP. End to end, LB IPAM gives the IP, BGP or L2 brings traffic to a node, and eBPF DNATs it to a pod. Pods leave masqueraded to their node's IP, in eBPF with bpf.masquerade=true or in legacy iptables. Egress Gateway sends selected pods out through a gateway node, which SNATs them to a fixed egress IP. With no node matching the nodeSelector, the traffic is dropped, and a failed gateway stops it too.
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
| BGP | A protocol, not the router. Enabled with [`bgpControlPlane.enabled`](https://docs.cilium.io/en/stable/helm-reference/) |
| Default pod egress | SNAT to the node IP, which changes when the pod moves |
| Egress Gateway requirements | [`bpf.masquerade: true`](https://docs.cilium.io/en/stable/helm-reference/), [`kubeProxyReplacement: true`](https://docs.cilium.io/en/stable/helm-reference/), [`egressGateway.enabled: true`](https://docs.cilium.io/en/stable/helm-reference/) |
| Egress Gateway node fails | In open source, the matching traffic stops |
| Checking Egress Gateway | `cilium-dbg bpf egress list` |
| Requesting a specific IP | `lbipam.cilium.io/ips` annotation |
| BGP port and resources | TCP 179. CiliumBGPClusterConfig, CiliumBGPPeerConfig, CiliumBGPAdvertisement |
| Checking BGP | `cilium bgp peers` and `cilium bgp routes` |
| L2 announcements | One node answers ARP, picked by a Lease per Service. Needs kube-proxy replacement |
| Masquerading | SNAT to the node IP for traffic leaving the cluster, on by default. [`bpf.masquerade: true`](https://docs.cilium.io/en/stable/helm-reference/) for eBPF |
| Egress Gateway NAT | SNAT, on the gateway node |
| `egressIP` and `interface` | One or the other. A policy with both is ignored. With neither, the default route's interface |

**My Doubts**

> **Where do SNAT and DNAT happen?**
> *Service DNAT happens when the packet leaves the pod (eBPF on the lxc) or at [`connect()`](https://man7.org/linux/man-pages/man2/connect.2.html), and NodePort traffic is translated on `eth0`. SNAT happens on `eth0` on the way out of the cluster.*

> **Where does the public IP live?**
> *You configure it on an interface of the gateway node. On AWS, that's an extra private IP on the ENI plus an Elastic IP.*

> **Does all the traffic get stuck on one node?**
> *The traffic that matches the policy does. Each pod leaves through one gateway node, and nothing moves it on a failed health check. Failover is an Enterprise feature.*

> **Do I have to mark the Service to use the pool?**
> *Only if the pool has a `serviceSelector`. To request a specific IP, use the `lbipam.cilium.io/ips` annotation.*

> **What does announcing the IP mean?**
> *The IP isn't on any interface. On the same network, a node answers ARP for it (L2). On another network, a node teaches the router the route (BGP).*

> **Does Egress Gateway do DNAT or SNAT?**
> *SNAT. The gateway node replaces the pod's source IP with the egress IP on the way out and reverses it on the reply.*

> **Can an Egress Gateway policy use an IP address and a network interface together?**
> *No. `egressIP` and `interface` are mutually exclusive, and Cilium ignores a policy that sets both. Set one of them, or neither, in which case Cilium picks the interface of the default route and its first IP.*

> **What is masquerading in Cilium?**
> *It's the SNAT of traffic leaving the cluster to the node's IP, because pod IPs usually aren't routable outside. It's on by default and skips [`ipv4NativeRoutingCIDR`](https://docs.cilium.io/en/stable/helm-reference/).*

(cca-cluster-mesh)=
## Cluster Mesh (10%)

> *Every Pair of Clusters Needs Its Own Connection*

[Cluster Mesh](https://docs.cilium.io/en/stable/network/clustermesh/intro/) connects several Cilium clusters into one network, which helps with fault isolation, scale, and spreading workloads across regions. Pods reach pods in other clusters directly, a global Service balances and fails over across clusters, and policies can filter by source cluster.

All clusters need the same routing mode (all tunnel or all native) and Pod CIDRs that don't overlap. Their nodes must reach each other, and each cluster needs a unique [`cluster.name`](https://docs.cilium.io/en/stable/helm-reference/) and [`cluster.id`](https://docs.cilium.io/en/stable/helm-reference/).

Each cluster runs a `clustermesh-apiserver`, a Deployment in kube-system on port 2379, which the Helm chart exposes as NodePort 32379 by default. It has its own etcd, separate from the Kubernetes one, where it publishes the cluster's Services, identities, and nodes for the other clusters to read.

```bash
k -n kube-system get deploy clustermesh-apiserver  # the apiserver and its etcd
k -n kube-system get svc clustermesh-apiserver     # NodePort 32379 by default
```

KVStoreMesh, on by default, copies the remote clusters' data into that local etcd, so each agent reads only the local copy, with fewer connections and less load. The agent still reads its own cluster's data from the kube-apiserver.

`enable` runs in each cluster, and `connect` runs once per pair and covers both directions. Connections don't chain, so a full mesh of n clusters needs n × (n − 1) / 2 connects, which is 3 for three clusters and 6 for four.

```bash
cilium clustermesh enable --context c1 --service-type LoadBalancer  # in each cluster
cilium clustermesh connect --context c1 --destination-context c2    # once per pair
cilium clustermesh status --context c1                              # check the mesh
```

By default, a Service only uses local pods. A [global Service](https://docs.cilium.io/en/stable/network/clustermesh/global-services/) is the same Service (name, namespace, and ports) created in each cluster with the `global` annotation. Remote backends then show up in the BPF maps (`cilium-dbg service list`), not in the EndpointSlices.

```yaml
apiVersion: v1
kind: Service
metadata:
  name: backend
  namespace: shop
  annotations:
    service.cilium.io/global: "true"     # balance and fail over across clusters
    service.cilium.io/shared: "true"     # default, "false" hides local pods
    service.cilium.io/affinity: "local"  # none (default), local, or remote
spec:
  selector:
    app: backend
  ports:
    - port: 80
```

With [`affinity`](https://docs.cilium.io/en/stable/network/clustermesh/affinity/) set to `local`, traffic stays in the cluster until the local pods fail, and `remote` prefers the other clusters, which helps during maintenance. `shared: "false"` controls who sees your pods, not which pods you see.

Policies don't replicate, so the same rule in every cluster means applying it in each one. To filter by source cluster, use the label `io.cilium.k8s.policy.cluster: <cluster.name>`. The agent puts it on the identity, so it doesn't show up in `kubectl get pod --show-labels`, and [Network Policy](#cca-network-policy) lists others like it.

**Draw It For Me**

```{animation} /_static/2026/2026-12-18/cca-revision-cluster-mesh/
Animated revision of the Cluster Mesh domain, with three clusters that each run a clustermesh-apiserver, a cilium-agent, a client, and a backend Service. Cluster Mesh joins clusters that share a routing mode and have separate Pod CIDRs, names, and IDs. cilium clustermesh enable deploys a clustermesh-apiserver in each cluster, with its own etcd on 2379. connect runs once per pair and covers both directions. Three clusters need three connects. KVStoreMesh, on by default, copies remote data into the local etcd, and the agent reads that local copy. By default a Service only uses local pods. The global annotation balances it across the clusters. affinity local keeps traffic in its cluster until the local pods fail. remote prefers the other clusters. shared false on cluster-2 hides its pods from the others, while cluster-2 still uses remote pods. Policies don't replicate. Each one can filter clients by the io.cilium.k8s.policy.cluster label.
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
> *No. `connect` does it, in the `cilium-clustermesh` Secret. With Helm, it's [`clustermesh.config.clusters`](https://docs.cilium.io/en/stable/helm-reference/).*

> **Is there a right order, from A to B?**
> *No. One connect covers both directions.*

> **If cluster 1 connects to cluster 2 and to cluster 3, does cluster 2 see cluster 3?**
> *No. Each cluster reads directly from each remote one, so cluster 2 needs its own connect with cluster 3. That's why the count grows with the number of pairs, not as a factorial.*

> **Is the clustermesh component a DaemonSet?**
> *No, it's a Deployment. The DaemonSets are the agent and Envoy, which already existed.*

> **Does the agent read the mesh etcd and write it into eBPF?**
> *Yes, but only the remote data. That means the ipcache with remote IPs and identities, and the Service maps with remote backends.*

> **Is a global Service a normal Service?**
> *Yes. Only the annotation is Cilium's.*

> **With `shared: "false"` on cluster B, does B only reach its own pods?**
> *It's the opposite. B still reaches A's pods, but A no longer sees B's pods.*

> **Is there a failover annotation?**
> *No. Failover comes with `global`, and `affinity` only sets the preference.*

> **When does traffic to a global Service only reach the remote cluster?**
> *When the local cluster has no healthy pods for it. With `service.cilium.io/affinity: "remote"`, traffic prefers the remote clusters even with local pods running.*

(cca-cli-cheatsheet)=
## Extra: Cilium CLI Cheatsheet

On your machine, against the current kubeconfig context:

```bash
cilium install --helm-set key=value                  # install with the Helm chart, or --values
cilium upgrade --version <version>                   # upgrade
cilium uninstall                                     # remove
cilium status --wait                                 # wait until ready
cilium connectivity test                             # test the datapath and policies
cilium config view                                   # read cilium-config
cilium config set debug true                         # change it, restarts the agents
cilium hubble enable --ui                            # Relay plus the UI
cilium hubble port-forward                           # Relay on localhost:4245
cilium hubble ui                                     # UI on localhost:12000
cilium clustermesh enable                            # deploy the clustermesh-apiserver
cilium clustermesh connect --destination-context c2  # connect a pair
cilium clustermesh status                            # check the mesh
cilium encryption status                             # encryption state
cilium bgp peers                                     # BGP sessions
cilium bgp routes                                    # BGP routes
cilium sysdump                                       # logs and state from every node
```

Inside an agent pod, where cilium-dbg talks to the agent over `/var/run/cilium/cilium.sock`:

```bash
kubectl -n kube-system exec -it ds/cilium -c cilium-agent -- bash
cilium-dbg status --verbose     # health, KubeProxyReplacement, IPAM, proxy
cilium-dbg monitor --type drop  # live drops on this node
cilium-dbg endpoint list        # local endpoints
cilium-dbg identity list        # known identities
cilium-dbg policy get           # loaded policy rules
cilium-dbg service list         # Services and backends, remote included
cilium-dbg bpf lb list          # the same, from the BPF map
cilium-dbg bpf ct list          # conntrack entries
cilium-dbg bpf ipcache list     # IP to identity
cilium-dbg bpf egress list      # Egress Gateway rules
cilium-dbg encrypt status       # this node's encryption
cilium-dbg debuginfo            # this agent's state
cilium-health status            # reachability to the other nodes
cilium-bugtool                  # debug archive for this node
```

(cca-ports)=
## Extra: Cilium Ports Cheatsheet

| Port | What listens |
| --- | --- |
| 4240/TCP | `cilium-health` checks between nodes |
| 4244/TCP | Hubble server, in each agent |
| 4245/TCP | Hubble Relay, and `cilium hubble port-forward` |
| 12000/TCP | `cilium hubble ui` |
| 4250/TCP | Mutual authentication between agents |
| 9879/TCP | Agent health API, localhost only |
| 9962/TCP | Agent metrics |
| 9963/TCP | Operator metrics |
| 9964/TCP | Envoy metrics |
| 9965/TCP | Hubble metrics |
| 2379/TCP | `clustermesh-apiserver` etcd, NodePort 32379 by default |
| 8472/UDP | VXLAN |
| 6081/UDP | Geneve |
| 51871/UDP | WireGuard |
| ESP (IP protocol 50) | IPsec |
| 179/TCP | BGP |

(cca-annotations)=
## Extra: Cilium Annotation Cheatsheet

| Annotation | On | What it does |
| --- | --- | --- |
| `service.cilium.io/global: "true"` | Service | Balances the Service across the Cluster Mesh clusters |
| `service.cilium.io/shared: "false"` | Service | Stops this cluster from advertising its pods to the others. The default is `"true"` |
| `service.cilium.io/affinity` | Service | `local`, `remote`, or `none` (default) for a global Service |
| `service.cilium.io/lb-l7: enabled` | Service | Sends the traffic through Envoy for per-request load balancing (Beta), with [`loadBalancer.l7.backend=envoy`](https://docs.cilium.io/en/stable/helm-reference/) |
| `service.cilium.io/lb-l7-algorithm` | Service | `round_robin`, `least_request`, or `random` for that Envoy load balancing. The default comes from [`loadBalancer.l7.algorithm`](https://docs.cilium.io/en/stable/helm-reference/) |
| `service.cilium.io/type` | Service | Exposes only that type (`LoadBalancer` or `NodePort`), without the other frontends it normally brings along |
| `service.cilium.io/node`, `service.cilium.io/node-selector` | Service | Exposes the Service only on some nodes. `node` matches the node label `service.cilium.io/node`, and `node-selector` takes any label selector |
| `service.cilium.io/forwarding-mode` | Service | `dsr` or `snat` for this Service, with [`bpf.lbModeAnnotation=true`](https://docs.cilium.io/en/stable/helm-reference/). Set it when creating the Service |
| `service.cilium.io/lb-algorithm` | Service | `random` or `maglev` for this Service, with [`bpf.lbAlgorithmAnnotation=true`](https://docs.cilium.io/en/stable/helm-reference/). Set it when creating the Service |
| `service.cilium.io/src-ranges-policy` | Service | Makes `loadBalancerSourceRanges` an allow list (`allow`, the default) or a deny list (`deny`) |
| `lbipam.cilium.io/ips` | Service | Requests specific IPs from the LB IPAM pool |
| `lbipam.cilium.io/sharing-key` | Service | Services with the same key share one IP when their ports don't conflict |
| `ingress.cilium.io/loadbalancer-mode` | Ingress | `dedicated` or `shared`, overriding [`ingressController.loadbalancerMode`](https://docs.cilium.io/en/stable/helm-reference/) |
| `ingress.cilium.io/tls-passthrough` | Ingress | Passes TLS through to the backend instead of terminating it in Envoy |
| `kubernetes.io/egress-bandwidth`, `kubernetes.io/ingress-bandwidth` | Pod | Rate limits such as `"10M"`, enforced by the [Bandwidth Manager](https://docs.cilium.io/en/stable/network/kubernetes/bandwidth-manager/) with [`bandwidthManager.enabled=true`](https://docs.cilium.io/en/stable/helm-reference/) |
| `policy.cilium.io/proxy-visibility` | Pod | L7 visibility for Hubble, as `"<Ingress/80/TCP/HTTP>"`. No longer supported, and a [CNP](https://docs.cilium.io/en/stable/network/kubernetes/policy/#ciliumnetworkpolicy) with an L7 rule replaces it |

(cca-hubble-cheatsheet)=
## Extra: Hubble CLI Cheatsheet

On your machine, against Hubble Relay on `localhost:4245` after `cilium hubble port-forward` (or `--server` for another address):

```bash
hubble status                                                  # Relay health, buffered flows, connected nodes
hubble status -P                                               # the same, port-forwarding Relay by itself
hubble list nodes                                              # nodes Relay is connected to
hubble config view                                             # CLI settings, such as the server
hubble observe                                                 # the last flows from every node
hubble observe -f                                              # follow live
hubble observe --last 100                                      # the last 100 flows
hubble observe --since 5m                                      # the last 5 minutes
hubble observe -n shop                                         # one namespace
hubble observe --pod shop/backend                              # to or from one pod
hubble observe --from-pod shop/frontend --to-pod shop/backend  # one direction
hubble observe -l app=backend                                  # by label
hubble observe --to-label reserved:world                       # leaving the cluster
hubble observe --port 53                                       # by port
hubble observe --verdict DROPPED                               # only drops
hubble observe --verdict AUDIT                                 # what audit mode would drop
hubble observe -t policy-verdict                               # policy decisions
hubble observe -t l7                                           # HTTP and DNS, needs an L7 rule
hubble observe --protocol dns                                  # DNS queries
hubble observe --http-status 5+                                # HTTP 5xx responses
hubble observe --http-method get --http-path /api              # by method and path
hubble observe --to-fqdn api.example.com                       # to an external name
hubble observe --not -n kube-system                            # everything but kube-system
hubble observe --print-node-name                               # the node that saw each flow
hubble observe -o json                                         # JSON, for jq

# verdicts   FORWARDED, DROPPED, AUDIT, REDIRECTED, ERROR, TRACED, TRANSLATED
# -t types   drop, l7, policy-verdict, trace, trace-sock, capture
```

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
      "description": "My revision notes for the Cilium Certified Associate (CCA) exam, one section per domain, from eBPF and architecture to BGP and Cluster Mesh, with exam cues and the questions I asked.",
      "datePublished": "2026-12-18",
      "inLanguage": "en",
      "url": "https://carlosneto.dev/blog/2026/2026-12-18-cca-revision/",
      "mainEntityOfPage": "https://carlosneto.dev/blog/2026/2026-12-18-cca-revision/",
      "image": "https://carlosneto.dev/_static/2026/2026-12-18/cca-revision-architecture/step-6.webp",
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
