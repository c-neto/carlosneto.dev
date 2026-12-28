---
tags: kubernetes, cncf, kubestronaut, certification, exam-revision
date: "2026-12-23"
author: Carlos Neto
title: "CKA Exam Revision: Certified Kubernetes Administrator"
card: "Knowing how to fix it isn't enough on the CKA. You need to fix it fast."
description: "My revision notes for the Certified Kubernetes Administrator (CKA) exam, with the theory behind each type of task and the fastest kubectl, kubeadm, and node commands to solve it, from etcd backups to fixing a broken control plane."
myst:
  html_meta:
    description: "My revision notes for the Certified Kubernetes Administrator (CKA) exam, with the theory behind each type of task and the fastest kubectl, kubeadm, and node commands to solve it, from etcd backups to fixing a broken control plane."
og:title: "CKA Exam Revision: Certified Kubernetes Administrator"
og:description: "My revision notes for the Certified Kubernetes Administrator (CKA) exam, with the theory behind each type of task and the fastest kubectl, kubeadm, and node commands to solve it, from etcd backups to fixing a broken control plane."
---

*__Publication Date:__ 2026/12/23*

---

# CKA Exam Revision: Certified Kubernetes Administrator

This blog post covers my revision for the Certified Kubernetes Administrator (CKA) exam, organized by domain, with the theory that each task depends on, an animated diagram of it, the tasks the exam asks solved with the fastest command or documentation example, and a cheat sheet of exam cues for each domain.

> _This post assumes the aliases and Vim techniques described in [Vim for Kubernetes Certification Exams (CKA, CKAD & CKS)](/blog/2026/2026-07-15-vim-kubernetes-exams.md) and [Workstation Setup for Kubernetes Exams (CKA, CKAD & CKS)](/blog/2026/2026-07-09-workstation-setup-kubernetes-exams.md)._

```{toc}
```

(cka-architecture)=
## Cluster Architecture, Installation and Configuration (25%)

> *kubeadm Builds and Upgrades the Cluster One Minor Version at a Time*

This domain is about building a cluster, keeping it up to date, and controlling who can use it. [kubeadm](https://kubernetes.io/docs/reference/setup-tools/kubeadm/) does the first two. `kubeadm init` creates the control plane, and `kubeadm join` adds nodes with a token. A CNI plugin has to be installed before pods get a network and nodes turn `Ready`.

**[Control plane](https://kubernetes.io/docs/concepts/overview/components/#control-plane-components)**: its components run as static pods, from the manifests in `/etc/kubernetes/manifests`, with certificates in `/etc/kubernetes/pki` that kubeadm issues for one year. A [high availability](https://kubernetes.io/docs/setup/production-environment/tools/kubeadm/high-availability/) control plane has more than one node behind a load balancer.

**[Upgrade](https://kubernetes.io/docs/tasks/administer-cluster/kubeadm/kubeadm-upgrade/)**: it goes one minor version at a time, control plane first, then each worker. A node that isn't in the cluster yet has nothing to upgrade. It only needs the packages at the control plane's version before joining.

**[etcd](https://kubernetes.io/docs/tasks/administer-cluster/configure-upgrade-etcd/)**: it holds the whole cluster state, so a backup of the cluster is a snapshot of etcd. A restore writes the snapshot to a new data directory, and the etcd manifest is changed to point to it.

**[kubeconfig](https://kubernetes.io/docs/concepts/configuration/organize-cluster-access-kubeconfig/)**: it lists clusters, users, and the contexts that pair them. The certificates of a user can be inside the file, base64 encoded.

**[RBAC](https://kubernetes.io/docs/reference/access-authn-authz/rbac/)**: it grants access with Roles and ClusterRoles bound to users, groups, or ServiceAccounts. A Role with a ClusterRoleBinding isn't possible, while a ClusterRole with a RoleBinding grants it in one namespace only.

**[CertificateSigningRequest](https://kubernetes.io/docs/reference/access-authn-authz/certificate-signing-requests/)**: it's how a new user gets a client certificate signed by the cluster. Kubernetes has no object for users, so the CN of the certificate is the user name in RBAC.

A pod has an identity too. It reaches the API through the `kubernetes.default` Service, and its [ServiceAccount](https://kubernetes.io/docs/concepts/security/service-accounts/) token and the cluster CA are mounted under `/var/run/secrets/kubernetes.io/serviceaccount`. Without the token, the request is `system:anonymous` and gets a 403.

**[CRD](https://kubernetes.io/docs/concepts/extend-kubernetes/api-extension/custom-resources/)**: it adds a kind to the API, and an operator acts on it. The CNI, CSI, and CRI interfaces extend the cluster in another way. They plug in networking, storage, and runtimes.

[Kustomize](https://kubernetes.io/docs/tasks/manage-kubernetes-objects/kustomization/) builds YAML from a base plus overlays, such as `staging` and `prod`, that patch it. A resource added to the base reaches every overlay. Kustomize keeps no state, so a resource removed from the files stays in the cluster until deleted by hand.

**Draw It For Me**

```{animation} /_static/2026/2026-12-23/cka-revision-architecture/
Animated revision of the Cluster Architecture, Installation and Configuration domain, with the nodes, the files, or the objects in the middle and a box with what to remember below. kubeadm init creates the control plane, join adds nodes, and the CNI makes them Ready. The control plane runs as static pods, and kubeadm issues its certificates for one year. A high availability control plane has more than one node behind a load balancer. An upgrade goes one minor version at a time, the control plane first, then each worker. A backup of the cluster is a snapshot of etcd, and a restore goes to a new directory. A kubeconfig has clusters, users, and the contexts that pair them. The binding decides where the permissions of a role apply. A CertificateSigningRequest gives a new user a certificate signed by the cluster. A pod reaches the API with the token of its ServiceAccount. A CRD adds a kind to the API, and CNI, CSI, and CRI plug in the network, storage, and runtime. Kustomize builds each overlay from the base, and it keeps no state.
```

**» Task: Read contexts and credentials from a kubeconfig**

`kubectl config` reads any file with `--kubeconfig`, and `--raw` shows the certificate data that `view` hides.

```bash
# context names, one per line
k config get-contexts -o name --kubeconfig /opt/kubeconfig > /opt/contexts

# the current context
k config current-context --kubeconfig /opt/kubeconfig > /opt/current-context

# one user's client certificate, decoded
k config view --raw --kubeconfig /opt/kubeconfig -o jsonpath='{.users[?(@.name=="dev-user")].user.client-certificate-data}' | base64 -d > /opt/cert
```

**» Task: Install a cluster or add a node with kubeadm**

Run `kubeadm init` on the first node, copy the kubeconfig, and install the CNI. To add a node, print a join command with a new token and run it there.

```bash
# first control plane node, the pod CIDR must match the CNI
kubeadm init --pod-network-cidr=10.244.0.0/16

# kubectl access for the current user
mkdir -p $HOME/.kube && cp /etc/kubernetes/admin.conf $HOME/.kube/config

# install the CNI, the manifest comes from the question or the CNI documentation
k apply -f <cni-manifest.yaml>

# on the control plane, a join command with a new token that expires after 24 hours
kubeadm token create --print-join-command

# on the new node, as root, run the printed command, then check from the control plane
kubeadm join 192.0.2.10:6443 --token <token> --discovery-token-ca-cert-hash sha256:<hash>
k get nodes
```

For a high availability control plane, `kubeadm init` gets the load balancer address and uploads the certificates, and the other control plane nodes join with the certificate key.

```bash
# first control plane node, behind a load balancer
kubeadm init --control-plane-endpoint "lb.example.com:6443" --upload-certs

# another control plane node, token, hash, and key come from the init output
kubeadm join lb.example.com:6443 --token <token> --discovery-token-ca-cert-hash sha256:<hash> --control-plane --certificate-key <key>
```

**» Task: Upgrade the cluster, or bring a node to the control plane's version and join it**

The steps are in [Upgrading kubeadm clusters](https://kubernetes.io/docs/tasks/administer-cluster/kubeadm/kubeadm-upgrade/). The package manager holds the Kubernetes packages, so unhold, install the exact version, and hold again.

For a node that isn't in the cluster yet, `kubeadm upgrade node` fails without `/etc/kubernetes/kubelet.conf`. Install the kubelet and kubectl at the control plane's exact version, then join it.

```bash
# the control plane's version, the target for every node
k get nodes

# control plane node, upgrade kubeadm first
apt-mark unhold kubeadm && apt-get update && apt-get install -y kubeadm=1.37.1-1.1 && apt-mark hold kubeadm

# shows the target versions
kubeadm upgrade plan

# first control plane node, other control plane nodes and workers run kubeadm upgrade node
kubeadm upgrade apply v1.37.1

# evict the pods before touching the kubelet
k drain cp01 --ignore-daemonsets --delete-emptydir-data

# the exact versions the repository has
apt-cache madison kubelet | grep 1.37

# upgrade the kubelet and kubectl, then restart the kubelet
apt-mark unhold kubelet kubectl && apt-get install -y kubelet=1.37.1-1.1 kubectl=1.37.1-1.1 && apt-mark hold kubelet kubectl
systemctl daemon-reload && systemctl restart kubelet

# put the node back
k uncordon cp01
```

**» Task: Back up etcd, or report how it's configured**

`etcdctl` needs the endpoint and the etcd certificates, and all of them are in the etcd manifest. The same manifest answers questions about etcd itself, such as where the server key is and whether client certificates are required.

```bash
# endpoint, certificates, key, and --client-cert-auth, all in the etcd manifest
grep -E "listen-client|cert-file|key-file|trusted-ca|client-cert-auth" /etc/kubernetes/manifests/etcd.yaml

# server certificate expiry
openssl x509 -noout -enddate -in /etc/kubernetes/pki/etcd/server.crt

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

**» Task: Check and renew the cluster certificates**

`openssl` reads the date from one file and `kubeadm certs` shows all of them, and both must agree. The renew command is `kubeadm certs renew` with the certificate name, as in [Certificate Management with kubeadm](https://kubernetes.io/docs/tasks/administer-cluster/kubeadm/kubeadm-certs/).

```bash
# expiry of the kube-apiserver server certificate
openssl x509 -noout -enddate -in /etc/kubernetes/pki/apiserver.crt

# every certificate kubeadm manages, with its expiry
kubeadm certs check-expiration

# renew one certificate, or all
kubeadm certs renew apiserver
kubeadm certs renew all
```

**» Task: Give a ServiceAccount or a user permissions with RBAC**

The two roles and the two bindings have `create` commands. Test one permission that you granted and one that you didn't.

```bash
# ServiceAccount, Role, and RoleBinding that only create Secrets and ConfigMaps
k create serviceaccount processor -n shop
k create role processor --verb=create --resource=secrets,configmaps -n shop
k create rolebinding processor --role=processor --serviceaccount=shop:processor -n shop

# yes for what was granted, no for anything else
k auth can-i create secrets --as=system:serviceaccount:shop:processor -n shop
k auth can-i get secrets --as=system:serviceaccount:shop:processor -n shop

# ClusterRole and binding for the whole cluster
k create clusterrole node-reader --verb=get,list --resource=nodes
k create clusterrolebinding jane-nodes --clusterrole=node-reader --user=jane
```

The request of a new user has no `create` command. Copy the CertificateSigningRequest from [Certificate Signing Requests](https://kubernetes.io/docs/reference/access-authn-authz/certificate-signing-requests/), set `signerName: kubernetes.io/kube-apiserver-client` and `usages: ["client auth"]`, and paste the base64 request.

```bash
# key and certificate request for the user, the CN is the user name
openssl genrsa -out jane.key 2048
openssl req -new -key jane.key -out jane.csr -subj "/CN=jane"

# value of the request field in the CSR YAML
base64 -w0 jane.csr

# approve it and extract the signed certificate
k certificate approve jane
k get csr jane -o jsonpath='{.status.certificate}' | base64 -d > jane.crt

# add the user to the kubeconfig
k config set-credentials jane --client-certificate=jane.crt --client-key=jane.key --embed-certs=true
k config set-context jane --cluster=kubernetes --user=jane
```

**» Task: Call the API from inside a pod with its ServiceAccount**

Create a pod with the ServiceAccount the question names, open a shell in it, and send the token in the `Authorization` header, as in [Accessing the Kubernetes API from a Pod](https://kubernetes.io/docs/tasks/run-application/access-api-from-pod/).

```bash
# pod YAML, add namespace and serviceAccountName, then create it
k run api-client --image=nginx:1-alpine $x > pod.yaml
vim pod.yaml
k apply -f pod.yaml

# inside the pod, list the Secrets with the ServiceAccount's token
k exec -it api-client -n shop -- sh
SA=/var/run/secrets/kubernetes.io/serviceaccount
curl --cacert $SA/ca.crt -H "Authorization: Bearer $(cat $SA/token)" https://kubernetes.default/api/v1/secrets > /tmp/result.json

# copy the result out of the pod
k exec api-client -n shop -- cat /tmp/result.json > /opt/result.json
```

**» Task: Install an operator with Helm and create its custom resource**

Many charts install their CRDs only when a value says so, such as `crds.enabled=true` in [cert-manager's chart](https://cert-manager.io/docs/installation/helm/). Helm and Kustomize have more commands in the [CKAD revision](/blog/2026/2026-12-22-ckad-revision.md).

```bash
# release in its own namespace, with the CRDs
helm install cert-manager jetstack/cert-manager -n cert-manager --create-namespace --set crds.enabled=true

# the new kinds, and the fields of the one to create
k get crd | grep cert-manager
k explain clusterissuer.spec.selfSigned

# add the field the question asks for to the given YAML, then create it
vim /opt/cluster-issuer.yaml
k apply -f /opt/cluster-issuer.yaml
k get clusterissuer
```

The question can also ask which CNI, CSI, or CRI the cluster uses, and part of the answer is on the node.

```bash
# CNI configuration and binaries on the node
ls /etc/cni/net.d /opt/cni/bin

# CSI drivers and the container runtime in use
k get csidrivers
crictl info | head -20
```

**» Task: Change a Kustomize base and its overlays**

Add the new resource to the base, and put a field that differs in the overlay's patch. When you remove a resource, remove the patches that name it too, and run `kubectl delete` on the live one.

```bash
# HPA YAML to paste into the base, without the namespace
k autoscale deployment api --min=2 --max=4 --cpu=50% $x

# remove the old resource from the base and from every overlay patch that names it
vim base/api.yaml prod/api.yaml staging/api.yaml

# build to check, then compare with the cluster and apply
k kustomize prod
k kustomize prod | k diff -f -
k apply -k prod
k apply -k staging

# delete what Kustomize no longer builds
k delete configmap old-config -n api-prod
k delete configmap old-config -n api-staging
```

:::{dropdown} Exam Cue
| Exam cue | What to remember |
| --- | --- |
| Context names in a file | `kubectl config get-contexts -o name --kubeconfig <file>` |
| Certificate data in a kubeconfig | `kubectl config view --raw`, then `base64 -d` |
| Control plane manifests | `/etc/kubernetes/manifests` |
| Cluster certificates | `/etc/kubernetes/pki` |
| Node stays `NotReady` after join | No CNI installed, or the kubelet is down |
| Print a join command | `kubeadm token create --print-join-command` |
| Node not in the cluster yet | Install the kubelet at the control plane's version, then `kubeadm join` |
| HA control plane | `kubeadm init --control-plane-endpoint ... --upload-certs`, join with `--control-plane --certificate-key` |
| Upgrade path | One minor version at a time, 1.36 to 1.37 |
| Upgrade order | Control plane first, then workers |
| First control plane node | `kubeadm upgrade plan`, then `kubeadm upgrade apply v1.37.x` |
| Other nodes | `kubeadm upgrade node` |
| Before upgrading the kubelet | `kubectl drain <node> --ignore-daemonsets` |
| etcd backup flags | `--endpoints`, `--cacert`, `--cert`, `--key`, paths in the etcd manifest |
| etcd restore | `etcdutl snapshot restore --data-dir`, then update the manifest's `hostPath` |
| etcd client certificates required | `--client-cert-auth=true` in the etcd manifest |
| Certificate expiry | `openssl x509 -noout -enddate -in <crt>`, or `kubeadm certs check-expiration` |
| Renew one certificate | `kubeadm certs renew apiserver` |
| Role and binding | `kubectl create role` and `kubectl create rolebinding` |
| Role with a ClusterRoleBinding | Not possible |
| Permission check | `kubectl auth can-i <verb> <resource> --as=<user or system:serviceaccount:ns:sa>` |
| Certificate for a new user | `openssl`, CSR YAML from the docs, `kubectl certificate approve` |
| API from inside a pod | `https://kubernetes.default`, token and `ca.crt` under `/var/run/secrets/kubernetes.io/serviceaccount` |
| Chart CRDs | A value such as `crds.enabled=true` |
| Kustomize removed a resource | Delete it from the cluster by hand |
:::


(cka-workloads)=
## Workloads and Scheduling (15%)

> *The Scheduler Filters Nodes by Requests, Taints, and Affinity*

Workloads and scheduling is running applications and controlling where they land. Deployments, rollouts, ConfigMaps, and Secrets have their theory and commands in the [CKAD revision](/blog/2026/2026-12-22-ckad-revision.md), and the CKA adds the scheduler.

**[kube-scheduler](https://kubernetes.io/docs/concepts/scheduling-eviction/kube-scheduler/)**: it filters out the nodes that can't fit a pod and scores the rest. A node is filtered out when it lacks the requested CPU or memory, carries a taint the pod doesn't tolerate, or doesn't match the pod's selector or affinity. If no node is left, the pod stays `Pending`.

**[Taint and toleration](https://kubernetes.io/docs/concepts/scheduling-eviction/taint-and-toleration/)**: a taint keeps pods away from a node, and a toleration in the pod allows it there, without attracting it. The control plane carries the taint `node-role.kubernetes.io/control-plane:NoSchedule`.

**[Node affinity](https://kubernetes.io/docs/tasks/configure-pod-container/assign-pods-nodes-using-node-affinity/)**: it places pods by the labels of the node, as a hard rule or as a preference. `nodeSelector` is the simple form, with only a label match.

**[Pod anti-affinity](https://kubernetes.io/docs/concepts/scheduling-eviction/assign-pod-node/#inter-pod-affinity-and-anti-affinity)**: it places pods by the pods that already run. With `topologyKey: kubernetes.io/hostname`, two pods with the same label don't share a node. [Topology spread constraints](https://kubernetes.io/docs/concepts/scheduling-eviction/topology-spread-constraints/) do the same with `maxSkew: 1`.

**[PriorityClass](https://kubernetes.io/docs/concepts/scheduling-eviction/pod-priority-preemption/)**: it lets important pods evict less important ones when the cluster is full. **[Quality of Service](https://kubernetes.io/docs/concepts/workloads/pods/pod-qos/)** decides which pods the kubelet evicts first when the node runs out of resources.

There are three classes. **BestEffort** pods have no requests or limits and go first, **Burstable** pods have some, and **Guaranteed** pods have requests equal to limits for every container.

**[Static pod](https://kubernetes.io/docs/tasks/configure-pod-container/static-pod/)**: the kubelet creates it from a manifest file on the node, without the scheduler. A pod with `nodeName` set skips the scheduler too.

**[Controller](https://kubernetes.io/docs/concepts/workloads/controllers/)**: it creates the pods and brings them back, so it's what you scale. A StatefulSet names its pods `name-0` and `name-1`, and a DaemonSet runs one pod on each node that accepts it.

**[HorizontalPodAutoscaler](https://kubernetes.io/docs/tasks/run-application/horizontal-pod-autoscale-walkthrough/)**: it scales replicas from metrics-server data, and a target in percentage only works when the pods declare CPU requests.

**Draw It For Me**

```{animation} /_static/2026/2026-12-23/cka-revision-workloads/
Animated revision of the Workloads and Scheduling domain, with the pod or its rule on the left, the nodes on the right, and a box with what to remember below. The scheduler filters out the nodes that can't take the pod, and scores the rest. A taint keeps pods away, and a toleration allows a pod without attracting it. Node affinity places pods by the labels of the node, as a hard rule or a preference. Pod anti-affinity keeps two pods with the same label off the same node. A PriorityClass lets an important pod take the place of a less important one. The Quality of Service class decides which pods the kubelet evicts first. The kubelet creates a static pod by itself, and nodeName also skips the scheduler. The controller creates the pods and brings them back, so it's what you scale. The autoscaler adds replicas when the usage passes a percentage of the CPU request.
```

**» Task: Scale the controller behind a set of pods**

The name of the pods usually shows the kind, and `ownerReferences` names it when the name doesn't. Scale that object, not the pods.

```bash
# the kind that owns the pod
k get pod db-0 -n shop -o jsonpath='{.metadata.ownerReferences[0].kind}'
k get deploy,ds,sts -n shop

# one replica
k scale sts db -n shop --replicas=1
```

**» Task: Find the pods evicted first when a node runs out of resources**

The class of each pod is in `.status.qosClass`, so print it next to the name and filter `BestEffort`.

```bash
# QoS class of each pod
k get pod -n shop -o jsonpath='{range .items[*]}{.metadata.name} {.status.qosClass}{"\n"}{end}'

# only the BestEffort ones, into the file the question names
k get pod -n shop -o jsonpath='{range .items[*]}{.metadata.name} {.status.qosClass}{"\n"}{end}' | grep BestEffort | cut -d' ' -f1 > /opt/pods-first.txt
```

**» Task: Run a DaemonSet on every node, control plane included**

A [DaemonSet](https://kubernetes.io/docs/concepts/workloads/controllers/daemonset/) has no `create` command, so generate a Deployment, change the kind, and add the toleration for the control plane.

```bash
# start from a Deployment, then kind: DaemonSet, no replicas, strategy, or status
k create deployment agent -n shop --image=httpd:2-alpine $x > ds.yaml
vim ds.yaml
k apply -f ds.yaml

# one pod per node, control plane included
k get pod -n shop -l app=agent -o wide
```

```yaml
    spec:
      tolerations:
        - key: node-role.kubernetes.io/control-plane
          effect: NoSchedule                 # lets the pod run on the control plane
      containers:
        - name: httpd
          image: httpd:2-alpine
          resources:
            requests:
              cpu: 10m
              memory: 10Mi
```

**» Task: Spread a Deployment so each node runs at most one of its pods**

Generate the Deployment and add the anti-affinity or the spread constraint, with the Deployment's own pod label. With more replicas than worker nodes, the extra pod stays `Pending`, and `describe` says why.

```yaml
    spec:
      affinity:
        podAntiAffinity:
          requiredDuringSchedulingIgnoredDuringExecution:
            - labelSelector:
                matchLabels:
                  id: important              # the Deployment's own pod label
              topologyKey: kubernetes.io/hostname
      # topologySpreadConstraints:           # same result
      #   - maxSkew: 1
      #     topologyKey: kubernetes.io/hostname
      #     whenUnsatisfiable: DoNotSchedule
      #     labelSelector:
      #       matchLabels:
      #         id: important
      containers:
        - name: container1
          image: nginx:1-alpine
        - name: container2                   # a second container is one more item in the list
          image: registry.k8s.io/pause:3.10
```

```bash
# 2/3 ready with two workers, the third pod Pending
k get deploy,pod -n shop -l id=important -o wide

# didn't match pod anti-affinity rules
k describe pod <pending-pod> -n shop | tail -5
```

**» Task: Place pods with taints, labels, and affinity**

Taints and labels have commands, and the pod side has no flag.

```bash
# taint a node, a trailing - removes it
k taint nodes node01 dedicated=gpu:NoSchedule
k taint nodes node01 dedicated=gpu:NoSchedule-

# label a node, then check the labels
k label nodes node01 disktype=ssd
k get nodes --show-labels

# taints and allocated resources of a node
k describe node node01 | grep -E "Taints|Allocated" -A5

# pod YAML, then add nodeSelector, affinity, or tolerations
k run web --image=nginx --dry-run=client -o yaml > pod.yaml

# which node each pod landed on
k get pods -o wide
```

Copy the affinity and the tolerations from [Assign Pods to Nodes using Node Affinity](https://kubernetes.io/docs/tasks/configure-pod-container/assign-pods-nodes-using-node-affinity/) and [Taints and Tolerations](https://kubernetes.io/docs/concepts/scheduling-eviction/taint-and-toleration/), and edit the keys and values.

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

**» Task: Create a static pod, a PriorityClass, or drain a node**

For a static pod, the fastest way is to generate the YAML straight into the manifest directory of the node. The other two have commands.

```bash
# the directory the kubelet watches
grep staticPodPath /var/lib/kubelet/config.yaml

# static pod, the node name is appended to the pod name
k run static-web --image=nginx --dry-run=client -o yaml > /etc/kubernetes/manifests/static-web.yaml

# PriorityClass, then priorityClassName in the pod spec
k create priorityclass high --value=1000000 --description="critical apps"

# make a node unschedulable, drain also evicts the pods
k cordon node01
k drain node01 --ignore-daemonsets --delete-emptydir-data
k uncordon node01
```

**» Task: Autoscale a Deployment**

`kubectl autoscale` creates it. In recent kubectl versions the flag is `--cpu=70%`. Set the CPU request first if the Deployment has none.

```bash
# scale between 2 and 10 replicas at 70% of the CPU request
k autoscale deployment web --cpu=70% --min=2 --max=10

# current and target usage
k get hpa

# requests and limits for a Deployment
k set resources deployment web --requests=cpu=250m,memory=128Mi --limits=memory=256Mi
```

:::{dropdown} Exam Cue
| Exam cue | What to remember |
| --- | --- |
| Pods named `x-0`, `x-1` | A StatefulSet, `kubectl scale sts` |
| Evicted first | `BestEffort`, no requests or limits, in `.status.qosClass` |
| Evicted last | `Guaranteed`, requests equal to limits |
| DaemonSet on the control plane too | Toleration for `node-role.kubernetes.io/control-plane:NoSchedule` |
| One pod per node | Pod anti-affinity or topology spread with `topologyKey: kubernetes.io/hostname` |
| More replicas than nodes with anti-affinity | The extra pods stay `Pending` |
| Pod stuck in `Pending` | No node fits. Check requests, taints, selectors, and PVCs with `kubectl describe pod` |
| Taint a node | `kubectl taint nodes node1 key=value:NoSchedule` |
| Remove a taint | Same command with a trailing `-` |
| Toleration effect | Allows scheduling, doesn't force it |
| Force a node | `nodeSelector` or required node affinity |
| Skip the scheduler | `spec.nodeName` |
| Static pod | `kubectl run ... --dry-run=client -o yaml > <staticPodPath>/x.yaml` |
| Static pod path | `staticPodPath` in `/var/lib/kubelet/config.yaml` |
| Preemption | `kubectl create priorityclass`, higher `value` wins |
| Autoscale a Deployment | `kubectl autoscale deployment web --cpu=70% --min=2 --max=10` |
| HPA shows `<unknown>` | No metrics-server, or the pods have no CPU request |
| Mark a node unschedulable | `kubectl cordon`, and `drain` also evicts the pods |
:::


(cka-networking)=
## Services and Networking (20%)

> *CoreDNS Names the Service, and kube-proxy Makes Its IP Reach a Pod*

Services and networking is how pods reach each other and how traffic reaches them from outside. Every pod gets an IP from the CNI plugin, but that IP changes with the pod.

**[Service](https://kubernetes.io/docs/concepts/services-networking/service/)**: it gives a group of pods a stable virtual IP. **ClusterIP** is the default and internal, **NodePort** opens a port on every node, and **LoadBalancer** asks the cloud for an external IP. A headless Service (`clusterIP: None`) returns the pod IPs directly from DNS, and a Service without a selector needs its EndpointSlices created by hand.

**[kube-proxy](https://kubernetes.io/docs/reference/networking/virtual-ips/)**: it runs on every node and makes the Service IP reach a pod. In its default mode, it turns each Service into iptables rules, with the namespace and the name in a comment, and removes them when the Service goes away.

**[Service CIDR](https://kubernetes.io/docs/tasks/network/extend-service-ip-ranges/)**: it's the range that Service IPs come from, set on the kube-apiserver and on the kube-controller-manager. It also lives in ServiceCIDR objects. Existing Services keep their IPs after a change, and only new ones get an address from the new range.

**[CoreDNS](https://kubernetes.io/docs/concepts/services-networking/dns-pod-service/)**: it gives each Service a name, `<service>.<namespace>.svc.cluster.local`. It reads its `Corefile` from the `coredns` ConfigMap in `kube-system`, where the `kubernetes` line lists the zones it answers for Services.

**[Ingress](https://kubernetes.io/docs/concepts/services-networking/ingress/)**: it routes HTTP by host and path with an ingress controller. The **[Gateway API](https://gateway-api.sigs.k8s.io/)** is its successor and splits the work in two. The operator owns the Gateway, with listeners and TLS, and the application team owns the HTTPRoute, with hostnames, paths, and backends.

In an HTTPRoute, a path and a header in the same match item mean AND. The match with more header matches [takes precedence](https://gateway-api.sigs.k8s.io/references/spec/) over the plain one, whatever their order.

**[NetworkPolicy](https://kubernetes.io/docs/concepts/services-networking/network-policies/)**: it restricts pod traffic by label, namespace, and IP block, and works only with a CNI that enforces it. Each egress rule pairs its `to` with its `ports`, and separate rules are joined by OR.

**Draw It For Me**

```{animation} /_static/2026/2026-12-23/cka-revision-networking/
Animated revision of the Services and Networking domain, with the client on the left, the Service, the route, or the policy in the middle, the pods on the right, and a box with what to remember below. The IP of a pod changes with the pod, and the IP of the Service stays the same. The type of the Service decides who can reach it. kube-proxy turns each Service into rules on the node, and the kernel follows them. A new Service range only reaches the Services created after the change. CoreDNS gives each Service a name, and its Corefile lists the zones it answers. An Ingress is one object, and the Gateway API splits the work in two. In an HTTPRoute, a path and a header in the same match mean AND. Each egress rule pairs its destination with its port, and separate rules mean OR.
```

**» Task: Expose pods and check the Service**

`kubectl expose` copies the selector, and `kubectl create service` takes a fixed node port or `--clusterip=None`. Check the endpoints, then the name.

```bash
# Service for a pod or Deployment, the selector is copied from it
k expose pod web -n shop --name=web-svc --port=3000 --target-port=80

# NodePort with a fixed port
k create service nodeport web --tcp=80:8080 --node-port=30080

# headless Service
k create service clusterip web-headless --clusterip=None --tcp=80:8080

# empty endpoints mean the selector matches no pod
k get endpointslices -n shop
k describe service web-svc -n shop

# DNS test, busybox 1.28 has a working nslookup
k run tmp --image=busybox:1.28 --rm -it --restart=Never -- nslookup web-svc.shop.svc.cluster.local
```

**» Task: Show the iptables rules kube-proxy wrote for a Service**

The rules carry the Service's name in a comment, so `grep` finds them on the node.

```bash
# kube-proxy mode, empty means iptables, the logs say it too
k -n kube-system get cm kube-proxy -o yaml | grep mode
k -n kube-system logs ds/kube-proxy | grep -i proxier

# on the node, the rules of one Service, into a file
iptables-save | grep web-svc > /opt/iptables.txt

# delete the Service, and the rules disappear
k delete svc web-svc -n shop
iptables-save | grep web-svc
```

**» Task: Change the Service CIDR**

Change the flag in the two static pod manifests, then create a ServiceCIDR object with the new range, as in [Extend Service IP Ranges](https://kubernetes.io/docs/tasks/network/extend-service-ip-ranges/).

```bash
# change --service-cluster-ip-range in both manifests, then wait for both pods to come back
vim /etc/kubernetes/manifests/kube-apiserver.yaml
vim /etc/kubernetes/manifests/kube-controller-manager.yaml
watch crictl ps

# the current ranges
k get servicecidr

# add the new range
cat <<'EOF' | k apply -f -
apiVersion: networking.k8s.io/v1
kind: ServiceCIDR
metadata:
  name: new-range
spec:
  cidrs:
    - 11.96.0.0/12
EOF

# the old one stays Terminating while Services still use its IPs
k delete servicecidr kubernetes

# a new Service gets an IP from the new range
k expose pod web --name=web-svc2 --port=80
k get svc
```

**» Task: Add a domain to CoreDNS**

A second domain is one more word on the `kubernetes` line, as in [Customizing DNS Service](https://kubernetes.io/docs/tasks/administer-cluster/dns-custom-nameservers/). Back the ConfigMap up first, since a syntax error takes cluster DNS down.

```bash
# backup that restores in one command
k -n kube-system get cm coredns -o yaml > /opt/coredns_backup.yaml

# change the line to: kubernetes custom-domain cluster.local in-addr.arpa ip6.arpa
k -n kube-system edit cm coredns

# restart, the pods must come back Running
k -n kube-system rollout restart deployment coredns
k -n kube-system get pod -l k8s-app=kube-dns

# both names resolve to the same Service IP
k run tmp --image=busybox:1 --rm -it --restart=Never -- nslookup kubernetes.default.svc.custom-domain

# restore if it breaks
k replace --force -f /opt/coredns_backup.yaml
k -n kube-system rollout restart deployment coredns
```

**» Task: Replace an Ingress with a Gateway API HTTPRoute**

`kubectl create ingress web --class=nginx --rule="shop.example.com/*=web:80"` writes an Ingress in one line. The Gateway API has no `create` command, so copy the Gateway and HTTPRoute from the [HTTP routing guide](https://gateway-api.sigs.k8s.io/guides/http-routing/) and edit the names.

To migrate an Ingress, each path becomes a rule with a `PathPrefix` match and a `backendRef`, and `parentRefs` names the existing Gateway.

```bash
# the Gateway to attach to, its listeners and allowed namespaces
k get gatewayclass,gateway -A
k get gateway main -n shop -o yaml

# the Ingress to translate
cat /opt/ingress.yaml
```

```yaml
apiVersion: gateway.networking.k8s.io/v1
kind: HTTPRoute
metadata:
  name: web
  namespace: shop
spec:
  parentRefs:
    - name: main                       # the existing Gateway, which owns listeners and TLS
  hostnames: ["shop.example.com"]
  rules:
    - matches:
        - path:
            type: PathPrefix
            value: /desktop              # one rule per Ingress path
      backendRefs:
        - name: web-desktop
          port: 80
    - matches:
        - path:
            type: PathPrefix
            value: /auto
          headers:                       # same item as the path, so AND
            - type: Exact
              name: user-agent
              value: mobile
      backendRefs:
        - name: web-mobile
          port: 80
    - matches:
        - path:
            type: PathPrefix
            value: /auto                 # everything else on /auto
      backendRefs:
        - name: web-desktop
          port: 80
          weight: 90                     # traffic split, when the question asks for one
        - name: web-desktop-v2
          port: 80
          weight: 10
```

```bash
# whether the route was accepted, then test each path
k describe httproute web -n shop
curl shop.example.com:30080/auto -H "User-Agent: mobile"
curl shop.example.com:30080/auto
```

**» Task: Restrict a pod's egress to specific pods and ports**

It has no `create` command, so copy the example from [NetworkPolicy resource](https://kubernetes.io/docs/concepts/services-networking/network-policies/#networkpolicy-resource). "db1 on 1111 and db2 on 2222" needs two rules, since one rule with both selectors and both ports would also allow db2 on 1111.

```yaml
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: backend-egress
  namespace: shop
spec:
  podSelector:
    matchLabels:
      app: backend
  policyTypes: ["Egress"]
  egress:
    - to:                              # rule 1, db1 AND port 1111
        - podSelector:
            matchLabels:
              app: db1
      ports:
        - protocol: TCP
          port: 1111
    - to:                              # rule 2, OR db2 AND port 2222
        - podSelector:
            matchLabels:
              app: db2
      ports:
        - protocol: TCP
          port: 2222
```

```bash
# allowed connections answer, any other one hangs
k exec backend-0 -n shop -- curl -s -m 3 <db1-ip>:1111
k exec backend-0 -n shop -- curl -s -m 3 <vault-ip>:3333

# how Kubernetes reads the policy
k describe networkpolicy backend-egress -n shop
```

:::{dropdown} Exam Cue
| Exam cue | What to remember |
| --- | --- |
| Service DNS | `<service>.<namespace>.svc.cluster.local` |
| Pod DNS | `10-244-1-5.<namespace>.pod.cluster.local` |
| DNS test | `kubectl run tmp --image=busybox:1.28 --rm -it --restart=Never -- nslookup web` |
| DNS config of the cluster | CoreDNS `Corefile` in the `coredns` ConfigMap in `kube-system` |
| Extra cluster domain | Add it to the `kubernetes` plugin line, then restart CoreDNS |
| Headless Service | `kubectl create service clusterip x --clusterip=None --tcp=80:80` |
| Service with no endpoints | `kubectl get endpointslices`, the selector matches no pod |
| Service CIDR | `--service-cluster-ip-range` on the kube-apiserver and kube-controller-manager, plus a ServiceCIDR object |
| Existing Services after a CIDR change | Keep their IPs |
| Pod CIDR | `--cluster-cidr` on the kube-controller-manager, or the CNI config |
| CNI configuration | `/etc/cni/net.d`, binaries in `/opt/cni/bin` |
| kube-proxy modes | `iptables` (default) or `ipvs` |
| Rules of one Service | `iptables-save \| grep <service>` on the node |
| Ingress in one line | `kubectl create ingress web --class=nginx --rule="host/path*=svc:port"` |
| Gateway API roles | GatewayClass and Gateway for operators. HTTPRoute for app teams |
| Gateway API YAML | Copy from the HTTP routing guide |
| Path and header in one match item | AND |
| Precedence between matches | More header matches wins, not the rule order |
| Traffic split | `backendRefs` with `weight` |
| Egress to pod X on port A and pod Y on port B | Two rules, each with its own `to` and `ports` |
| Policy has no effect | The CNI doesn't enforce NetworkPolicies, such as Flannel |
:::


(cka-storage)=
## Storage (10%)

> *A StorageClass Creates the Volume When the Claim Asks for It*

Storage in Kubernetes is giving pods data that outlives them.

**[PersistentVolume](https://kubernetes.io/docs/concepts/storage/persistent-volumes/)** (PV): it's a piece of storage in the cluster. A **PersistentVolumeClaim** (PVC) is a request for one, and a pod mounts the claim. A PVC binds to a PV that matches its size, access mode, and StorageClass.

**[StorageClass](https://kubernetes.io/docs/concepts/storage/storage-classes/)**: it creates PVs on demand, so nobody pre-creates them. One class can be the default, for the claims that name none.

**[Access modes](https://kubernetes.io/docs/concepts/storage/persistent-volumes/#access-modes)**: they are `ReadWriteOnce` (one node), `ReadOnlyMany`, `ReadWriteMany`, and `ReadWriteOncePod` (one pod).

**[Reclaim policy](https://kubernetes.io/docs/concepts/storage/persistent-volumes/#reclaiming)**: it decides what happens to the PV when the claim is deleted, with `Retain` keeping the data and `Delete` removing it.

**[Volume binding mode](https://kubernetes.io/docs/concepts/storage/storage-classes/#volume-binding-mode)**: it decides when the volume is created. With `WaitForFirstConsumer`, the claim stays `Pending` until a pod uses it, and the volume is created in the zone of that pod.

**Draw It For Me**

```{animation} /_static/2026/2026-12-23/cka-revision-storage/
Animated revision of the Storage domain, with the pod and its claim on the left, the volume on the right, and a box with what to remember below. A pod mounts a claim, and the claim binds to a volume that matches it. A StorageClass creates the volume on demand, and one class can be the default. The access mode says how many nodes or pods can mount the volume. The reclaim policy decides what happens to the volume when the claim is deleted. With WaitForFirstConsumer, the volume is created in the zone of the first pod that uses it.
```

**» Task: Mount a hostPath PersistentVolume in a Deployment**

The PV, the PVC, and the Deployment's volume are the same task as in the [CKAD revision](/blog/2026/2026-12-22-ckad-revision.md#ckad-design-build). When the question says no class, set `storageClassName: ""` on both, or a default StorageClass takes the claim. A `hostPath` volume keeps its data on one node only.

```bash
# both must show Bound
k get pv,pvc -n shop

# the mount path shows under Mounts
k describe pod -n shop -l app=files | grep -A2 Mounts
```

**» Task: Create a StorageClass and a claim that uses it**

Neither has a `create` command, so copy them from [Storage Classes](https://kubernetes.io/docs/concepts/storage/storage-classes/) and [Persistent Volumes](https://kubernetes.io/docs/concepts/storage/persistent-volumes/#persistentvolumeclaims), and edit the name, the size, and the class.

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
k get pv,pvc,sc

# why a claim is Pending
k describe pvc data
```

**» Task: Change the default class, grow a claim, or keep a volume**

Changing the default class, growing a claim, and keeping a volume after its claim is deleted have no imperative command, and nobody memorizes the `patch` JSON. Copy it from the page that has it, change the name, and check the result.

| Task | Copy from | What to change and check |
| --- | --- | --- |
| Make a class the default | [Change the default StorageClass](https://kubernetes.io/docs/tasks/administer-cluster/change-default-storage-class/) | Use the page's two `patch` lines, the first with the old default's name and `false`, the second with the new class's name and `true`. `k get sc` shows `(default)` next to the new one |
| Keep the data after the claim is deleted | [Change the Reclaim Policy of a PersistentVolume](https://kubernetes.io/docs/tasks/administer-cluster/change-pv-reclaim-policy/) | Replace `<your-pv-name>` in the `patch pv` line. `k get pv` shows `Retain` in the reclaim policy column |
| Grow a claim | [Expanding Persistent Volumes Claims](https://kubernetes.io/docs/concepts/storage/persistent-volumes/#expanding-persistent-volumes-claims) | The page has no command, only "edit the PVC object and specify a larger size". The class needs `allowVolumeExpansion: true`, then `k edit pvc data` and raise `spec.resources.requests.storage`. The file system grows when a pod uses the claim |

:::{dropdown} Exam Cue
| Exam cue | What to remember |
| --- | --- |
| PV, PVC, StorageClass YAML | Copy from the Persistent Volumes and Storage Classes pages |
| PV and PVC with no class | `storageClassName: ""` on both |
| PVC stuck in `Pending` | `kubectl describe pvc`, no matching PV, wrong class, or `WaitForFirstConsumer` with no pod yet |
| Access modes | `ReadWriteOnce`, `ReadOnlyMany`, `ReadWriteMany`, `ReadWriteOncePod` |
| One node versus one pod | `ReadWriteOnce` versus `ReadWriteOncePod` |
| Reclaim policies | `Retain` and `Delete` (`Recycle` is deprecated) |
| Static PV default | `Retain` |
| Dynamic PV default | `Delete`, from the StorageClass |
| Grow a PVC | `allowVolumeExpansion: true`, then `kubectl edit pvc` and raise the size |
| Default StorageClass | Annotation `storageclass.kubernetes.io/is-default-class: "true"` |
| Node-local path | `hostPath`, for tests only |
:::


(cka-troubleshooting)=
## Troubleshooting (30%)

> *Start at the Kubelet, Then the Static Pods, Then the Workload*

Troubleshooting is the largest domain, and it means finding why a node, a control plane component, a workload, or a Service doesn't work, and fixing it fast. The exam breaks something on purpose, such as a wrong flag in a static pod manifest, a stopped kubelet, or a Service with the wrong selector. My Killer Shell result was 37 out of 73, which showed how much faster I needed to be in this domain.

**[kubelet](https://kubernetes.io/docs/reference/command-line-tools-reference/kubelet/)**: it runs the pods of its node and reports the node's state. A node goes `NotReady` when it stops reporting. It's a systemd service, so its state and logs come from `systemctl` and `journalctl`, and its configuration is in `/var/lib/kubelet/config.yaml`.

**[Control plane components](https://kubernetes.io/docs/concepts/overview/components/#control-plane-components)**: they are static pods, so the kubelet recreates one a few seconds after its manifest is saved. When the kube-apiserver is down, `kubectl` stops working, and the only access left is the node.

Each component breaks something different. Without the kube-scheduler, new pods stay `Pending` with no events. Without the kube-controller-manager, a Deployment doesn't scale.

**[Container runtime](https://kubernetes.io/docs/tasks/debug/debug-cluster/crictl/)**: it runs the containers, and `crictl` talks to it directly. It works without the API, but only on the node where the pod runs, as root. The logs are also in `/var/log/pods`.

**[Pod status](https://kubernetes.io/docs/tasks/debug/debug-application/debug-pods/)**: `Pending` means that no node accepted the pod or that a volume is missing, `ImagePullBackOff` means that the image didn't download, and `CrashLoopBackOff` means that the container keeps exiting.

A Service reaches a pod through its selector, its endpoints, and its `targetPort`, and a client finds the Service through DNS. When it doesn't answer, one of these is wrong.

**Draw It For Me**

```{animation} /_static/2026/2026-12-23/cka-revision-troubleshooting/
Animated revision of the Troubleshooting domain, with the part that broke on top, the command or the place to look below it, and a box with what to remember. A node goes NotReady when its kubelet stops reporting. When the kube-apiserver is down, the only access left is the node. Each component breaks something different, so the symptom tells you where to look. crictl talks to the container runtime directly, without the API. The status of a pod tells you which part failed. When a Service doesn't answer, check the parts of the path one by one.
```

**» Task: Bring a `NotReady` node back**

On the node, `systemctl status kubelet` and `journalctl -u kubelet` show why, usually a wrong path or option in the configuration or a missing certificate. Fix it, reload systemd, and restart the kubelet.

```bash
# which node is NotReady and why
k get nodes
k describe node node01 | grep -A10 Conditions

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

**» Task: Fix a broken control plane component**

While the API answers, read the logs with `kubectl`. When it doesn't, work on the node, with `crictl` for the containers, logs under `/var/log/pods`, and the manifests in `/etc/kubernetes/manifests`.

```bash
# control plane pods and their logs, while the API still answers
k -n kube-system get pods
k -n kube-system logs kube-apiserver-cp01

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

**» Task: Find a pod's container on the node and read it with crictl**

Find the node first, then the container ID there. `crictl inspect` shows details such as `info.runtimeType`, and `crictl logs` writes to both stdout and stderr, so redirect both.

```bash
# the node the pod runs on
k get pod web -n shop -o wide

# on that node, the container ID and its runtime type
ssh node01
sudo -i
crictl ps | grep web
crictl inspect <container-id> | grep runtimeType

# the container's logs, stdout and stderr
crictl logs <container-id> &> /tmp/web.log
```

**» Task: Find why a workload doesn't run**

`kubectl describe` and the events have the reason for most states, and `kubectl logs --previous` shows the crashed container. A `Pending` pod with no events sends you to the control plane.

```bash
# why a pod doesn't run
k describe pod web
k get events --sort-by=.lastTimestamp

# logs of the crashed container and of a specific one
k logs web --previous
k logs web -c app

# everything that isn't running
k get pods -A --field-selector=status.phase!=Running

# shell on a node through the API, the host filesystem is under /host
k debug node/node01 -it --image=busybox
```

**» Task: Report resource usage in a script**

`kubectl top` shows CPU and memory from the [metrics-server](https://kubernetes.io/docs/tasks/debug/debug-cluster/resource-usage-monitoring/), and `--containers` splits a pod into its containers. A script runs in a new shell without the `k` alias, so it must say `kubectl`.

```bash
# node usage, written with kubectl
echo 'kubectl top node' > /opt/node.sh

# pod and container usage
echo 'kubectl top pod --containers=true' > /opt/pod.sh

# the heaviest pods
k top pods -A --sort-by=memory
```

**» Task: Find why a Service doesn't answer**

For Services, the order is endpoints, selector, `targetPort`, then DNS, as in [Debug Services](https://kubernetes.io/docs/tasks/debug/debug-application/debug-service/).

```bash
# no endpoints means the selector matches no pod
k get endpointslices
k get pods --show-labels

# DNS and connectivity from inside the cluster
k run tmp --image=busybox:1.28 --rm -it --restart=Never -- nslookup web
k run tmp --image=busybox --rm -it --restart=Never -- wget -qO- -T 2 web:80

# CoreDNS itself
k -n kube-system get pods -l k8s-app=kube-dns
```

:::{dropdown} Exam Cue
| Exam cue | What to remember |
| --- | --- |
| Node `NotReady` | `systemctl status kubelet`, `journalctl -u kubelet` |
| Kubelet configuration | `/var/lib/kubelet/config.yaml`, flags in `/var/lib/kubelet/kubeadm-flags.env` |
| After changing a systemd unit | `systemctl daemon-reload` then `restart` |
| `kubectl` doesn't answer | The kube-apiserver is down. Check its manifest and `crictl ps -a` |
| Container logs without the API | `crictl logs <id>` or `/var/log/pods` |
| Runtime type of a container | `crictl inspect <id> \| grep runtimeType` |
| Save `crictl logs` to a file | `&>`, the logs go to stdout and stderr |
| Static pod fix applied | Save the manifest, the kubelet recreates the pod |
| Pod `Pending` with no events | The kube-scheduler is down |
| Deployment doesn't scale | The kube-controller-manager is down |
| Expired certificates | `kubeadm certs check-expiration`, then `kubeadm certs renew all` |
| Service unreachable | `kubectl get endpointslices`, check the selector and `targetPort` |
| DNS fails | CoreDNS pods and the `kube-dns` Service in `kube-system` |
| Resource usage | `kubectl top nodes`, `kubectl top pods --containers`, needs metrics-server |
| Command written into a script | `kubectl`, the `k` alias doesn't exist there |
| Events in order | `kubectl get events --sort-by=.lastTimestamp` |
| Shell on a node | `kubectl debug node/<node> -it --image=busybox` |
:::


(cka-cli-cheatsheet)=
## Extra: CKA Node Cheatsheet

The commands that run on the node, outside `kubectl`, and the kinds that have no `create` command. The context switch, `$x`, and `kubectl explain` from the [CKAD revision](/blog/2026/2026-12-22-ckad-revision.md) apply here too.

```bash
# each task names the instance, connect to it, then become root for systemctl and manifests
ssh cp01
sudo -i

# a worker is reached from its control plane instance
ssh node01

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
| DaemonSet | `kubectl create deployment ... $x`, then `kind: DaemonSet` without `replicas`, `strategy`, `status` |
| Gateway and HTTPRoute | [Gateway API HTTP routing guide](https://gateway-api.sigs.k8s.io/guides/http-routing/) |
| NetworkPolicy | [NetworkPolicy resource example](https://kubernetes.io/docs/concepts/services-networking/network-policies/#networkpolicy-resource) |
| ServiceCIDR | [Extend Service IP Ranges](https://kubernetes.io/docs/tasks/network/extend-service-ip-ranges/) |
| HorizontalPodAutoscaler | `kubectl autoscale ... $x` |
| CertificateSigningRequest | [Certificate Signing Requests](https://kubernetes.io/docs/reference/access-authn-authz/certificate-signing-requests/) |
| Node affinity | [Assign Pods to Nodes using Node Affinity](https://kubernetes.io/docs/tasks/configure-pod-container/assign-pods-nodes-using-node-affinity/) |
| Pod anti-affinity and topology spread | [Assigning Pods to Nodes](https://kubernetes.io/docs/concepts/scheduling-eviction/assign-pod-node/) and [Pod Topology Spread Constraints](https://kubernetes.io/docs/concepts/scheduling-eviction/topology-spread-constraints/) |
| Taints and tolerations | [Taints and Tolerations](https://kubernetes.io/docs/concepts/scheduling-eviction/taint-and-toleration/) |
| Static pod | `kubectl run ... --dry-run=client -o yaml` into the `staticPodPath` |
| Upgrade steps | [Upgrading kubeadm clusters](https://kubernetes.io/docs/tasks/administer-cluster/kubeadm/kubeadm-upgrade/) |

## References

- [Certified Kubernetes Administrator (CKA) (Linux Foundation)](https://training.linuxfoundation.org/certification/certified-kubernetes-administrator-cka/)
- [Certified Kubernetes Administrator (CKA) (KodeKloud)](https://notes.kodekloud.com/docs/Certified-Kubernetes-Administrator-CKA/index)
- [Ultimate CKA Mock Exam Series (KodeKloud)](https://notes.kodekloud.com/docs/Ultimate-Certified-Kubernetes-Administrator-CKA-Mock-Exam-Series/index)
- [KodeKloud Notes MCP Server (KodeKloud)](https://notes.kodekloud.com/mcp)
- [Organizing Cluster Access Using kubeconfig Files (Kubernetes)](https://kubernetes.io/docs/concepts/configuration/organize-cluster-access-kubeconfig/)
- [Upgrading kubeadm Clusters (Kubernetes)](https://kubernetes.io/docs/tasks/administer-cluster/kubeadm/kubeadm-upgrade/)
- [kubeadm join (Kubernetes)](https://kubernetes.io/docs/reference/setup-tools/kubeadm/kubeadm-join/)
- [Highly Available Topology with kubeadm (Kubernetes)](https://kubernetes.io/docs/setup/production-environment/tools/kubeadm/high-availability/)
- [Operating etcd Clusters for Kubernetes (Kubernetes)](https://kubernetes.io/docs/tasks/administer-cluster/configure-upgrade-etcd/)
- [Certificate Management with kubeadm (Kubernetes)](https://kubernetes.io/docs/tasks/administer-cluster/kubeadm/kubeadm-certs/)
- [Certificate Signing Requests (Kubernetes)](https://kubernetes.io/docs/reference/access-authn-authz/certificate-signing-requests/)
- [Accessing the Kubernetes API from a Pod (Kubernetes)](https://kubernetes.io/docs/tasks/run-application/access-api-from-pod/)
- [Helm Installation (cert-manager)](https://cert-manager.io/docs/installation/helm/)
- [Declarative Management of Kubernetes Objects Using Kustomize (Kubernetes)](https://kubernetes.io/docs/tasks/manage-kubernetes-objects/kustomization/)
- [Pod Quality of Service Classes (Kubernetes)](https://kubernetes.io/docs/concepts/workloads/pods/pod-qos/)
- [Assigning Pods to Nodes (Kubernetes)](https://kubernetes.io/docs/concepts/scheduling-eviction/assign-pod-node/)
- [Pod Topology Spread Constraints (Kubernetes)](https://kubernetes.io/docs/concepts/scheduling-eviction/topology-spread-constraints/)
- [Taints and Tolerations (Kubernetes)](https://kubernetes.io/docs/concepts/scheduling-eviction/taint-and-toleration/)
- [Horizontal Pod Autoscaler Walkthrough (Kubernetes)](https://kubernetes.io/docs/tasks/run-application/horizontal-pod-autoscale-walkthrough/)
- [DNS for Services and Pods (Kubernetes)](https://kubernetes.io/docs/concepts/services-networking/dns-pod-service/)
- [Customizing DNS Service (Kubernetes)](https://kubernetes.io/docs/tasks/administer-cluster/dns-custom-nameservers/)
- [Extend Service IP Ranges (Kubernetes)](https://kubernetes.io/docs/tasks/network/extend-service-ip-ranges/)
- [HTTP Routing (Kubernetes SIG Network)](https://gateway-api.sigs.k8s.io/guides/http-routing/)
- [API Specification (Kubernetes SIG Network)](https://gateway-api.sigs.k8s.io/references/spec/)
- [Network Policies (Kubernetes)](https://kubernetes.io/docs/concepts/services-networking/network-policies/)
- [Persistent Volumes (Kubernetes)](https://kubernetes.io/docs/concepts/storage/persistent-volumes/)
- [Troubleshooting Clusters (Kubernetes)](https://kubernetes.io/docs/tasks/debug/debug-cluster/)
- [Debug Services (Kubernetes)](https://kubernetes.io/docs/tasks/debug/debug-application/debug-service/)
- [Debugging Kubernetes Nodes With crictl (Kubernetes)](https://kubernetes.io/docs/tasks/debug/debug-cluster/crictl/)
- [Tools for Monitoring Resources (Kubernetes)](https://kubernetes.io/docs/tasks/debug/debug-cluster/resource-usage-monitoring/)
- [Debugging a Node With kubectl debug (Kubernetes)](https://kubernetes.io/docs/tasks/debug/debug-cluster/kubectl-node-debug/)

```{raw} html
<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@graph": [
    {
      "@type": "BlogPosting",
      "headline": "CKA Exam Revision: Certified Kubernetes Administrator",
      "description": "My revision notes for the Certified Kubernetes Administrator (CKA) exam, with the theory behind each type of task and the fastest kubectl, kubeadm, and node commands to solve it, from etcd backups to fixing a broken control plane.",
      "datePublished": "2026-12-23",
      "inLanguage": "en",
      "url": "https://carlosneto.dev/blog/2026/2026-12-23-cka-revision/",
      "mainEntityOfPage": "https://carlosneto.dev/blog/2026/2026-12-23-cka-revision/",
      "image": "https://carlosneto.dev/_static/2026/2026-12-23/cka-revision-architecture/step-1.webp",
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
        {"@type": "ListItem", "position": 3, "name": "CKA Exam Revision: Certified Kubernetes Administrator"}
      ]
    }
  ]
}
</script>
```
