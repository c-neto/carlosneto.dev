---
tags: kubernetes, cncf, kubestronaut, certification, exam-revision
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

This blog post covers my revision for the Kubernetes and Cloud Native Associate (KCNA) exam for anyone who is starting to study Kubernetes, with study source suggestions, a short summary of every exam domain plus its key takeaways, examples, an animated diagram, a cheat sheet of exam cues, and the questions and answers that came up while I studied.

```{toc}
```

(kcna-study-source)=
## Study Source Suggestions

[Kubernetes: Up and Running](https://www.amazon.com/dp/1492046531) book was my primary study source for the KCNA. I bought it and really enjoyed it. It's excellent study material for the exam and a great reference for anyone who wants to learn Kubernetes in a practical way. For me, it has the best definition of Kubernetes, which I summarized in the [Kubernetes Fundamentals (44%)](#kcna-fundamentals) section.

If you like video courses, there are a few options I suggest. The [KodeKloud KCNA course](https://kodekloud.com/courses/kubernetes-and-cloud-native-associate-kcna) is organized by exam domain, with labs, a mock exam, and a free text version on [KodeKloud Notes](https://notes.kodekloud.com/docs/Kubernetes-and-Cloud-Native-Associate-KCNA/index). For Brazilians, [Mateus Müller](https://www.linkedin.com/in/mateus-gabriel-m%C3%BCller-790709bb/) course [Kubernetes: Do Básico ao Avançado](https://www.udemy.com/course/kubernetes-do-basico-ao-avancado/) on Udemy goes from the basics to advanced topics in Portuguese.

(kcna-fundamentals)=
## Kubernetes Fundamentals (44%)

> *Velocity + Scaling + Abstraction + Efficiency = Kubernetes*

Kubernetes is an open source platform that orchestrates containerized applications, keeping distributed systems reliable, fault-tolerant, and scalable as usage grows. It was born at Google, out of the experience of running production workloads on [Borg](https://research.google/pubs/large-scale-cluster-management-at-google-with-borg/), Google's internal cluster manager, as described in [Borg, Omega, and Kubernetes](https://queue.acm.org/detail.cfm?id=2898444), and became open source in 2014.

Kubernetes builds on a few fundamentals. With *immutable infrastructure*, you don't patch a running application. You build a new image and replace the container, and the old image stays around for a rollback. With [*declarative configuration*](https://kubernetes.io/docs/tasks/manage-kubernetes-objects/declarative-config/), you describe the desired state, such as `replicas: 3`, usually in YAML files kept in source control, and Kubernetes makes the actual state match it. *Self-healing* comes from [controllers](https://kubernetes.io/docs/concepts/architecture/controller/) that keep reconciling the actual state with the desired one. [Health checks](https://kubernetes.io/docs/concepts/configuration/liveness-readiness-startup-probes/), when configured, tell Kubernetes whether the application started correctly, whether it is ready to receive traffic, and whether it needs a restart, which keeps the service reliable while a new version rolls out.

Built on those fundamentals, Chapter 1 of *Kubernetes: Up and Running* lists four benefits of adopting Kubernetes, which are **velocity**, **scaling**, **abstracting the infrastructure**, and **efficiency**.

- **Velocity:** Teams ship changes faster while the service stays available. A new version is a new image, and a [rolling update](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/#rolling-update-deployment) replaces the pods gradually, sending traffic only to the ones that pass their readiness check.

- **Abstracting the infrastructure:** Kubernetes configuration describes how the application runs, such as its image, replicas, and ports, more than the machines underneath it. The same manifests run on clusters in AWS, Azure, or on-premises with a few environment-specific changes.

- **Scaling:** Kubernetes lets the application scale on demand. A [HorizontalPodAutoscaler](https://kubernetes.io/docs/concepts/workloads/autoscaling/horizontal-pod-autoscale/) changes the replica count from metrics such as CPU, and the [scheduler](https://kubernetes.io/docs/concepts/scheduling-eviction/kube-scheduler/), the *orchestrator* part of Kubernetes, decides which machines run the new replicas.

- **Efficiency:** Kubernetes runs the same workloads on fewer machines. It packs containers from many teams onto the same servers, and developers share one test cluster split by [namespaces](https://kubernetes.io/docs/concepts/overview/working-with-objects/namespaces/) instead of three machines each.

Kubernetes is complex. It has a huge operational cost and needs specialists, so it has to pay for itself. It makes sense when the application has fluctuating scale, needs fault tolerance, and has to run 24/7. Thinking that any containerized application belongs on Kubernetes is a mistake, since it runs there but won't use what Kubernetes offers. A good test is [The Twelve-Factor App](https://12factor.net/), which asks for stateless processes, configuration in environment variables, fast startup and graceful shutdown, and logs as event streams.

**Draw It For Me**

```{animation} /_static/2026/2026-12-20/kcna-revision-fundamentals/
Animated revision of the Kubernetes Fundamentals domain, with the desired state on the left, the control plane in the middle, the cluster nodes on the right, and a box with what to remember below. Kubernetes orchestrates containers across machines and keeps them reliable and scalable. It was born at Google from Borg, its internal cluster manager, and became open source in 2014. Immutable infrastructure builds a new image and replaces the container. The old one stays for rollback. Declarative configuration describes the desired state in YAML, and Kubernetes makes the cluster match it. Controllers keep reconciling. When a pod dies, they create a new one to get back to three. Health checks, when configured, say if the app started, is ready for traffic, or needs a restart. Velocity. A rolling update replaces the pods gradually and sends traffic only to the ready ones. Abstraction. The same manifests run on AWS, Azure, or on-premises with a few environment-specific changes. Scaling. The HPA changes the replica count from CPU, and the scheduler picks the machine for the new pod. Efficiency. Pods from many teams share fewer machines, and namespaces split one test cluster. It has a huge operational cost. It pays off with fluctuating scale, fault tolerance, and 24/7 operation. Any container runs there, but only an app that follows the Twelve-Factor App uses what it offers.
```

**Key Takeaways**

- Kubernetes is an open source platform that orchestrates containers. Google built it from its experience with Borg and open sourced it in 2014.
- It becomes a service only when a cloud provider runs it for you, as EKS, GKE, and AKS do.
- Immutable infrastructure, declarative configuration, and self-healing controllers are the fundamentals behind its benefits.
- The four benefits are velocity, scaling, abstracting the infrastructure, and efficiency.
- Efficiency means the same workloads on fewer machines, with less manual work to run them.
- Kubernetes pays for its operational cost when the application has fluctuating scale, needs fault tolerance, and runs 24/7.

**Exam Cue**

| Exam cue | What to remember |
| --- | --- |
| Origin of Kubernetes | Google, from its experience with Borg, open source since 2014 |
| Platform or service | A platform. Managed Kubernetes, such as EKS, GKE, or AKS, is the service |
| Immutable infrastructure | Build a new image and replace the container, and keep the old image for rollback |
| Imperative versus declarative | Actions ("run A, B, C") versus state ("replicas equals three") |
| Infrastructure as code | Declarative configuration in source control |
| Rollback in a declarative system | Reapply the previous state |
| Self-healing | Controllers keep reconciling the actual state with the desired state |
| One of three replicas is deleted | Kubernetes creates a new one |
| A fourth replica is created by hand | Kubernetes deletes one |
| Startup, readiness, and liveness probes | The app started, it is ready for traffic, it needs a restart. None runs unless configured |
| Four benefits | Velocity, scaling, abstracting the infrastructure, efficiency |
| Velocity | A new image rolled out gradually, with traffic only to ready pods |
| Abstracting the infrastructure | The same manifests on AWS, Azure, or on-premises with a few environment-specific changes |
| Scaling | The HPA changes the replica count from metrics, and the scheduler places the pods |
| Efficiency | Fewer machines and less manual work for the same workloads, with shared clusters split by namespaces |
| "Any containerized application benefits from Kubernetes" | False. It runs, but only an application that follows the Twelve-Factor App uses what Kubernetes offers |
| When Kubernetes is worth it | Fluctuating scale, fault tolerance, 24/7 operation |

**My Doubts**

> **Is Kubernetes a platform or a service?**
> *A platform. It is open source software you install on a cluster of machines, and the [official docs](https://kubernetes.io/docs/concepts/overview/) call it a portable, extensible, open source platform for managing containerized workloads and services. It becomes a service only when a cloud provider runs it for you as managed Kubernetes, such as [EKS](https://aws.amazon.com/eks/), [GKE](https://cloud.google.com/kubernetes-engine), or [AKS](https://azure.microsoft.com/en-us/products/kubernetes-service).*

> **Efficiency of what?**
> *Of what you spend on machines and on the people who run them. The book measures efficiency as useful work against what it costs, and a server costs power, cooling, and space even with its CPU idle. Kubernetes packs workloads onto fewer machines to keep them busy, and it automates work that scripts and manual configuration used to need.*

(kcna-orchestration)=
## Container Orchestration (28%)

> *Services, RBAC, and Volumes Turn Pods into Applications*

Container orchestration is everything the cluster adds around the pods so they work as an application. That means networking so they find each other, security so only the right identities act, storage that survives a pod, and a service mesh when traffic needs more than routing.

Every [pod](https://kubernetes.io/docs/concepts/workloads/pods/) gets its own IP, and every pod reaches every other pod without NAT. The [CNI](https://kubernetes.io/docs/concepts/extend-kubernetes/compute-storage-net/network-plugins/) plugin, such as [Calico](https://docs.tigera.io/calico/latest/about/), [Cilium](https://cilium.io/), or [Flannel](https://github.com/flannel-io/flannel), implements the [Kubernetes Network Model](https://kubernetes.io/docs/concepts/services-networking/#the-kubernetes-network-model). Pod IPs change when pods restart, so a [Service](https://kubernetes.io/docs/concepts/services-networking/service/) gives a group of pods one stable IP and DNS name.

The Service types build on each other. [**ClusterIP**](https://kubernetes.io/docs/concepts/services-networking/service/#type-clusterip), the default, is reachable only inside the cluster. [**NodePort**](https://kubernetes.io/docs/concepts/services-networking/service/#type-nodeport) opens a port from 30000 to 32767 on every node. [**LoadBalancer**](https://kubernetes.io/docs/concepts/services-networking/service/#loadbalancer) asks the cloud provider for an external load balancer. I explain how each type works, with animated diagrams, in [Back to Basics: How Kubernetes Services Work](/blog/2026/2026-12-13-kubernetes-services.md). [CoreDNS](https://kubernetes.io/docs/concepts/services-networking/dns-pod-service/) resolves `web.shop.svc.cluster.local` to the ClusterIP, and an [Ingress](https://kubernetes.io/docs/concepts/services-networking/ingress/) routes HTTP by host and path to Services through an [ingress controller](https://kubernetes.io/docs/concepts/services-networking/ingress-controllers/).

Every request to the [kube-apiserver](https://kubernetes.io/docs/reference/command-line-tools-reference/kube-apiserver/) goes through [authentication](https://kubernetes.io/docs/reference/access-authn-authz/authentication/), [authorization](https://kubernetes.io/docs/reference/access-authn-authz/authorization/), and [admission control](https://kubernetes.io/docs/reference/access-authn-authz/admission-controllers/). People authenticate with certificates or an identity provider, and pods with a [ServiceAccount](https://kubernetes.io/docs/concepts/security/service-accounts/). [RBAC](https://kubernetes.io/docs/reference/access-authn-authz/rbac/) authorizes, with a [Role](https://kubernetes.io/docs/reference/access-authn-authz/rbac/#role-and-clusterrole) scoped to a namespace, a ClusterRole for the whole cluster, and [bindings](https://kubernetes.io/docs/reference/access-authn-authz/rbac/#rolebinding-and-clusterrolebinding) that attach them to subjects.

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

A [volume](https://kubernetes.io/docs/concepts/storage/volumes/) in a pod lives as long as the pod. A [PersistentVolume](https://kubernetes.io/docs/concepts/storage/persistent-volumes/) (PV) is storage in the cluster, a [PersistentVolumeClaim](https://kubernetes.io/docs/concepts/storage/persistent-volumes/#persistentvolumeclaims) (PVC) is a pod's request for it, and a [StorageClass](https://kubernetes.io/docs/concepts/storage/storage-classes/) creates PVs on demand. The [CSI](https://kubernetes-csi.github.io/docs/) lets storage vendors ship drivers outside the Kubernetes code.

A [service mesh](https://istio.io/latest/about/service-mesh/) adds mTLS, retries, traffic splitting, and telemetry between services without changing the code. [Istio](https://istio.io/) does it with an [Envoy](https://www.envoyproxy.io/) sidecar proxy in each pod, or without sidecars in [ambient mode](https://istio.io/latest/docs/ambient/overview/), and its control plane is [`istiod`](https://istio.io/latest/docs/ops/deployment/architecture/).

**Draw It For Me**

```{animation} /_static/2026/2026-12-20/kcna-revision-orchestration/
Animated revision of the Container Orchestration domain, with clients outside the cluster on the left, the shop namespace in the middle, the control plane and add-ons on the right, and a box with what to remember below. Every pod gets its own IP, and the CNI plugin connects pods across nodes without NAT. A Service gives the pods one stable IP and DNS name, and CoreDNS resolves the name. ClusterIP is the default. NodePort opens a port on every node, and LoadBalancer adds a cloud LB. An Ingress routes HTTP by host and path to Services, and it needs an ingress controller. Every API request goes through authentication, then RBAC authorization, then admission control. A Role and a RoleBinding let the web ServiceAccount read pods in the shop namespace. Without a NetworkPolicy all traffic is allowed. Once a policy selects db, only web reaches it. A PVC asks for storage, the StorageClass creates the PV through a CSI driver, and the pod mounts it. A service mesh adds mTLS, retries, and traffic splits through Envoy sidecars, run by istiod. A container orchestrator places, restarts, scales, connects, and updates containers across machines. Swarm, Nomad, and ECS are alternatives. OpenShift, Rancher, EKS, GKE, and AKS run Kubernetes.
```

**Key Takeaways**

- A container orchestrator places, restarts, scales, connects, and updates containers across a cluster of machines.
- Docker Swarm, Nomad, and Amazon ECS are alternatives to Kubernetes. OpenShift, Rancher, EKS, GKE, and AKS run Kubernetes underneath.
- Every pod gets its own IP from the CNI plugin, and a Service gives a group of pods a stable IP and DNS name.
- ClusterIP is the default Service type, and NodePort and LoadBalancer build on it.
- Every API request passes authentication, then RBAC authorization, then admission control.
- Without a NetworkPolicy, all pod traffic is allowed.
- A PVC requests storage, a PV provides it, and a StorageClass creates PVs on demand through a CSI driver.
- A service mesh such as Istio adds mTLS, retries, and traffic splitting without code changes.

**Exam Cue**

| Exam cue | What to remember |
| --- | --- |
| What a container orchestrator does | Places, restarts, scales, connects, and updates containers across machines |
| Alternatives to Kubernetes | Docker Swarm, Nomad, Mesos, Amazon ECS, Google Cloud Run |
| "OpenShift is an alternative to Kubernetes" | False. OpenShift, Rancher, EKS, GKE, and AKS run Kubernetes |
| Pod network model | One IP per pod, and every pod reaches every other pod without NAT |
| Who gives pods their network | The CNI plugin, such as Calico, Cilium, or Flannel |
| Default Service type | ClusterIP |
| NodePort range | 30000 to 32767 |
| LoadBalancer | Asks the cloud provider for an external load balancer |
| Service DNS name | `<service>.<namespace>.svc.cluster.local` |
| Who resolves cluster names | CoreDNS |
| Ingress | HTTP routing by host and path, needs an ingress controller |
| Request path in the API | Authentication, authorization, admission control |
| Identity of a pod | Its ServiceAccount |
| Role versus ClusterRole | Namespace scope versus cluster scope |
| RoleBinding | Attaches a Role to users, groups, or ServiceAccounts |
| "Pods are isolated by default" | False. Without a NetworkPolicy, everything is allowed |
| NetworkPolicy on a CNI without policy support | Has no effect |
| Security context | User, capabilities, and privileges of a container |
| `emptyDir` and other ephemeral volumes | Live as long as the pod |
| PV versus PVC | The storage versus the request for it |
| Dynamic provisioning | A StorageClass |
| CSI | Storage drivers shipped outside the Kubernetes code |
| Access modes | `ReadWriteOnce`, `ReadOnlyMany`, `ReadWriteMany`, `ReadWriteOncePod` |
| Reclaim policy | `Retain` keeps the data. `Delete` is the default for dynamic PVs |
| Service mesh | mTLS, retries, traffic splitting, and telemetry with no code change |
| Sidecar proxy in Istio | Envoy |
| Istio without sidecars | Ambient mode |
| Istio control plane | `istiod` |

**My Doubts**

> **What is a container orchestrator?**
> *Software that runs containers across a cluster of machines for you. It decides which machine runs each container, restarts the ones that fail, scales the replicas, connects them over the network, and rolls out new versions. Without one, you would do all that by hand with [`docker run`](https://docs.docker.com/reference/cli/docker/container/run/) on every server.*

> **What are the alternatives to Kubernetes?**
> *Other orchestrators and managed container services. [Docker Swarm](https://docs.docker.com/engine/swarm/) comes built into Docker and is simpler, with fewer features. [HashiCorp Nomad](https://developer.hashicorp.com/nomad) is a single binary that schedules containers, plain binaries, and VMs. [Apache Mesos](https://mesos.apache.org/), with [Marathon](https://github.com/mesosphere/marathon), was common before Kubernetes took over and has fallen out of use. In the cloud, [Amazon ECS](https://aws.amazon.com/ecs/) and [Google Cloud Run](https://cloud.google.com/run) run containers without a control plane for you to manage. [OpenShift](https://www.redhat.com/en/technologies/cloud-computing/openshift), [Rancher](https://www.rancher.com/), EKS, GKE, and AKS are not alternatives, since they run Kubernetes underneath.*

(kcna-architecture)=
## Cloud Native Architecture (12%)

> *Autoscaling and Open Standards Keep Workloads Portable*

Cloud native architecture is the way of building applications as small, loosely coupled services that scale, recover, and deploy on their own. Kubernetes supports it with autoscaling, open standards that keep each layer replaceable, and a community that governs the projects in the open.

Kubernetes scales at three levels. The [HorizontalPodAutoscaler](https://kubernetes.io/docs/concepts/workloads/autoscaling/horizontal-pod-autoscale/) (HPA) adds or removes pods based on metrics such as CPU, read from the [metrics-server](https://github.com/kubernetes-sigs/metrics-server). The [VerticalPodAutoscaler](https://github.com/kubernetes/autoscaler/tree/master/vertical-pod-autoscaler) (VPA) changes the requests of the pods. The [Cluster Autoscaler](https://github.com/kubernetes/autoscaler/tree/master/cluster-autoscaler) adds nodes when pods are pending for lack of room and removes idle ones.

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

Open standards keep each layer replaceable. The [OCI](https://opencontainers.org/) defines images and runtimes, the [CRI](https://kubernetes.io/docs/concepts/architecture/cri/) connects the [kubelet](https://kubernetes.io/docs/reference/command-line-tools-reference/kubelet/) to the runtime, the [CNI](https://www.cni.dev/) connects networking, and the [CSI](https://github.com/container-storage-interface/spec) connects storage. Any compliant implementation plugs in without changing Kubernetes.

The [CNCF](https://www.cncf.io/) hosts the [projects](https://www.cncf.io/projects/), and they mature from **Sandbox** to **Incubating** to **Graduated**. Kubernetes itself is organized in [Special Interest Groups](https://github.com/kubernetes/community/blob/master/sig-list.md) (SIGs), and a change goes through a [Kubernetes Enhancement Proposal](https://github.com/kubernetes/enhancements) (KEP). Features move from [alpha to beta to stable](https://kubernetes.io/docs/reference/command-line-tools-reference/feature-gates/#feature-stages) (GA).

**Draw It For Me**

```{animation} /_static/2026/2026-12-20/kcna-revision-architecture/
Animated revision of the Cloud Native Architecture domain, with the autoscalers on the left, the cluster nodes in the middle, the ecosystem on the right, and a box with what to remember below. Cloud native apps are small, loosely coupled services that scale, recover, and deploy on their own. The HPA reads CPU from the metrics-server and adds pods when usage passes 70% of the request. The VPA changes the requests of the pods instead of their count. When pods stay pending for lack of room, the Cluster Autoscaler adds a node, and removes idle ones. Serverless runs code on demand and scales to zero. Knative brings it to Kubernetes. Open standards keep each layer replaceable. OCI, CRI, CNI, and CSI plug in without changing Kubernetes. Other orchestrators use CNI and CSI too. The CRI exists only in Kubernetes. The CNCF hosts the projects, and they mature from Sandbox to Incubating to Graduated. Kubernetes is organized in SIGs, a change starts as a KEP, and features go from alpha to beta to GA.
```

**Key Takeaways**

- Cloud native applications are small, loosely coupled services that scale, recover, and deploy on their own.
- The HPA scales pods, the VPA resizes pods, and the Cluster Autoscaler scales nodes.
- The HPA reads metrics from the metrics-server and needs CPU requests to scale on CPU utilization.
- Serverless scales to zero, Knative brings it to Kubernetes, and CloudEvents standardizes the events.
- OCI, CRI, CNI, and CSI keep runtimes, networking, and storage replaceable.
- Other orchestrators use CNI and CSI too, while the CRI exists only in Kubernetes.
- CNCF projects go from Sandbox to Incubating to Graduated, and Kubernetes features go from alpha to beta to GA.

**Exam Cue**

| Exam cue | What to remember |
| --- | --- |
| Cloud native application | Small, loosely coupled services that scale, recover, and deploy on their own |
| Scale the number of pods | HPA |
| Change pod requests | VPA |
| Add nodes for pending pods | Cluster Autoscaler, which also removes idle nodes |
| HPA metric source | metrics-server |
| HPA on CPU utilization | Needs CPU requests on the pods |
| Scale to zero | Serverless, such as Knative |
| Event format standard | CloudEvents |
| OCI | Image and runtime specification |
| CRI | Interface between the kubelet and the container runtime |
| CNI | Networking interface |
| CSI | Storage interface |
| "CNI and CSI only work with Kubernetes" | False. Mesos, Nomad, and Cloud Foundry use them too |
| Interface that only Kubernetes uses | CRI |
| CNCF maturity levels | Sandbox, Incubating, Graduated |
| How Kubernetes changes are proposed | KEP |
| Who owns an area of Kubernetes | A SIG |
| Feature stages | Alpha, beta, stable (GA) |

**My Doubts**

> **Are CNI, CSI, and CRI only for Kubernetes, or open standards for other orchestrators too?**
> *Mostly open standards. The [CNI](https://github.com/containernetworking/cni) is also used by Mesos, Cloud Foundry, and Amazon ECS, and the [CSI](https://github.com/container-storage-interface/spec) by Mesos, Nomad, and Cloud Foundry, so a storage vendor writes one driver for all of them. The OCI image and runtime specs cover Docker, Podman, and containerd too. The CRI is the exception, since it is the Kubernetes API between the kubelet and the runtime.*

(kcna-delivery)=
## Cloud Native Application Delivery (16%)

> *GitOps Makes Git the Source of Truth and the Cluster Pulls From It*

Application delivery is the path from a code change to a running application, automated by CI/CD. CI builds and tests every change into an image, and CD deploys it. In cloud native delivery, the deployment is declarative, so the target state lives in files rather than in scripts.

[GitOps](https://opengitops.dev/) keeps that declared state in [Git](https://git-scm.com/) and lets an agent in the cluster apply it. Its four principles are that the state is **declarative**, **versioned and immutable**, **pulled automatically**, and **continuously reconciled**. A change happens through a commit, and the history of the repository is the audit log.

Deployment is **push** or **pull**. In push, the CI pipeline runs [`kubectl`](https://kubernetes.io/docs/reference/kubectl/) or `helm` against the cluster, so it needs credentials to it. In pull, an agent inside the cluster, such as [Argo CD](https://argo-cd.readthedocs.io/) or [Flux](https://fluxcd.io/), watches the repository and applies changes, so no credential leaves the cluster and manual drift is reverted.

Let's see an Argo CD [Application](https://argo-cd.readthedocs.io/en/stable/user-guide/application-specification/) in practice.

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

[Helm](https://helm.sh/) packages Kubernetes manifests as charts with templated values, and [Kustomize](https://kustomize.io/) patches plain YAML with overlays, built into [`kubectl apply -k`](https://kubernetes.io/docs/tasks/manage-kubernetes-objects/kustomization/). Both feed CD and GitOps tools.

**Draw It For Me**

```{animation} /_static/2026/2026-12-20/kcna-revision-delivery/
Animated revision of the Cloud Native Application Delivery domain, with continuous integration on the left, the desired state in Git in the middle, the cluster on the right, and a box with what to remember below. CI builds and tests every change into an image, and CD deploys it. In push, the pipeline runs kubectl or helm against the cluster, so it holds the cluster credentials. GitOps keeps the declared state in Git, and a commit is the only way to change it. In pull, Argo CD or Flux inside the cluster watches the repo and applies it. No credential leaves. A manual change in the cluster is drift. selfHeal reverts it, and prune deletes what left Git. A rollback in GitOps is reverting the commit, and the agent applies the previous state. Helm packages manifests as charts with values, and Kustomize patches plain YAML with overlays. GitOps is a practice. Argo CD and Flux are the tools you install to apply it.
```

**Key Takeaways**

- CI builds and tests every change into an image, and CD deploys it.
- GitOps is a practice, and Argo CD and Flux are the tools that apply it.
- The four GitOps principles are declarative, versioned and immutable, pulled automatically, and continuously reconciled.
- Pull-based delivery keeps cluster credentials inside the cluster and reverts drift.
- The Git history is the audit log, and a rollback is a git revert.
- Helm packages manifests as charts, and Kustomize patches plain YAML with overlays.

**Exam Cue**

| Exam cue | What to remember |
| --- | --- |
| CI versus CD | Build and test versus deploy |
| "GitOps is a tool you install" | False. It is a practice, and Argo CD or Flux applies it |
| Four GitOps principles | Declarative, versioned and immutable, pulled automatically, continuously reconciled |
| Source of truth in GitOps | The Git repository |
| Audit log in GitOps | The Git history |
| Push versus pull | The pipeline applies versus an agent in the cluster pulls |
| Credentials in push deployment | The CI pipeline holds the cluster credentials |
| GitOps tools | Argo CD and Flux |
| Drift | Manual change in the cluster, reverted by reconciliation |
| Argo CD `selfHeal` | Reverts manual changes in the cluster |
| Argo CD `prune` | Deletes resources removed from Git |
| Rollback in GitOps | Revert the commit |
| Helm | Charts with templated values |
| Kustomize | Overlays on plain YAML, built into `kubectl apply -k` |

**My Doubts**

> **Is GitOps a service I install, or a method?**
> *A method. GitOps is a way of operating where Git holds the desired state and an agent keeps the cluster matching it, as the [OpenGitOps](https://opengitops.dev/) principles define. What you install is a tool that applies it, such as Argo CD or Flux. It makes every change a commit, keeps cluster credentials out of CI, reverts drift, and turns a rollback into a git revert.*

(kcna-observability)=
## Extra: Cloud Native Observability Cheatsheet

Observability had its own domain in the older curriculum, and it is now part of [Cloud Native Architecture](#kcna-architecture):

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

The kubectl commands that cover the concepts in this post:

```bash
k run nginx --image=nginx                                   # creates a pod
k create deployment web --image=nginx --replicas=3          # creates a Deployment
k expose deployment web --port=80                           # creates a ClusterIP Service
k get pods -o wide                                          # shows pod IPs and nodes
k describe pod nginx                                        # events and status
k explain deployment.spec.strategy                          # documents any field
k apply -f web.yaml                                         # declarative create or update
k rollout undo deployment/web                               # rolls back to the previous ReplicaSet
k taint nodes node1 env=prod:NoSchedule                     # adds a taint
k auth can-i list pods --as=system:serviceaccount:shop:web  # checks RBAC
```

## References

- [Kubernetes: Up and Running, 2nd Edition (O'Reilly)](https://www.oreilly.com/library/view/kubernetes-up-and/9781492046523/)
- [Borg, Omega, and Kubernetes (ACM Queue)](https://queue.acm.org/detail.cfm?id=2898444)
- [The Twelve-Factor App (12factor.net)](https://12factor.net/)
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
      "image": "https://carlosneto.dev/_static/2026/2026-12-20/kcna-revision-fundamentals/step-4.webp",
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
