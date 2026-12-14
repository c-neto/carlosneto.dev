---
tags: cilium, aws, certification
date: "2026-12-14"
category: Kubernetes
author: Carlos Neto
title: "Cilium Gateway API: How an External Request Reaches a Pod"
description: "How a packet travels from a client on the internet to an application pod through Cilium's Gateway API, a Service without a selector, and the Envoy on each node."
myst:
  html_meta:
    description: "How a packet travels from a client on the internet to an application pod through Cilium's Gateway API, a Service without a selector, and the Envoy on each node."
og:title: "Cilium Gateway API: How an External Request Reaches a Pod"
og:description: "How a packet travels from a client on the internet to an application pod through Cilium's Gateway API, a Service without a selector, and the Envoy on each node."
---

*__Publication Date:__ 2026/12/14*

---

# Cilium Gateway API: How an External Request Reaches a Pod

This blog post covers how Cilium's Gateway API implementation handles internet-facing connections to a Kubernetes cluster, with configuration files and animated diagrams that follow the request from the client through each cluster component until it reaches the application pod.

## Cilium Handles External Requests Without Dedicated Proxy Pods

I wrote this post as part of my studies for the [CCA (Cilium Certified Associate)](https://training.linuxfoundation.org/certification/cilium-certified-associate-cca/) exam. In [Cilium: A Deep Dive into Packet Flow in Kubernetes](/blog/2026/2026-12-10-cilium-packet-flow.md), I followed the packet path inside a Kubernetes cluster. Now, I explore how Cilium tracks connections that come from outside the cluster. The post explains how Cilium implements the [Gateway API](https://gateway-api.sigs.k8s.io/docs/introduction/) (_the same logic applies to [Ingress](https://kubernetes.io/docs/concepts/services-networking/ingress/)_).

Cilium manages external requests with some unconventional strategies that confused me. For example, there are no dedicated pods behind the load balancer to receive incoming connections and apply the route rules that forward them to the application pods, as there are in [Istio Ingress](https://istio.io/latest/docs/tasks/traffic-management/ingress/ingress-control/). In Cilium, every cluster node can be responsible for forwarding the connection to the application, based on the eBPF rules that the Cilium agent on each node writes from watching the API server.

Another disruptive approach, for me, is that the `type: LoadBalancer` Service is created automatically by the Cilium operator when a [Gateway](https://kubernetes.io/docs/concepts/services-networking/gateway/#api-kind-gateway) is created. So far, so good, but there is a fundamental difference. The LoadBalancer Service created by the Cilium operator has no application label selector. The ones responsible for forwarding the connection are the eBPF rules on each node. The Host header of the request is used to find the [HTTPRoute](https://kubernetes.io/docs/concepts/services-networking/gateway/#api-kind-httproute) that matches the correct destination, the ClusterIP of the application Service, whose EndpointSlices list the pod IPs. So the LoadBalancer Service exists only to create a load balancer from the outside world to the Kubernetes nodes.

The Cilium Gateway API requires an installation that fully replaces kube-proxy, with the `kubeProxyReplacement: true` configuration. I believe this is the origin of its unconventional mechanisms, while alternatives like Istio Ingress are not so intrusive as to require replacing kube-proxy. The kube-proxy replacement is necessary because traffic arrives at the Gateway's selector-less Service, and only Cilium's eBPF datapath, not kube-proxy, knows how to redirect it to the node's Envoy proxy. Strictly, Cilium only needs to handle NodePorts, and `kubeProxyReplacement: true` is the usual way to ensure that.

I created this post just to clarify these points, which burned my brain and cost me an entire Saturday of studying. To follow it, a solid understanding of how Kubernetes Services work is important, and I covered that in [Back to Basics: How Kubernetes Services Work](/blog/2026/2026-12-13-kubernetes-services.md). Here, I focus on Cilium itself and explain the practical actions that each Gateway API configuration triggers. The following animation summarizes the entire blog post:

```{animation} /_static/2026/2026-12-14/cilium-gateway-summary/
Animated end-to-end diagram of Cilium's Gateway API. After you apply a Gateway, the Cilium operator creates a LoadBalancer Service with no selector, and the cloud controller creates an AWS NLB that targets every node on the NodePort. After you apply an HTTPRoute, the operator generates a CiliumEnvoyConfig. The agent on every node reads it, points the NodePort to the local Envoy in the eBPF services map, and loads the routes and endpoints into Envoy. The client resolves example.com in public DNS and connects to the NLB, which sends the request to Node X on port 32152. eBPF on eth0 diverts it to Envoy, which matches Host example.com and opens a second connection to an app1-service pod IP, with the client IP in X-Forwarded-For. eBPF finds the pod's node in cilium_ipcache, and VXLAN carries the packet to the pod on Node Y. The pod replies to Envoy, and Envoy replies to the client
```


> _The content assumes a Cilium installation with [`routingMode: tunnel`](https://docs.cilium.io/en/stable/network/concepts/routing/) and [`ingressController.loadbalancerMode: dedicated`](https://docs.cilium.io/en/stable/network/servicemesh/ingress/). There are other options that can change the flow. However, the rationale remains the same._

## A Gateway Becomes a Selector-Less Service and an Envoy Config on Every Node

[Cilium's Gateway API](https://docs.cilium.io/en/stable/network/servicemesh/gateway-api/gateway-api/) is an implementation of the Kubernetes Gateway API that manages external requests to the cluster. In the example below, a client on the internet opens `example.com`, and the application runs as pods behind a ClusterIP Service called `app1-service`, in a Kubernetes cluster running on AWS.

First, in the values of the Cilium Helm chart, you need to enable the kube-proxy replacement, so the Cilium agent handles the NodePorts, and the Gateway API support, which creates the `cilium` GatewayClass.

```yaml
kubeProxyReplacement: true  # Cilium handles Services and NodePorts instead of kube-proxy
l7Proxy: true               # Cilium can send traffic to the node's Envoy (on by default)
gatewayAPI:
  enabled: true             # Creates the GatewayClass "cilium"
```

This part was the hardest for me to understand. Cilium creates no proxy pods for the Gateway. The usual model, used by Istio, Envoy Gateway, NGINX, and Contour, runs dedicated proxy pods (usually a Deployment) and a LoadBalancer Service with a selector pointing to them. Cilium has no such middle layer. To understand it better, look at what happens when the following Gateway is created.

```yaml
apiVersion: gateway.networking.k8s.io/v1
kind: Gateway
metadata:
  name: my-gateway
  namespace: demo
spec:
  gatewayClassName: cilium  # who implements it: Cilium
  infrastructure:
    annotations:            # copied to the Service the operator creates
      service.beta.kubernetes.io/aws-load-balancer-type: "external"
  listeners:
  - name: web-gw
    protocol: HTTP
    port: 80
```

The Cilium operator sees a Gateway with the `cilium` class and creates a LoadBalancer Service, `cilium-gateway-my-gateway`. The cloud controller sees that `type: LoadBalancer` and provisions the load balancer. You don't edit this Service directly. Its annotations come from the Gateway, under `spec.infrastructure.annotations`, and that's where an annotation such as [`service.beta.kubernetes.io/aws-load-balancer-type: "external"`](https://kubernetes-sigs.github.io/aws-load-balancer-controller/v3.7/guide/service/annotations/) goes.

The other point to watch is that the Service the Cilium operator creates *has no selector*. Its only role is to expose the NodePort to the outside world. When a connection reaches a node, eBPF diverts it to the node's local Envoy, and Envoy opens a new connection to an application pod, which can run on another node. The operator also creates an EndpointSlice with a dummy endpoint, because the Cilium agent [doesn't program a Service with no backends](https://github.com/cilium/cilium/issues/19262) into its eBPF maps.

```yaml
# >>> this Service is created by the Cilium operator!

apiVersion: v1
kind: Service
metadata:
  name: cilium-gateway-my-gateway   # cilium-gateway-<gateway-name>
  namespace: demo
  annotations:
    service.beta.kubernetes.io/aws-load-balancer-type: "external"   # copied from the Gateway (spec.infrastructure.annotations)
  labels:
    io.cilium.gateway/owning-gateway: my-gateway
  ownerReferences:
    - apiVersion: gateway.networking.k8s.io/v1
      kind: Gateway
      name: my-gateway
      uid: 3f1c2a9e-0000-0000-0000-000000000000
      controller: true
spec:
  type: LoadBalancer
  # >>> no selector defined!!!
  ports:
  - name: port-80
    port: 80
    protocol: TCP
    nodePort: 31234

---
apiVersion: discovery.k8s.io/v1
kind: EndpointSlice
metadata:
  name: cilium-gateway-my-gateway
  namespace: demo
  labels:
    kubernetes.io/service-name: cilium-gateway-my-gateway
    io.cilium.gateway/owning-gateway: my-gateway
  ownerReferences:
    - apiVersion: gateway.networking.k8s.io/v1
      kind: Gateway
      name: my-gateway
      uid: 3f1c2a9e-0000-0000-0000-000000000000
      controller: true
addressType: IPv4
endpoints:
- addresses:
  - 192.192.192.192   # dummy IP
  conditions:
    ready: true
ports:
- port: 9999          # dummy port
  protocol: TCP
```

The Service exists only to get an entry point, the external load balancer and the NodePort on every node. Since a cloud controller with `instance` targets doesn't look at the selector, that's enough. With `ip` targets, the load balancer would register the Service's endpoints, and this Service has no pods behind it.

The destination lives in another object. When the Gateway and its routes are created, the operator also generates a Cilium CRD called [CiliumEnvoyConfig](https://docs.cilium.io/en/stable/network/servicemesh/l7-traffic-management/). It carries Envoy configuration plus the Services whose traffic Envoy should handle. Here it defines which traffic to divert (the traffic of the `cilium-gateway-my-gateway` Service goes to Envoy) and how to route it (the hosts and paths of the routes, already in Envoy's format).

The CiliumEnvoyConfig is just an object stored in the API server, and it does nothing on its own. The Cilium agent on each node does the work ahead of time. As soon as the object appears, the agent reads it and programs two things. In the node's eBPF, it writes "whatever arrives at this Service's NodePort, send to the local Envoy". In the node's Envoy, it loads the routes, such as Host `example.com` goes to `app1-service`. At request time, nobody reads any config, because eBPF and Envoy are already programmed.

The operator keeps the object in sync, so when a route changes, the object changes and the agents reprogram the node. The `app1-service` pods can come and go without touching it, because it only names the Service, and the agent passes the current pod IPs to Envoy.

The route itself is written by the application team, as an [HTTPRoute](https://gateway-api.sigs.k8s.io/api-types/httproute/) attached to the Gateway through `parentRefs`.

```yaml
apiVersion: gateway.networking.k8s.io/v1
kind: HTTPRoute
metadata:
  name: http-app-1
spec:
  parentRefs:
  - name: my-gateway          # attaches the route to the Gateway
  hostnames:
  - "example.com"
  rules:
  - backendRefs:
    - name: app1-service      # this one is a normal Service, WITH a selector
      port: 80
```

So there are two Services in the path. `cilium-gateway-my-gateway` has no selector and is only the entry point. `app1-service` is a normal ClusterIP with a selector, pointing to the application pods, and it's where the information about the pods has always been.

```{animation} /_static/2026/2026-12-14/cilium-gateway-api-objects/
Animated diagram of the objects behind Cilium's Gateway API. The Helm values turn on the kube-proxy replacement and the Gateway API, which creates the cilium GatewayClass. Applying the Gateway makes the cilium-operator create the Service cilium-gateway-my-gateway, of type LoadBalancer and with no selector, and the cloud controller creates an AWS NLB that targets every node on the NodePort. Applying the HTTPRoute makes the operator generate a CiliumEnvoyConfig. The cilium-agent on every node reads it, writes the NodePort to local Envoy entry in the services map, and loads the example.com route into Envoy. When pods come and go, the agent updates the Envoy endpoints from the EndpointSlice without changing the CiliumEnvoyConfig
```

## An External Request Takes Two Connections, Client to Envoy and Envoy to Pod

Putting it together, the path of a request to `example.com` looks like this.

__1. Public DNS__: The client asks public DNS for the IP of `example.com` and gets the address of the AWS load balancer. The cluster hasn't taken part yet.

__2. Load balancer__: The load balancer picks a node and sends the request to that node's IP, on the NodePort of the Gateway Service (say, 32152). It knows nothing about pods. It only sees nodes and a port.

__3. eBPF on the node__: The packet comes in through `eth0`. The eBPF program attached there sees that the destination is the Gateway's NodePort. That Service's entry in the Services map lists no pods, because the agent wrote "send to this node's Envoy" in it. So eBPF doesn't look for any pod and diverts the packet to the local Envoy, using the kernel's TPROXY facility.

__4. Envoy matches the route__: Envoy receives the HTTP request and reads the `Host` header. DNS was only used outside, to find the load balancer. Inside the cluster, what matters is the `Host: example.com` that came with the request. With it and the path, Envoy matches the HTTPRoute rule and knows the destination is `app1-service`.

__5. Envoy picks the pod__: Envoy picks one of the `app1-service` pods and opens a new connection to its IP. It knows which pod, but not which node the pod is on. The client address goes along in the `X-Forwarded-For` header, which Envoy appends [by default](https://docs.cilium.io/en/stable/network/servicemesh/gateway-api/gateway-api/).

__6. eBPF takes it to the pod__: eBPF finds the node when that new connection leaves, by querying `cilium_ipcache`. From here, it's the same path I described in [Cilium: A Deep Dive into Packet Flow in Kubernetes](/blog/2026/2026-12-10-cilium-packet-flow.md), except there's no Service translation, because Envoy already connects to the pod IP. If the pod is on the same node, delivery goes through its `lxc`. If it's on another node, the packet travels in the VXLAN envelope to the right node.

__7. The way back__: The pod replies to Envoy, and Envoy replies to the client. There are two connections, client to Envoy and Envoy to pod. The client never talks to the pod directly.

```{animation} /_static/2026/2026-12-14/cilium-gateway-packet-flow/
Animated diagram of the packet path. The agent programs the BPF maps and Envoy from the CiliumEnvoyConfig. The client resolves example.com to the NLB, which sends the request to NodePort 32152 on Node X. eBPF on eth0 finds the NodePort in the services map and redirects the packet to the local Envoy, which matches the Host header with the HTTPRoute and opens a second connection to an app1-service pod, with the client IP in X-Forwarded-For. eBPF finds the pod's node in cilium_ipcache, cilium_vxlan wraps the packet for Node Y, and Node Y unwraps it and delivers it through the lxc. The pod replies to Envoy over connection 2, and Envoy replies to the client over connection 1, so the client never talks to the pod
```

> _This is the simplified flow in encapsulation mode (VXLAN), Cilium's default. Generated object names and details change between versions, so check the documentation for yours._

## Key Takeaways

- ClusterIP, NodePort, and LoadBalancer stack on top of each other. With `instance` targets, the cloud controller that creates the load balancer looks at the Service type, the NodePort, and the nodes, never at the selector.
- Cilium's Gateway API runs no dedicated proxy pods. The operator creates a LoadBalancer Service without a selector as the entry point, and eBPF diverts its traffic to the Envoy already running on each node.
- The routing lives in a CiliumEnvoyConfig that the agent turns into eBPF and Envoy configuration before any request arrives, while the backend Service in the HTTPRoute keeps a normal selector.
- An external request uses two connections, client to Envoy and Envoy to pod, and from Envoy onward it follows the same pod-to-pod path as traffic inside the cluster.
- A NodePort answering on every node is not the same as every node being exposed. Private subnets, security groups, and Cilium's host firewall decide who can reach it.

## References

- [Gateway API Support (Cilium)](https://docs.cilium.io/en/stable/network/servicemesh/gateway-api/gateway-api/)
- [L7-Aware Traffic Management (Cilium)](https://docs.cilium.io/en/stable/network/servicemesh/l7-traffic-management/)
- [Host Firewall (Cilium)](https://docs.cilium.io/en/stable/security/host-firewall/)
- [Service (Kubernetes)](https://kubernetes.io/docs/concepts/services-networking/service/)
- [EndpointSlices (Kubernetes)](https://kubernetes.io/docs/concepts/services-networking/endpoint-slices/)
- [Virtual IPs and Service Proxies (Kubernetes)](https://kubernetes.io/docs/reference/networking/virtual-ips/)
- [Network Load Balancer (AWS Load Balancer Controller)](https://kubernetes-sigs.github.io/aws-load-balancer-controller/latest/guide/service/nlb/)
- [Configure Kubernetes Ingress for hybrid nodes (Amazon EKS)](https://docs.aws.amazon.com/eks/latest/userguide/hybrid-nodes-ingress.html)
- [HTTPRoute (Gateway API)](https://gateway-api.sigs.k8s.io/api-types/httproute/)
- [Cilium Gateway API, Cilium Certified Associate (CCA) Prep Course (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Cilium-Certified-Associate-CCA-Certification/Service-Mesh/Cilium-Gateway-API/page)
- [Demo Cilium Gateway API, Cilium Certified Associate (CCA) Prep Course (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Cilium-Certified-Associate-CCA-Certification/Service-Mesh/Demo-Cilium-Gateway-API/page)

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
      "headline": "Cilium Gateway API: How an External Request Reaches a Pod",
      "description": "How a packet travels from a client on the internet to an application pod through Cilium's Gateway API, a Service without a selector, and the Envoy on each node.",
      "datePublished": "2026-12-14",
      "inLanguage": "en",
      "url": "https://carlosneto.dev/blog/2026/2026-12-14-cilium-gateway-api/",
      "mainEntityOfPage": "https://carlosneto.dev/blog/2026/2026-12-14-cilium-gateway-api/",
      "image": "https://carlosneto.dev/_static/2026/2026-12-14/cilium-gateway-packet-flow/step-8.webp",
      "keywords": ["Cilium", "Gateway API", "Envoy", "Kubernetes Services", "AWS load balancer"],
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
        {"@type": "ListItem", "position": 3, "name": "Cilium Gateway API: How an External Request Reaches a Pod"}
      ]
    }
  ]
}
</script>
```
