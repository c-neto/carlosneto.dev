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

I wrote this post while studying for the [CCA (Cilium Certified Associate)](https://training.linuxfoundation.org/certification/cilium-certified-associate-cca/) exam. In [Cilium: A Deep Dive into Packet Flow in Kubernetes](/blog/2026/2026-12-10-cilium-packet-flow.md), I followed the packet path inside a Kubernetes cluster. Here, I follow the connections that come from outside it, through Cilium's implementation of the [Gateway API](https://gateway-api.sigs.k8s.io/docs/introduction/) (_the same logic applies to [Ingress](https://kubernetes.io/docs/concepts/services-networking/ingress/)_).

Cilium handles these connections with some unconventional strategies that confused me. The usual model, used by [Istio Ingress](https://istio.io/latest/docs/tasks/traffic-management/ingress/ingress-control/), Envoy Gateway, NGINX, and Contour, runs dedicated proxy pods (usually a Deployment) behind a LoadBalancer Service with a selector pointing to them. Cilium has no such layer. Every node can forward the connection to the application, using the eBPF rules that the Cilium agent on each node writes from watching the API server.

Another disruptive approach, for me, is the LoadBalancer Service itself. The Cilium operator creates it automatically when a [Gateway](https://kubernetes.io/docs/concepts/services-networking/gateway/#api-kind-gateway) is created, but without an application label selector. It exists only to bring traffic from the outside world to the nodes. From there, eBPF hands the connection to the node's Envoy, which uses the Host header to find the [HTTPRoute](https://kubernetes.io/docs/concepts/services-networking/gateway/#api-kind-httproute) that points to the application Service and its pods.

Unlike Istio Ingress, Cilium's Gateway API requires replacing kube-proxy (`kubeProxyReplacement: true`), and I believe that's where its unconventional mechanisms come from. Traffic arrives at a Service with no selector, and only Cilium's eBPF datapath, not kube-proxy, knows how to redirect it to the node's Envoy. Strictly, Cilium only needs to handle NodePorts, and `kubeProxyReplacement: true` is the usual way to ensure that.

These points burned my brain and cost me an entire Saturday of studying. To follow the post, you need a solid understanding of how Kubernetes Services work, which I covered in [Back to Basics: How Kubernetes Services Work](/blog/2026/2026-12-13-kubernetes-services.md). The following animation summarizes the entire blog post:

```{animation} /_static/2026/2026-12-14/cilium-gateway-summary/
Animated end-to-end diagram of Cilium's Gateway API. After you apply a Gateway, the Cilium operator creates a LoadBalancer Service with no selector, and the cloud controller creates an AWS NLB that targets every node on the NodePort. After you apply an HTTPRoute, the operator generates a CiliumEnvoyConfig. The agent on every node reads it, points the NodePort to the local Envoy in the eBPF services map, and loads the routes and endpoints into Envoy. The client resolves example.com in public DNS and connects to the NLB, which sends the request to Node X on port 32152. eBPF on eth0 diverts it to Envoy, which matches Host example.com and opens a second connection to an app1-service pod IP, with the client IP in X-Forwarded-For. eBPF finds the pod's node in cilium_ipcache, and VXLAN carries the packet to the pod on Node Y. The pod replies to Envoy, and Envoy replies to the client
```


> _The content assumes a Cilium installation with [`routingMode: tunnel`](https://docs.cilium.io/en/stable/network/concepts/routing/) and [`ingressController.loadbalancerMode: dedicated`](https://docs.cilium.io/en/stable/network/servicemesh/ingress/). Other options can change the flow, but the rationale stays the same._

## A Gateway Becomes a Selector-Less Service and an Envoy Config on Every Node

The example uses [Cilium's Gateway API](https://docs.cilium.io/en/stable/network/servicemesh/gateway-api/gateway-api/) in a Kubernetes cluster on AWS. A client on the internet opens `example.com`, and the application runs as pods behind a ClusterIP Service called `app1-service`. The Cilium Helm values turn on the kube-proxy replacement and the Gateway API support.

```yaml
kubeProxyReplacement: true  # Cilium handles Services and NodePorts instead of kube-proxy
l7Proxy: true               # Cilium can send traffic to the node's Envoy (on by default)
gatewayAPI:
  enabled: true             # Creates the GatewayClass "cilium"
```

The part that was hardest for me to understand starts when the following Gateway is created.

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
      service.beta.kubernetes.io/aws-load-balancer-nlb-target-type: "instance"
  listeners:
  - name: web-gw
    protocol: HTTP
    port: 80
```

The Cilium operator sees the `cilium` class and creates the LoadBalancer Service `cilium-gateway-my-gateway`, and the cloud controller provisions a load balancer for it. You don't edit this Service directly. Its annotations, such as [`service.beta.kubernetes.io/aws-load-balancer-nlb-target-type`](https://kubernetes-sigs.github.io/aws-load-balancer-controller/v3.7/guide/service/annotations/), come from the Gateway's `spec.infrastructure.annotations`.

The Service __has no selector__. Its only role is to give the outside world an entry point, the load balancer and the NodePort on every node. The operator also creates an EndpointSlice with a dummy endpoint, because the Cilium agent [doesn't program a Service with no backends](https://github.com/cilium/cilium/issues/19262) into its eBPF maps.

```yaml
# >>> this Service is created by the Cilium operator!

apiVersion: v1
kind: Service
metadata:
  name: cilium-gateway-my-gateway   # cilium-gateway-<gateway-name>
  namespace: demo
  annotations:
    service.beta.kubernetes.io/aws-load-balancer-type: "external"   # copied from the Gateway (spec.infrastructure.annotations)
    service.beta.kubernetes.io/aws-load-balancer-nlb-target-type: "instance"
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
    nodePort: 32152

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

The destination lives in another object. From the Gateway and its routes, the operator generates a [CiliumEnvoyConfig](https://docs.cilium.io/en/stable/network/servicemesh/l7-traffic-management/), a Cilium CRD that defines which traffic to divert (the traffic of the `cilium-gateway-my-gateway` Service goes to Envoy) and how to route it (the hosts and paths of the routes, already in Envoy's format).

The object does nothing on its own. As soon as it appears, the Cilium agent on each node reads it and programs two things ahead of time. In the node's eBPF, it writes "whatever arrives at this Service's NodePort, send to the local Envoy". In the node's Envoy, it loads the routes, such as Host `example.com` goes to `app1-service`. When a route changes, the operator updates the object and the agents reprogram the node. When `app1-service` pods come and go, the object stays the same, because it only names the Service, and the agent passes the current pod IPs to Envoy.

The application team writes the route itself, an [HTTPRoute](https://gateway-api.sigs.k8s.io/api-types/httproute/) attached to the Gateway through `parentRefs`.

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

So there are two Services in the path. `cilium-gateway-my-gateway` has no selector and is only the entry point, while `app1-service` is a normal ClusterIP whose selector points to the application pods.

```{animation} /_static/2026/2026-12-14/cilium-gateway-api-objects/
Animated diagram of the objects behind Cilium's Gateway API. The Helm values turn on the kube-proxy replacement and the Gateway API, which creates the cilium GatewayClass. Applying the Gateway makes the cilium-operator create the Service cilium-gateway-my-gateway, of type LoadBalancer and with no selector, and the cloud controller creates an AWS NLB that targets every node on the NodePort. Applying the HTTPRoute makes the operator generate a CiliumEnvoyConfig. The cilium-agent on every node reads it, writes the NodePort to local Envoy entry in the services map, and loads the example.com route into Envoy. When pods come and go, the agent updates the Envoy endpoints from the EndpointSlice without changing the CiliumEnvoyConfig
```

## Cilium's Gateway API Needs the AWS NLB in Instance Target Mode

The [AWS Load Balancer Controller](https://kubernetes-sigs.github.io/aws-load-balancer-controller/latest/guide/service/nlb/) creates a Network Load Balancer (NLB) for the Gateway's Service, and the target type decides whether the traffic ever reaches Cilium. The [`service.beta.kubernetes.io/aws-load-balancer-nlb-target-type`](https://kubernetes-sigs.github.io/aws-load-balancer-controller/v3.7/guide/service/annotations/) annotation accepts `instance` or `ip`, and only `instance` works with Cilium's Gateway API.

In `instance` mode, the NLB registers the cluster nodes as targets on the Service's NodePort, 32152 in this example. It never looks for pods, so the missing selector doesn't matter. The health check is a TCP connection to the same port by default, and on every node eBPF diverts it to the local Envoy, which accepts it, so every node shows up as healthy.

In `ip` mode, the NLB skips the nodes and the NodePort and sends traffic straight to the pod IPs listed in the Service's endpoints. The Gateway Service has no selector, and its only endpoint is the operator's dummy IP, which belongs to no pod. The controller [only registers endpoints that reference a pod](https://github.com/kubernetes-sigs/aws-load-balancer-controller/blob/main/pkg/backend/endpoint_resolver.go), so the target group stays empty and the NLB has nowhere to send the request. The [Amazon EKS documentation for hybrid nodes](https://docs.aws.amazon.com/eks/latest/userguide/hybrid-nodes-ingress.html) describes this failure as unregistered targets. Since hybrid nodes require `ip` targets on an NLB, Cilium's Gateway API can't use an NLB with them.

Setting the target type explicitly in the Gateway's `spec.infrastructure.annotations`, next to the load balancer type, keeps the setup from depending on the controller's default.

```{animation} /_static/2026/2026-12-14/cilium-gateway-nlb-target-type/
Animated diagram of the AWS NLB target type for the Gateway's Service. The Gateway's annotation sets nlb-target-type to instance, and the AWS Load Balancer Controller registers Node X and Node Y as targets on NodePort 32152. The NLB health check opens TCP to 32152, eBPF on each node's eth0 hands it to the local Envoy, and both targets turn healthy. A request from the client reaches the NLB and goes to Node X on the NodePort, where eBPF diverts it to Envoy. With nlb-target-type set to ip, the controller skips the nodes and reads the Service's EndpointSlice, whose only endpoint is the dummy 192.192.192.192:9999 with no Pod targetRef. The controller skips that endpoint too, so the target group stays empty and the client's request stops at the NLB
```

## An External Request Takes Two Connections, Client to Envoy and Envoy to Pod

Putting it together, the path of a request to `example.com` looks like this.

__1. Public DNS__: The client asks public DNS for the IP of `example.com` and gets the address of the AWS load balancer. The cluster hasn't taken part yet.

__2. Load balancer__: The load balancer picks a node and sends the request to the Gateway Service's NodePort, 32152, on that node's IP. It knows nothing about pods, only nodes and a port.

__3. eBPF on the node__: The eBPF program attached to `eth0` sees that the destination is the Gateway's NodePort. That Service's entry in the Services map lists no pods, only the "send to this node's Envoy" the agent wrote in it, so eBPF diverts the packet to the local Envoy with the kernel's TPROXY facility.

__4. Envoy matches the route__: DNS was only used outside, to find the load balancer. Inside the cluster, Envoy reads the `Host: example.com` header and the path, matches the HTTPRoute rule, and knows the destination is `app1-service`.

__5. Envoy picks the pod__: Envoy picks one of the `app1-service` pods and opens a new connection to its IP. It knows which pod, but not which node the pod is on. The client address goes along in the `X-Forwarded-For` header, which Envoy appends [by default](https://docs.cilium.io/en/stable/network/servicemesh/gateway-api/gateway-api/).

__6. eBPF takes it to the pod__: When the new connection leaves, eBPF finds the pod's node in `cilium_ipcache`. From here, it's the same path I described in [Cilium: A Deep Dive into Packet Flow in Kubernetes](/blog/2026/2026-12-10-cilium-packet-flow.md), without the Service translation, because Envoy already connects to the pod IP. A pod on the same node gets the packet through its `lxc`, and a pod on another node gets it in the VXLAN envelope.

__7. The way back__: The pod replies to Envoy over the second connection, and Envoy replies to the client over the first. The client never talks to the pod directly.

```{animation} /_static/2026/2026-12-14/cilium-gateway-packet-flow/
Animated diagram of the packet path. The agent programs the BPF maps and Envoy from the CiliumEnvoyConfig. The client resolves example.com to the NLB, which sends the request to NodePort 32152 on Node X. eBPF on eth0 finds the NodePort in the services map and redirects the packet to the local Envoy, which matches the Host header with the HTTPRoute and opens a second connection to an app1-service pod, with the client IP in X-Forwarded-For. eBPF finds the pod's node in cilium_ipcache, cilium_vxlan wraps the packet for Node Y, and Node Y unwraps it and delivers it through the lxc. The pod replies to Envoy over connection 2, and Envoy replies to the client over connection 1, so the client never talks to the pod
```

> _This is the simplified flow in encapsulation mode (VXLAN), Cilium's default. Generated object names and details change between versions, so check the documentation for yours._

## Key Takeaways

- On AWS, the Gateway's NLB needs `instance` targets, which register the nodes on the NodePort and never look at the selector. In `ip` mode the controller registers only pod endpoints, and the Gateway Service has none, so the target group stays empty.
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
- [Service Annotations (AWS Load Balancer Controller)](https://kubernetes-sigs.github.io/aws-load-balancer-controller/v3.7/guide/service/annotations/)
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
