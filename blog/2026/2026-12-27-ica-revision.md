---
tags: kubernetes, istio, certification, exam-revision
date: "2026-12-27"
author: Carlos Neto
title: "ICA Exam Revision: Istio Certified Associate"
card: "All ICA domains, from routing traffic to finding out why it isn't arriving."
description: "My revision notes for the Istio Certified Associate (ICA) exam, with how each part of Istio works and the tasks the exam asks, solved step by step from the documentation examples."
myst:
  html_meta:
    description: "My revision notes for the Istio Certified Associate (ICA) exam, with how each part of Istio works and the tasks the exam asks, solved step by step from the documentation examples."
og:title: "ICA Exam Revision: Istio Certified Associate"
og:description: "My revision notes for the Istio Certified Associate (ICA) exam, with how each part of Istio works and the tasks the exam asks, solved step by step from the documentation examples."
---

*__Publication Date:__ 2026/12/27*

---

# ICA Exam Revision: Istio Certified Associate

This blog post covers my revision for the Istio Certified Associate (ICA) exam, organized by domain, with how each part of Istio works, an animated diagram of it, the tasks the exam asks solved step by step from the documentation examples, and a cheat sheet of exam cues for each domain.

```{toc}
```

(ica-installation)=
## Installation, Upgrade and Configuration (20%)

> *Revisions Let Two Control Planes Run Side by Side During an Upgrade*

[Istio](https://istio.io/latest/docs/overview/what-is-istio/) is a service mesh. It takes traffic control, mTLS, and telemetry between services out of the application code and puts them in proxies that every request goes through. Those proxies are the **data plane**. The **control plane** configures them and never carries a request.

The control plane is [istiod](https://istio.io/latest/docs/ops/deployment/architecture/#istiod). It reads the Services and the Istio resources from the Kubernetes API, turns them into [Envoy](https://www.envoyproxy.io/) configuration, and pushes it to every proxy. It also signs the certificates for mTLS and answers the webhooks that inject the sidecar and validate the YAML. The data plane has two modes.

**[Sidecar mode](https://istio.io/latest/docs/overview/dataplane-modes/#sidecar-mode)**: every pod gets an Envoy container, `istio-proxy`, next to the application. `iptables` rules inside the pod send its TCP traffic through that container, so the application doesn't change. The [injection](https://istio.io/latest/docs/setup/additional-setup/sidecar-injection/) happens when the pod is created, which means that a namespace label only reaches new pods, and the ones already running need a restart.

**[Ambient mode](https://istio.io/latest/docs/ambient/overview/)**: there is no sidecar. A `ztunnel` on each node handles mTLS and L4 policies for the pods there. Anything that reads HTTP, such as a path match or a retry, needs a [waypoint](https://istio.io/latest/docs/ambient/usage/waypoint/), an Envoy that you deploy for a namespace or a Service. The pods don't change, so a label is enough to join the mesh, with no restart.

You can install Istio with [istioctl](https://istio.io/latest/docs/setup/install/istioctl/) or with [Helm](https://istio.io/latest/docs/setup/install/helm/). Helm has one chart for each piece, `base` for the CRDs, `istiod`, and `gateway`. istioctl starts from a [profile](https://istio.io/latest/docs/setup/additional-setup/config-profiles/), a ready set of components. `default` brings `istiod` and an ingress gateway, `demo` adds an egress gateway, and `minimal` has only `istiod`.

**[IstioOperator](https://istio.io/latest/docs/reference/config/istio.operator.v1alpha1/)**: it's the file with your changes to the profile. `meshConfig` has the settings of the whole mesh, such as access logs, `components` turns gateways on and off, and the `k8s` block of a component sets its resources and replicas. It looks like a Kubernetes resource, but only `istioctl` reads it, so `kubectl apply` isn't the way to use it.

**[Revision](https://istio.io/latest/docs/setup/upgrade/canary/)**: it's a control plane with a name, used in canary upgrades. The new `istiod` runs next to the old one, and each namespace moves when you change its `istio.io/rev` label, so you can move one at a time, and move it back if something breaks. A **revision tag**, such as `prod`, is an alias for a revision. The namespaces keep the label `prod`, and you move the tag in the next upgrade.

An [in-place upgrade](https://istio.io/latest/docs/setup/upgrade/in-place/) replaces the only control plane with `istioctl upgrade`. It has fewer steps, but every namespace changes at once. In both kinds, the pods keep the old proxy until you restart them.

**Draw It For Me**

```{animation} /_static/2026/2026-12-27/ica-revision-installation/
Animated revision of the Installation, Upgrade and Configuration domain, with the mesh, a profile, or an upgrade in the middle and a box with what to remember below. Proxies carry every request in the data plane, and the control plane only configures them. istiod turns the resources into Envoy configuration and pushes it to every proxy. In sidecar mode, iptables rules send the pod's TCP traffic through the istio-proxy container. Injection happens when a pod is created, so the label only reaches new pods. In ambient mode, a ztunnel on each node handles mTLS and L4, and a waypoint reads HTTP. istioctl starts from a profile, and Helm installs the same pieces as separate charts. An IstioOperator file has your changes to the profile, and only istioctl reads it. In a canary upgrade, a second istiod runs next to the old one, and namespaces move one by one. A revision tag is an alias, so the next upgrade moves the tag and the labels stay the same. An in-place upgrade replaces the only istiod, so every namespace changes at once.
```

**» Task: Customize the installation with an IstioOperator file**

Open [Configure gateways](https://istio.io/latest/docs/setup/additional-setup/customize-installation/#configure-gateways), copy the first example into `istio.yaml`, and delete the `k8s` block of the second gateway. Set `name`, `namespace`, and `enabled` to what the question asks. An egress gateway takes the same item under `egressGateways`.

For the resources, copy the `pilot` block from [Customize Kubernetes settings](https://istio.io/latest/docs/setup/additional-setup/customize-installation/#customize-kubernetes-settings), on the same page, and paste it under the same `components`. `pilot` is the name of `istiod` in this file. Then add `profile` and `meshConfig` at the top of `spec`. When the question only wants the file, stop at `istioctl manifest generate`, which shows if it's valid.

```yaml
apiVersion: install.istio.io/v1alpha1
kind: IstioOperator
spec:
  profile: default                     # istiod and one ingress gateway
  meshConfig:
    accessLogFile: /dev/stdout         # Envoy access logs in every proxy
    # outboundTrafficPolicy:
    #   mode: REGISTRY_ONLY            # blocks unknown hosts, ALLOW_ANY by default
  components:
    egressGateways:
      - name: istio-egressgateway
        enabled: true                  # off in the default profile
    ingressGateways:
      - name: istio-ingressgateway     # the name is required to change a built-in gateway
        enabled: false
      - name: shop-gateway             # a new list item creates another gateway
        namespace: shop
        enabled: true
    pilot:
      k8s:
        resources:
          requests:
            cpu: 100m                  # 500m by default
            memory: 128Mi              # 2Gi by default
          limits:
            cpu: 200m                  # below the default request, lower the request too
            memory: 256Mi
```

```bash
# render the manifests without installing, an unknown field name fails here
istioctl manifest generate -f istio.yaml > /tmp/istio.yaml

# check the cluster, then install
istioctl x precheck
istioctl install -f istio.yaml -y

# istiod and the gateways, in the namespaces from the file
k get deploy -A | grep -iE 'istio|gateway'

# one or two values don't need a file
istioctl install --set profile=demo --set meshConfig.accessLogFile=/dev/stdout -y
```

**» Task: Add the sidecar to a namespace, to one workload, or to none**

For a namespace, add the label, restart the pods, and check that `READY` goes from `1/1` to `2/2`. To keep one workload out, copy the pod label from the table in [Controlling the injection policy](https://istio.io/latest/docs/setup/additional-setup/sidecar-injection/#controlling-the-injection-policy), open the Deployment with `kubectl edit`, and paste it under `spec.template.metadata.labels`, next to `app`.

When the question wants a sidecar in a namespace without the label, pass the application's file through [`istioctl kube-inject`](https://istio.io/latest/docs/setup/additional-setup/sidecar-injection/#manual-sidecar-injection), which writes the container into the YAML.

```yaml
spec:
  template:
    metadata:
      labels:
        app: legacy
        sidecar.istio.io/inject: "false"   # quoted, on the pod template
```

```bash
# automatic injection for every new pod in the namespace
k label namespace shop istio-injection=enabled

# recreate the pods that already run
k rollout restart deployment -n shop
k get pod -n shop

# manual injection, the namespace stays without the label
istioctl kube-inject -f app.yaml | k apply -n tools -f -

# keep one Deployment out of the mesh, with the label above
k edit deployment legacy -n shop
```

**» Task: Upgrade a namespace with a canary control plane and a revision tag**

Copy the file from the first task to `canary.yaml` and change `profile` to `minimal`, so the installation adds only the new `istiod` and leaves the ingress gateway alone. Add `hub` and `tag` with the image, and `revision` with the name. A revision name can't have dots, so 1.32.2 becomes `1-32-2`.

Install the file, then copy `istioctl tag set` from [Stable revision labels](https://istio.io/latest/docs/setup/upgrade/canary/#stable-revision-labels) and change the tag and the revision. At the end, swap the label of the namespace, restart its pods, and check the version in `istioctl proxy-status`.

```yaml
apiVersion: install.istio.io/v1alpha1
kind: IstioOperator
spec:
  profile: minimal                     # only istiod
  hub: docker.io/istio                 # image registry
  tag: 1.32.2                          # image version
  revision: 1-32-2                     # creates istiod-1-32-2, next to the old istiod
  components:
    egressGateways:                    # only when the question asks for one
      - name: shop-egress
        enabled: true
```

```bash
# check the cluster, then install the second control plane next to the first
istioctl x precheck
istioctl install -f canary.yaml -y
k get pod -n istio-system -l app=istiod

# tag that points to the new revision
istioctl tag set prod --revision 1-32-2
istioctl tag list

# istio-injection wins over istio.io/rev, so the same command removes it
k label namespace shop istio-injection- istio.io/rev=prod
k rollout restart deployment -n shop

# the namespace's proxies show the new istiod and the new version
istioctl proxy-status | grep shop

# move the tag in a later upgrade, then restart the pods again
istioctl tag set prod --revision <new-revision> --overwrite

# remove the old control plane once nothing uses it
istioctl uninstall --revision <old-revision> -y
```

For an in-place upgrade, use the `istioctl` of the new version and the same file as in the installation, since `upgrade` without `-f` goes back to the default profile.

```bash
# the version must be at most one minor ahead of the installed one
istioctl version
istioctl x precheck

# replace the control plane, then restart the pods of each namespace
istioctl upgrade -f istio.yaml -y
k rollout restart deployment -n shop
```

**» Task: Install Istio with Helm**

Open [Install with Helm](https://istio.io/latest/docs/setup/install/helm/) and run its commands in order, the repository first, then `base`, `istiod`, and `gateway`. To change a setting, find the field in `helm show values` and pass it with `--set`, or save the values to a file, edit it, and pass the file with `-f`.

```bash
# chart repository
helm repo add istio https://blob.istio.io/istio-release/charts
helm repo update

# CRDs first, then istiod, then a gateway
helm install istio-base istio/base -n istio-system --set defaultRevision=default --create-namespace
helm install istiod istio/istiod -n istio-system --wait
helm install istio-ingress istio/gateway -n istio-ingress --create-namespace --wait

# fields a chart accepts, then a change in one of them
helm show values istio/istiod | less
helm upgrade istiod istio/istiod -n istio-system --reuse-values --set meshConfig.accessLogFile=/dev/stdout

# the three releases, and the pods
helm ls -A
k get pod -A | grep istio
```

**» Task: Run a namespace in ambient mode**

Install the `ambient` profile and label the namespace. If the question has a rule that reads HTTP, install the [Gateway API CRDs](https://istio.io/latest/docs/ambient/getting-started/#install-the-kubernetes-gateway-api-crds) with the command from the page, because a waypoint is a Kubernetes Gateway. Then create the waypoint with [`istioctl waypoint apply`](https://istio.io/latest/docs/ambient/usage/waypoint/#deploy-a-waypoint-proxy), where `--enroll-namespace` adds the label that sends the namespace's traffic through it.

```bash
# control plane, CNI agent, and ztunnel
istioctl install --set profile=ambient -y

# the namespace joins the mesh, no restart
k label namespace shop istio.io/dataplane-mode=ambient

# workloads in the mesh show HBONE as the protocol
istioctl ztunnel-config workload

# waypoint for L7, enabled for the whole namespace
istioctl waypoint apply -n shop --enroll-namespace
istioctl waypoint status -n shop
```

:::{dropdown} Exam Cue
| Exam cue | What to remember |
| --- | --- |
| Control plane | `istiod`, in `istio-system`, component name `pilot` |
| Profiles | `default`, `demo`, `minimal`, `ambient`, `empty`, `remote`, `preview` |
| Ingress gateway but no egress gateway | `default` |
| Ingress and egress gateways, high tracing | `demo` |
| Only `istiod` | `minimal` |
| Write the file, don't install | `istioctl manifest generate -f` to check it |
| istiod limits below 500m or 2Gi | Lower the requests too, or Kubernetes rejects the pod |
| Sidecar injection label | `istio-injection=enabled`, on the namespace |
| Skip injection for one workload | `sidecar.istio.io/inject: "false"`, on the pod template |
| Inject without labeling the namespace | `istioctl kube-inject -f app.yaml \| kubectl apply -f -` |
| Existing pods after enabling injection | Restart them |
| `istio-proxy` missing from `spec.containers` | Look in `spec.initContainers`, a native sidecar on newer Kubernetes versions |
| Revision label | `istio.io/rev=<revision or tag>`, and remove `istio-injection` |
| Both labels on a namespace | `istio-injection` wins |
| Revision name | No dots, `1-32-2` for 1.32.2 |
| Revision tag | `istioctl tag set prod --revision 1-32-2`, `--overwrite` to move it |
| Check before installing or upgrading | `istioctl x precheck` |
| Canary upgrade | Can skip one minor version, an in-place upgrade can't |
| Helm charts | `base`, `istiod`, `gateway`, plus `cni` and `ztunnel` for ambient |
| `istioctl upgrade` | In-place, with the same `-f` file as the installation, fails if it used `--revision` |
| Ambient label | `istio.io/dataplane-mode=ambient`, no restart |
| L7 in ambient | A waypoint, and the `istio.io/use-waypoint` label on the namespace or Service |
| Access logs | `meshConfig.accessLogFile=/dev/stdout` |
| Block unknown external hosts | `meshConfig.outboundTrafficPolicy.mode: REGISTRY_ONLY` |
:::


(ica-traffic)=
## Traffic Management (35%)

> *VirtualServices Route, DestinationRules Shape, and ServiceEntries Add Hosts*

Istio keeps a [registry](https://istio.io/latest/docs/concepts/traffic-management/#introducing-istio-traffic-management) with every Kubernetes Service and its pods, and `istiod` sends it to the proxies. When a pod calls `reviews`, its own proxy catches the request, finds the host in the registry, applies the rules for it, and picks a pod. The rules run on the client's side, so a client without a sidecar skips them. Each resource below changes one part of that path.

**[VirtualService](https://istio.io/latest/docs/reference/config/networking/virtual-service/)**: it decides where a request goes. It matches the host, then the path, a header, or the client's labels, from top to bottom, and the first rule that matches sends the request to a destination. The same rule can split the traffic by weight, rewrite the path, set a timeout, or inject a fault. A Kubernetes Service alone only spreads connections over its pods.

**[DestinationRule](https://istio.io/latest/docs/reference/config/networking/destination-rule/)**: it sets how the request is delivered, after the route is chosen. It groups the pods of a Service into **subsets** by label, usually `version`, and a VirtualService uses those names to reach `v1` or `v2`. It also has the load balancing algorithm, the connection limits, and the TLS mode, for the whole Service, one port, or one subset.

**[Gateway](https://istio.io/latest/docs/reference/config/networking/gateway/)**: it opens a port for a host at the edge of the mesh. The `selector` picks the Envoy pods of the ingress or egress gateway, and `servers` has the port, the protocol, the hosts, and TLS. It has no routes, so a VirtualService names it under `gateways`. Without that field, a VirtualService applies only to calls between pods. To cover both, list the Gateway and the reserved name `mesh`, with the public and the internal host under `hosts`.

**[ServiceEntry](https://istio.io/latest/docs/reference/config/networking/service-entry/)**: it adds a host that isn't a Kubernetes Service to the registry, such as an external API. The proxies can then apply routes, timeouts, and retries to it. It's mandatory when the mesh runs with [`REGISTRY_ONLY`](https://istio.io/latest/docs/tasks/traffic-management/egress/egress-control/#change-to-the-blocking-by-default-policy), which blocks every host outside the registry. The default, `ALLOW_ANY`, lets them through. `resolution` says where the IP comes from, `DNS` for a lookup or `STATIC` for addresses you write.

**[WorkloadEntry](https://istio.io/latest/docs/reference/config/networking/workload-entry/)**: it describes one server outside Kubernetes, such as a VM, with its address and labels. A ServiceEntry finds it by label with `workloadSelector`, as a Service does with pods, so the VM and the pods can answer on the same host.

**[Egress gateway](https://istio.io/latest/docs/tasks/traffic-management/egress/egress-gateway/)**: it's the exit point of the mesh, where outbound traffic can be logged and controlled. A request makes two hops, from the sidecar to the egress gateway and from there to the external host. That takes a ServiceEntry for the host, a Gateway for the egress pods, and a VirtualService with one rule for each hop.

**[Sidecar](https://istio.io/latest/docs/reference/config/networking/sidecar/)**: it limits the hosts a proxy knows, and it doesn't inject anything. Every proxy receives the configuration of the whole mesh by default, so in a large mesh a Sidecar saves memory. A host you leave out is only unknown, and unknown hosts still pass with `ALLOW_ANY`. To block them, the Sidecar also needs `REGISTRY_ONLY`.

Some fields protect the client from a slow or broken service. In the VirtualService, a [timeout](https://istio.io/latest/docs/concepts/traffic-management/#timeouts) stops waiting after a limit, and [retries](https://istio.io/latest/docs/concepts/traffic-management/#retries) repeat a failed request. In the DestinationRule, the [circuit breaker](https://istio.io/latest/docs/concepts/traffic-management/#circuit-breakers) has two parts. `connectionPool` caps the connections and the waiting requests, and `outlierDetection` stops sending requests, for a while, to a pod that keeps failing. [Locality failover](https://istio.io/latest/docs/tasks/traffic-management/locality-load-balancing/failover/), which moves the traffic to another zone or region, depends on `outlierDetection` too.

Two more fields of the VirtualService are for testing. [Fault injection](https://istio.io/latest/docs/tasks/traffic-management/fault-injection/) adds a delay or an error to part of the requests, so you see how the client reacts without breaking the service. [Mirroring](https://istio.io/latest/docs/tasks/traffic-management/mirroring/) sends a copy of each request to another version and throws its answer away, so the new version gets real traffic and the user only sees the current one.

**Draw It For Me**

```{animation} /_static/2026/2026-12-27/ica-revision-traffic/
Animated revision of the Traffic Management domain, with the client and its proxy on the left, the Istio resources in the middle, the Services or external hosts on the right, and a box with what to remember below. The client's proxy catches the request, finds the host, applies the rules, and picks a pod. A VirtualService reads its rules from top to bottom, and the first one that matches wins. A DestinationRule groups the pods into subsets and sets how the request is delivered. A Gateway opens a port for a host, and the VirtualService bound to it has the routes. Without gateways, a rule only sees calls between pods. List the Gateway and mesh to cover both. With REGISTRY_ONLY, a host outside the registry is blocked until a ServiceEntry adds it. A WorkloadEntry gives a server outside Kubernetes an address and labels, like a pod. Traffic to an egress gateway makes two hops, and the VirtualService has one rule for each. A Sidecar limits the hosts a proxy knows, and REGISTRY_ONLY blocks the ones left out. A timeout stops waiting after a limit, and retries repeat the failed request. connectionPool refuses the extra requests with 503, and outlierDetection ejects a failing pod. Fault injection tests the client, and mirroring tests a new version with real traffic.
```

In the documentation, stay on the `Istio APIs` tab, since the `Gateway API` one uses other kinds. Most examples come inside `kubectl apply -f - <<EOF`, so copy only the YAML before the last `EOF` to your file. The checks below run from a `curl` pod with a sidecar in the `shop` namespace, created with the command in the [workflow cheatsheet](#ica-workflow).

**» Task: Publish applications on one host, each on its own path**

Open [Configuring ingress using a gateway](https://istio.io/latest/docs/tasks/traffic-management/ingress/ingress-control/#configuring-ingress-using-a-gateway) and copy the Gateway and the VirtualService into `shop.yaml`. In the Gateway, change the name, the namespace, and the host, and check the `selector` against the labels of the gateway pods. It's `istio: ingressgateway` when `istioctl` installed them and `istio: ingress` with the Helm commands above.

In the VirtualService, repeat the host, change `gateways` to the name of the Gateway, with the namespace in front when it's in another one, and point `destination` to the Service and its port. When the application answers on another path, add `rewrite` next to `match`.

Write one VirtualService for each application, in its own namespace. Istio [merges](https://istio.io/latest/docs/ops/best-practices/traffic-management/#split-virtual-services) the ones with the same host and Gateway, but it doesn't guarantee their order, so only one can go without a `match`.

```yaml
apiVersion: networking.istio.io/v1
kind: Gateway
metadata:
  name: public
  namespace: istio-system
spec:
  selector:
    istio: ingressgateway              # label of the ingress gateway pods
  servers:
    - port:
        number: 80
        name: http
        protocol: HTTP
      hosts:
        - "shop.example.com"
---
apiVersion: networking.istio.io/v1
kind: VirtualService
metadata:
  name: web
  namespace: shop                      # the application's namespace
spec:
  hosts:
    - "shop.example.com"               # same host as in the Gateway
  gateways:
    - istio-system/public              # <namespace>/<name> of the Gateway
  http:
    - route:                           # no match, gets every path the others don't
        - destination:
            host: web                  # Service in this namespace
            port:
              number: 8000             # Service port, not the container port
---
apiVersion: networking.istio.io/v1
kind: VirtualService
metadata:
  name: reviews-public
  namespace: reviews
spec:
  hosts:
    - "shop.example.com"
  gateways:
    - istio-system/public
  http:
    - match:
        - uri:
            prefix: /reviews
      rewrite:
        uri: /list                     # the path the application answers on
      route:
        - destination:
            host: reviews
```

```bash
# create the three resources, then look for mistakes
k apply -f shop.yaml
istioctl analyze -n shop

# node IP and the node port of the gateway's port 80
export IP=$(k get nodes -o jsonpath='{.items[0].status.addresses[?(@.type=="InternalIP")].address}')
export PORT=$(k get svc istio-ingressgateway -n istio-system -o jsonpath='{.spec.ports[?(@.port==80)].nodePort}')

# the Host header replaces the DNS record
curl -i -H "Host: shop.example.com" http://$IP:$PORT/
curl -i -H "Host: shop.example.com" http://$IP:$PORT/reviews
```

**» Task: Split traffic between versions, by weight or by header**

Open [Destination rule example](https://istio.io/latest/docs/concepts/traffic-management/#destination-rule-example) and copy the DestinationRule into `split.yaml`. Change `host` to the Service and the `labels` of each subset to the ones on the pods, and delete `v3` and both `trafficPolicy` blocks.

Then open [Apply weight-based routing](https://istio.io/latest/docs/tasks/traffic-management/traffic-shifting/#apply-weight-based-routing), copy the VirtualService from step 4, and change the host, the subsets, and the weights. The page cuts `metadata` out of that example, so write the name and the namespace. For a header, copy the `match` rule from [Route based on user identity](https://istio.io/latest/docs/tasks/traffic-management/request-routing/#route-based-on-user-identity) and paste it above the weighted one. If the requests come from outside, use the public host and the Gateway, since a rule for the Service name doesn't see them.

```yaml
apiVersion: networking.istio.io/v1
kind: DestinationRule
metadata:
  name: reviews
  namespace: reviews
spec:
  host: reviews                        # the Service
  subsets:
    - name: v1
      labels:
        version: v1                    # pod label, check with --show-labels
    - name: v2
      labels:
        version: v2
---
apiVersion: networking.istio.io/v1
kind: VirtualService
metadata:
  name: reviews
  namespace: reviews
spec:
  hosts:
    - reviews                          # the name the client calls
  # gateways: ["istio-system/public"]  # for requests from the gateway, with its host
  http:
    - match:                           # delete this rule for a split by weight only
        - headers:
            end-user:
              exact: tester
      route:
        - destination:
            host: reviews
            subset: v2
    - route:                           # everything else
        - destination:
            host: reviews
            subset: v1
          weight: 90                   # one destination without weight gets 100%
        - destination:
            host: reviews
            subset: v2
          weight: 10
```

```bash
# labels of the pods, for the subsets
k get pod -n reviews --show-labels

# create both, analyze names a subset that doesn't exist
k apply -f split.yaml
istioctl analyze -n reviews

# 100 requests from a pod in the mesh, counted by answer
k exec -n shop curl -- sh -c 'for i in $(seq 100); do curl -s reviews.reviews; echo; done' | sort | uniq -c

# the header always reaches v2
k exec -n shop curl -- curl -s -H "end-user: tester" reviews.reviews
```

**» Task: Mirror the traffic of one version to another**

Mirroring uses the subsets of the previous task, so create that DestinationRule first. Open [Mirroring traffic](https://istio.io/latest/docs/tasks/traffic-management/mirroring/#mirroring-traffic-to-httpbin-v2), copy the VirtualService from step 1 into `mirror.yaml`, and change the host. The version under `route` answers the user, and the one under `mirror` receives the copy. Change `mirrorPercentage` when the question asks for part of the traffic.

```yaml
apiVersion: networking.istio.io/v1
kind: VirtualService
metadata:
  name: reviews
  namespace: reviews
spec:
  hosts:
    - reviews
  http:
    - route:
        - destination:
            host: reviews
            subset: v1                 # answers every request
      mirror:
        host: reviews
        subset: v2                     # receives the copy
      mirrorPercentage:
        value: 100                     # 100 by default
```

```bash
# create it, then send a request
k apply -f mirror.yaml
k exec -n shop curl -- curl -s reviews.reviews

# the copy arrives in v2 with -shadow at the end of the host
k logs -n reviews -l version=v2 -c istio-proxy --tail=20 | grep shadow
```

**» Task: Choose the load balancing algorithm, with a different one for one port**

Open the [DestinationRule reference](https://istio.io/latest/docs/reference/config/networking/destination-rule/) and copy the example named `bookinfo-ratings-port` into `lb.yaml`. Change the host, and keep one item under `portLevelSettings`, with the port and the algorithm the question gives. The example has nothing for the other ports, so add `loadBalancer` above `portLevelSettings`.

```yaml
apiVersion: networking.istio.io/v1
kind: DestinationRule
metadata:
  name: web
  namespace: shop
spec:
  host: web
  trafficPolicy:
    loadBalancer:
      simple: RANDOM                   # LEAST_REQUEST by default, or ROUND_ROBIN, PASSTHROUGH
    portLevelSettings:
      - port:
          number: 443                  # inherits nothing from the settings above
        loadBalancer:
          simple: LEAST_REQUEST
```

```bash
# create it
k apply -f lb.yaml

# lbPolicy of each port, as the client's proxy received it
istioctl proxy-config cluster curl -n shop --fqdn web.shop.svc.cluster.local -o json | grep -E '"name": "outbound|lbPolicy'
```

**» Task: Limit connections and eject failing pods**

Open [Configuring the circuit breaker](https://istio.io/latest/docs/tasks/traffic-management/circuit-breaking/#configuring-the-circuit-breaker) and copy the DestinationRule from step 1 into `breaker.yaml`. It already has every field, so change the host and the numbers. To test it, deploy the `fortio` client from [Adding a client](https://istio.io/latest/docs/tasks/traffic-management/circuit-breaking/#adding-a-client) in a namespace with injection, and open more connections than the limit.

```yaml
apiVersion: networking.istio.io/v1
kind: DestinationRule
metadata:
  name: orders
  namespace: shop
spec:
  host: orders
  trafficPolicy:
    connectionPool:
      tcp:
        maxConnections: 1
      http:
        http1MaxPendingRequests: 1     # requests waiting for a connection
        maxRequestsPerConnection: 1    # 1 turns keep-alive off
    outlierDetection:
      consecutive5xxErrors: 3          # 5 by default
      interval: 5s                     # how often the errors are checked
      baseEjectionTime: 5m             # how long the pod stays out
      maxEjectionPercent: 100          # share of the pods that can be out, 10% by default
```

```bash
# create the rule, and the load client from the Istio release folder
k apply -f breaker.yaml
k apply -n load -f samples/httpbin/sample-client/fortio-deploy.yaml

# 3 connections at a time, some requests return 503
k exec -n load deploy/fortio -c fortio -- /usr/bin/fortio load -c 3 -qps 0 -n 30 -loglevel Warning http://orders.shop:8000/

# upstream_rq_pending_overflow counts the refused ones
k exec -n load deploy/fortio -c istio-proxy -- pilot-agent request GET stats | grep orders | grep pending
```

**» Task: Inject a delay or an error**

Open [Injecting an HTTP delay fault](https://istio.io/latest/docs/tasks/traffic-management/fault-injection/#injecting-an-http-delay-fault) or [Injecting an HTTP abort fault](https://istio.io/latest/docs/tasks/traffic-management/fault-injection/#injecting-an-http-abort-fault) and copy the VirtualService from step 2 into `fault.yaml`. Write the `metadata` that the page cuts, change the host, and delete the `subset` lines if there's no DestinationRule.

Set `fixedDelay` or `httpStatus`, and the percentage. The example only hits one user, by header. Delete that `match` to hit everyone, or replace it with `sourceLabels` and the labels of the client pods.

```yaml
apiVersion: networking.istio.io/v1
kind: VirtualService
metadata:
  name: web
  namespace: shop
spec:
  hosts:
    - web
  http:
    - match:
        - sourceLabels:
            run: curl                  # only clients with this pod label
      fault:
        delay:
          fixedDelay: 5s
          percentage:
            value: 50                  # without percentage, no request is delayed
      route:
        - destination:
            host: web
    - fault:                           # every other client
        abort:
          httpStatus: 500
          percentage:
            value: 100
      route:                           # required, even when every request fails
        - destination:
            host: web
```

```bash
# create it
k apply -f fault.yaml

# status and time of a request, with "fault filter abort" as the body of an aborted one
k exec -n shop curl -- curl -s -w '\n%{http_code} %{time_total}s\n' web:8000
```

If the fault doesn't show up, look at the client. It needs a sidecar and has to call the host in the VirtualService, not a pod IP. A call over HTTPS that the application itself serves also skips the fault, because the proxy only sees encrypted bytes.

**» Task: Set a timeout and retries**

Open [Request Timeouts](https://istio.io/latest/docs/tasks/traffic-management/request-timeouts/#request-timeouts), copy the VirtualService from step 4 into `timeout.yaml`, and change the host and the time. Then copy the `retries` block from [Retries](https://istio.io/latest/docs/concepts/traffic-management/#retries), paste it in the same rule, at the level of `timeout`, and add `retryOn` when the question names the errors. Don't put them in a VirtualService that [injects a fault](https://istio.io/latest/docs/ops/common-problems/network-issues/#virtual-service-with-fault-injection-and-retrytimeout-policies-not-working-as-expected), because they're ignored there.

```yaml
apiVersion: networking.istio.io/v1
kind: VirtualService
metadata:
  name: web
  namespace: shop
spec:
  hosts:
    - web
  http:
    - route:
        - destination:
            host: web
      timeout: 3s                      # whole request, retries included, off by default
      retries:
        attempts: 2                    # 2 retries, so up to 3 requests
        perTryTimeout: 1s
        retryOn: 5xx
```

```bash
# create it
k apply -f timeout.yaml

# httpbin answers after 5 seconds, the proxy gives up before with 504
k exec -n shop curl -- curl -s -o /dev/null -w '%{http_code} %{time_total}s\n' web:8000/delay/5

# one request that fails shows three lines in the server's access log
k exec -n shop curl -- curl -s web:8000/status/500
k logs -n shop deploy/web -c istio-proxy --tail=5
```

**» Task: Reach an external host when the mesh blocks unknown ones**

Open [Egress gateway for HTTP traffic](https://istio.io/latest/docs/tasks/traffic-management/egress/egress-gateway/#egress-gateway-for-http-traffic) and copy the ServiceEntry from step 1 into `external.yaml`, since it already has ports 80 and 443. Change the name and the host, and keep `resolution: DNS`. Every namespace can use it, wherever you create it, unless you set `exportTo`.

```yaml
apiVersion: networking.istio.io/v1
kind: ServiceEntry
metadata:
  name: example
  namespace: shop
spec:
  hosts:
    - www.example.com
  location: MESH_EXTERNAL              # no mTLS to it
  ports:
    - number: 80
      name: http
      protocol: HTTP
    - number: 443
      name: https
      protocol: HTTPS
  resolution: DNS                      # the proxy resolves the host
```

```bash
# the policy of the mesh, empty means ALLOW_ANY
k get configmap istio -n istio-system -o yaml | grep -A1 outboundTrafficPolicy

# create it, then both answer
k apply -f external.yaml
k exec -n shop curl -- curl -sI http://www.example.com
k exec -n shop curl -- curl -sI https://www.example.com
```

**» Task: Send external traffic through an egress gateway**

Create the ServiceEntry of the previous task first, with `resolution: DNS`, since `NONE` makes the gateway send the traffic back to itself. Then go back to [Egress gateway for HTTP traffic](https://istio.io/latest/docs/tasks/traffic-management/egress/egress-gateway/#egress-gateway-for-http-traffic) and copy the Gateway from step 3 and the VirtualService from step 4 into `egress.yaml`.

Change the host in both. Give the Gateway a new name and use it in every `gateways` of the VirtualService. Delete the `subset` lines, and then you don't need the DestinationRule of the page, which only declares that subset. In the first rule, check that `destination.host` is the Service of the egress gateway.

For HTTPS, open [Egress gateway for HTTPS traffic](https://istio.io/latest/docs/tasks/traffic-management/egress/egress-gateway/#egress-gateway-for-https-traffic), copy the port 443 server and the `tls` rules, and paste them in the same two resources. They match the SNI instead of the path, because the gateway doesn't open the application's TLS.

```yaml
apiVersion: networking.istio.io/v1
kind: Gateway
metadata:
  name: example-egress
  namespace: shop
spec:
  selector:
    istio: egressgateway               # label of the egress gateway pods
  servers:
    - port:
        number: 80
        name: http
        protocol: HTTP
      hosts:
        - www.example.com
    - port:
        number: 443
        name: tls
        protocol: TLS
      hosts:
        - www.example.com
      tls:
        mode: PASSTHROUGH
---
apiVersion: networking.istio.io/v1
kind: VirtualService
metadata:
  name: example-through-egress
  namespace: shop
spec:
  hosts:
    - www.example.com
  gateways:
    - mesh                             # the sidecars
    - example-egress                   # the Gateway above
  http:
    - match:
        - gateways: ["mesh"]           # hop 1, from the sidecar to the egress gateway
          port: 80
      route:
        - destination:
            host: istio-egressgateway.istio-system.svc.cluster.local
            port:
              number: 80
    - match:
        - gateways: ["example-egress"] # hop 2, from the egress gateway to the host
          port: 80
      route:
        - destination:
            host: www.example.com
            port:
              number: 80
  tls:
    - match:
        - gateways: ["mesh"]
          port: 443
          sniHosts: ["www.example.com"]
      route:
        - destination:
            host: istio-egressgateway.istio-system.svc.cluster.local
            port:
              number: 443
    - match:
        - gateways: ["example-egress"]
          port: 443
          sniHosts: ["www.example.com"]
      route:
        - destination:
            host: www.example.com
            port:
              number: 443
```

```bash
# name of the egress gateway's Service, for destination.host
k get svc -n istio-system | grep egress

# create both, then send one request of each kind
k apply -f egress.yaml
k exec -n shop curl -- curl -sI http://www.example.com
k exec -n shop curl -- curl -sI https://www.example.com

# both show in the egress gateway's log, outbound|80 and outbound|443
k logs -n istio-system -l istio=egressgateway -c istio-proxy --tail=5
```

**» Task: Give a server outside the cluster a name in the mesh**

Open the [ServiceEntry reference](https://istio.io/latest/docs/reference/config/networking/service-entry/) and copy the `foo.bar.com` example into `legacy.yaml`, since it already maps a port for each endpoint. Change the host and set `resolution` to `STATIC`. Keep one endpoint, with the IP of the server, and write the port it listens on under `ports`, with the port name from the top of the file. When the question also asks for a VirtualService, its `destination.host` is this host.

To put that server and pods behind one name, copy the `details.bookinfo.com` example and the WorkloadEntry right before it, on the same page. In the WorkloadEntry, change the address and the labels, and delete `serviceAccount`, which is for a server that runs a sidecar. In the ServiceEntry, change the host and use the same label in `workloadSelector`. Both go in the namespace of the pods.

```yaml
apiVersion: networking.istio.io/v1
kind: ServiceEntry
metadata:
  name: legacy
  namespace: shop
spec:
  hosts:
    - legacy.example.com
  location: MESH_EXTERNAL
  ports:
    - number: 80                       # the port the client calls
      name: http
      protocol: HTTP
  resolution: STATIC
  endpoints:
    - address: 192.0.2.10              # the server's IP
      ports:
        http: 9090                     # port name from above, port on the server
---
apiVersion: networking.istio.io/v1
kind: WorkloadEntry
metadata:
  name: nginx-node
  namespace: shop
spec:
  address: 192.0.2.10
  labels:
    app: nginx                         # same label as the nginx pods
---
apiVersion: networking.istio.io/v1
kind: ServiceEntry
metadata:
  name: nginx
  namespace: shop
spec:
  hosts:
    - nginx.example.com
  location: MESH_INTERNAL              # workloadSelector only works with it
  ports:
    - number: 80
      name: http
      protocol: HTTP
  resolution: STATIC
  workloadSelector:                    # instead of endpoints
    labels:
      app: nginx
```

```bash
# INTERNAL-IP of the node that runs the server
k get nodes -o wide

# create them, the pod IPs and 192.0.2.10 are endpoints of the same host
k apply -f legacy.yaml
istioctl proxy-config endpoint curl -n shop | grep example.com

# call it from a pod in the mesh
k exec -n shop curl -- curl -s http://nginx.example.com

# the same without a DNS record, the proxy routes by the Host header
k exec -n shop curl -- curl -s --resolve nginx.example.com:80:192.0.2.10 http://nginx.example.com
```

A ServiceEntry doesn't create a DNS record. If curl answers `Could not resolve host`, the request never reached the proxy, and the fix is `--resolve` for a test or [DNS proxying](https://istio.io/latest/docs/ops/configuration/traffic-management/dns-proxy/) for the mesh.

**» Task: Limit which namespaces a workload can call**

Open the [Sidecar reference](https://istio.io/latest/docs/reference/config/networking/sidecar/) and copy the second example, with three namespaces under `hosts`, into `sidecar.yaml`. Change `metadata.namespace` to the namespace of the workload, and list the ones it can call, as `<namespace>/*`. Add `outboundTrafficPolicy` by hand, since the example doesn't have it, and a `workloadSelector` when the question is about one workload.

```yaml
apiVersion: networking.istio.io/v1
kind: Sidecar
metadata:
  name: default                        # the usual name for the namespace-wide one
  namespace: shop
spec:
  # workloadSelector:                  # without it, every pod in the namespace
  #   labels:
  #     app: web
  egress:
    - hosts:
        - "./*"                        # this namespace, blocked if you leave it out
        - "payments/*"
        - "istio-system/*"
  outboundTrafficPolicy:
    mode: REGISTRY_ONLY                # blocks everything not listed
```

```bash
# create it, then only the listed namespaces show up as clusters
k apply -f sidecar.yaml
istioctl proxy-config cluster deploy/web -n shop
```

:::{dropdown} Exam Cue
| Exam cue | What to remember |
| --- | --- |
| Gateway `selector` | `istio: ingressgateway` from istioctl, `istio: ingress` from the Helm docs |
| Gateway in another namespace | `gateways: ["<namespace>/<name>"]` in the VirtualService |
| Public path different from the application's | `rewrite.uri`, next to `match` |
| Two VirtualServices for one host | Merged on a gateway, not in the mesh |
| Rule without `match` | Goes last, and only one per host |
| Rule for calls between pods and from outside | `gateways: [<gateway>, mesh]`, with both hosts |
| VirtualService ignored from outside | `hosts` has the Service name, not the public host |
| Subsets | Pod labels, declared in the DestinationRule |
| Subset not declared | 503, `istioctl analyze` shows it |
| All traffic to v1 | One destination, `subset: v1`, no weight |
| Copy traffic to another version | `mirror`, 100% by default |
| Default load balancing | `LEAST_REQUEST` |
| Another algorithm for one port | `trafficPolicy.portLevelSettings`, inherits nothing |
| Circuit breaker | `connectionPool` and `outlierDetection` in the DestinationRule |
| Outlier defaults | 5 errors, 10s interval, 30s ejection, 10% of the pods |
| Failover to another zone or region | `loadBalancer.localityLbSetting`, and it needs `outlierDetection` |
| Delay or abort | `fault` in the VirtualService, always with `percentage` |
| Fault for some clients | `match.sourceLabels` |
| Fault ignored | Client without sidecar, call by pod IP, or the application's own HTTPS |
| Fault on a call by IP | Call the Service name, or add a ServiceEntry with the IP in `addresses` |
| Fault plus retries or timeout | Don't work in the same VirtualService |
| Default timeout and retries | No timeout, 2 retries |
| `attempts: 2` | Up to 3 requests in total |
| ServiceEntry resolution | `DNS`, `STATIC` (with `endpoints`), `NONE` |
| Service port 80, server on 9090 | `endpoints[].ports: {http: 9090}` |
| Pods and an external server on one host | WorkloadEntry, `workloadSelector`, `MESH_INTERNAL` |
| `Could not resolve host` | A ServiceEntry creates no DNS record |
| Egress gateway | ServiceEntry, Gateway, and a VirtualService with two rules per port |
| HTTPS through the egress gateway | `tls` rules with `sniHosts`, `mode: PASSTHROUGH` |
| Limit what a proxy knows | Sidecar, `egress.hosts` as `<namespace>/<host>` |
| Sidecar that also blocks the other hosts | `outboundTrafficPolicy.mode: REGISTRY_ONLY` |
:::


(ica-security)=
## Securing Workloads (25%)

> *PeerAuthentication Turns on mTLS, and AuthorizationPolicy Decides Who Gets In*

Istio checks two things in each request, who is calling and whether that caller can do it. PeerAuthentication checks the service that calls, RequestAuthentication checks the user's token, and AuthorizationPolicy decides. The three run on the side of the pod that receives the request, the opposite of the routing rules.

`istiod` gives every workload a [certificate](https://istio.io/latest/docs/concepts/security/#pki) with a [SPIFFE](https://spiffe.io/) identity, `spiffe://cluster.local/ns/<namespace>/sa/<serviceaccount>`. The identity is the ServiceAccount, so it stays the same when the pod restarts with another IP, and a policy can name it. With [mutual TLS](https://istio.io/latest/docs/concepts/security/#mutual-tls-authentication), each side checks the other's certificate, and the traffic is encrypted. Two pods with a proxy [already use it](https://istio.io/latest/docs/tasks/security/authentication/authn-policy/#auto-mutual-tls) without any resource.

**[PeerAuthentication](https://istio.io/latest/docs/reference/config/security/peer_authentication/)**: it says if a workload still takes plain text. **PERMISSIVE**, the default, takes mTLS and plain text, so clients without a sidecar keep working during a migration. **STRICT** takes only mTLS, and **DISABLE** only plain text. These modes cover the TLS between proxies. An application that serves its own HTTPS keeps doing it in any of them.

The namespace of the policy sets its scope. In `istio-system` it covers the whole mesh, in any other namespace it covers that one, and a `selector` limits it to some pods. When more than one applies, the most specific wins.

**[RequestAuthentication](https://istio.io/latest/docs/reference/config/security/request_authentication/)**: it validates the user's [JWT](https://jwt.io/introduction) with the public keys of the issuer. A bad token is rejected, but a request without a token passes, so it takes an AuthorizationPolicy to require one.

**[AuthorizationPolicy](https://istio.io/latest/docs/reference/config/security/authorization-policy/)**: it allows or denies a request. In each rule, `from` is the caller, `to` is the method, the path, or the port, and `when` has extra conditions, such as a claim of the JWT. The caller is usually a ServiceAccount or a namespace, and no field takes the client's pod label. Those two come from the mTLS certificate, so a client without a sidecar never matches them.

The policies run in a [fixed order](https://istio.io/latest/docs/concepts/security/#implicit-enablement), `CUSTOM`, then `DENY`, then `ALLOW`. A workload without policies accepts everything, but once an `ALLOW` policy selects it, a request that matches none gets 403. So the way to deny everything is an `ALLOW` policy without rules, which other `ALLOW` policies can open later. A `DENY` for everything would win over them.

At the edge, the TLS [mode](https://istio.io/latest/docs/reference/config/networking/gateway/#ServerTLSSettings-TLSmode) is a field of the Gateway. `SIMPLE` is regular HTTPS, and `MUTUAL` also asks for the client's certificate. In both, the Gateway decrypts the traffic with a certificate from a Kubernetes Secret, named in `credentialName`, and the VirtualService stays the same as for HTTP. `PASSTHROUGH` sends the traffic on without decrypting it.

**Draw It For Me**

```{animation} /_static/2026/2026-12-27/ica-revision-security/
Animated revision of the Securing Workloads domain, with the caller on the left, the proxy that checks the request in the middle, the result on the right, and a box with what to remember below. The server's proxy checks who is calling, and AuthorizationPolicy decides if it can. istiod signs a certificate for each workload, and the identity in it is the ServiceAccount. With mutual TLS, each side checks the other's certificate, and the traffic is encrypted. PERMISSIVE accepts mTLS and plain text, STRICT only mTLS, and DISABLE only plain text. The namespace of the policy sets its scope, and the most specific policy wins. RequestAuthentication rejects a bad token, but a request without a token still passes. In an AuthorizationPolicy, from is the caller, to is the operation, and when adds conditions. The policies run in a fixed order, CUSTOM, then DENY, then ALLOW. An ALLOW policy without rules denies everything, and other ALLOW policies open some paths. At the edge, SIMPLE and MUTUAL decrypt at the gateway, and PASSTHROUGH doesn't.
```

**» Task: Require mTLS, with one port in plain text**

Open [Globally enabling Istio mutual TLS](https://istio.io/latest/docs/tasks/security/authentication/authn-policy/#globally-enabling-istio-mutual-tls-in-strict-mode) and copy the policy into `mtls.yaml`. It's ready for the whole mesh, and changing the namespace limits it to that one.

For the exception, go to [Enable mutual TLS per workload](https://istio.io/latest/docs/tasks/security/authentication/authn-policy/#enable-mutual-tls-per-workload), further down the page, and copy the second policy, with `portLevelMtls`. Change the namespace, the `app` label, and the port, which is the container's and not the Service's.

```yaml
apiVersion: security.istio.io/v1
kind: PeerAuthentication
metadata:
  name: default
  namespace: istio-system              # whole mesh, another namespace limits it to that one
spec:
  mtls:
    mode: STRICT
---
apiVersion: security.istio.io/v1
kind: PeerAuthentication
metadata:
  name: web
  namespace: shop
spec:
  selector:
    matchLabels:
      app: web                         # portLevelMtls needs a selector
  mtls:
    mode: STRICT                       # every other port
  portLevelMtls:
    8080:                              # container port, not the Service port
      mode: DISABLE                    # or PERMISSIVE, to take both
```

```bash
# create both, then list every policy with its mode
k apply -f mtls.yaml
k get peerauthentication -A

# from a pod without a sidecar, the connection is reset (exit code 56)
k exec -n legacy deploy/curl -- curl -s web.shop:8000

# from a pod in the mesh, it answers
k exec -n shop curl -- curl -s -o /dev/null -w '%{http_code}\n' web.shop:8000
```

**» Task: Serve HTTPS at the gateway and redirect HTTP to it**

Create the Secret in the namespace of the gateway pods, `istio-system`, even when the Gateway is somewhere else. Open [Configure a TLS ingress gateway for a single host](https://istio.io/latest/docs/tasks/traffic-management/ingress/secure-ingress/#configure-a-tls-ingress-gateway-for-a-single-host), copy the Gateway into `https.yaml`, and change the host and `credentialName`, which is the name of the Secret.

For the redirect, copy the port 80 server from the first example of the [Gateway reference](https://istio.io/latest/docs/reference/config/networking/gateway/), which has `httpsRedirect`, and paste it under the same `servers`. The VirtualService only needs the name of this Gateway.

```yaml
apiVersion: networking.istio.io/v1
kind: Gateway
metadata:
  name: public
  namespace: shop
spec:
  selector:
    istio: ingressgateway
  servers:
    - port:
        number: 80
        name: http
        protocol: HTTP
      hosts:
        - "shop.example.com"
      tls:
        httpsRedirect: true            # answers 301 to https://
    - port:
        number: 443
        name: https
        protocol: HTTPS
      hosts:
        - "shop.example.com"
      tls:
        mode: SIMPLE                   # MUTUAL also asks for the client's certificate
        credentialName: shop-cert      # name of the Secret
```

```bash
# Secret with the certificate and the key, then the Gateway
k create secret tls shop-cert -n istio-system --cert=tls.crt --key=tls.key
k apply -f https.yaml

# node port of 443
export TLS_PORT=$(k get svc istio-ingressgateway -n istio-system -o jsonpath='{.spec.ports[?(@.port==443)].nodePort}')

# 301 with the https:// location, $IP and $PORT come from the ingress task
curl -sI -H "Host: shop.example.com" http://$IP:$PORT/

# --resolve instead of the Host header, since TLS needs the name in the SNI
curl -k --resolve shop.example.com:$TLS_PORT:$IP https://shop.example.com:$TLS_PORT/
```

**» Task: Deny everything, then allow some paths from some callers**

Open [Configure access control for workloads using HTTP traffic](https://istio.io/latest/docs/tasks/security/authorization/authz-http/#configure-access-control-for-workloads-using-http-traffic) and copy two policies into `authz.yaml`. The first is `allow-nothing`, from step 1, where you only change the name and the namespace.

The second is `details-viewer`, from step 3, which has both `from` and `to`. Change the selector to the workload that receives the calls, and `principals` to the ServiceAccount of the caller, without `spiffe://`. Replace `methods` with `paths` when the question gives paths.

```yaml
apiVersion: security.istio.io/v1
kind: AuthorizationPolicy
metadata:
  name: deny-all
  namespace: shop
spec: {}                               # no rules, so nothing is allowed
---
apiVersion: security.istio.io/v1
kind: AuthorizationPolicy
metadata:
  name: allow-get
  namespace: shop
spec:
  selector:
    matchLabels:
      app: web                         # without it, every workload in the namespace
  action: ALLOW
  rules:
    - from:                            # delete it to allow any caller
        - source:
            principals: ["cluster.local/ns/tools/sa/curl"]   # <trust-domain>/ns/<ns>/sa/<sa>
            # namespaces: ["tools"]    # or everything in a namespace
      to:                              # from and to in the same rule mean AND
        - operation:
            paths: ["/get", "/headers"]  # exact, "/api/*" is a prefix
            # methods: ["GET"]
```

```bash
# ServiceAccount of the caller, for principals
k get pod -n tools -l app=curl -o jsonpath='{.items[0].spec.serviceAccountName}'

# create both policies
k apply -f authz.yaml

# 200 on an allowed path, 403 with "RBAC: access denied" on the others
k exec -n tools deploy/curl -- curl -s -w '\n%{http_code}\n' web.shop:8000/get
k exec -n tools deploy/curl -- curl -s -w '\n%{http_code}\n' web.shop:8000/ip

# policies the pod's proxy received
istioctl x authz check deploy/web -n shop
```

**» Task: Require a valid JWT**

Copy the RequestAuthentication from [End-user authentication](https://istio.io/latest/docs/tasks/security/authentication/authn-policy/#end-user-authentication) and the AuthorizationPolicy from [Require a valid token](https://istio.io/latest/docs/tasks/security/authentication/authn-policy/#require-a-valid-token), further down the same page, into `jwt.yaml`. Both examples protect the ingress gateway, so change the namespace and the selector of the two to your workload. Then set `issuer` and `jwksUri` to the values in the question.

```yaml
apiVersion: security.istio.io/v1
kind: RequestAuthentication
metadata:
  name: web-jwt
  namespace: shop
spec:
  selector:
    matchLabels:
      app: web
  jwtRules:
    - issuer: "https://issuer.example.com"
      jwksUri: "https://issuer.example.com/.well-known/jwks.json"
---
apiVersion: security.istio.io/v1
kind: AuthorizationPolicy
metadata:
  name: web-require-jwt
  namespace: shop
spec:
  selector:
    matchLabels:
      app: web
  action: DENY
  rules:
    - from:
        - source:
            notRequestPrincipals: ["*"]   # requests without a valid token
```

```bash
# create both
k apply -f jwt.yaml

# 403 without a token, 401 with a bad one, 200 with a valid one
k exec -n shop curl -- curl -s -o /dev/null -w '%{http_code}\n' web:8000
k exec -n shop curl -- curl -s -o /dev/null -w '%{http_code}\n' -H "Authorization: Bearer bad" web:8000
k exec -n shop curl -- curl -s -o /dev/null -w '%{http_code}\n' -H "Authorization: Bearer $TOKEN" web:8000
```

:::{dropdown} Exam Cue
| Exam cue | What to remember |
| --- | --- |
| Workload identity | `spiffe://<trust-domain>/ns/<ns>/sa/<sa>` |
| Default mTLS mode | `PERMISSIVE` |
| mTLS for the whole mesh | PeerAuthentication in `istio-system`, no `selector` |
| Namespace strict, whatever the mesh says | PeerAuthentication in that namespace |
| Policy precedence | Workload, then namespace, then mesh |
| One port in plain text | `portLevelMtls`, needs a `selector`, uses the container port |
| Plain-text client against `STRICT` | Connection reset, curl exit code 56 |
| Self-signed certificate error | The application's own TLS, `DISABLE` doesn't change it |
| Gateway TLS modes | `SIMPLE`, `MUTUAL` for client certificates, `PASSTHROUGH` without decrypting |
| Gateway certificate | `credentialName`, a Secret in the namespace of the gateway pods |
| HTTP to HTTPS | `tls.httpsRedirect: true` on the port 80 server, answers 301 |
| Test HTTPS on the gateway | `curl -k --resolve host:port:ip`, the Host header isn't enough |
| Policy evaluation order | `CUSTOM`, `DENY`, `ALLOW` |
| Deny all in a namespace | AuthorizationPolicy with `spec: {}` |
| Deny-all written as `action: DENY` with `rules: [{}]` | Blocks everything, no `ALLOW` can open it |
| Allow all | `rules: [{}]` |
| `principals` format | `cluster.local/ns/<ns>/sa/<sa>`, without `spiffe://` |
| Allow a whole namespace | `from.source.namespaces` |
| Allow by the client's pod label | No such field, use its ServiceAccount |
| Allowed caller still gets 403 | It has no sidecar, so no identity |
| Several items in `from` or in `rules` | OR |
| `from` and `to` in one rule | AND |
| Validate JWTs | RequestAuthentication with `issuer` and `jwksUri` |
| "RequestAuthentication requires a token" | False. It accepts requests without one |
| Missing and invalid token | 403 from the AuthorizationPolicy, 401 from the RequestAuthentication |
| L7 policy in ambient | Needs a waypoint. ztunnel enforces L4 only |
| Certificate lifetime | 24h by default, rotated by the proxy |
:::


(ica-troubleshooting)=
## Troubleshooting (20%)

> *istioctl Shows What the Proxy Actually Received*

Troubleshooting Istio is comparing what you configured with what each proxy received. Before that, rule out plain Kubernetes, since a pod that isn't running or a Service with a wrong `selector` or `targetPort` breaks the request whatever the Istio rules say.

A resource goes through three places, and each has its own command. [`istioctl analyze`](https://istio.io/latest/docs/ops/diagnostic-tools/istioctl-analyze/) reads the resources and names references that don't exist, such as a Gateway, a host, or a subset, so it's the first command in every question. [`istioctl proxy-status`](https://istio.io/latest/docs/ops/diagnostic-tools/proxy-cmd/#get-an-overview-of-your-mesh) shows if `istiod` delivered the configuration to each proxy. `istioctl proxy-config` prints what one proxy has.

Inside the proxy, a request goes through [four parts](https://istio.io/latest/docs/ops/diagnostic-tools/proxy-cmd/#deep-dive-into-envoy-configuration). A **listener** receives it on a port, a **route** chooses the destination by host and path, a **cluster** is that destination, one for each Service port and subset, and an **endpoint** is the IP of a pod. A Gateway becomes listeners, a VirtualService becomes routes, and a DestinationRule changes clusters, so the part with the problem tells you which resource to open.

The [access log](https://istio.io/latest/docs/tasks/observability/logs/access-log/) of the proxy says what happened to one request. After the status code comes a [response flag](https://www.envoyproxy.io/docs/envoy/latest/configuration/observability/access_log/usage), such as `NR` for no route, and then a detail. `via_upstream` in that detail means that the code came from the application, not from Envoy. The log is on in the `demo` profile and off in `default`, where `meshConfig.accessLogFile` turns it on.

Istio takes the protocol of a port from [its name or from `appProtocol`](https://istio.io/latest/docs/ops/configuration/traffic-management/protocol-selection/) in the Service, such as `http-web` or `grpc-api`, and tries to detect it when neither says. A port treated as TCP skips every HTTP rule, so the VirtualService is there and does nothing.

When `istiod` is down, the proxies keep the last configuration they received. The current routes still work, but changes don't arrive, and a new pod in a namespace with injection isn't even created, because the webhook that would inject its sidecar doesn't answer.

**Draw It For Me**

```{animation} /_static/2026/2026-12-27/ica-revision-troubleshooting/
Animated revision of the Troubleshooting domain, with the way of a request or a resource from left to right, the command or the resource for each part under it, and a box with what to remember below. Rule out plain Kubernetes first, with the pod, the selector, and the targetPort. A resource goes through three places, and each one has its own command. Inside the proxy, a request goes through a listener, a route, a cluster, and an endpoint. The access log has the status code, a response flag, and a detail for each request. Istio takes the protocol of a port from its name or from appProtocol. When istiod is down, the current routes still work, but changes and new pods don't.
```

**» Task: Fix a host that doesn't answer through the gateway**

The question gives a Gateway and a VirtualService that already exist, with one or more wrong fields. Run `istioctl analyze` and fix what it names with `kubectl edit`. If the host still doesn't answer, print both resources and compare the fields in the table, in the order the request crosses them, until you find the pair that doesn't match.

| Field | Has to match |
| --- | --- |
| Gateway `spec.selector` | Labels of the ingress gateway pods, `istio: ingressgateway` |
| Gateway `servers[].hosts` and `port` | The host in the request, port 80 with `HTTP` |
| VirtualService `hosts` | The same host |
| VirtualService `gateways` | `<namespace>/<name>` of the Gateway |
| VirtualService `destination` | The Service name and the Service port |
| Service `selector` and `targetPort` | The pod labels and the container port |

```bash
# names the broken references
istioctl analyze -n shop

# both resources, then the labels, the Service, and its endpoints to compare
k get gateways.networking.istio.io,virtualservice -n shop -o yaml
k get pod -n istio-system --show-labels | grep ingress
k get svc,endpointslice -n shop

# fix the fields
k edit gateways.networking.istio.io shop -n shop
k edit virtualservice shop -n shop

# hosts and VirtualServices the gateway received
istioctl proxy-config route deploy/istio-ingressgateway -n istio-system

# a 404 here means no route matched, $IP and $PORT come from the ingress task
curl -i -H "Host: shop.example.com" http://$IP:$PORT/
```

**» Task: Find why the pods have no sidecar**

`READY` at `1/1` is the sign. Run [`istioctl x check-inject`](https://istio.io/latest/docs/ops/diagnostic-tools/check-inject/) on the Deployment and read the reason it gives. If the namespace label is missing or misspelled, or `istio.io/rev` names a revision that doesn't exist, fix the label. If the pod template has `sidecar.istio.io/inject: "false"`, delete that line with `kubectl edit`. Then restart the pods, which is also the whole fix when the label is right and the pods are older than it.

```bash
# INJECTED and REASON for each webhook
istioctl x check-inject -n shop deploy/web

# labels of the namespace, and of the pod template
k get namespace shop --show-labels
k get deploy web -n shop -o yaml | grep -A6 'template:'

# fix the label, then recreate the pods
k label namespace shop istio-injection=enabled --overwrite
k rollout restart deployment web -n shop

# a pod without a Deployment has to be replaced
k get pod curl -n shop -o yaml > curl.yaml
k replace --force -f curl.yaml
```

**» Task: Find why a request returns 503 or ignores a rule**

Work from the client, the side that applies routes, subsets, faults, and retries. Send the request again, read the last line of the client's proxy log, and look up its flag in the table at the end of this section.

Then print the routes, the clusters, and the endpoints of that proxy, in this order, and stop at the first one that's wrong. If the route isn't yours, fix `hosts` or `gateways` in the VirtualService, or the port name in the Service. If the subset has no cluster, fix the DestinationRule. If there are no healthy endpoints, fix the pods or the `selector` of the Service.

```bash
# access log of the client's proxy
k logs -n shop curl -c istio-proxy --tail=5

# rules and policies that apply to a pod
istioctl x describe pod <pod> -n shop

# routes, clusters, and endpoints
istioctl proxy-config route curl -n shop
istioctl proxy-config cluster curl -n shop --fqdn web.shop.svc.cluster.local
istioctl proxy-config endpoint curl -n shop | grep web

# port name and appProtocol
k get svc web -n shop -o yaml | grep -A6 'ports:'

# more detail in the proxy's log
istioctl proxy-config log curl -n shop --level debug
```

If all of them are right, look for an mTLS conflict, usually a DestinationRule with `tls.mode: DISABLE` against a `STRICT` workload. Change it to `ISTIO_MUTUAL`, or delete the `tls` block.

**» Task: Check the control plane**

Check that the `istiod` pod runs, and read its log if it restarts. Then compare the versions and look for proxies in `STALE`, which usually have a network problem with `istiod`. A proxy that's missing from the list isn't connected to any `istiod`. If the rest is fine and new pods come without a sidecar, check that the webhooks exist.

```bash
# istiod running, and its errors
k get pod -n istio-system
k logs -n istio-system deploy/istiod --tail=100 | grep -iE 'error|warn'

# versions of istioctl, the control plane, and the data plane
istioctl version

# state of each proxy
istioctl proxy-status

# difference between what istiod has and what one proxy has
istioctl proxy-status deploy/web -n shop

# webhooks that inject sidecars and validate the YAML
k get mutatingwebhookconfiguration,validatingwebhookconfiguration | grep istio

# L4 traffic in ambient mode
k logs -n istio-system ds/ztunnel
```

:::{dropdown} Exam Cue
| Exam cue | What to remember |
| --- | --- |
| First command | `istioctl analyze -n <namespace>`, or `-A` |
| 404 from the gateway | No route for the host or path, flag `NR` |
| `via_upstream` after the flag | The code came from the application |
| 503 with `UH` | No healthy endpoint |
| 503 with `UF` | Connection failed, often an mTLS conflict |
| 503 with `UO` | Circuit breaker limit |
| `NC` | Cluster not found, such as an undeclared subset |
| 504 with `UT` | Timeout |
| `DI` and `FI` | Delay and abort from fault injection |
| 403 with `RBAC: access denied` | AuthorizationPolicy |
| Pod has one container | Not injected, use `istioctl x check-inject` |
| VirtualService ignored | Wrong host, wrong `gateways`, or a port treated as TCP |
| Port protocol | `http-<name>` or `appProtocol`, which wins |
| 503 after a DestinationRule | `tls.mode` conflicts with `STRICT`, use `ISTIO_MUTUAL` |
| Connection reset after `STRICT` | The client has no sidecar and sends plain text |
| Rules applied to a pod | `istioctl x describe pod` |
| What a proxy received | `istioctl proxy-config listener`, `route`, `cluster`, `endpoint`, `secret` |
| Proxy out of sync | `istioctl proxy-status` shows `STALE` |
| `NOT SENT` in `proxy-status` | Normal, `istiod` had nothing to send |
| Proxy logs | `kubectl logs <pod> -c istio-proxy` |
| Proxy log level | `istioctl proxy-config log <pod> --level debug` |
| `kubectl get gateway` shows the wrong kind | `gateways.networking.istio.io`, the Gateway API has a Gateway too |
:::


(ica-workflow)=
## Extra: Istio Exam Workflow Cheatsheet

The commands that save time in every question, whatever the domain:

```bash
# Istio resources by short name
k get vs,dr,se,we,pa,ra,ap -A

# field names without opening the docs
k explain virtualservice.spec.http.fault --recursive

# check a file before applying it, alone and against the cluster
istioctl validate -f vs.yaml
istioctl analyze -n shop vs.yaml

# test client in a namespace with injection, gets the label run=curl
k run curl -n shop --image=curlimages/curl --command -- sleep 1d

# status code of a request from inside the mesh
k exec -n shop curl -- curl -s -o /dev/null -w '%{http_code}\n' web:8000

# save the original before fixing it
k get vs web -n shop -o yaml > web-vs.yaml
```

The page to open for each resource, and the example to copy:

| Task | Page and example |
| --- | --- |
| IstioOperator | [Customizing the installation configuration](https://istio.io/latest/docs/setup/additional-setup/customize-installation/) |
| Injection labels | [Controlling the injection policy](https://istio.io/latest/docs/setup/additional-setup/sidecar-injection/#controlling-the-injection-policy) |
| Revisions and tags | [Canary Upgrades](https://istio.io/latest/docs/setup/upgrade/canary/) |
| Gateway and VirtualService | [Ingress Gateways](https://istio.io/latest/docs/tasks/traffic-management/ingress/ingress-control/#configuring-ingress-using-a-gateway) |
| Subsets | [Destination rule example](https://istio.io/latest/docs/concepts/traffic-management/#destination-rule-example) |
| Weights | [Traffic Shifting](https://istio.io/latest/docs/tasks/traffic-management/traffic-shifting/) |
| Headers | [Request Routing](https://istio.io/latest/docs/tasks/traffic-management/request-routing/) |
| Mirror | [Mirroring](https://istio.io/latest/docs/tasks/traffic-management/mirroring/) |
| Delay and abort | [Fault Injection](https://istio.io/latest/docs/tasks/traffic-management/fault-injection/) |
| Timeout<br>Retries | [Request Timeouts](https://istio.io/latest/docs/tasks/traffic-management/request-timeouts/)<br>[Retries](https://istio.io/latest/docs/concepts/traffic-management/#retries) |
| Circuit breaker | [Circuit Breaking](https://istio.io/latest/docs/tasks/traffic-management/circuit-breaking/) |
| External host and egress gateway | [Egress Gateways](https://istio.io/latest/docs/tasks/traffic-management/egress/egress-gateway/) |
| STATIC host, WorkloadEntry | [ServiceEntry reference](https://istio.io/latest/docs/reference/config/networking/service-entry/) |
| Sidecar | [Sidecar reference](https://istio.io/latest/docs/reference/config/networking/sidecar/) |
| mTLS and JWT | [Authentication Policy](https://istio.io/latest/docs/tasks/security/authentication/authn-policy/) |
| Allow and deny | [HTTP Traffic](https://istio.io/latest/docs/tasks/security/authorization/authz-http/) |
| HTTPS at the gateway | [Secure Gateways](https://istio.io/latest/docs/tasks/traffic-management/ingress/secure-ingress/) |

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
- [Istio Service Mesh (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Istio-Certified-Associate-ICA-Certification/Introduction/Istio-Service-Mesh/page)
- [Ambient Mesh (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Istio-Certified-Associate-ICA-Certification/Introduction/Ambient-Mesh/page)
- [Customize Istio Installation (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Istio-Certified-Associate-ICA-Certification/Installation-Configuration/Customize-Istio-Installation/page)
- [Demo Canary Release Istio Upgrade (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Istio-Certified-Associate-ICA-Certification/Installation-Configuration/Demo-Canary-Release-Istio-Upgrade/page)
- [Gateways (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Istio-Certified-Associate-ICA-Certification/Traffic-Management/Gateways/page)
- [Virtual Services (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Istio-Certified-Associate-ICA-Certification/Traffic-Management/Virtual-Services/page)
- [Destination Rules (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Istio-Certified-Associate-ICA-Certification/Traffic-Management/Destination-Rules/page)
- [Service Entries (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Istio-Certified-Associate-ICA-Certification/Traffic-Management/Service-Entries/page)
- [Workload Entry (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Istio-Certified-Associate-ICA-Certification/Traffic-Management/Workload-Entry/page)
- [Sidecar (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Istio-Certified-Associate-ICA-Certification/Traffic-Management/Sidecar/page)
- [Circuit Breakers (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Istio-Certified-Associate-ICA-Certification/Traffic-Management/Circuit-Breakers/page)
- [Fault Injection (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Istio-Certified-Associate-ICA-Certification/Traffic-Management/Fault-Injection/page)
- [Mirroring (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Istio-Certified-Associate-ICA-Certification/Traffic-Management/Mirroring/page)
- [Authentication (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Istio-Certified-Associate-ICA-Certification/Securing-Workloads/Authentication/page)
- [Authorization (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Istio-Certified-Associate-ICA-Certification/Securing-Workloads/Authorizaton/page)
- [Tips and Tricks (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Istio-Certified-Associate-ICA-Certification/Troubleshooting/Tips-Tricks/page)
- [Common Problems (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Istio-Certified-Associate-ICA-Certification/Troubleshooting/Demo-Common-Problems/page)
- [Traffic Management Concepts (Istio)](https://istio.io/latest/docs/concepts/traffic-management/)
- [Security Concepts (Istio)](https://istio.io/latest/docs/concepts/security/)
- [Architecture (Istio)](https://istio.io/latest/docs/ops/deployment/architecture/)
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

```{raw} html
<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@graph": [
    {
      "@type": "BlogPosting",
      "headline": "ICA Exam Revision: Istio Certified Associate",
      "description": "My revision notes for the Istio Certified Associate (ICA) exam, with how each part of Istio works and the tasks the exam asks, solved step by step from the documentation examples.",
      "datePublished": "2026-12-27",
      "inLanguage": "en",
      "url": "https://carlosneto.dev/blog/2026/2026-12-27-ica-revision/",
      "mainEntityOfPage": "https://carlosneto.dev/blog/2026/2026-12-27-ica-revision/",
      "image": "https://carlosneto.dev/_static/2026/2026-12-27/ica-revision-installation/step-1.webp",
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
        {"@type": "ListItem", "position": 3, "name": "ICA Exam Revision: Istio Certified Associate"}
      ]
    }
  ]
}
</script>
```
