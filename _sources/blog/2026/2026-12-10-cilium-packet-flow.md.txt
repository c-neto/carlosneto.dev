---
tags: cilium, ebpf, cncf, certification
date: "2026-12-10"
category: Kubernetes
author: Carlos Neto
title: "Cilium: A Deep Dive into Packet Flow in Kubernetes"
description: "What I learned studying for the Cilium CCA exam about how a packet goes from a frontend pod to a backend pod on another node and back, through eBPF, VXLAN, and conntrack."
myst:
  html_meta:
    description: "What I learned studying for the Cilium CCA exam about how a packet goes from a frontend pod to a backend pod on another node and back, through eBPF, VXLAN, and conntrack."
og:title: "Cilium: A Deep Dive into Packet Flow in Kubernetes"
og:description: "What I learned studying for the Cilium CCA exam about how a packet goes from a frontend pod to a backend pod on another node and back, through eBPF, VXLAN, and conntrack."
---

*__Publication Date:__ 2026/12/10*

---

# Cilium: A Deep Dive into Packet Flow in Kubernetes

This blog post covers the life cycle of a packet in a Kubernetes cluster with Cilium, from one pod to another across nodes and back, as a brain dump of my studies, written in my own words to consolidate what I understood.

```{toc}
```

## The Scenario

I'm studying for the [CCA (Cilium Certified Associate)](https://training.linuxfoundation.org/certification/cilium-certified-associate-cca/). As with every certification I've taken on the way to [Golden Kubestronaut](https://www.cncf.io/training/kubestronaut/), one of the challenges is understanding what each technology is, what it's for, and what problem it solves. 

> _I tell how I passed the five Kubernetes certifications on that path in [Kubestronaut: My Honest Journey (Including Procrastination and Retake)](/blog/2026/2026-11-15-kubestronaut-journey.md)._

[Cilium](https://cilium.io/) is no different. One of the most delicate parts to understand, and also one of the most important, is the life cycle of a packet between source and destination in a Kubernetes cluster with Cilium installed. In practice, a lot is involved, and at first it looks complex, but broken into parts, it starts to get simpler.

Let's start with a scenario where I have an application called __Frontend__ that wants to send a packet to the __Backend__ application. To keep it simple, the two applications run on different nodes. The Frontend is a pod running on Node 1, and the Backend is a pod running on Node 2. In each pod, the application runs in a container. The packet is born in the Frontend.

In the Frontend's source code, the connection doesn't point to the Backend pod's IP. It points to the [Kubernetes Service](https://kubernetes.io/docs/concepts/services-networking/service/) (the `kind: Service`) in front of the Backend. Before any packet leaves, [CoreDNS](https://kubernetes.io/docs/tasks/administer-cluster/coredns/) translates that Service's name into its IP, the ClusterIP. So at this point, all I have is the Service IP, not the pod IP. The question is how this Service IP becomes the IP of the pod running the Backend application on Node 2, and that's where we dig deeper to really understand the packet's path between source and destination in a cluster with Cilium.

Cilium has two [routing modes](https://docs.cilium.io/en/stable/network/concepts/routing/), and this whole explanation uses the tunnel mode with VXLAN. It's the default and the most common one, since it asks the least of the network between the nodes. In the other one, the native routing mode (`routing-mode: native`), there's no VXLAN. The packet leaves the node with the Backend pod IP as the destination, and it's up to the network to know which node each pod IP is on. When all nodes share the same L2 network, Cilium can add those routes on every node itself (`auto-direct-node-routes`). Otherwise, the routes come from a BGP daemon, or from the cloud provider's network, which already knows how to reach the pod IPs.

```{animation} /_static/2026/2026-12-10/cilium-packet-flow-summary/
Animated summary of the whole path, with a blue trail for the outbound path and a teal trail for the return. First, the Cilium agent on each node watches the kube-apiserver and fills the BPF maps services, cilium_ipcache, and cilium_lxc. On the way out, the Frontend packet crosses the veth pair to lxc. There, eBPF swaps the Service IP for the Backend pod IP, records the swap in conntrack, and finds Node 2 in cilium_ipcache. cilium_vxlan wraps it in UDP 8472 and eth0 sends it to Node 2. There, cilium_vxlan unwraps it, eBPF checks the policy and finds the Backend lxc in cilium_lxc, and the lxc works as a cable to the Backend. On the way back, eBPF on the Backend lxc finds the Frontend on Node 1 and cilium_vxlan wraps the reply. Node 1 unwraps it, eBPF on cilium_vxlan reads conntrack and swaps the source back to the Service IP, and the Frontend lxc works as a cable to the Frontend
```

> _This is a simplified flow, and the details change with the configuration. For example, with [kube-proxy replacement](https://docs.cilium.io/en/stable/network/kubernetes/kubeproxy-free/), Cilium can swap the Service IP as soon as the application opens the connection._

## Node 1: The Packet Leaves the Frontend

For now, we're only talking about Node 1. The packet leaves the Frontend container's network interface (the pod's `eth0`) and goes to the other end, which is the interface between the container and Node 1. The two ends form a virtual cable, the [veth pair](https://man7.org/linux/man-pages/man4/veth.4.html), and the end on the node is the [`lxc` interface](https://docs.cilium.io/en/stable/network/concepts/routing/) (its name starts with `lxc`). Cilium manages this interface, which is born with each pod. When a pod is created, Cilium creates its veth pair, and it can do that because it runs with elevated privileges (root) on the node.

And what does this interface do? An eBPF program is hooked to it. The program on the lxc queries the [BPF maps](https://docs.cilium.io/en/stable/network/ebpf/maps/), which are areas of kernel memory. The [Cilium agent](https://docs.cilium.io/en/stable/overview/component-overview/), the [DaemonSet](https://kubernetes.io/docs/concepts/workloads/controllers/daemonset/) that runs on each node, fills these maps. It watches the [kube-apiserver](https://kubernetes.io/docs/reference/command-line-tools-reference/kube-apiserver/) and knows which Services exist and which pods are behind each one. The eBPF program reads these maps without changing them. It only writes to maps that hold runtime state, such as conntrack.

So when the packet reaches the lxc with the Service IP as its destination, the eBPF program does three things. First, it queries the Services map (what [`cilium-dbg service list`](https://docs.cilium.io/en/stable/cmdref/cilium-dbg_service_list/) shows), picks one of the Backend pods, and swaps the Service IP for that pod's IP. That's a DNAT. Then it records this swap in [conntrack](https://docs.cilium.io/en/stable/network/ebpf/maps/), so the reply can find its way back (more on that at the end). Finally, it queries the `cilium_ipcache` map and asks which cluster node this pod IP is on. The answer is Node 2.

Keep in mind that the pod IP is internal to the cluster, and the physical network doesn't know it. The node IP, on the other hand, is a real network IP, but it doesn't go into the packet. Inside the kernel, every network packet, whatever protocol the application uses, is represented by a structure called [skb (socket buffer)](https://docs.kernel.org/networking/skbuff.html). It holds the packet bytes plus a metadata sheet the kernel uses internally. The eBPF program only writes the Node 2 IP on that sheet as the tunnel destination. The packet itself still carries the pod IPs.

Next, the eBPF program forwards the packet to another Cilium-managed interface, [`cilium_vxlan`](https://docs.cilium.io/en/stable/network/ebpf/intro/). What does it do? It reads the metadata from the sheet and encapsulates the packet. Unlike the eBPF program, which only wrote on the sheet, it really takes the whole original packet and puts it inside another packet, with new addressing headers on the outside. These headers carry the Node 1 IP as the source, the Node 2 IP as the destination, and UDP port 8472, [the port where Cilium's VXLAN tunnel listens](https://docs.cilium.io/en/stable/network/concepts/routing/) on Node 2.

So what we have here is an encapsulated packet, with the node addresses on the outside and the original Frontend packet, untouched, on the inside. Then it goes to Node 1's `eth0`, which doesn't do anything special. It just takes the packet and sends it over the physical network until it reaches Node 2.

```{animation} /_static/2026/2026-12-10/cilium-packet-flow-node1/
Animated diagram of the packet leaving Node 1. It crosses the veth pair to the lxc interface, where the eBPF program looks up the Service and swaps the Service IP for the Backend pod IP. The program records the swap in conntrack and learns from cilium_ipcache that the pod is on Node 2. The Node 2 IP goes into the skb metadata, and cilium_vxlan wraps the packet in a UDP 8472 envelope from Node 1 to Node 2. eth0 sends it over the physical network, and the skb metadata stays behind
```

## Node 2: The Packet Arrives

Node 2 receives the packet on its `eth0` and sees that it carries Node 2's own IP and UDP port 8472. The kernel then thinks, "Cilium's VXLAN tunnel listens on this port," and sends the packet to Node 2's `cilium_vxlan`, which removes the envelope. Out comes the original Frontend packet, with the destination pod IP. Then the eBPF program attached to cilium_vxlan runs and does two things. First, it checks the policy. The sender's identity [travels in the VXLAN header](https://docs.cilium.io/en/stable/network/concepts/routing/), and the eBPF program checks whether that identity is allowed to talk to the Backend on that port. If it isn't, the packet is dropped right there. Then it queries the `cilium_lxc` map and finds which lxc leads to the Backend pod.

It sends the packet to that lxc, which doesn't run eBPF at this point. The packet is already resolved, so the lxc only acts as a cable. Through the veth pair, the packet reaches the pod's eth0 and, finally, the Backend application. All of this only works because, back at the source, Node 1's eBPF program knew the destination pod IP. It knew because the Cilium agent is always watching the API server and keeps the BPF maps up to date.

```{animation} /_static/2026/2026-12-10/cilium-packet-flow-node2/
Animated diagram of the packet arriving on Node 2. eth0 receives it on UDP port 8472 and hands it to cilium_vxlan, which removes the envelope. The eBPF program checks the policy with the sender identity from the VXLAN header and finds the Backend lxc in cilium_lxc. The Backend lxc runs no eBPF and works as a cable, and the packet reaches the Backend container
```

## The Return Trip: Conntrack

Remember that on the way out, the eBPF program only changed the destination, from the Service IP to the Backend pod IP? The source stayed the Frontend's real IP. So the Backend, which knows nothing about the Service, replies straight to the Frontend's IP, with its own IP as the source. But the Frontend sent the packet to the Service IP. If the reply arrived with the Backend pod IP as the source, the Frontend's TCP wouldn't recognize it and would drop it.

That's where conntrack comes in. On the way out, the eBPF program on the Frontend's lxc swapped the Service IP for the pod IP. At that exact moment, it wrote down in a table that this Frontend connection was meant for the Service and went to this pod.

On the way back, the path is reversed. The reply leaves the Backend pod and goes through its lxc, and now the eBPF program on that lxc does run, because the packet is leaving a pod. It queries `cilium_ipcache` and finds out the Frontend lives on Node 1. (Node 2 also has its own conntrack, but there it only serves to recognize that the packet is a reply. The IP swap is undone on Node 1.) Node 2's `cilium_vxlan` wraps the packet, and Node 2's `eth0` sends it over the network.

On Node 1, the packet comes in through `eth0`, the kernel sees port 8472 and hands it to `cilium_vxlan`, which removes the envelope. The eBPF program on cilium_vxlan reads conntrack, finds the connection, and swaps the source. Out goes the Backend pod IP, in goes the Service IP. Then it queries `cilium_lxc` to find the Frontend's lxc. On the way back, the Frontend's lxc doesn't run eBPF. It's just a cable. The packet reaches the pod's eth0, and as far as the Frontend knows, the Service answered. So the eBPF program on the lxc creates the conntrack entry at the source, and on the way back the eBPF program on cilium_vxlan reads it. This works because conntrack belongs to the whole node, and any eBPF program on Node 1 can read it.

```{animation} /_static/2026/2026-12-10/cilium-packet-flow-return/
Animated diagram of the reply. The Backend answers the Frontend pod IP from its own IP. The eBPF program on the Backend lxc finds in cilium_ipcache that the Frontend is on Node 1, and cilium_vxlan wraps the packet. On Node 1, cilium_vxlan removes the envelope. The eBPF program finds the connection in conntrack and swaps the source from the Backend pod IP to the Service IP. The Frontend lxc works as a cable, and the packet reaches the Frontend
```

I also learned a few things about conntrack itself. It isn't only for TCP, since it also tracks UDP (DNS depends on it) and even ICMP. It isn't skb metadata either. The skb metadata only lives while the packet is inside the machine, while conntrack is a separate table, another BPF map on the node, that lasts for the whole connection. Conntrack isn't part of TCP or UDP, and neither protocol knows it exists. And it doesn't keep the connection alive, because that's TCP's job. It only remembers each ongoing connection, so that all its packets go to the same backend pod and the reply comes back with the Service IP.

## Questions I Had Along the Way

> **If the Frontend already knows the IP, why is all this happening?**
> _Because it only knows the Service IP, and that IP belongs to no one. No pod or network card has that address. It's a virtual IP, a nickname for the group of pods. Someone has to swap the nickname for a real pod, and the eBPF program on the lxc does that._

> **If the eBPF program on the lxc already finds the pod IP and the node IP, why doesn't it wrap the packet itself?**
> _Division of labor. The kernel already has a ready and tested VXLAN tunnel engine. The eBPF program fills in the label (the note on the skb's metadata sheet), and `cilium_vxlan` does the packing._

> **Is this note with the node IP part of TCP?**
> _No. It lives on the skb's metadata sheet, which is internal to the kernel. When the packet leaves through the network card, only the bytes go. The sheet stays behind._

> **Even with the container speaking TCP, is the envelope between nodes UDP? What if something goes wrong with the packet?**
> _Yes. The container's TCP travels untouched inside the [UDP envelope](https://datatracker.ietf.org/doc/html/rfc7348) and still guarantees delivery end to end. If an envelope gets lost, the Frontend's TCP notices the missing acknowledgment and retransmits. With UDP, each packet arrives whole or not at all, and if it arrives corrupted, the checks (including the inner TCP's own) catch it. If the envelope were TCP too, there would be two TCPs retransmitting the same thing, one inside the other, and the connection would get slow._

> **What if another program tries to listen on the same port 8472 on the node?**
> _The kernel refuses, because Cilium's tunnel already holds the port. This conflict shows up for real when two [CNIs](https://kubernetes.io/docs/concepts/extend-kubernetes/compute-storage-net/network-plugins/) run tunnels on the same node, as in a migration from [Flannel](https://github.com/flannel-io/flannel) to Cilium. Flannel also uses 8472, which is why Cilium lets you [change the tunnel port](https://docs.cilium.io/en/stable/installation/k8s-install-migration/) (`tunnelPort`). On the security side, creating a virtual interface requires network admin privileges on the node, and whoever already has root on the node doesn't need any trick, because they already see that node's traffic. The real risk is that the VXLAN envelope travels unencrypted, and that's what Cilium's [IPsec or WireGuard encryption](https://docs.cilium.io/en/stable/security/network/encryption/) is for._

## Key Takeaways

- A Service IP is virtual. No pod or network card owns it, so the eBPF program on the source pod's `lxc` interface swaps it for a backend pod IP with a DNAT.
- The Cilium agent writes the Service, IP, and endpoint maps from what it sees in the kube-apiserver. The eBPF programs in the datapath read those maps and only write runtime state such as conntrack.
- Inside the kernel, every packet is represented by an skb (socket buffer), which holds the packet bytes plus metadata the kernel uses internally and never sends on the wire. The eBPF program on `lxc` writes the destination node IP only in that metadata, so the packet still carries the pod IPs until `cilium_vxlan` reads the metadata and builds the outer headers.
- In VXLAN mode, traffic between nodes is a UDP envelope on port 8472 with the original packet intact inside, and the inner TCP still handles retransmission end to end.
- The destination node enforces the policy, using the sender identity carried in the VXLAN header.
- Conntrack is written on the source node on the way out and read on the way back to restore the Service IP as the source, so the reply looks like it came from the Service.
- Two CNIs that tunnel on the same node conflict on port 8472, which is why Cilium exposes `tunnelPort` for migrations such as Flannel to Cilium.
- The VXLAN envelope is not encrypted. Turn on Cilium's IPsec or WireGuard encryption when traffic between nodes needs protection.

## References

- [Packet Walk, Cilium Certified Associate (CCA) Prep Course (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Cilium-Certified-Associate-CCA-Certification/Exploring-Cilium/Packet-Walk/page)
- [Routing (Cilium)](https://docs.cilium.io/en/stable/network/concepts/routing/)
- [eBPF Maps (Cilium)](https://docs.cilium.io/en/stable/network/ebpf/maps/)
- [Kubernetes Without kube-proxy (Cilium)](https://docs.cilium.io/en/stable/network/kubernetes/kubeproxy-free/)
- [Migrating a cluster to Cilium (Cilium)](https://docs.cilium.io/en/stable/installation/k8s-install-migration/)
- [Transparent Encryption (Cilium)](https://docs.cilium.io/en/stable/security/network/encryption/)

---

> _I'm Carlos Neto, and this blog is where I share my experiences and open source contributions. More about me on [my home page](/index.md). If you have questions or a different approach, contact me on [LinkedIn](https://www.linkedin.com/in/c-neto/)._

---

```{raw} html
<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@graph": [
    {
      "@type": "BlogPosting",
      "headline": "Cilium: A Deep Dive into Packet Flow in Kubernetes",
      "description": "What I learned studying for the Cilium CCA exam about how a packet goes from a frontend pod to a backend pod on another node and back, through eBPF, VXLAN, and conntrack.",
      "datePublished": "2026-12-10",
      "inLanguage": "en",
      "url": "https://carlosneto.dev/blog/2026/2026-12-10-cilium-packet-flow/",
      "mainEntityOfPage": "https://carlosneto.dev/blog/2026/2026-12-10-cilium-packet-flow/",
      "image": "https://carlosneto.dev/_static/2026/2026-12-10/cilium-packet-flow-summary/step-10.webp",
      "keywords": ["Cilium", "eBPF", "VXLAN", "conntrack", "Kubernetes networking"],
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
        {"@type": "ListItem", "position": 3, "name": "Cilium: A Deep Dive into Packet Flow in Kubernetes"}
      ]
    }
  ]
}
</script>
```
