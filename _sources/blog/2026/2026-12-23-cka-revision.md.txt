---
tags: kubernetes, cncf, certification, exam-revision
date: "2026-12-23"
category: Kubernetes
author: Carlos Neto
title: "CKA Revision: The Certified Kubernetes Administrator Exam, Domain by Domain"
description: "My revision notes for the Certified Kubernetes Administrator (CKA) exam, one section per domain, with the fastest kubectl, kubeadm, and node commands for each task, from etcd backups to fixing a broken control plane."
myst:
  html_meta:
    description: "My revision notes for the Certified Kubernetes Administrator (CKA) exam, one section per domain, with the fastest kubectl, kubeadm, and node commands for each task, from etcd backups to fixing a broken control plane."
og:title: "CKA Revision: The Certified Kubernetes Administrator Exam, Domain by Domain"
og:description: "My revision notes for the Certified Kubernetes Administrator (CKA) exam, one section per domain, with the fastest kubectl, kubeadm, and node commands for each task, from etcd backups to fixing a broken control plane."
---

*__Publication Date:__ 2026/12/23*

---

# CKA Revision: The Certified Kubernetes Administrator Exam, Domain by Domain

This blog post covers my revision for the Certified Kubernetes Administrator (CKA) exam, with a one-line summary of what each component is and the fastest command or documentation example to configure or fix it, plus a cheat sheet of exam cues for each domain.

> _For more details and tips on the CNCF exams, I recommend my other posts [Kubestronaut: My Honest Journey (Including Procrastination and Retake)](/blog/2026/2026-11-15-kubestronaut-journey.md), [Vim for Kubernetes Certification Exams (CKA, CKAD & CKS)](/blog/2026/2026-07-15-vim-kubernetes-exams.md), and [Workstation Setup for Kubernetes Exams (CKA, CKAD & CKS)](/blog/2026/2026-07-09-workstation-setup-kubernetes-exams.md)._

```{toc}
```

(cka-architecture)=
## Cluster Architecture, Installation and Configuration (25%)

> *kubeadm Builds and Upgrades the Cluster One Minor Version at a Time*

[kubeadm](https://kubernetes.io/docs/reference/setup-tools/kubeadm/) bootstraps a cluster. `kubeadm init` creates the control plane as static pods in `/etc/kubernetes/manifests`, with certificates in `/etc/kubernetes/pki`, and `kubeadm join` adds nodes with a token. A CNI plugin has to be installed before pods get a network and nodes turn `Ready`.

```bash
# first control plane node, the pod CIDR must match the CNI
kubeadm init --pod-network-cidr=10.244.0.0/16

# kubectl access for the current user
mkdir -p $HOME/.kube && cp /etc/kubernetes/admin.conf $HOME/.kube/config

# install the CNI, the manifest comes from the question or the CNI documentation
kubectl apply -f <cni-manifest.yaml>

# join command for a new node, the token expires after 24 hours
kubeadm token create --print-join-command

# run the join command on the worker, then check from the control plane
kubectl get nodes
```

For a [high availability](https://kubernetes.io/docs/setup/production-environment/tools/kubeadm/high-availability/) control plane, `kubeadm init` gets a load balancer address and uploads the certificates, and the other control plane nodes join with the certificate key.

```bash
# first control plane node, behind a load balancer
kubeadm init --control-plane-endpoint "lb.example.com:6443" --upload-certs

# another control plane node, token, hash, and key come from the init output
kubeadm join lb.example.com:6443 --token <token> --discovery-token-ca-cert-hash sha256:<hash> --control-plane --certificate-key <key>
```

[Upgrades](https://kubernetes.io/docs/tasks/administer-cluster/kubeadm/kubeadm-upgrade/) go one minor version at a time, control plane first, then each worker. The package manager holds the Kubernetes packages, so unhold, install the exact version, and hold again.

```bash
# control plane node, upgrade kubeadm first
apt-mark unhold kubeadm && apt-get update && apt-get install -y kubeadm=1.37.1-1.1 && apt-mark hold kubeadm

# shows the target versions
kubeadm upgrade plan

# first control plane node, other control plane nodes and workers run kubeadm upgrade node
kubeadm upgrade apply v1.37.1

# evict the pods before touching the kubelet
kubectl drain cp01 --ignore-daemonsets --delete-emptydir-data

# upgrade the kubelet and kubectl, then restart the kubelet
apt-mark unhold kubelet kubectl && apt-get install -y kubelet=1.37.1-1.1 kubectl=1.37.1-1.1 && apt-mark hold kubelet kubectl
systemctl daemon-reload && systemctl restart kubelet

# put the node back
kubectl uncordon cp01
```

**etcd** holds the whole cluster state, so a [backup](https://kubernetes.io/docs/tasks/administer-cluster/configure-upgrade-etcd/) is a snapshot taken with `etcdctl` and the etcd certificates. A restore writes the snapshot to a new data directory, and the etcd static pod manifest is changed to point to it.

```bash
# the endpoint and certificate paths are in the etcd manifest
grep -E "listen-client|cert-file|key-file|trusted-ca" /etc/kubernetes/manifests/etcd.yaml

# snapshot with the four flags
ETCDCTL_API=3 etcdctl snapshot save /opt/backup.db \
  --endpoints=https://127.0.0.1:2379 \
  --cacert=/etc/kubernetes/pki/etcd/ca.crt \
  --cert=/etc/kubernetes/pki/etcd/server.crt \
  --key=/etc/kubernetes/pki/etcd/server.key

# check the snapshot
etcdutl snapshot status /opt/backup.db

# restore into a new directory
etcdutl snapshot restore /opt/backup.db --data-dir=/var/lib/etcd-restored

# point the hostPath of the etcd-data volume to /var/lib/etcd-restored, the kubelet restarts etcd
vim /etc/kubernetes/manifests/etcd.yaml
```

[RBAC](https://kubernetes.io/docs/reference/access-authn-authz/rbac/) grants access with Roles and ClusterRoles bound to users, groups, or ServiceAccounts, and all four have `create` commands. A new user needs a client certificate, which has no `create` command. Copy the CertificateSigningRequest from [Certificate Signing Requests](https://kubernetes.io/docs/reference/access-authn-authz/certificate-signing-requests/), set `signerName: kubernetes.io/kube-apiserver-client` and `usages: ["client auth"]`, and paste the base64 request.

```bash
# Role and binding in a namespace
kubectl create role pod-reader --verb=get,list,watch --resource=pods -n shop
kubectl create rolebinding jane-read --role=pod-reader --user=jane -n shop

# ClusterRole and binding for the whole cluster
kubectl create clusterrole node-reader --verb=get,list --resource=nodes
kubectl create clusterrolebinding jane-nodes --clusterrole=node-reader --user=jane

# check what a user can do
kubectl auth can-i list pods --as=jane -n shop

# key and certificate request for the user, the CN is the user name
openssl genrsa -out jane.key 2048
openssl req -new -key jane.key -out jane.csr -subj "/CN=jane"

# value of the request field in the CSR YAML
base64 -w0 jane.csr

# approve it and extract the signed certificate
kubectl certificate approve jane
kubectl get csr jane -o jsonpath='{.status.certificate}' | base64 -d > jane.crt

# add the user to the kubeconfig
kubectl config set-credentials jane --client-certificate=jane.crt --client-key=jane.key --embed-certs=true
kubectl config set-context jane --cluster=kubernetes --user=jane
```

[Helm](https://helm.sh/docs/) and [Kustomize](https://kubectl.docs.kubernetes.io/references/kustomize/) install cluster components with the commands in the [CKAD revision](/blog/2026/2026-12-22-ckad-revision.md). A [CRD](https://kubernetes.io/docs/concepts/extend-kubernetes/api-extension/custom-resources/) adds a kind to the API and an operator acts on it, and the CNI, CSI, and CRI interfaces plug in networking, storage, and runtimes.

```bash
# custom kinds and the fields of one of them
kubectl get crd
kubectl explain crontab.spec

# CNI configuration and binaries on the node
ls /etc/cni/net.d /opt/cni/bin

# CSI drivers and the container runtime in use
kubectl get csidrivers
crictl info | head -20
```

**Exam Cue**

| Exam cue | What to remember |
| --- | --- |
| Control plane manifests | `/etc/kubernetes/manifests` |
| Cluster certificates | `/etc/kubernetes/pki` |
| Node stays `NotReady` after join | No CNI installed, or the kubelet is down |
| Print a join command | `kubeadm token create --print-join-command` |
| HA control plane | `kubeadm init --control-plane-endpoint ... --upload-certs`, join with `--control-plane --certificate-key` |
| Upgrade path | One minor version at a time, 1.36 to 1.37 |
| Upgrade order | Control plane first, then workers |
| First control plane node | `kubeadm upgrade plan`, then `kubeadm upgrade apply v1.37.x` |
| Other nodes | `kubeadm upgrade node` |
| Before upgrading the kubelet | `kubectl drain <node> --ignore-daemonsets` |
| etcd backup flags | `--endpoints`, `--cacert`, `--cert`, `--key`, paths in the etcd manifest |
| etcd restore | `etcdutl snapshot restore --data-dir`, then update the manifest's `hostPath` |
| Certificate expiry | `kubeadm certs check-expiration` |
| Role and binding | `kubectl create role` and `kubectl create rolebinding` |
| User permission check | `kubectl auth can-i <verb> <resource> --as=<user>` |
| Certificate for a new user | `openssl`, CSR YAML from the docs, `kubectl certificate approve` |

(cka-workloads)=
## Workloads and Scheduling (15%)

> *The Scheduler Filters Nodes by Requests, Taints, and Affinity*

Workloads and scheduling is running applications and controlling where they land. Deployments, rollouts, ConfigMaps, and Secrets have their commands in the [CKAD revision](/blog/2026/2026-12-22-ckad-revision.md). The CKA adds the [kube-scheduler](https://kubernetes.io/docs/concepts/scheduling-eviction/kube-scheduler/), which filters out the nodes that can't fit a pod and scores the rest.

A node is filtered out when it lacks the requested CPU or memory, carries a [taint](https://kubernetes.io/docs/concepts/scheduling-eviction/taint-and-toleration/) the pod doesn't tolerate, or doesn't match the pod's `nodeSelector` or [node affinity](https://kubernetes.io/docs/tasks/configure-pod-container/assign-pods-nodes-using-node-affinity/). Taints and labels have commands, and the pod side has no flag.

```bash
# taint a node, a trailing - removes it
kubectl taint nodes node01 dedicated=gpu:NoSchedule
kubectl taint nodes node01 dedicated=gpu:NoSchedule-

# label a node, then check the labels
kubectl label nodes node01 disktype=ssd
kubectl get nodes --show-labels

# taints and allocated resources of a node
kubectl describe node node01 | grep -E "Taints|Allocated" -A5

# pod YAML, then add nodeSelector, affinity, or tolerations
kubectl run web --image=nginx --dry-run=client -o yaml > pod.yaml

# which node each pod landed on
kubectl get pods -o wide
```

Affinity and tolerations have no flag, so copy them from the pages linked above and edit the keys and values.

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

A pod with `nodeName` set skips the scheduler. A [static pod](https://kubernetes.io/docs/tasks/configure-pod-container/static-pod/) is created by the kubelet from a manifest file, so the fastest way is to generate the YAML straight into the manifest directory. A [PriorityClass](https://kubernetes.io/docs/concepts/scheduling-eviction/pod-priority-preemption/) lets important pods evict less important ones when the cluster is full.

```bash
# the directory the kubelet watches
grep staticPodPath /var/lib/kubelet/config.yaml

# static pod, the node name is appended to the pod name
kubectl run static-web --image=nginx --dry-run=client -o yaml > /etc/kubernetes/manifests/static-web.yaml

# PriorityClass, then priorityClassName in the pod spec
kubectl create priorityclass high --value=1000000 --description="critical apps"

# make a node unschedulable, drain also evicts the pods
kubectl cordon node01
kubectl drain node01 --ignore-daemonsets --delete-emptydir-data
kubectl uncordon node01
```

The [HorizontalPodAutoscaler](https://kubernetes.io/docs/tasks/run-application/horizontal-pod-autoscale-walkthrough/) scales replicas from metrics-server data, and it only works when the pods declare CPU requests.

```bash
# scale between 2 and 10 replicas at 70% of the CPU request
kubectl autoscale deployment web --cpu-percent=70 --min=2 --max=10

# current and target usage
kubectl get hpa

# requests and limits for a Deployment
kubectl set resources deployment web --requests=cpu=250m,memory=128Mi --limits=memory=256Mi
```

**Exam Cue**

| Exam cue | What to remember |
| --- | --- |
| Pod stuck in `Pending` | No node fits. Check requests, taints, selectors, and PVCs with `kubectl describe pod` |
| Taint a node | `kubectl taint nodes node1 key=value:NoSchedule` |
| Remove a taint | Same command with a trailing `-` |
| Toleration effect | Allows scheduling, doesn't force it |
| Force a node | `nodeSelector` or required node affinity |
| Skip the scheduler | `spec.nodeName` |
| Control plane taint | `node-role.kubernetes.io/control-plane:NoSchedule` |
| Static pod | `kubectl run ... --dry-run=client -o yaml > <staticPodPath>/x.yaml` |
| Static pod path | `staticPodPath` in `/var/lib/kubelet/config.yaml` |
| Preemption | `kubectl create priorityclass`, higher `value` wins |
| Autoscale a Deployment | `kubectl autoscale deployment web --cpu-percent=70 --min=2 --max=10` |
| HPA shows `<unknown>` | No metrics-server, or the pods have no CPU request |
| Mark a node unschedulable | `kubectl cordon`, and `drain` also evicts the pods |

(cka-networking)=
## Services and Networking (20%)

> *CoreDNS Names the Service, and kube-proxy Makes Its IP Reach a Pod*

Services and networking is how pods reach each other and how traffic reaches them from outside. Every pod gets an IP from the CNI plugin, a [Service](https://kubernetes.io/docs/concepts/services-networking/service/) gives a group of pods a stable virtual IP, [CoreDNS](https://kubernetes.io/docs/concepts/services-networking/dns-pod-service/) gives it a name, and kube-proxy programs the node so that IP reaches a pod.

```bash
# pod and node IPs
kubectl get pods -A -o wide
kubectl get nodes -o wide

# service CIDR and pod CIDR, set on the control plane components
grep service-cluster-ip-range /etc/kubernetes/manifests/kube-apiserver.yaml
grep cluster-cidr /etc/kubernetes/manifests/kube-controller-manager.yaml

# kube-proxy mode, empty means iptables
kubectl -n kube-system get cm kube-proxy -o yaml | grep mode

# rules kube-proxy wrote for a Service
iptables-save | grep web
```

**ClusterIP** is the default and internal, **NodePort** opens a port on every node, and **LoadBalancer** asks the cloud for an external IP. A headless Service (`clusterIP: None`) returns the pod IPs directly from DNS, and a Service without a selector needs its EndpointSlices created by hand.

```bash
# Service for a Deployment, the selector is copied from it
kubectl expose deployment web --port=80 --target-port=8080

# NodePort with a fixed port
kubectl create service nodeport web --tcp=80:8080 --node-port=30080

# headless Service
kubectl create service clusterip web-headless --clusterip=None --tcp=80:8080

# empty endpoints mean the selector matches no pod
kubectl get endpointslices
kubectl describe service web

# DNS test, busybox 1.28 has a working nslookup
kubectl run tmp --image=busybox:1.28 --rm -it --restart=Never -- nslookup web.shop.svc.cluster.local

# CoreDNS configuration and restart
kubectl -n kube-system get cm coredns -o yaml
kubectl -n kube-system rollout restart deployment coredns
```

An [Ingress](https://kubernetes.io/docs/concepts/services-networking/ingress/) routes HTTP by host and path with an ingress controller, and `kubectl create ingress web --class=nginx --rule="shop.example.com/*=web:80"` writes it in one line. The [Gateway API](https://gateway-api.sigs.k8s.io/) is its successor and has no `create` command, so copy the Gateway and HTTPRoute from the [HTTP routing guide](https://gateway-api.sigs.k8s.io/guides/http-routing/) and edit the names. The operator owns the Gateway, with listeners and TLS, and the application team owns the HTTPRoute, with hostnames, paths, and backends.

```yaml
apiVersion: gateway.networking.k8s.io/v1
kind: Gateway
metadata:
  name: public-gw
  namespace: infra
spec:
  gatewayClassName: nginx              # kubectl get gatewayclass
  listeners:
    - name: https
      protocol: HTTPS
      port: 443
      hostname: shop.example.com
      tls:
        mode: Terminate
        certificateRefs:
          - name: shop-tls             # a kubernetes.io/tls Secret
      allowedRoutes:
        namespaces:
          from: All                    # routes from any namespace can attach
---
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

```bash
# what exists and whether the route was accepted
kubectl get gatewayclass,gateway,httproute -A
kubectl describe httproute web -n shop
```

A [NetworkPolicy](https://kubernetes.io/docs/concepts/services-networking/network-policies/) restricts pod traffic by label, namespace, and IP block, and works only with a CNI that enforces it. It has no `create` command, so copy the example from the page and use the YAML in the [CKAD revision](/blog/2026/2026-12-22-ckad-revision.md) as a base.

**Exam Cue**

| Exam cue | What to remember |
| --- | --- |
| Service DNS | `<service>.<namespace>.svc.cluster.local` |
| Pod DNS | `10-244-1-5.<namespace>.pod.cluster.local` |
| DNS test | `kubectl run tmp --image=busybox:1.28 --rm -it --restart=Never -- nslookup web` |
| DNS config of the cluster | CoreDNS `Corefile` in a ConfigMap in `kube-system` |
| Headless Service | `kubectl create service clusterip x --clusterip=None --tcp=80:80` |
| Service with no endpoints | `kubectl get endpointslices`, the selector matches no pod |
| Service CIDR | `--service-cluster-ip-range` on the kube-apiserver |
| Pod CIDR | `--cluster-cidr` on the kube-controller-manager, or the CNI config |
| CNI configuration | `/etc/cni/net.d`, binaries in `/opt/cni/bin` |
| kube-proxy modes | `iptables` (default) or `ipvs` |
| Ingress in one line | `kubectl create ingress web --class=nginx --rule="host/path*=svc:port"` |
| Gateway API roles | GatewayClass and Gateway for operators. HTTPRoute for app teams |
| Gateway API YAML | Copy from the HTTP routing guide |
| Traffic split | `backendRefs` with `weight` |
| Policy has no effect | The CNI doesn't enforce NetworkPolicies, such as Flannel |

(cka-storage)=
## Storage (10%)

> *A StorageClass Creates the Volume When the Claim Asks for It*

Storage in Kubernetes is giving pods data that outlives them. A [PersistentVolume](https://kubernetes.io/docs/concepts/storage/persistent-volumes/) (PV) is a piece of storage in the cluster, a PersistentVolumeClaim (PVC) is a request for one, and a pod mounts the claim. A [StorageClass](https://kubernetes.io/docs/concepts/storage/storage-classes/) creates PVs on demand, so nobody pre-creates them. None of the three has a `create` command, so copy them from the documentation and edit the name, size, and class.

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

```bash
# volumes, claims, and classes, Bound means the claim found a volume
kubectl get pv,pvc,sc

# why a claim is Pending
kubectl describe pvc data

# make a class the default
kubectl patch storageclass fast -p '{"metadata":{"annotations":{"storageclass.kubernetes.io/is-default-class":"true"}}}'

# grow a claim, needs allowVolumeExpansion on the class
kubectl patch pvc data -p '{"spec":{"resources":{"requests":{"storage":"20Gi"}}}}'

# keep the data after the claim is deleted
kubectl patch pv pv-data -p '{"spec":{"persistentVolumeReclaimPolicy":"Retain"}}'
```

**Exam Cue**

| Exam cue | What to remember |
| --- | --- |
| PV, PVC, StorageClass YAML | Copy from the Persistent Volumes and Storage Classes pages |
| PVC stuck in `Pending` | `kubectl describe pvc`, no matching PV, wrong class, or `WaitForFirstConsumer` with no pod yet |
| Access modes | `ReadWriteOnce`, `ReadOnlyMany`, `ReadWriteMany`, `ReadWriteOncePod` |
| One node versus one pod | `ReadWriteOnce` versus `ReadWriteOncePod` |
| Reclaim policies | `Retain` and `Delete` (`Recycle` is deprecated) |
| Static PV default | `Retain` |
| Dynamic PV default | `Delete`, from the StorageClass |
| Grow a PVC | `allowVolumeExpansion: true`, then `kubectl patch pvc` with the new size |
| Default StorageClass | Annotation `storageclass.kubernetes.io/is-default-class: "true"` |
| Node-local path | `hostPath`, for tests only |

(cka-troubleshooting)=
## Troubleshooting (30%)

> *Start at the Kubelet, Then the Static Pods, Then the Workload*

Troubleshooting is the largest domain, and it means finding why a node, a control plane component, a workload, or a Service doesn't work, and fixing it fast. The exam breaks something on purpose, such as a wrong flag in a static pod manifest, a stopped kubelet, or a Service with the wrong selector. My Killer Shell result was 37 out of 73, which showed how much faster I needed to be in this domain.

A node goes `NotReady` when its **kubelet** stops reporting. On the node, `systemctl status kubelet` and `journalctl -u kubelet` show why, usually a wrong path or option in `/var/lib/kubelet/config.yaml` or a missing certificate. Fix it, then `systemctl daemon-reload` and `systemctl restart kubelet` bring it back.

```bash
# which node is NotReady and why
kubectl get nodes
kubectl describe node node01 | grep -A10 Conditions

# on the node, the kubelet state and its last errors
ssh node01
systemctl status kubelet
journalctl -u kubelet --no-pager | tail -30

# the unit, its flags, and its configuration
systemctl cat kubelet
cat /var/lib/kubelet/kubeadm-flags.env /var/lib/kubelet/config.yaml

# apply the fix
systemctl daemon-reload && systemctl restart kubelet
```

The control plane components are static pods, so when the kube-apiserver is down, `kubectl` stops working. Then you work on the node, with `crictl` for the containers, logs under `/var/log/pods`, and the manifests in `/etc/kubernetes/manifests`. The kubelet recreates a static pod a few seconds after its manifest is saved.

```bash
# control plane pods and their logs, while the API still answers
kubectl -n kube-system get pods
kubectl -n kube-system logs kube-apiserver-cp01

# with the API down, containers straight from the runtime
crictl ps -a
crictl logs <container-id>
ls /var/log/pods

# a wrong flag, path, or image in the manifest is the usual break
vim /etc/kubernetes/manifests/kube-apiserver.yaml

# expired certificates
kubeadm certs check-expiration
kubeadm certs renew all
```

For workloads, `kubectl describe` and the events explain `Pending`, `ImagePullBackOff`, and `CrashLoopBackOff`, and `kubectl logs --previous` shows the crashed container. A `Pending` pod with no events points to a stopped kube-scheduler, and a Deployment that doesn't scale points to the kube-controller-manager.

```bash
# why a pod doesn't run
kubectl describe pod web
kubectl get events --sort-by=.lastTimestamp

# logs of the crashed container and of a specific one
kubectl logs web --previous
kubectl logs web -c app

# everything that isn't running
kubectl get pods -A --field-selector=status.phase!=Running

# shell on a node through the API, the host filesystem is under /host
kubectl debug node/node01 -it --image=busybox

# CPU and memory, needs the metrics-server
kubectl top nodes
kubectl top pods -A --sort-by=memory
```

For Services, the order is endpoints, selector, `targetPort`, then DNS, as in [Debug Services](https://kubernetes.io/docs/tasks/debug/debug-application/debug-service/).

```bash
# no endpoints means the selector matches no pod
kubectl get endpointslices
kubectl get pods --show-labels

# DNS and connectivity from inside the cluster
kubectl run tmp --image=busybox:1.28 --rm -it --restart=Never -- nslookup web
kubectl run tmp --image=busybox --rm -it --restart=Never -- wget -qO- -T 2 web:80

# CoreDNS itself
kubectl -n kube-system get pods -l k8s-app=kube-dns
```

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
| Expired certificates | `kubeadm certs check-expiration`, then `kubeadm certs renew all` |
| Service unreachable | `kubectl get endpointslices`, check the selector and `targetPort` |
| DNS fails | CoreDNS pods and the `kube-dns` Service in `kube-system` |
| Resource usage | `kubectl top nodes`, `kubectl top pods`, needs metrics-server |
| Events in order | `kubectl get events --sort-by=.lastTimestamp` |
| Shell on a node | `kubectl debug node/<node> -it --image=busybox` |

(cka-cli-cheatsheet)=
## Extra: CKA Node Cheatsheet

The commands that run on the node, outside `kubectl`, and the kinds that have no `create` command. The context switch, `$x`, and `kubectl explain` from the [CKAD revision](/blog/2026/2026-12-22-ckad-revision.md) apply here too.

```bash
# most tasks say which node to fix, then become root for systemctl and manifests
ssh node01
sudo -i

# is the kubelet running, and why it isn't
systemctl status kubelet
journalctl -u kubelet -f

# after a fix
systemctl daemon-reload && systemctl restart kubelet

# every container, including exited ones, and logs when the API is down
crictl ps -a
crictl logs <container-id>

# certificate details
openssl x509 -in /etc/kubernetes/pki/apiserver.crt -noout -text
```

| Kind | Fastest path |
| --- | --- |
| StorageClass, PV, PVC | [Storage Classes](https://kubernetes.io/docs/concepts/storage/storage-classes/) and [Persistent Volumes](https://kubernetes.io/docs/concepts/storage/persistent-volumes/) |
| Gateway and HTTPRoute | [Gateway API HTTP routing guide](https://gateway-api.sigs.k8s.io/guides/http-routing/) |
| NetworkPolicy | [NetworkPolicy resource example](https://kubernetes.io/docs/concepts/services-networking/network-policies/#networkpolicy-resource) |
| CertificateSigningRequest | [Certificate Signing Requests](https://kubernetes.io/docs/reference/access-authn-authz/certificate-signing-requests/) |
| Node affinity | [Assign Pods to Nodes using Node Affinity](https://kubernetes.io/docs/tasks/configure-pod-container/assign-pods-nodes-using-node-affinity/) |
| Taints and tolerations | [Taints and Tolerations](https://kubernetes.io/docs/concepts/scheduling-eviction/taint-and-toleration/) |
| Static pod | `kubectl run ... --dry-run=client -o yaml` into the `staticPodPath` |
| Upgrade steps | [Upgrading kubeadm clusters](https://kubernetes.io/docs/tasks/administer-cluster/kubeadm/kubeadm-upgrade/) |

## References

- [Certified Kubernetes Administrator (CKA) (Linux Foundation)](https://training.linuxfoundation.org/certification/certified-kubernetes-administrator-cka/)
- [Certified Kubernetes Administrator (CKA) (KodeKloud)](https://notes.kodekloud.com/docs/Certified-Kubernetes-Administrator-CKA/index)
- [Ultimate CKA Mock Exam Series (KodeKloud)](https://notes.kodekloud.com/docs/Ultimate-Certified-Kubernetes-Administrator-CKA-Mock-Exam-Series/index)
- [KodeKloud Notes MCP Server (KodeKloud)](https://notes.kodekloud.com/mcp)
- [Upgrading kubeadm Clusters (Kubernetes)](https://kubernetes.io/docs/tasks/administer-cluster/kubeadm/kubeadm-upgrade/)
- [Highly Available Topology with kubeadm (Kubernetes)](https://kubernetes.io/docs/setup/production-environment/tools/kubeadm/high-availability/)
- [Operating etcd Clusters for Kubernetes (Kubernetes)](https://kubernetes.io/docs/tasks/administer-cluster/configure-upgrade-etcd/)
- [Certificate Signing Requests (Kubernetes)](https://kubernetes.io/docs/reference/access-authn-authz/certificate-signing-requests/)
- [Assigning Pods to Nodes (Kubernetes)](https://kubernetes.io/docs/concepts/scheduling-eviction/assign-pod-node/)
- [Taints and Tolerations (Kubernetes)](https://kubernetes.io/docs/concepts/scheduling-eviction/taint-and-toleration/)
- [Horizontal Pod Autoscaler Walkthrough (Kubernetes)](https://kubernetes.io/docs/tasks/run-application/horizontal-pod-autoscale-walkthrough/)
- [DNS for Services and Pods (Kubernetes)](https://kubernetes.io/docs/concepts/services-networking/dns-pod-service/)
- [HTTP Routing (Kubernetes SIG Network)](https://gateway-api.sigs.k8s.io/guides/http-routing/)
- [Persistent Volumes (Kubernetes)](https://kubernetes.io/docs/concepts/storage/persistent-volumes/)
- [Troubleshooting Clusters (Kubernetes)](https://kubernetes.io/docs/tasks/debug/debug-cluster/)
- [Debug Services (Kubernetes)](https://kubernetes.io/docs/tasks/debug/debug-application/debug-service/)
- [Debugging Kubernetes Nodes With crictl (Kubernetes)](https://kubernetes.io/docs/tasks/debug/debug-cluster/crictl/)
- [Debugging a Node With kubectl debug (Kubernetes)](https://kubernetes.io/docs/tasks/debug/debug-cluster/kubectl-node-debug/)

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
      "description": "My revision notes for the Certified Kubernetes Administrator (CKA) exam, one section per domain, with the fastest kubectl, kubeadm, and node commands for each task, from etcd backups to fixing a broken control plane.",
      "datePublished": "2026-12-23",
      "inLanguage": "en",
      "url": "https://carlosneto.dev/blog/2026/2026-12-23-cka-revision/",
      "mainEntityOfPage": "https://carlosneto.dev/blog/2026/2026-12-23-cka-revision/",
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
