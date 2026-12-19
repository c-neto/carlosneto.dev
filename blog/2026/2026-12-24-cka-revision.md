---
tags: kubernetes, cncf, certification, exam-revision
date: "2026-12-24"
category: Kubernetes
author: Carlos Neto
title: "CKA Revision: The Certified Kubernetes Administrator Exam, Domain by Domain"
description: "My revision notes for the Certified Kubernetes Administrator (CKA) exam, one section per domain, from kubeadm upgrades and etcd backups to troubleshooting a broken control plane, with exam cues for each domain."
myst:
  html_meta:
    description: "My revision notes for the Certified Kubernetes Administrator (CKA) exam, one section per domain, from kubeadm upgrades and etcd backups to troubleshooting a broken control plane, with exam cues for each domain."
og:title: "CKA Revision: The Certified Kubernetes Administrator Exam, Domain by Domain"
og:description: "My revision notes for the Certified Kubernetes Administrator (CKA) exam, one section per domain, from kubeadm upgrades and etcd backups to troubleshooting a broken control plane, with exam cues for each domain."
---

*__Publication Date:__ 2026/12/24*

---

# CKA Revision: The Certified Kubernetes Administrator Exam, Domain by Domain

This blog post covers my revision for the Certified Kubernetes Administrator (CKA) exam, with a short summary of every exam domain plus its key takeaways, examples, an animated diagram, a cheat sheet of exam cues, and the questions and answers that came up while I studied.

```{toc}
```

(cka-architecture)=
## Cluster Architecture, Installation and Configuration (25%)

> *kubeadm Builds and Upgrades the Cluster One Minor Version at a Time*

The CKA is a hands-on exam about building, operating, and fixing a Kubernetes cluster, in a terminal with the Kubernetes documentation open. It covers everything in the CKAD plus the cluster itself, and it was my first Kubernetes certification, as I wrote in [Kubestronaut: My Honest Journey (Including Procrastination and Retake)](/blog/2026/2026-11-15-kubestronaut-journey.md).

[kubeadm](https://kubernetes.io/docs/reference/setup-tools/kubeadm/) is the tool that bootstraps a cluster. `kubeadm init` creates the control plane as static pods in `/etc/kubernetes/manifests`, with certificates in `/etc/kubernetes/pki`, and `kubeadm join` adds nodes with a token. A CNI plugin has to be installed before pods get a network and nodes turn `Ready`.

[Upgrades](https://kubernetes.io/docs/tasks/administer-cluster/kubeadm/kubeadm-upgrade/) go one minor version at a time, control plane first. On each node you upgrade the `kubeadm` package, run `kubeadm upgrade apply` on the first control plane node (`kubeadm upgrade node` on the others), drain the node, upgrade `kubelet` and `kubectl`, restart the kubelet, and uncordon it.

**etcd** holds the whole cluster state, so a [backup](https://kubernetes.io/docs/tasks/administer-cluster/configure-upgrade-etcd/) is a snapshot taken with `etcdctl` and the etcd certificates. A restore writes the snapshot to a new data directory, and the etcd static pod manifest is changed to point to it.

```bash
# the certificate paths come from /etc/kubernetes/manifests/etcd.yaml
ETCDCTL_API=3 etcdctl snapshot save /opt/backup.db \
  --endpoints=https://127.0.0.1:2379 \
  --cacert=/etc/kubernetes/pki/etcd/ca.crt \
  --cert=/etc/kubernetes/pki/etcd/server.crt \
  --key=/etc/kubernetes/pki/etcd/server.key
etcdutl snapshot restore /opt/backup.db --data-dir=/var/lib/etcd-restored   # new directory
# then change the hostPath of etcd-data in /etc/kubernetes/manifests/etcd.yaml to /var/lib/etcd-restored
```

[RBAC](https://kubernetes.io/docs/reference/access-authn-authz/rbac/) grants access with Roles and ClusterRoles bound to users, groups, or ServiceAccounts. [Helm](https://helm.sh/docs/) and [Kustomize](https://kubectl.docs.kubernetes.io/references/kustomize/) install cluster components, and [CRDs](https://kubernetes.io/docs/concepts/extend-kubernetes/api-extension/custom-resources/) with operators extend the API. The CNI, CSI, and CRI interfaces let you plug in networking, storage, and runtimes.

**Draw It For Me**

<TODO>

**Key Takeaways**

- kubeadm runs the control plane as static pods, with certificates in `/etc/kubernetes/pki`.
- Upgrades go one minor version at a time, control plane before workers.
- Each node is drained, upgraded, and uncordoned.
- An etcd backup is an `etcdctl` snapshot with the etcd certificates.
- A restore goes to a new data directory, and the etcd manifest points to it.

**Exam Cue**

| Exam cue | What to remember |
| --- | --- |
| Control plane manifests | `/etc/kubernetes/manifests` |
| Cluster certificates | `/etc/kubernetes/pki` |
| Node stays `NotReady` after join | No CNI installed, or the kubelet is down |
| Print a join command | `kubeadm token create --print-join-command` |
| Upgrade path | One minor version at a time, 1.36 to 1.37 |
| Upgrade order | Control plane first, then workers |
| See available versions | `kubeadm upgrade plan` |
| First control plane node | `kubeadm upgrade apply v1.37.x` |
| Other nodes | `kubeadm upgrade node` |
| Before upgrading the kubelet | `kubectl drain <node> --ignore-daemonsets` |
| etcd backup flags | `--endpoints`, `--cacert`, `--cert`, `--key` |
| etcd restore | New `--data-dir`, then update the manifest's `hostPath` |
| Certificate expiry | `kubeadm certs check-expiration` |
| User permission check | `kubectl auth can-i <verb> <resource> --as=<user>` |

**My Doubts**

<TODO>

(cka-workloads)=
## Workloads and Scheduling (15%)

> *The Scheduler Filters Nodes by Requests, Taints, and Affinity*

Workloads and scheduling is running applications and controlling where they land. The workload side is Deployments, rollouts, ConfigMaps, Secrets, and autoscaling, covered in more depth in my [CKAD revision](/blog/2026/2026-12-23-ckad-revision.md). The CKA adds the scheduler and how to steer it.

The [kube-scheduler](https://kubernetes.io/docs/concepts/scheduling-eviction/kube-scheduler/) filters out nodes that can't fit a pod, then scores the rest. A node is filtered out when it lacks the requested CPU or memory, carries a [taint](https://kubernetes.io/docs/concepts/scheduling-eviction/taint-and-toleration/) the pod doesn't tolerate, or doesn't match the pod's `nodeSelector` or [node affinity](https://kubernetes.io/docs/concepts/scheduling-eviction/assign-pod-node/).

Let's see the scheduling fields of a pod in practice.

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: gpu-job
spec:
  priorityClassName: high              # higher priority can preempt lower pods
  nodeSelector:
    disktype: ssd                      # simple label match
  affinity:
    nodeAffinity:
      requiredDuringSchedulingIgnoredDuringExecution:     # hard rule
        nodeSelectorTerms:
          - matchExpressions:
              - key: gpu
                operator: In
                values: ["nvidia"]
      # preferredDuringSchedulingIgnoredDuringExecution   # soft rule, with a weight
  tolerations:
    - key: dedicated
      operator: Equal
      value: gpu
      effect: NoSchedule               # allows, doesn't attract
  containers:
    - name: job
      image: busybox
      resources:
        requests:
          cpu: "2"                     # the scheduler only places it where 2 CPUs are free
```

A pod with `nodeName` set skips the scheduler entirely. A [static pod](https://kubernetes.io/docs/tasks/configure-pod-container/static-pod/) is created by the kubelet from its manifest directory, and a [PriorityClass](https://kubernetes.io/docs/concepts/scheduling-eviction/pod-priority-preemption/) lets important pods evict less important ones when the cluster is full. The [HorizontalPodAutoscaler](https://kubernetes.io/docs/concepts/workloads/autoscaling/horizontal-pod-autoscale/) scales replicas from metrics-server data.

**Draw It For Me**

<TODO>

**Key Takeaways**

- The scheduler filters nodes by requests, taints, and selectors, then scores them.
- A toleration allows a pod onto a tainted node but doesn't attract it.
- Required node affinity is a hard rule, and preferred affinity is a weighted hint.
- `nodeName` and static pods skip the scheduler.
- PriorityClasses let important pods preempt others.

**Exam Cue**

| Exam cue | What to remember |
| --- | --- |
| Pod stuck in `Pending` | No node fits. Check requests, taints, selectors, and PVCs |
| Taint a node | `kubectl taint nodes node1 key=value:NoSchedule` |
| Remove a taint | Same command with a trailing `-` |
| Toleration effect | Allows scheduling, doesn't force it |
| Force a node | `nodeSelector` or required node affinity |
| Skip the scheduler | `spec.nodeName` |
| Control plane taint | `node-role.kubernetes.io/control-plane:NoSchedule` |
| Static pod path | `staticPodPath` in `/var/lib/kubelet/config.yaml` |
| Preemption | PriorityClass, higher `value` wins |
| Autoscale a Deployment | `kubectl autoscale deployment web --cpu-percent=70 --min=2 --max=10` |
| Mark a node unschedulable | `kubectl cordon`, and `drain` also evicts the pods |

**My Doubts**

<TODO>

(cka-networking)=
## Services and Networking (20%)

> *CoreDNS Names the Service, and kube-proxy Makes Its IP Reach a Pod*

Services and networking is how pods reach each other and how traffic reaches them from outside. Every pod gets an IP from the CNI plugin, a [Service](https://kubernetes.io/docs/concepts/services-networking/service/) gives a group of pods a stable virtual IP, [CoreDNS](https://kubernetes.io/docs/concepts/services-networking/dns-pod-service/) gives it a name, and kube-proxy programs the node so that IP reaches a pod.

**ClusterIP** is the default and internal, **NodePort** opens a port on every node, and **LoadBalancer** asks the cloud for an external IP. A Service without a selector needs EndpointSlices created by hand, and a headless Service (`clusterIP: None`) returns the pod IPs directly from DNS.

The [Gateway API](https://gateway-api.sigs.k8s.io/) is the successor to Ingress, splitting the roles. The cluster operator owns the GatewayClass and Gateway (listeners, ports, TLS), and the application team owns the HTTPRoute (hostnames, paths, backends). An [Ingress](https://kubernetes.io/docs/concepts/services-networking/ingress/) still routes HTTP by host and path with an ingress controller.

```yaml
apiVersion: gateway.networking.k8s.io/v1
kind: HTTPRoute
metadata:
  name: web
  namespace: shop
spec:
  parentRefs:
    - name: public-gw                  # the Gateway that owns listeners and TLS
      namespace: infra
  hostnames: ["shop.example.com"]
  rules:
    - matches:
        - path:
            type: PathPrefix
            value: /api
      backendRefs:
        - name: api                    # a Service
          port: 8080
          weight: 90                   # traffic split
        - name: api-v2
          port: 8080
          weight: 10
```

A [NetworkPolicy](https://kubernetes.io/docs/concepts/services-networking/network-policies/) restricts pod traffic by label, namespace, and IP block, and works only with a CNI that supports it. The CNI configuration lives in `/etc/cni/net.d`, and the pod and Service CIDRs are set on the kube-controller-manager and kube-apiserver.

**Draw It For Me**

<TODO>

**Key Takeaways**

- The CNI gives pod IPs, a Service gives a stable IP, and CoreDNS gives it a name.
- kube-proxy makes the Service IP reach a pod.
- Headless Services return pod IPs from DNS.
- Gateway API splits infrastructure (Gateway) from routing (HTTPRoute).
- NetworkPolicies need a CNI that enforces them.

**Exam Cue**

| Exam cue | What to remember |
| --- | --- |
| Service DNS | `<service>.<namespace>.svc.cluster.local` |
| Pod DNS | `10-244-1-5.<namespace>.pod.cluster.local` |
| DNS config of the cluster | CoreDNS `Corefile` in a ConfigMap in `kube-system` |
| Headless Service | `clusterIP: None`, DNS returns pod IPs |
| Service CIDR | `--service-cluster-ip-range` on the kube-apiserver |
| Pod CIDR | `--cluster-cidr` on the kube-controller-manager, or the CNI config |
| CNI configuration | `/etc/cni/net.d`, binaries in `/opt/cni/bin` |
| kube-proxy modes | `iptables` (default) or `ipvs` |
| Gateway API roles | GatewayClass and Gateway for operators. HTTPRoute for app teams |
| Traffic split | `backendRefs` with `weight` |
| Policy has no effect | The CNI doesn't enforce NetworkPolicies, such as Flannel |
| Test a Service | `kubectl run tmp --image=busybox --rm -it --restart=Never -- nslookup web` |

**My Doubts**

<TODO>

(cka-storage)=
## Storage (10%)

> *A StorageClass Creates the Volume When the Claim Asks for It*

Storage in Kubernetes is giving pods data that outlives them. A [PersistentVolume](https://kubernetes.io/docs/concepts/storage/persistent-volumes/) (PV) is a piece of storage in the cluster, a PersistentVolumeClaim (PVC) is a request for one, and a pod mounts the claim. A [StorageClass](https://kubernetes.io/docs/concepts/storage/storage-classes/) creates PVs on demand, so nobody pre-creates them.

A PVC binds to a PV that matches its size, access mode, and StorageClass. Access modes are `ReadWriteOnce` (one node), `ReadOnlyMany`, `ReadWriteMany`, and `ReadWriteOncePod` (one pod). The reclaim policy decides what happens to the PV when the claim is deleted, with `Retain` keeping the data and `Delete` removing it.

```yaml
apiVersion: storage.k8s.io/v1
kind: StorageClass
metadata:
  name: fast
provisioner: ebs.csi.aws.com             # the CSI driver
reclaimPolicy: Delete                    # the default, Retain keeps the volume
volumeBindingMode: WaitForFirstConsumer  # creates it in the zone of the first pod
allowVolumeExpansion: true               # lets a PVC grow
---
apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: data
spec:
  storageClassName: fast
  accessModes: ["ReadWriteOnce"]
  resources:
    requests:
      storage: 10Gi
```

**Draw It For Me**

<TODO>

**Key Takeaways**

- A PVC requests storage, a PV provides it, and a pod mounts the PVC.
- A StorageClass creates PVs on demand through a CSI driver.
- A PVC binds only to a PV with a matching size, access mode, and class.
- `Retain` keeps the data after the claim is deleted, and `Delete` removes it.

**Exam Cue**

| Exam cue | What to remember |
| --- | --- |
| PVC stuck in `Pending` | No matching PV, wrong class, or `WaitForFirstConsumer` with no pod yet |
| Access modes | `ReadWriteOnce`, `ReadOnlyMany`, `ReadWriteMany`, `ReadWriteOncePod` |
| One node versus one pod | `ReadWriteOnce` versus `ReadWriteOncePod` |
| Reclaim policies | `Retain` and `Delete` (`Recycle` is deprecated) |
| Static PV default | `Retain` |
| Dynamic PV default | `Delete`, from the StorageClass |
| Grow a PVC | `allowVolumeExpansion: true`, then raise the request |
| Default StorageClass | Annotation `storageclass.kubernetes.io/is-default-class: "true"` |
| Node-local path | `hostPath`, for tests only |

**My Doubts**

<TODO>

(cka-troubleshooting)=
## Troubleshooting (30%)

> *Start at the Kubelet, Then the Static Pods, Then the Workload*

Troubleshooting is the largest domain, and it means finding why a node, a control plane component, a workload, or a Service doesn't work, and fixing it fast. The exam breaks something on purpose, such as a wrong flag in a static pod manifest, a stopped kubelet, or a Service with the wrong selector.

A node goes `NotReady` when its **kubelet** stops reporting. On the node, `systemctl status kubelet` and `journalctl -u kubelet` show why, usually a wrong path or option in `/var/lib/kubelet/config.yaml` or a missing certificate. After a fix, `systemctl daemon-reload` and `systemctl restart kubelet` bring it back.

The control plane components are static pods, so when the kube-apiserver is down, `kubectl` stops working. Then you work on the node, with `crictl ps -a` and `crictl logs` for the containers, logs under `/var/log/pods`, and the manifests in `/etc/kubernetes/manifests`. The kubelet recreates a static pod a few seconds after its manifest is saved.

For workloads, `kubectl describe` and `kubectl get events` explain `Pending`, `ImagePullBackOff`, and `CrashLoopBackOff`, and `kubectl logs --previous` shows the crashed container. For Services, `kubectl get endpointslices` shows whether the selector matches any pod, and a test pod checks DNS and connectivity. `kubectl top` needs the metrics-server.

My Killer Shell result was 37 out of 73, which showed how much faster I needed to be in this domain, and the routine that got me there is in [Kubestronaut: My Honest Journey (Including Procrastination and Retake)](/blog/2026/2026-11-15-kubestronaut-journey.md).

**Draw It For Me**

<TODO>

**Key Takeaways**

- A `NotReady` node usually means the kubelet, checked with `systemctl` and `journalctl`.
- With the kube-apiserver down, use `crictl` and the manifests on the node.
- The kubelet recreates a static pod after its manifest is saved.
- A Service with no endpoints has a selector that matches no pod.
- `describe`, events, and `logs --previous` explain most pod failures.

**Exam Cue**

| Exam cue | What to remember |
| --- | --- |
| Node `NotReady` | `systemctl status kubelet`, `journalctl -u kubelet` |
| Kubelet configuration | `/var/lib/kubelet/config.yaml`, flags in `/var/lib/kubelet/kubeadm-flags.env` |
| After changing a systemd unit | `systemctl daemon-reload` then `restart` |
| `kubectl` doesn't answer | The kube-apiserver is down. Check its manifest and `crictl ps -a` |
| Container logs without the API | `crictl logs <id>` or `/var/log/pods` |
| Static pod fix applied | Save the manifest, the kubelet recreates the pod |
| Pod `Pending` with no events | The kube-scheduler is down |
| Deployment doesn't scale | The kube-controller-manager is down |
| Service unreachable | `kubectl get endpointslices`, check the selector and `targetPort` |
| DNS fails | CoreDNS pods and the `kube-dns` Service in `kube-system` |
| Resource usage | `kubectl top nodes`, `kubectl top pods`, needs metrics-server |
| Events in order | `kubectl get events --sort-by=.metadata.creationTimestamp` |

**My Doubts**

<TODO>

(cka-cli-cheatsheet)=
## Extra: CKA Node Cheatsheet

The commands that run on the node, outside `kubectl`:

```bash
ssh node01                                                    # most tasks say which node to fix
sudo -i                                                       # root for systemctl and manifests
systemctl status kubelet                                      # is the kubelet running
journalctl -u kubelet -f                                      # why it isn't
systemctl daemon-reload && systemctl restart kubelet          # after a fix
crictl ps -a                                                  # every container, including exited ones
crictl logs <container-id>                                    # logs when the API is down
apt-mark unhold kubeadm && apt-get install -y kubeadm=1.37.1-1.1 && apt-mark hold kubeadm  # upgrade kubeadm
kubeadm upgrade plan                                          # target versions
kubeadm upgrade apply v1.37.1                                 # first control plane node
kubectl drain node01 --ignore-daemonsets --delete-emptydir-data   # before the kubelet upgrade
kubectl uncordon node01                                       # after it
openssl x509 -in /etc/kubernetes/pki/apiserver.crt -noout -text   # certificate details
```

My other preparation notes are in [Vim for Kubernetes Certification Exams](/blog/2026/2026-07-15-vim-kubernetes-exams.md) and [Workstation Setup for Kubernetes Exams](/blog/2026/2026-07-09-workstation-setup-kubernetes-exams.md).

## References

- [Certified Kubernetes Administrator (CKA) (Linux Foundation)](https://training.linuxfoundation.org/certification/certified-kubernetes-administrator-cka/)
- [Certified Kubernetes Administrator (CKA) (KodeKloud)](https://notes.kodekloud.com/docs/Certified-Kubernetes-Administrator-CKA/index)
- [Ultimate CKA Mock Exam Series (KodeKloud)](https://notes.kodekloud.com/docs/Ultimate-Certified-Kubernetes-Administrator-CKA-Mock-Exam-Series/index)
- [KodeKloud Notes MCP Server (KodeKloud)](https://notes.kodekloud.com/mcp)
- [Upgrading kubeadm Clusters (Kubernetes)](https://kubernetes.io/docs/tasks/administer-cluster/kubeadm/kubeadm-upgrade/)
- [Operating etcd Clusters for Kubernetes (Kubernetes)](https://kubernetes.io/docs/tasks/administer-cluster/configure-upgrade-etcd/)
- [Assigning Pods to Nodes (Kubernetes)](https://kubernetes.io/docs/concepts/scheduling-eviction/assign-pod-node/)
- [Taints and Tolerations (Kubernetes)](https://kubernetes.io/docs/concepts/scheduling-eviction/taint-and-toleration/)
- [DNS for Services and Pods (Kubernetes)](https://kubernetes.io/docs/concepts/services-networking/dns-pod-service/)
- [Gateway API (Kubernetes SIG Network)](https://gateway-api.sigs.k8s.io/)
- [Persistent Volumes (Kubernetes)](https://kubernetes.io/docs/concepts/storage/persistent-volumes/)
- [Troubleshooting Clusters (Kubernetes)](https://kubernetes.io/docs/tasks/debug/debug-cluster/)
- [Debugging Kubernetes Nodes With crictl (Kubernetes)](https://kubernetes.io/docs/tasks/debug/debug-cluster/crictl/)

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
      "headline": "CKA Revision: The Certified Kubernetes Administrator Exam, Domain by Domain",
      "description": "My revision notes for the Certified Kubernetes Administrator (CKA) exam, one section per domain, from kubeadm upgrades and etcd backups to troubleshooting a broken control plane, with exam cues for each domain.",
      "datePublished": "2026-12-24",
      "inLanguage": "en",
      "url": "https://carlosneto.dev/blog/2026/2026-12-24-cka-revision/",
      "mainEntityOfPage": "https://carlosneto.dev/blog/2026/2026-12-24-cka-revision/",
      "keywords": ["Kubernetes", "CKA", "Certified Kubernetes Administrator", "kubeadm", "Certification"],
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
        {"@type": "ListItem", "position": 3, "name": "CKA Revision: The Certified Kubernetes Administrator Exam, Domain by Domain"}
      ]
    }
  ]
}
</script>
```
