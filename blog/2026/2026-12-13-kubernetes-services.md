---
tags: aws, certification
date: "2026-12-13"
category: Kubernetes
author: Carlos Neto
title: "Back to Basics: How Kubernetes Services Work"
description: "How ClusterIP, NodePort, and LoadBalancer Services stack on top of each other in Kubernetes, from kube-proxy rules to the cloud load balancer that never reads the selector."
myst:
  html_meta:
    description: "How ClusterIP, NodePort, and LoadBalancer Services stack on top of each other in Kubernetes, from kube-proxy rules to the cloud load balancer that never reads the selector."
og:title: "Back to Basics: How Kubernetes Services Work"
og:description: "How ClusterIP, NodePort, and LoadBalancer Services stack on top of each other in Kubernetes, from kube-proxy rules to the cloud load balancer that never reads the selector."
---

*__Publication Date:__ 2026/12/13*

---

# Back to Basics: How Kubernetes Services Work

This blog post covers what a Kubernetes Service is and how ClusterIP, NodePort, and LoadBalancer each build on the previous type, ending with a cloud load balancer that reaches the pods through the NodePort without reading the selector.

> I wrote this review while studying for the [CCA (Cilium Certified Associate)](https://training.linuxfoundation.org/certification/cilium-certified-associate-cca/) exam, as the base for [Cilium Gateway API: How an External Request Reaches a Pod](/blog/2026/2026-12-13-cilium-gateway-api.md), which needs a solid understanding of how Services work.

## A Service Gives Pods That Come and Go One Stable Address

A [Service](https://kubernetes.io/docs/concepts/services-networking/service/) is a Kubernetes object that puts an application running in one or more pods behind a single, stable address. Other workloads in the cluster, and clients outside it, use that address to reach the application without knowing which pods are running or on which nodes.

Pods come and go. A [Deployment](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/) replaces them during a rollout or after a failure, and each new pod gets a new IP, so a client can't rely on pod IPs. The Service solves this by grouping the pods with a label selector, giving them a stable virtual IP and a DNS name, and spreading the traffic sent to that address across those pods. Kubernetes keeps track of which pods are behind it at each moment, and the Service type decides where it can be reached from, only inside the cluster or also from outside.

Kubernetes has three main [Service types](https://kubernetes.io/docs/concepts/services-networking/service/#publishing-services-service-types), ClusterIP, NodePort, and LoadBalancer, and they are compositions, each one built on top of the previous. A NodePort Service does everything a ClusterIP Service does and adds a port on every node. A LoadBalancer Service does everything a NodePort Service does and adds an external load balancer in front of those ports, so by default it also gets a NodePort and a ClusterIP. With Cilium's kube-proxy replacement, which its Gateway API requires, eBPF programs do the work of [kube-proxy's iptables rules](https://kubernetes.io/docs/reference/networking/virtual-ips/), and the Service types behave the same way. I covered eBPF itself in [eBPF: Superpowers for the Linux Kernel](/blog/2026/2026-12-13-ebpf-basics.md).

```{animation} /_static/2026/2026-12-13/kubernetes-services-intro/
Animated diagram of a Kubernetes Service. A client pod connects to a pod IP, and when a rollout replaces that pod with a new IP, the connection fails. A Service named app1-service selects the pods labeled app=app1 and gives them the stable IP 10.96.0.10. The client sends to app1-service, and the traffic spreads across the three pods. When another pod is replaced, the Service follows the new pod and keeps its address. The last step shows ClusterIP, NodePort, and LoadBalancer as nested layers, each built on the previous one
```

## ClusterIP Turns a Service Name into Pod IPs Inside the Cluster

ClusterIP is the default type, and it's how a set of pods becomes reachable by name inside the cluster. When the Service is created, the API server [allocates](https://kubernetes.io/docs/concepts/services-networking/cluster-ip-allocation/) a [virtual IP](https://kubernetes.io/docs/concepts/services-networking/service/#type-clusterip) for it from the cluster's Service IP range. No pod owns that IP. It stays the same for the whole life of the Service, while the pods behind it change.

The Service ties that IP to the pods through the [`selector`](https://kubernetes.io/docs/concepts/overview/working-with-objects/labels/#label-selectors). The EndpointSlice controller, part of [kube-controller-manager](https://kubernetes.io/docs/reference/command-line-tools-reference/kube-controller-manager/), watches the pods whose labels match the selector and writes their IPs, ports, and readiness into [`EndpointSlices`](https://kubernetes.io/docs/concepts/services-networking/endpoint-slices/) owned by the Service. When a pod is replaced, only the EndpointSlice changes, and the ClusterIP stays where it was.

The [DNS name](https://kubernetes.io/docs/concepts/services-networking/dns-pod-service/) comes from [CoreDNS](https://kubernetes.io/docs/tasks/administer-cluster/coredns/), which works together with the ClusterIP. CoreDNS watches the Services and answers `app1-service`, or the full name `app1-service.<namespace>.svc.cluster.local` with the default cluster domain, with the ClusterIP. CoreDNS itself runs behind a ClusterIP Service (named `kube-dns` in most clusters), and the kubelet writes that IP as the nameserver in each pod's `/etc/resolv.conf`. So a client only needs the Service name. The name resolves to the ClusterIP, and the ClusterIP leads to the pods.

[kube-proxy](https://kubernetes.io/docs/reference/command-line-tools-reference/kube-proxy/) does the last step. On every node, it watches the Services and the EndpointSlices and programs kernel rules that translate the ClusterIP and port into the IP and port of one of the ready pods. The translation happens on the client's node, before the packet leaves it.

```{animation} /_static/2026/2026-12-13/kubernetes-services-clusterip/
Animated diagram of a ClusterIP Service. The EndpointSlice controller applies the selector and writes the app1 pod IP to an EndpointSlice, and kube-proxy on every node reads the Service and the EndpointSlice and programs kernel rules. A pod resolves app1-service in CoreDNS, connects to the virtual IP 10.96.0.10, and the kernel rules on its node swap it for the IP of the pod on Node 2
```

## NodePort Opens the Same Port on Every Node

A NodePort Service keeps everything from ClusterIP, the virtual IP, the DNS name, and the EndpointSlices, and adds a [port](https://kubernetes.io/docs/concepts/services-networking/service/#type-nodeport) that is open on every node. The control plane picks that port from the range 30000-32767 by default, or uses the one you set in `nodePort`. kube-proxy then programs the same kind of rule on every node, this time for the node's own IP and that port. No process listens on it, because a kernel rule intercepts the packets sent to it. Clients inside the cluster keep using the Service name, and clients outside reach the application at `<any-node-IP>:<nodePort>`.

The request can land on any node, even one that doesn't run the application. Every node's rules know every pod behind the Service, so with the default [`externalTrafficPolicy: Cluster`](https://kubernetes.io/docs/reference/networking/virtual-ips/#external-traffic-policy) the node can forward the request to a pod on another node. To make the reply come back through it, that node also [replaces the client's source IP](https://kubernetes.io/docs/tutorials/services/source-ip/#source-ip-for-services-with-type-nodeport) with its own, so the pod sees the node's IP instead of the client's. With `externalTrafficPolicy: Local`, the node only sends the request to pods running on itself. The client IP is preserved, but a node without a pod drops the request.

NodePort works, but the client has to know the node IPs, pick one that is up, and use a port in the 30000 range. A LoadBalancer Service fills that gap.

```{animation} /_static/2026/2026-12-13/kubernetes-services-nodeport/
Animated diagram of a NodePort Service. kube-proxy on every node adds a rule for port 30080 on the node IP. A client outside the cluster reaches port 30080 on Node 1, which runs no app1 pod, and the kernel rules forward the packet to the pod on Node 2
```

## LoadBalancer Adds an External Load Balancer with a Single Address

A LoadBalancer Service keeps everything from NodePort and adds an [external load balancer](https://kubernetes.io/docs/concepts/services-networking/service/#loadbalancer) with a single address in front of the nodes. The load balancer lives outside the cluster, so a [cloud controller](https://kubernetes.io/docs/concepts/architecture/cloud-controller/) creates it. The controller watches the Services of this type, calls the cloud provider's API, and writes the load balancer's address to the Service status, which `kubectl get service` shows as `EXTERNAL-IP`. Without a controller, `EXTERNAL-IP` stays `<pending>`.

With `instance` targets, the controller registers the nodes as targets on the NodePort, without ever looking at the `selector`. The load balancer sends the request to one of the nodes, and from there it follows the NodePort path, where the node's rules pick a pod from the EndpointSlices. With `ip` targets, an option of the [AWS Load Balancer Controller](https://kubernetes-sigs.github.io/aws-load-balancer-controller/latest/guide/service/nlb/), the controller registers the pod IPs from the EndpointSlices instead, and the load balancer sends the traffic straight to the pods, skipping the NodePort. That is the case where [`allocateLoadBalancerNodePorts: false`](https://kubernetes.io/docs/concepts/services-networking/service/#load-balancer-nodeport-allocation) makes sense, since it stops Kubernetes from allocating the NodePort.

With `externalTrafficPolicy: Local`, the control plane also allocates a `healthCheckNodePort`, and on that port kube-proxy reports a node as healthy only when it runs a ready pod of the Service. The load balancer's [health check](https://kubernetes.io/docs/tasks/access-application-cluster/create-external-load-balancer/#preserving-the-client-source-ip) then stops sending traffic to the other nodes, so requests only reach nodes that can serve them locally, and the node no longer replaces the client's source IP.

```{animation} /_static/2026/2026-12-13/kubernetes-services-loadbalancer/
Animated diagram of a LoadBalancer Service. The cloud controller creates a load balancer that targets every node on the NodePort and fills in EXTERNAL-IP without reading the selector. The load balancer sends a client request to Node 1, and the kernel rules there forward it to the pod on Node 2. With externalTrafficPolicy Local, the health check marks Node 1 unhealthy because it has no app1 pod
```

## Key Takeaways

- A ClusterIP is a stable virtual IP that CoreDNS returns for the Service name, and kube-proxy programs kernel rules that send its traffic to the pods matching the selector, tracked in EndpointSlices.
- A NodePort answers on every node. With `externalTrafficPolicy: Cluster`, the default, a node that doesn't run the application forwards the request to one that does and replaces the client's source IP with its own.
- Each Service type does everything the previous one does and adds one layer, so a LoadBalancer Service also has a NodePort and a ClusterIP. With `instance` targets, the cloud controller that creates the load balancer looks at the Service type, the NodePort, and the nodes, never at the selector.
- With `externalTrafficPolicy: Local`, the load balancer's health check keeps only the nodes that run a pod of the Service.
- Cilium's kube-proxy replacement does the same work with eBPF programs instead of iptables rules, and the Service types behave the same way.

## References

- [Service (Kubernetes)](https://kubernetes.io/docs/concepts/services-networking/service/)
- [ClusterIP Allocation (Kubernetes)](https://kubernetes.io/docs/concepts/services-networking/cluster-ip-allocation/)
- [Using CoreDNS for Service Discovery (Kubernetes)](https://kubernetes.io/docs/tasks/administer-cluster/coredns/)
- [kube-controller-manager (Kubernetes)](https://kubernetes.io/docs/reference/command-line-tools-reference/kube-controller-manager/)
- [EndpointSlices (Kubernetes)](https://kubernetes.io/docs/concepts/services-networking/endpoint-slices/)
- [Virtual IPs and Service Proxies (Kubernetes)](https://kubernetes.io/docs/reference/networking/virtual-ips/)
- [Network Load Balancer (AWS Load Balancer Controller)](https://kubernetes-sigs.github.io/aws-load-balancer-controller/latest/guide/service/nlb/)
- [DNS for Services and Pods (Kubernetes)](https://kubernetes.io/docs/concepts/services-networking/dns-pod-service/)
- [Labels and Selectors (Kubernetes)](https://kubernetes.io/docs/concepts/overview/working-with-objects/labels/)
- [kube-proxy (Kubernetes)](https://kubernetes.io/docs/reference/command-line-tools-reference/kube-proxy/)
- [Cloud Controller Manager (Kubernetes)](https://kubernetes.io/docs/concepts/architecture/cloud-controller/)
- [Create an External Load Balancer (Kubernetes)](https://kubernetes.io/docs/tasks/access-application-cluster/create-external-load-balancer/)
- [Using Source IP (Kubernetes)](https://kubernetes.io/docs/tutorials/services/source-ip/)
- [Service Annotations (AWS Load Balancer Controller)](https://kubernetes-sigs.github.io/aws-load-balancer-controller/latest/guide/service/annotations/)
- [Kubernetes Without kube-proxy (Cilium)](https://docs.cilium.io/en/stable/network/kubernetes/kubeproxy-free/)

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
      "headline": "Back to Basics: How Kubernetes Services Work",
      "description": "How ClusterIP, NodePort, and LoadBalancer Services stack on top of each other in Kubernetes, from kube-proxy rules to the cloud load balancer that never reads the selector.",
      "datePublished": "2026-12-13",
      "inLanguage": "en",
      "url": "https://carlosneto.dev/blog/2026/2026-12-13-kubernetes-services/",
      "mainEntityOfPage": "https://carlosneto.dev/blog/2026/2026-12-13-kubernetes-services/",
      "image": "https://carlosneto.dev/_static/2026/2026-12-13/kubernetes-services-loadbalancer/step-2.webp",
      "keywords": ["Kubernetes", "Services", "kube-proxy", "NodePort", "LoadBalancer"],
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
        {"@type": "ListItem", "position": 3, "name": "Back to Basics: How Kubernetes Services Work"}
      ]
    }
  ]
}
</script>
```
