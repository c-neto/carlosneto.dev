---
tags: kubernetes, cncf, certification, exam-revision
date: "2026-12-20"
category: Kubernetes
author: Carlos Neto
title: "KCNA Revision: The Kubernetes and Cloud Native Associate Exam, Domain by Domain"
description: "My revision notes for the Kubernetes and Cloud Native Associate (KCNA) exam, one section per domain, from cluster architecture to GitOps, with exam cues for each domain."
myst:
  html_meta:
    description: "My revision notes for the Kubernetes and Cloud Native Associate (KCNA) exam, one section per domain, from cluster architecture to GitOps, with exam cues for each domain."
og:title: "KCNA Revision: The Kubernetes and Cloud Native Associate Exam, Domain by Domain"
og:description: "My revision notes for the Kubernetes and Cloud Native Associate (KCNA) exam, one section per domain, from cluster architecture to GitOps, with exam cues for each domain."
---

*__Publication Date:__ 2026/12/20*

---

# KCNA Revision: The Kubernetes and Cloud Native Associate Exam, Domain by Domain

This blog post covers my revision for the Kubernetes and Cloud Native Associate (KCNA) exam, with a short summary of every exam domain plus its key takeaways, examples, an animated diagram, a cheat sheet of exam cues, and the questions and answers that came up while I studied.

```{toc}
```

(kcna-fundamentals)=
## Kubernetes Fundamentals (44%)

> *The Control Plane Decides and the Nodes Run Containers*

Kubernetes is a container orchestrator. It runs containers across a group of machines, keeps them in the state you declared, and replaces what fails, so you describe what you want and the cluster keeps it that way. The KCNA is the conceptual entry point to it, and where it fits in the certification path is in [Kubestronaut: My Honest Journey (Including Procrastination and Retake)](/blog/2026/2026-11-15-kubestronaut-journey.md).

A container is a process isolated by Linux namespaces and limited by cgroups, sharing the host kernel. A virtual machine brings its own kernel, so containers start faster and weigh less. The [OCI](https://opencontainers.org/) standardizes the image and runtime formats, so an image built with Docker runs on any compliant runtime.

The **control plane** makes the decisions. The [kube-apiserver](https://kubernetes.io/docs/concepts/architecture/#kube-apiserver) is the only entry point and the only component that talks to **etcd**, the key-value store of the whole cluster state. The **kube-scheduler** picks a node for each new pod, and the **kube-controller-manager** runs the loops that bring the current state to the desired one.

Each **node** runs the workloads. The **kubelet** receives the pods assigned to its node and starts them through the container runtime, over the [CRI](https://kubernetes.io/docs/concepts/architecture/cri/). The **kube-proxy** programs the rules that make a Service reach its pods. Kubernetes 1.24 removed dockershim, so the runtime is containerd or CRI-O, and Docker-built images keep working.

A [Pod](https://kubernetes.io/docs/concepts/workloads/pods/) is the smallest unit Kubernetes schedules, one or more containers that share the network and volumes. A [ReplicaSet](https://kubernetes.io/docs/concepts/workloads/controllers/replicaset/) keeps a number of identical pods running, and a [Deployment](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/) manages ReplicaSets to roll out new versions and roll them back.

Let's see a Deployment in practice.

```yaml
apiVersion: apps/v1                        # group/version, kubectl explain shows it
kind: Deployment
metadata:
  name: web
  namespace: shop                          # default, kube-system, kube-public, kube-node-lease come built in
  labels:
    app: web
spec:
  replicas: 3                              # the ReplicaSet keeps three pods
  selector:
    matchLabels:
      app: web                             # must match the template labels
  strategy:
    type: RollingUpdate                    # the default, Recreate stops everything first
  template:
    metadata:
      labels:
        app: web
    spec:
      containers:
        - name: nginx
          image: nginx:1.27
          resources:
            requests:
              cpu: 100m                    # what the scheduler reserves
            limits:
              memory: 128Mi                # over it, the container is OOM killed
```

The scheduler filters the nodes that fit the pod's requests and constraints, then scores them. A [taint](https://kubernetes.io/docs/concepts/scheduling-eviction/taint-and-toleration/) on a node repels pods, and only pods with a matching toleration can land there. [Node affinity](https://kubernetes.io/docs/concepts/scheduling-eviction/assign-pod-node/) and `nodeSelector` attract a pod to nodes with certain labels, so taints keep pods out and affinity pulls them in.

A [DaemonSet](https://kubernetes.io/docs/concepts/workloads/controllers/daemonset/) runs one pod per node, for agents such as log collectors. A [static pod](https://kubernetes.io/docs/tasks/configure-pod-container/static-pod/) is created by the kubelet from a file in `/etc/kubernetes/manifests`, with no scheduler involved, which is how kubeadm runs the control plane.

**Draw It For Me**

<TODO>

**Key Takeaways**

- The kube-apiserver is the only component that talks to etcd.
- The scheduler picks the node, and the kubelet starts the pod on it through the CRI.
- A Deployment manages ReplicaSets, and a ReplicaSet keeps the pod count.
- Taints repel pods, and node affinity attracts them.
- Requests drive scheduling, and limits cap what a container can use.

**Exam Cue**

| Exam cue | What to remember |
| --- | --- |
| Who decides where a pod runs | The kube-scheduler |
| Who stores the cluster state | etcd, reached only through the kube-apiserver |
| Who starts the containers on a node | The kubelet, through the CRI |
| Container versus VM | A container shares the host kernel. A VM has its own |
| "Kubernetes no longer runs Docker images" | False. Dockershim was removed in 1.24, but images are OCI and still run |
| Smallest deployable unit | The Pod |
| Deployment versus ReplicaSet | The Deployment handles rollouts and rollbacks. The ReplicaSet keeps the count |
| Default Deployment strategy | `RollingUpdate`, with 25% max surge and 25% max unavailable |
| Built-in namespaces | `default`, `kube-system`, `kube-public`, `kube-node-lease` |
| Taint effects | `NoSchedule`, `PreferNoSchedule`, `NoExecute` |
| One pod per node | DaemonSet |
| Static pods | Created by the kubelet from `/etc/kubernetes/manifests` |
| Requests versus limits | Requests are reserved for scheduling. Limits are the ceiling |
| Imperative versus declarative | `kubectl run` and `create` versus `kubectl apply -f` |

**My Doubts**

<TODO>

(kcna-orchestration)=
## Container Orchestration (28%)

> *Services, RBAC, and Volumes Turn Pods into Applications*

Container orchestration is everything the cluster adds around the pods so they work as an application. That means networking so they find each other, security so only the right identities act, storage that survives a pod, and a service mesh when traffic needs more than routing.

Every pod gets its own IP, and every pod reaches every other pod without NAT. The [CNI](https://kubernetes.io/docs/concepts/extend-kubernetes/compute-storage-net/network-plugins/) plugin, such as Calico, Cilium, or Flannel, implements that model. Pod IPs change when pods restart, so a [Service](https://kubernetes.io/docs/concepts/services-networking/service/) gives a group of pods one stable IP and DNS name.

The Service types build on each other. **ClusterIP**, the default, is reachable only inside the cluster. **NodePort** opens a port from 30000 to 32767 on every node. **LoadBalancer** asks the cloud provider for an external load balancer. [CoreDNS](https://kubernetes.io/docs/concepts/services-networking/dns-pod-service/) resolves `web.shop.svc.cluster.local` to the ClusterIP, and an [Ingress](https://kubernetes.io/docs/concepts/services-networking/ingress/) routes HTTP by host and path to Services through an ingress controller.

Every request to the kube-apiserver goes through authentication, authorization, and admission control. People authenticate with certificates or an identity provider, and pods with a [ServiceAccount](https://kubernetes.io/docs/concepts/security/service-accounts/). [RBAC](https://kubernetes.io/docs/reference/access-authn-authz/rbac/) authorizes, with a Role scoped to a namespace, a ClusterRole for the whole cluster, and bindings that attach them to subjects.

A [NetworkPolicy](https://kubernetes.io/docs/concepts/services-networking/network-policies/) restricts traffic between pods by label, namespace, or IP. Without any policy, all traffic is allowed, and the CNI must support policies for them to work. A [security context](https://kubernetes.io/docs/tasks/configure-pod-container/security-context/) sets the user, capabilities, and privileges of a container.

Let's see RBAC for a ServiceAccount in practice.

```yaml
apiVersion: rbac.authorization.k8s.io/v1
kind: Role                                   # namespaced, ClusterRole is cluster-wide
metadata:
  name: pod-reader
  namespace: shop
rules:
  - apiGroups: [""]                          # "" is the core group
    resources: ["pods"]
    verbs: ["get", "list", "watch"]          # nothing is allowed unless a rule says so
---
apiVersion: rbac.authorization.k8s.io/v1
kind: RoleBinding                            # ClusterRoleBinding for cluster-wide grants
metadata:
  name: read-pods
  namespace: shop
subjects:
  - kind: ServiceAccount                     # also User and Group
    name: web
    namespace: shop
roleRef:
  kind: Role
  name: pod-reader
  apiGroup: rbac.authorization.k8s.io
```

A volume in a pod lives as long as the pod. A [PersistentVolume](https://kubernetes.io/docs/concepts/storage/persistent-volumes/) (PV) is storage in the cluster, a PersistentVolumeClaim (PVC) is a pod's request for it, and a [StorageClass](https://kubernetes.io/docs/concepts/storage/storage-classes/) creates PVs on demand. The [CSI](https://kubernetes-csi.github.io/docs/) lets storage vendors ship drivers outside the Kubernetes code.

A [service mesh](https://istio.io/latest/about/service-mesh/) adds mTLS, retries, traffic splitting, and telemetry between services without changing the code. Istio does it with an Envoy sidecar proxy in each pod, or without sidecars in ambient mode, and its control plane is `istiod`.

**Draw It For Me**

<TODO>

**Key Takeaways**

- Every pod has its own IP, and a Service gives a group of pods a stable IP and name.
- ClusterIP is the default Service type, and NodePort and LoadBalancer build on it.
- Requests pass authentication, then RBAC authorization, then admission control.
- Without a NetworkPolicy, all pod traffic is allowed.
- A PVC requests storage, a PV provides it, and a StorageClass creates PVs on demand.

**Exam Cue**

| Exam cue | What to remember |
| --- | --- |
| Default Service type | ClusterIP |
| NodePort range | 30000 to 32767 |
| Service DNS name | `<service>.<namespace>.svc.cluster.local` |
| Who resolves cluster names | CoreDNS |
| Ingress | HTTP routing by host and path, needs an ingress controller |
| Who gives pods their network | The CNI plugin |
| Role versus ClusterRole | Namespace scope versus cluster scope |
| Identity of a pod | Its ServiceAccount |
| Request path in the API | Authentication, authorization, admission control |
| "Pods are isolated by default" | False. Without a NetworkPolicy, everything is allowed |
| PV versus PVC | The storage versus the request for it |
| Dynamic provisioning | A StorageClass |
| Access modes | `ReadWriteOnce`, `ReadOnlyMany`, `ReadWriteMany`, `ReadWriteOncePod` |
| Reclaim policy | `Retain` keeps the data. `Delete` is the default for dynamic PVs |
| Sidecar proxy in Istio | Envoy |
| Istio control plane | `istiod` |

**My Doubts**

<TODO>

(kcna-architecture)=
## Cloud Native Architecture (12%)

> *Autoscaling and Open Standards Keep Workloads Portable*

Cloud native architecture is the way of building applications as small, loosely coupled services that scale, recover, and deploy on their own. Kubernetes supports it with autoscaling, open standards that keep each layer replaceable, and a community that governs the projects in the open.

Kubernetes scales at three levels. The [HorizontalPodAutoscaler](https://kubernetes.io/docs/concepts/workloads/autoscaling/horizontal-pod-autoscale/) (HPA) adds or removes pods based on metrics such as CPU, read from the metrics-server. The [VerticalPodAutoscaler](https://github.com/kubernetes/autoscaler/tree/master/vertical-pod-autoscaler) (VPA) changes the requests of the pods. The [Cluster Autoscaler](https://github.com/kubernetes/autoscaler/tree/master/cluster-autoscaler) adds nodes when pods are pending for lack of room and removes idle ones.

```yaml
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: web
  namespace: shop
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: web
  minReplicas: 2
  maxReplicas: 10
  metrics:
    - type: Resource
      resource:
        name: cpu
        target:
          type: Utilization
          averageUtilization: 70               # percentage of the CPU request, so requests are required
```

**Serverless** runs code on demand and scales it to zero, so you pay only while it runs. On Kubernetes, [Knative](https://knative.dev/) provides it, and the [CloudEvents](https://cloudevents.io/) specification standardizes the events that trigger functions.

Open standards keep each layer replaceable. The OCI defines images and runtimes, the CRI connects the kubelet to the runtime, the CNI connects networking, and the CSI connects storage. Any compliant implementation plugs in without changing Kubernetes.

The [CNCF](https://www.cncf.io/) hosts the projects, and they mature from **Sandbox** to **Incubating** to **Graduated**. Kubernetes itself is organized in [Special Interest Groups](https://github.com/kubernetes/community/blob/master/sig-list.md) (SIGs), and a change goes through a [Kubernetes Enhancement Proposal](https://github.com/kubernetes/enhancements) (KEP). Features move from alpha to beta to stable (GA).

**Draw It For Me**

<TODO>

**Key Takeaways**

- The HPA scales pods, the VPA resizes pods, and the Cluster Autoscaler scales nodes.
- The HPA needs the metrics-server and CPU requests on the pods.
- Serverless scales to zero, and Knative brings it to Kubernetes.
- OCI, CRI, CNI, and CSI keep runtimes, networking, and storage replaceable.
- CNCF projects go from Sandbox to Incubating to Graduated.

**Exam Cue**

| Exam cue | What to remember |
| --- | --- |
| Scale the number of pods | HPA |
| Change pod requests | VPA |
| Add nodes for pending pods | Cluster Autoscaler |
| HPA metric source | metrics-server |
| Scale to zero | Serverless, such as Knative |
| Event format standard | CloudEvents |
| CRI, CNI, CSI | Runtime, networking, storage interfaces |
| OCI | Image and runtime specification |
| CNCF maturity levels | Sandbox, Incubating, Graduated |
| How Kubernetes changes are proposed | KEP |
| Who owns an area of Kubernetes | A SIG |
| Feature stages | Alpha, beta, stable (GA) |

**My Doubts**

<TODO>

(kcna-delivery)=
## Cloud Native Application Delivery (16%)

> *GitOps Makes Git the Source of Truth and the Cluster Pulls From It*

Application delivery is the path from a code change to a running application, automated by CI/CD. CI builds and tests every change into an image, and CD deploys it. In cloud native delivery the deployment is declarative, so the target state lives in files rather than in scripts.

[GitOps](https://opengitops.dev/) keeps that declared state in Git and lets an agent in the cluster apply it. Its four principles are that the state is **declarative**, **versioned and immutable**, **pulled automatically**, and **continuously reconciled**. A change happens through a commit, and the history of the repository is the audit log.

Deployment is **push** or **pull**. In push, the CI pipeline runs `kubectl` or `helm` against the cluster, so it needs credentials to it. In pull, an agent inside the cluster, such as [Argo CD](https://argo-cd.readthedocs.io/) or [Flux](https://fluxcd.io/), watches the repository and applies changes, so no credential leaves the cluster and manual drift is reverted.

Let's see an Argo CD Application in practice.

```yaml
apiVersion: argoproj.io/v1alpha1
kind: Application
metadata:
  name: web
  namespace: argocd
spec:
  source:
    repoURL: https://github.com/example/web-config
    path: overlays/prod                       # plain YAML, Helm, or Kustomize
    targetRevision: main
  destination:
    server: https://kubernetes.default.svc    # the cluster Argo CD runs in
    namespace: shop
  syncPolicy:
    automated:
      prune: true                             # deletes what was removed from Git
      selfHeal: true                          # reverts manual changes in the cluster
```

[Helm](https://helm.sh/) packages Kubernetes manifests as charts with templated values, and [Kustomize](https://kustomize.io/) patches plain YAML with overlays, built into `kubectl apply -k`. Both feed CD and GitOps tools.

**Draw It For Me**

<TODO>

**Key Takeaways**

- CI builds and tests, and CD deploys.
- GitOps is declarative, versioned and immutable, pulled automatically, and continuously reconciled.
- Pull-based delivery keeps cluster credentials inside the cluster and reverts drift.
- Argo CD and Flux are the GitOps agents, and Helm and Kustomize package the manifests.

**Exam Cue**

| Exam cue | What to remember |
| --- | --- |
| Four GitOps principles | Declarative, versioned and immutable, pulled automatically, continuously reconciled |
| Source of truth in GitOps | The Git repository |
| Push versus pull | The pipeline applies versus an agent in the cluster pulls |
| GitOps tools | Argo CD and Flux |
| Drift | Manual change in the cluster, reverted by reconciliation |
| Helm | Charts with templated values |
| Kustomize | Overlays on plain YAML, `kubectl apply -k` |
| Rollback in GitOps | Revert the commit |

**My Doubts**

<TODO>

(kcna-observability)=
## Extra: Cloud Native Observability Cheatsheet

The KodeKloud course still covers observability, from the older curriculum:

| Term | What to remember |
| --- | --- |
| Three signals | Logs, metrics, and traces |
| Prometheus | Pulls metrics over HTTP from `/metrics`, stores them as time series, queries with PromQL |
| Metric types | Counter, gauge, histogram, summary |
| Node Exporter | Exposes host metrics, CPU, memory, disk |
| Alertmanager | Groups, routes, and silences Prometheus alerts |
| OpenTelemetry | Vendor-neutral API, SDK, and Collector for the three signals |
| Jaeger | Distributed tracing backend |
| SLI, SLO, SLA | The measurement, the internal target, the contract with a penalty |
| Cost management | Right-size requests, autoscale, use spot or reserved instances |

(kcna-kubectl)=
## Extra: kubectl Cheatsheet

The commands the course labs use:

```bash
kubectl run nginx --image=nginx                         # creates a pod
kubectl create deployment web --image=nginx --replicas=3  # creates a Deployment
kubectl expose deployment web --port=80                 # creates a ClusterIP Service
kubectl get pods -o wide                                # shows pod IPs and nodes
kubectl describe pod nginx                              # events and status
kubectl explain deployment.spec.strategy                # documents any field
kubectl apply -f web.yaml                               # declarative create or update
kubectl rollout undo deployment/web                     # rolls back to the previous ReplicaSet
kubectl taint nodes node1 env=prod:NoSchedule           # adds a taint
kubectl auth can-i list pods --as=system:serviceaccount:shop:web  # checks RBAC
```

## References

- [Kubernetes and Cloud Native Associate (KCNA) (Linux Foundation)](https://training.linuxfoundation.org/certification/kubernetes-cloud-native-associate/)
- [Kubernetes and Cloud Native Associate (KCNA) (KodeKloud)](https://notes.kodekloud.com/docs/Kubernetes-and-Cloud-Native-Associate-KCNA/index)
- [KodeKloud Notes MCP Server (KodeKloud)](https://notes.kodekloud.com/mcp)
- [Kubernetes Architecture (KodeKloud)](https://notes.kodekloud.com/docs/Kubernetes-and-Cloud-Native-Associate-KCNA/Kubernetes-Fundamentals/Kubernetes-Architecture/page)
- [Taints and Tolerations vs Node Affinity (KodeKloud)](https://notes.kodekloud.com/docs/Kubernetes-and-Cloud-Native-Associate-KCNA/Scheduling/Taints-and-Tolerations-vs-Node-Affinity/page)
- [Pod Networking (KodeKloud)](https://notes.kodekloud.com/docs/Kubernetes-and-Cloud-Native-Associate-KCNA/Container-Orchestration-Networking/Pod-Networking/page)
- [Role Based Access Controls (KodeKloud)](https://notes.kodekloud.com/docs/Kubernetes-and-Cloud-Native-Associate-KCNA/Container-Orchestration-Security/Role-Based-Access-Controls/page)
- [Persistent Volume Claims (KodeKloud)](https://notes.kodekloud.com/docs/Kubernetes-and-Cloud-Native-Associate-KCNA/Container-Orchestration-Storage/Persistent-Volume-Claims/page)
- [Service Mesh (KodeKloud)](https://notes.kodekloud.com/docs/Kubernetes-and-Cloud-Native-Associate-KCNA/Container-Orchestration-Service-Mesh/Service-Mesh/page)
- [Horizontal Pod Autoscaler (KodeKloud)](https://notes.kodekloud.com/docs/Kubernetes-and-Cloud-Native-Associate-KCNA/Cloud-Native-Architecture/Horizontal-Pod-Autoscaler/page)
- [Open Standards (KodeKloud)](https://notes.kodekloud.com/docs/Kubernetes-and-Cloud-Native-Associate-KCNA/Cloud-Native-Architecture/Open-Standards/page)
- [GitOps Principles (KodeKloud)](https://notes.kodekloud.com/docs/Kubernetes-and-Cloud-Native-Associate-KCNA/Cloud-Native-Application-Delivery/GitOps-Principles/page)
- [Push vs Pull based Deployments (KodeKloud)](https://notes.kodekloud.com/docs/Kubernetes-and-Cloud-Native-Associate-KCNA/Cloud-Native-Application-Delivery/Push-vs-Pull-based-Deployments/page)
- [Cluster Architecture (Kubernetes)](https://kubernetes.io/docs/concepts/architecture/)
- [Services (Kubernetes)](https://kubernetes.io/docs/concepts/services-networking/service/)
- [Using RBAC Authorization (Kubernetes)](https://kubernetes.io/docs/reference/access-authn-authz/rbac/)
- [Persistent Volumes (Kubernetes)](https://kubernetes.io/docs/concepts/storage/persistent-volumes/)
- [Horizontal Pod Autoscaling (Kubernetes)](https://kubernetes.io/docs/concepts/workloads/autoscaling/horizontal-pod-autoscale/)
- [OpenGitOps Principles (OpenGitOps)](https://opengitops.dev/)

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
      "headline": "KCNA Revision: The Kubernetes and Cloud Native Associate Exam, Domain by Domain",
      "description": "My revision notes for the Kubernetes and Cloud Native Associate (KCNA) exam, one section per domain, from cluster architecture to GitOps, with exam cues for each domain.",
      "datePublished": "2026-12-20",
      "inLanguage": "en",
      "url": "https://carlosneto.dev/blog/2026/2026-12-20-kcna-revision/",
      "mainEntityOfPage": "https://carlosneto.dev/blog/2026/2026-12-20-kcna-revision/",
      "keywords": ["Kubernetes", "KCNA", "Kubernetes and Cloud Native Associate", "Cloud Native", "Certification"],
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
        {"@type": "ListItem", "position": 3, "name": "KCNA Revision: The Kubernetes and Cloud Native Associate Exam, Domain by Domain"}
      ]
    }
  ]
}
</script>
```
