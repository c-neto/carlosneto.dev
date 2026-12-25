---
tags: kubernetes, cncf, kubestronaut, certification, exam-revision
date: "2026-12-24"
category: Kubernetes
author: Carlos Neto
title: "CKS Revision: The Certified Kubernetes Security Specialist Exam, Domain by Domain"
description: "My revision notes for the Certified Kubernetes Security Specialist (CKS) exam, one section per domain, organized around the tasks the exam asks, with the fastest command or documentation example for each one, from kube-bench and AppArmor to Trivy and Falco."
myst:
  html_meta:
    description: "My revision notes for the Certified Kubernetes Security Specialist (CKS) exam, one section per domain, organized around the tasks the exam asks, with the fastest command or documentation example for each one, from kube-bench and AppArmor to Trivy and Falco."
og:title: "CKS Revision: The Certified Kubernetes Security Specialist Exam, Domain by Domain"
og:description: "My revision notes for the Certified Kubernetes Security Specialist (CKS) exam, one section per domain, organized around the tasks the exam asks, with the fastest command or documentation example for each one, from kube-bench and AppArmor to Trivy and Falco."
---

*__Publication Date:__ 2026/12/24*

---

# CKS Revision: The Certified Kubernetes Security Specialist Exam, Domain by Domain

This blog post covers my revision for the Certified Kubernetes Security Specialist (CKS) exam, organized by domain around the tasks the exam asks, with the fastest command or documentation example to apply or check each security control and a cheat sheet of exam cues for each domain.

Every task in these exams is done on a remote node over SSH, so much of the work is editing YAML and config files in Vim. Before the domains, I recommend [Vim for Kubernetes Certification Exams (CKA, CKAD & CKS)](/blog/2026/2026-07-15-vim-kubernetes-exams.md), with the minimal configuration and the editing techniques I use in the exam. For more details and tips on the CNCF exams, see also [Kubestronaut: My Honest Journey (Including Procrastination and Retake)](/blog/2026/2026-11-15-kubestronaut-journey.md) and [Workstation Setup for Kubernetes Exams (CKA, CKAD & CKS)](/blog/2026/2026-07-09-workstation-setup-kubernetes-exams.md).

```{toc}
```

(cks-cluster-setup)=
## Cluster Setup (15%)

> *Default Deny, CIS Checks, and Verified Binaries Come Before Anything Else*

Each CKS task runs on its own instance, so the first command is the `ssh` the question gives, and `sudo -i` before touching a node file. Most tasks end with a file to write, so redirect the output instead of copying it by hand.

**» Task: Isolate a namespace with a default deny and block the metadata endpoint**

A **default-deny** [NetworkPolicy](https://kubernetes.io/docs/concepts/services-networking/network-policies/) blocks all traffic, and specific policies open only what is needed. NetworkPolicy has no `create` command, so copy the [default deny example](https://kubernetes.io/docs/concepts/services-networking/network-policies/#default-deny-all-ingress-and-egress-traffic) and set the namespace. A second policy blocks `169.254.169.254`, the cloud metadata endpoint that hands out node credentials.

```yaml
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: default-deny
  namespace: shop
spec:
  podSelector: {}                      # every pod in the namespace
  policyTypes: ["Ingress", "Egress"]   # no rules, so everything is denied
---
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: block-metadata
  namespace: shop
spec:
  podSelector: {}
  policyTypes: ["Egress"]
  egress:
    - to:
        - ipBlock:
            cidr: 0.0.0.0/0
            except: ["169.254.169.254/32"]   # node credentials live there
```

**» Task: Let a client reach a protected API without changing the API's namespace**

When the question forbids changes to the server side, read its ingress policy and give the clients the labels it expects. The labels go in the Deployment's pod template, since labels added to the running pods are lost on the next rollout. The client side then gets an egress policy that only allows the API's namespace, through the `kubernetes.io/metadata.name` label every namespace has.

```bash
# which source labels open which port
k -n api get networkpolicy -o yaml | grep -B8 "port:"

# add the expected label under spec.template.metadata.labels, the pods restart
k -n gateway edit deploy gateway

# test with the pod IP of the API before and after
k -n api get pod -o wide
k -n gateway exec deploy/gateway -- curl -s -m 2 10.0.1.15:3000
```

```yaml
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: gateway-egress
  namespace: gateway
spec:
  podSelector:
    matchLabels:
      app: gateway
  policyTypes: ["Egress"]
  egress:
    - to:
        - namespaceSelector:
            matchLabels:
              kubernetes.io/metadata.name: api   # label set on every namespace
```

**» Task: Deny, block ICMP, or require authentication with a CiliumNetworkPolicy**

A [CiliumNetworkPolicy](https://docs.cilium.io/en/stable/security/policy/language/) selects pods with `endpointSelector` and adds what a NetworkPolicy lacks. `egressDeny` and `ingressDeny` win over any allow rule, `icmps` matches ICMP types, and `authentication.mode: required` turns on [mutual authentication](https://docs.cilium.io/en/stable/network/servicemesh/mutual-authentication/mutual-authentication/). Each item under `egress` or `egressDeny` is a separate rule joined by OR, and the selectors inside one item are joined by AND.

```yaml
apiVersion: cilium.io/v2
kind: CiliumNetworkPolicy
metadata:
  name: web-rules
  namespace: shop
spec:
  endpointSelector:
    matchLabels:
      role: web                        # pods the policy applies to
  egressDeny:
    - toEndpoints:
        - matchLabels:
            role: db
      icmps:
        - fields:
            - type: 8                  # EchoRequest, ping is denied and TCP still works
              family: IPv4
  egress:
    - toEndpoints:
        - matchLabels:
            role: cache
      authentication:
        mode: required                 # mutual authentication to the cache pods
```

A metadata block in Cilium needs the allow rules written out, since any egress rule turns on default deny for that direction. An empty `toEndpoints` item means the policy's own namespace, and `0.0.0.0/0` covers addresses outside the cluster but not pods, which Cilium matches by identity.

```yaml
apiVersion: cilium.io/v2
kind: CiliumNetworkPolicy
metadata:
  name: default
  namespace: shop
spec:
  endpointSelector: {}                 # every pod in the namespace
  egress:
    - toCIDR: ["0.0.0.0/0"]            # outside the cluster
    - toEndpoints:
        - {}                           # pods in this namespace
    - toEndpoints:
        - matchLabels:
            k8s:io.kubernetes.pod.namespace: kube-system   # DNS
  egressDeny:
    - toCIDR: ["169.254.169.254/32"]
      toPorts:
        - ports:
            - port: "80"               # AND with the CIDR above
              protocol: TCP
```

```bash
# policies and a quick test, -m 2 stops curl after 2 seconds
k -n shop get cnp
k -n shop exec deploy/web -- curl -s -m 2 169.254.169.254
k -n shop exec deploy/web -- ping -w 2 <db-pod-ip>
```

**» Task: Fix the findings kube-bench reports for the control plane and a node**

[kube-bench](https://github.com/aquasecurity/kube-bench) runs the [CIS Kubernetes Benchmark](https://www.cisecurity.org/benchmark/kubernetes) and prints each failed check with its fix. A task names the settings, so search for the setting, read the check number, apply the remediation, and run that check again until it shows `[PASS]`.

```bash
# find the check number of a setting, then show its remediation
kube-bench run --targets=master | grep -i profiling
kube-bench run --targets=master --check=1.3.2

# control plane flag, the kubelet recreates the static pod
vim /etc/kubernetes/manifests/kube-controller-manager.yaml

# ownership of the etcd data directory
chown etcd:etcd /var/lib/etcd

# on the worker, permissions of the kubelet configuration
chmod 600 /var/lib/kubelet/config.yaml
stat -c %a /var/lib/kubelet/config.yaml

# client CA of the kubelet, set in authentication.x509.clientCAFile, then restart
grep -A2 x509 /var/lib/kubelet/config.yaml
systemctl restart kubelet

# the same check again
kube-bench run --targets=node | grep 4.1.9
```

**» Task: Serve an existing Ingress with a given certificate**

An Ingress takes its certificate from a `kubernetes.io/tls` Secret in the same namespace. The Secret has a `create` command, and the `tls` block goes into the Ingress with `k edit`.

```bash
# TLS Secret from the given files
k -n shop create secret tls web-tls --cert=tls.crt --key=tls.key

# add spec.tls with hosts: [shop.example.com] and secretName: web-tls
k -n shop edit ingress web

# the certificate the server sends now, -k accepts a self-signed one
curl -kv https://shop.example.com:31443/ 2>&1 | grep -E "subject|issuer"
```

For a new Ingress, `k create ingress web --class=nginx --rule="shop.example.com/*=web:80,tls=web-tls"` writes the rule and the TLS block at once.

**» Task: Delete the Kubernetes binaries that don't match a given checksum**

A modified `kubelet` or `kube-apiserver` owns the node, so binaries are checked against the published hash. Comparing 128 characters by eye misses a single changed character, so let `sha512sum --check` compare them.

```bash
# OK or FAILED for each binary, two spaces between the hash and the name
echo "<given-hash>  kubelet" | sha512sum --check

# the published hash for a download
curl -LO https://dl.k8s.io/release/v1.35.0/bin/linux/amd64/kubectl.sha512
echo "$(cat kubectl.sha512)  kubectl" | sha512sum --check

# remove the ones that failed
rm kubelet
```

GUI access, such as the Kubernetes Dashboard, stays off or behind authentication, never exposed with a privileged ServiceAccount.

**Exam Cue**

| Exam cue | What to remember |
| --- | --- |
| CKS prerequisite | A passed CKA |
| Contexts or a user's certificate from a kubeconfig | Same commands as the [CKA revision](/blog/2026/2026-12-23-cka-revision.md) |
| Default deny | Copy from the NetworkPolicy page, `podSelector: {}` with `policyTypes` and no rules |
| Cloud metadata endpoint | `169.254.169.254`, block it with an `ipBlock.except` |
| Can't change the server's policy | Add the labels it expects to the client Deployment's pod template |
| Egress only into one namespace | `namespaceSelector` on `kubernetes.io/metadata.name` |
| Cilium deny | `egressDeny` or `ingressDeny`, it always wins over an allow |
| Cilium ping only | `icmps` with `type: 8` (EchoRequest) |
| Cilium mutual authentication | `authentication.mode: required` on the allow rule |
| Cilium same namespace | `toEndpoints: [{}]` |
| Cilium namespace label | `k8s:io.kubernetes.pod.namespace` |
| Find a kube-bench check | `kube-bench run --targets=master \| grep -i <setting>` |
| Check one item | `kube-bench run --targets=node --check=4.1.9` |
| etcd data directory | Owned by `etcd:etcd` |
| Kubelet config file | `chmod 600 /var/lib/kubelet/config.yaml` |
| TLS on an Ingress | `kubectl create secret tls`, then `spec.tls` with `kubectl edit ingress` |
| Verify a binary | `echo "<hash>  <file>" \| sha512sum --check` |
| Dashboard | Don't expose it, and don't give it `cluster-admin` |

(cks-cluster-hardening)=
## Cluster Hardening (15%)

> *Least-Privilege RBAC and Quiet ServiceAccounts Shrink What a Token Can Do*

[RBAC](https://kubernetes.io/docs/reference/access-authn-authz/rbac/) grants the smallest set of verbs and resources. Permissions such as `create pods`, `list secrets`, `escalate`, `bind`, and `impersonate` count as admin, since each leads to more access.

**» Task: Make sure a user can never read Secret values**

`list` on Secrets returns the values too, since `k get secrets -o yaml` only needs `list`. So `auth can-i get secrets` saying `no` proves nothing while `list` is still granted.

```bash
# where the user is bound, then the role behind it
k get clusterrolebinding -o wide | grep auditor
k edit clusterrole auditor

# both must be no after removing secrets from the list rule
k auth can-i list secrets --as auditor -A
k auth can-i get secrets --as auditor -A
```

**» Task: Find how a limited identity can still read Secrets**

When the context itself can't read Secrets, the pods it can `exec` into often can. A Secret can be mounted as a file or set as an environment variable, and the pod's ServiceAccount token may be allowed to read it from the API.

```bash
# which pods use a Secret, and how
k -n shop get pod -o yaml | grep -i -A3 secret

# mounted file and environment variable
k -n shop exec <pod> -- cat /etc/secret-volume/password
k -n shop exec <pod> -- env | grep PASS

# from a pod with a token mounted, call the API with it
k -n shop exec -it <pod> -- sh
TOKEN=$(cat /run/secrets/kubernetes.io/serviceaccount/token)
curl -sk -H "Authorization: Bearer $TOKEN" https://kubernetes.default/api/v1/namespaces/shop/secrets
```

The values come base64 encoded, so `echo <value> | base64 -d > /opt/secret1` writes the plain text the task asks for.

**» Task: Grant an operator only the permissions its logs ask for**

A crashing operator prints the exact denial, with the verb, the resource, and whether it's namespaced or cluster scope. Create that permission, delete the pod, and read the next error, until the logs show no `Forbidden`.

```bash
# the denial, --previous when the container restarted
k -n shop logs cert-bot-0 --previous | grep Forbidden

# namespaced resource, Role and RoleBinding
k -n shop create role cert-bot --verb=list,get --resource=configmaps
k -n shop create rolebinding cert-bot --role=cert-bot --serviceaccount=shop:cert-bot

# cluster scope resource, ClusterRole and ClusterRoleBinding
k create clusterrole cert-bot --verb=list --resource=certificatesigningrequests
k create clusterrolebinding cert-bot --clusterrole=cert-bot --serviceaccount=shop:cert-bot

# check as the ServiceAccount, then restart the pod
k auth can-i list csr --as system:serviceaccount:shop:cert-bot
k -n shop delete pod cert-bot-0
```

Approving [CertificateSigningRequests](https://kubernetes.io/docs/reference/access-authn-authz/certificate-signing-requests/) needs `update` on the `certificatesigningrequests/approval` subresource and `approve` on the `signers` resource for the signer name. A subresource has no flag in `create clusterrole`, so add the rule with `k edit clusterrole cert-bot`, copying the approver example from that page.

**» Task: Let a user create pods and Deployments in several namespaces**

One ClusterRole and a RoleBinding in each namespace give the same permissions in every namespace listed. A new namespace later only needs one more RoleBinding.

```bash
# permissions defined once
k create clusterrole pod-deployer --verb=create --resource=pods,deployments

# bound in each namespace
for ns in shop billing internal; do k -n $ns create rolebinding pod-deployer --clusterrole=pod-deployer --user=dev; done

# yes in the listed namespaces, no elsewhere
k -n shop auth can-i create deployments --as dev
k -n default auth can-i create deployments --as dev
```

**» Task: Mount a short-lived ServiceAccount token at a custom path**

Every pod gets a [ServiceAccount](https://kubernetes.io/docs/tasks/configure-pod-container/configure-service-account/) token by default. `automountServiceAccountToken: false` stops it, and a `projected` volume mounts a token with its own path and `expirationSeconds`, at least 600. The volume has no flag, so copy the token projection example from that page into the pod template.

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: api
  namespace: shop
spec:
  selector:
    matchLabels:
      app: api
  template:
    metadata:
      labels:
        app: api
    spec:
      serviceAccountName: api               # not the deprecated serviceAccount field
      automountServiceAccountToken: false   # no default token
      containers:
        - name: api
          image: nginx:1.27
          volumeMounts:
            - name: token
              mountPath: /var/run/secrets/api   # the token file lands here
      volumes:
        - name: token
          projected:
            sources:
              - serviceAccountToken:
                  path: token
                  expirationSeconds: 1800       # the kubelet renews it before expiry
```

```bash
# only the custom token is mounted
k -n shop exec deploy/api -- ls /var/run/secrets/api
k -n shop get pod -l app=api -o yaml | grep -A3 volumeMounts

# turn off the automount on the ServiceAccount itself, top-level field
k -n shop edit sa api
```

**» Task: Approve, deny, and write a CertificateSigningRequest**

A CSR object carries the base64 of a `.csr` file, and its name in the task is usually the CN of that file. The YAML template is on the CSR page.

```bash
# create, approve, and download the signed certificate
k create -f csr-app.yaml
k certificate approve app-user
k get csr app-user -o jsonpath='{.status.certificate}' | base64 -d > /opt/app-user.crt

# deny and keep the describe output
k certificate deny bad-user
k describe csr bad-user > /opt/bad-user.log

# the CN of a .csr file, and its base64 on one line for spec.request
openssl req -in new.csr -noout -subject
base64 -w0 < new.csr

# validate a written CSR YAML without creating it
k diff -f new-csr.yaml
```

**» Task: Restrict how the API server is reached**

API server settings are flags in its static pod manifest. Back it up outside `/etc/kubernetes/manifests`, since the kubelet would run a copy left in that directory as a second pod. The flags are in the [kube-apiserver reference](https://kubernetes.io/docs/reference/command-line-tools-reference/kube-apiserver/).

```bash
# backup outside the manifests directory
cp /etc/kubernetes/manifests/kube-apiserver.yaml ~/kube-apiserver.yaml

# remove --kubernetes-service-node-port, set --anonymous-auth=false or --tls-min-version=VersionTLS13
vim /etc/kubernetes/manifests/kube-apiserver.yaml
watch crictl ps

# the kubernetes Service stays NodePort until deleted, then comes back as ClusterIP
k delete svc kubernetes
k get svc kubernetes

# TLS 1.2 must now fail, &> keeps the error in the file
curl --tls-max 1.2 https://127.0.0.1:6443 &> /opt/curl.log
```

If the API server doesn't come back, its logs are in `/var/log/pods/kube-system_kube-apiserver-*`, and a flag written with a space instead of `=` is a common cause. Other flags to know are `--authorization-mode=Node,RBAC` and the `NodeRestriction` admission plugin, which stops a kubelet from changing other nodes. The kubelet has its own settings in `/var/lib/kubelet/config.yaml`, with `authentication.anonymous.enabled: false` and `authorization.mode: Webhook`.

**» Task: Change the kubelet configuration the kubeadm way, on every node**

On a kubeadm cluster, the `kubelet-config` ConfigMap in `kube-system` is the source for new nodes and upgrades, and each node keeps a copy in `/var/lib/kubelet/config.yaml`. The [reconfigure page](https://kubernetes.io/docs/tasks/administer-cluster/kubeadm/kubeadm-reconfigure/) has the steps.

```bash
# add the fields under data.kubelet, such as containerLogMaxSize: 5Mi
k -n kube-system edit cm kubelet-config

# on each node, pull the new config, then restart the kubelet
kubeadm upgrade node phase kubelet-config
systemctl restart kubelet

# the config the running kubelet uses
k get --raw /api/v1/nodes/<node>/proxy/configz | grep containerLog
```

Keeping Kubernetes upgraded closes known CVEs. One of my CKS tasks was a cluster upgrade, which is CKA material, so that preparation still pays off, and the commands are in the [CKA revision](/blog/2026/2026-12-23-cka-revision.md).

**Exam Cue**

| Exam cue | What to remember |
| --- | --- |
| `list` on Secrets | Reads the values too, remove it along with `get` |
| Check a user's permission | `kubectl auth can-i list secrets --as <user>` |
| Check a ServiceAccount | `--as system:serviceaccount:<ns>:<name>` |
| Dangerous verbs | `escalate`, `bind`, `impersonate` |
| Dangerous resources | `secrets`, `pods/exec`, creating pods |
| Secret reachable from a pod | Mounted file, `env`, or the ServiceAccount token with `curl` |
| Operator crashing on RBAC | Read `Forbidden` in the logs, add that verb, restart, repeat |
| Same permissions in many namespaces | One ClusterRole, one RoleBinding per namespace |
| Approve CSRs | `update` on `certificatesigningrequests/approval` and `approve` on `signers` |
| Disable the token mount | `automountServiceAccountToken: false` in the ServiceAccount or pod |
| Pod and ServiceAccount disagree | The pod spec wins |
| Token with an expiry and a path | `projected` volume with `serviceAccountToken.expirationSeconds` |
| Certificate from a CSR | `kubectl get csr <name> -o jsonpath='{.status.certificate}' \| base64 -d` |
| CN of a `.csr` | `openssl req -in new.csr -noout -subject` |
| API server on a NodePort | Remove `--kubernetes-service-node-port`, then delete the `kubernetes` Service |
| Minimum TLS version | `--tls-min-version=VersionTLS13` |
| Anonymous access | `--anonymous-auth=false` on the kube-apiserver and `authentication.anonymous.enabled` on the kubelet |
| Kubelet limited to its own node | `NodeRestriction` admission plugin |
| Manifest backup | Outside `/etc/kubernetes/manifests` |
| Kubelet config for all nodes | `kubelet-config` ConfigMap, then `kubeadm upgrade node phase kubelet-config` and a restart |
| Upgrade the cluster | The CKA procedure, one minor version at a time |

(cks-system-hardening)=
## System Hardening (10%)

> *AppArmor and seccomp Limit What a Container Can Ask the Kernel*

System hardening is reducing what the node and the containers on it can do. On the host that means removing packages, stopping services, closing ports, and giving IAM roles only what they need. For containers it means kernel-level profiles that limit files, capabilities, and system calls.

**» Task: Kill a process listening on a port and delete its binary**

The question gives a port, not a node, so check each node. `/proc/<pid>/exe` points to the binary that started the process.

```bash
# the process behind the port, on each node
ss -plnt | grep 6666

# the binary of that process
ls -l /proc/<pid>/exe

# stop it, delete the file, and check again
kill -9 <pid>
rm /usr/bin/<binary>
ss -plnt | grep 6666
```

```bash
# running services, then stop and disable one
systemctl list-units --type=service --state=running
systemctl disable --now <service>

# remove a package the node doesn't need
apt-get purge -y <package>
```

**» Task: Load an AppArmor profile on a node and run a Deployment with it**

[AppArmor](https://kubernetes.io/docs/tutorials/security/apparmor/) profiles are loaded on each node by `apparmor_parser`, and a pod that references a profile its node doesn't have fails to start. The pod refers to the name declared inside the file, after `profile`, not to the file name.

```bash
# copy the profile to the node and load it there
scp /opt/profile node01:~/
ssh node01
apparmor_parser -q ./profile

# the name to use in the pod
grep ^profile ./profile
aa-status | grep k8s-deny-write

# from the control plane, label the node for the nodeSelector
k label node node01 security=apparmor
k create deploy web --image=nginx:1.27 --dry-run=client -o yaml > web.yaml
```

```yaml
spec:
  template:
    spec:
      nodeSelector:
        security: apparmor             # the node with the profile loaded
      containers:
        - name: web
          image: nginx:1.27
          securityContext:
            appArmorProfile:
              type: Localhost
              localhostProfile: k8s-deny-write   # name from the profile line
```

```bash
# the pod may crash if the profile blocks what it needs, keep its logs
k logs deploy/web > /opt/web.log

# on the node, the profile the container runs with
crictl inspect <container-id> | grep -i apparmor
```

**» Task: Restrict the system calls of a container with seccomp**

[seccomp](https://kubernetes.io/docs/tutorials/security/seccomp/) restricts which system calls a container can make. `RuntimeDefault` uses the runtime's profile, and `Localhost` loads one from `/var/lib/kubelet/seccomp`. Copy the `audit.json` profile from the tutorial into that directory on the node where the pod runs.

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: web
spec:
  securityContext:
    seccompProfile:
      type: Localhost
      localhostProfile: profiles/audit.json   # relative to /var/lib/kubelet/seccomp
  containers:
    - name: nginx
      image: nginx:1.27
```

```bash
# 2 means a seccomp filter is active, 0 means none
k exec web -- grep Seccomp /proc/1/status

# on the node, the profile directory
ls /var/lib/kubelet/seccomp/profiles
```

**» Task: Change the Docker daemon configuration and run containers with it**

Docker on a CKS node is often installed next to containerd without being the Kubernetes runtime, so changing it doesn't touch the cluster. The daemon reads [`/etc/docker/daemon.json`](https://docs.docker.com/reference/cli/dockerd/), and `"icc": false` stops containers on the default bridge from reaching each other.

```bash
# add "icc": false, every entry but the last needs a trailing comma
vim /etc/docker/daemon.json
systemctl restart docker

# detached, with the restart policy the task asks for
docker run -d --name app1 --restart always nginx:1.27-alpine
docker run -d --name app2 --restart always nginx:1.27-alpine

# IPs change after a daemon restart, so read them again before testing
docker inspect app1 | grep IPAddress
docker exec app2 ping -c 2 -W 2 <app1-ip>
```

On my first attempt I got stuck on a task to configure Docker to expose the runtime over TCP instead of the Unix socket, and that cost me the time I needed for the last tasks. The daemon reads its listeners from `hosts` in `/etc/docker/daemon.json` or from `-H` in the systemd unit, and the two conflict if both are set.

```bash
# where the listeners are set today
cat /etc/docker/daemon.json
systemctl cat docker | grep ExecStart

# set it in one place only, then restart
systemctl daemon-reload && systemctl restart docker

# check that it listens, 2375 is plain and 2376 is TLS
ss -tlnp | grep dockerd
```

**Exam Cue**

| Exam cue | What to remember |
| --- | --- |
| Process behind a port | `ss -plnt \| grep <port>`, on every node |
| Binary of a process | `ls -l /proc/<pid>/exe` |
| Load an AppArmor profile | `apparmor_parser -q <file>` on the node the pod runs on |
| List loaded profiles | `aa-status` |
| Profile name for the pod | The word after `profile` in the file, not the file name |
| AppArmor in a pod | `securityContext.appArmorProfile` with `type: Localhost`, copy from the tutorial |
| Pod on a node without the profile | Fails to start, pin it with a `nodeSelector` |
| seccomp types | `RuntimeDefault`, `Localhost`, `Unconfined` |
| seccomp profile directory | `/var/lib/kubelet/seccomp` |
| Check seccomp in a container | `grep Seccomp /proc/1/status`, 2 means filtered |
| Stop and disable a service | `systemctl disable --now <service>` |
| Docker config file | `/etc/docker/daemon.json`, then `systemctl restart docker` |
| Isolate Docker containers | `"icc": false` |
| Container that keeps running | `docker run -d --restart always` |
| Docker over TCP | `hosts` in `/etc/docker/daemon.json` or `-H tcp://...` in the unit, not both |
| Docker ports | 2375 plain, 2376 with TLS |

(cks-microservice-vulnerabilities)=
## Minimize Microservice Vulnerabilities (20%)

> *Admission Policies and Sandboxes Contain a Compromised Pod*

This domain is limiting what a compromised pod can do and what pods are allowed to run at all.

**» Task: Apply Pod Security Standards to a namespace and record what they block**

[Pod Security Admission](https://kubernetes.io/docs/concepts/security/pod-security-admission/) applies the Privileged, Baseline, or Restricted [standard](https://kubernetes.io/docs/concepts/security/pod-security-standards/) per namespace through labels. `enforce` rejects the pod, `warn` prints a warning and lets it in, and `audit` only writes an audit event. Checks happen at creation, so running pods keep running until they're recreated.

```bash
# one label per mode
k label ns shop pod-security.kubernetes.io/enforce=baseline
k label ns shop pod-security.kubernetes.io/warn=restricted pod-security.kubernetes.io/audit=baseline

# warnings go to stderr, &> keeps them in the file
k apply -f bad-pod.yaml &> /opt/bad-pod.log

# a Deployment pod that breaks the rule isn't recreated, the ReplicaSet events say why
k -n shop delete pod <pod>
k -n shop describe rs -l app=hostpath-app | grep -i forbidden > /opt/psa.log

# remove a label you added only to test, a trailing dash deletes it
k label ns shop pod-security.kubernetes.io/enforce-
```

A pod that passes the Restricted profile sets these fields. They have no flags, so generate the pod and add them, or copy from the [security context page](https://kubernetes.io/docs/tasks/configure-pod-container/security-context/).

```yaml
spec:
  securityContext:
    runAsNonRoot: true
    seccompProfile:
      type: RuntimeDefault
  containers:
    - name: app
      image: app:1.0
      securityContext:
        allowPrivilegeEscalation: false
        capabilities:
          drop: ["ALL"]
```

**» Task: Make a Deployment's filesystem read-only except for one directory**

An **immutable** container can't change its own files at runtime, so a hijacked process can't drop a binary or rewrite a config. `readOnlyRootFilesystem: true` locks the root filesystem, and an `emptyDir` mounted on the one path the app writes to keeps it working. The full example is in the [CKAD revision](/blog/2026/2026-12-22-ckad-revision.md).

```bash
# keep the original and edit a copy, as the task usually asks
cp web.yaml web-new.yaml
vim web-new.yaml
k replace --force -f web-new.yaml

# the root fails and /tmp works
k exec deploy/web -- touch /test
k exec deploy/web -- touch /tmp/test
```

```yaml
      containers:
        - name: web
          image: nginx:1.27
          securityContext:
            readOnlyRootFilesystem: true   # container level
          volumeMounts:
            - name: tmp
              mountPath: /tmp              # the only writable path
      volumes:
        - name: tmp
          emptyDir: {}
```

**» Task: Run a pod in the gVisor sandbox on a given node**

A [RuntimeClass](https://kubernetes.io/docs/concepts/containers/runtime-class/) runs pods in a sandbox, [gVisor](https://gvisor.dev/) (`runsc`) or [Kata Containers](https://katacontainers.io/), so a kernel exploit doesn't reach the host. The handler has to be configured in the node's container runtime first, which the task usually states.

```bash
# the handler on the node
grep runsc /etc/containerd/config.toml

# generate the pod, then add runtimeClassName and nodeName
k -n shop run sandbox --image=nginx:1.27-alpine --dry-run=client -o yaml > sandbox.yaml
```

```yaml
apiVersion: node.k8s.io/v1
kind: RuntimeClass
metadata:
  name: gvisor
handler: runsc                         # gVisor's runtime, configured in containerd
---
apiVersion: v1
kind: Pod
metadata:
  name: sandbox
  namespace: shop
spec:
  runtimeClassName: gvisor             # runs with a user-space kernel
  nodeName: node01                     # only ever this node
  containers:
    - name: sandbox
      image: nginx:1.27-alpine
```

```bash
# inside gVisor, dmesg shows gVisor's own boot messages instead of the host's
k -n shop exec sandbox -- dmesg > /opt/sandbox-dmesg
```

**» Task: Rotate an immutable Secret, move a Secret, and turn a ConfigMap into a Secret**

A [Secret](https://kubernetes.io/docs/concepts/configuration/secret/) with `immutable: true` refuses `k edit` and `k apply`, so it can only be deleted and recreated. The docs recommend recreating the pods that use it, since they keep the old one mounted. Scaling the Deployment to 0 and back makes sure no old pod remains.

```bash
# base64 without a newline, quotes keep ! away from the shell
echo -n 'N3w!pass' | base64

# edit the value in a file, then delete and create in one step
k -n shop get secret db -o yaml > db.yaml
vim db.yaml
k replace --force -f db.yaml

# which Deployments use it, then recreate their pods
k -n shop describe deploy | grep -E "^Name:|secret 'db'|SecretName:\s+db"
k -n shop scale deploy api --replicas 0
k -n shop scale deploy api --replicas 2
k -n shop exec deploy/api -- env | grep PASS
```

Moving a Secret and converting a ConfigMap both start from the object's YAML. Change the namespace or the kind, remove `uid`, `resourceVersion`, and `creationTimestamp`, create it, and delete the original. Renaming `data` to `stringData` lets the ConfigMap's plain values go in unencoded.

```bash
# move: change metadata.namespace, then delete the old one
k -n shop get secret user-data -o yaml > user-data.yaml
vim user-data.yaml
k create -f user-data.yaml
k -n shop delete secret user-data

# convert: kind Secret and stringData instead of data
k -n shop get cm app-data -o yaml > app-data.yaml
vim app-data.yaml
k create -f app-data.yaml

# in the Deployment, configMap.name becomes secret.secretName, then remove the ConfigMap
k -n shop edit deploy web
k -n shop delete cm app-data
```

**» Task: Read a Secret straight from etcd, then encrypt Secrets at rest**

Without encryption at rest, etcd stores Secrets as plain bytes under `/registry/secrets/<namespace>/<name>`. `etcdctl` connects with the client certificate the API server already uses, so copy the paths from its manifest.

```bash
# the certificate paths the API server uses for etcd
grep etcd /etc/kubernetes/manifests/kube-apiserver.yaml

# the stored object, then decode the value of one key
ETCDCTL_API=3 etcdctl --endpoints=https://127.0.0.1:2379 \
  --cacert=/etc/kubernetes/pki/etcd/ca.crt \
  --cert=/etc/kubernetes/pki/apiserver-etcd-client.crt \
  --key=/etc/kubernetes/pki/apiserver-etcd-client.key \
  get /registry/secrets/shop/db > /opt/etcd-secret
k -n shop get secret db -o jsonpath='{.data.pass}' | base64 -d > /opt/db-pass
```

[Encryption at rest](https://kubernetes.io/docs/tasks/administer-cluster/encrypt-data/) uses an `EncryptionConfiguration` file, which has no `create` command, so copy it from that page. The first provider writes and the rest only read, so `identity` stays last to keep old, unencrypted Secrets readable.

```yaml
apiVersion: apiserver.config.k8s.io/v1
kind: EncryptionConfiguration
resources:
  - resources: ["secrets"]
    providers:
      - aescbc:
          keys:
            - name: key1
              secret: <base64 of 32 random bytes>   # head -c 32 /dev/urandom | base64
      - identity: {}                                # reads Secrets stored before the change
```

```bash
# add --encryption-provider-config=/etc/kubernetes/enc/enc.yaml and mount that directory as a hostPath volume
vim /etc/kubernetes/manifests/kube-apiserver.yaml
watch crictl ps

# rewrite the Secrets of one namespace so they're stored encrypted, -A for all
k -n shop get secrets -o json | k replace -f -

# the etcd value now starts with k8s:enc:aescbc:v1:, and the API still returns the plain value
ETCDCTL_API=3 etcdctl ... get /registry/secrets/shop/db | hexdump -C | head
```

**» Task: Inject the Istio sidecar into every pod of a namespace**

[Istio](https://istio.io/latest/docs/setup/additional-setup/sidecar-injection/) adds its proxy at pod creation, through a mutating webhook that watches a namespace label. Existing pods only get it after a restart, and mTLS between two services needs the proxy on both sides.

```bash
# the label the webhook watches, istio-injection in a default install
k get mutatingwebhookconfiguration -o yaml | grep -A2 namespaceSelector

# label the namespace and restart every Deployment in it
k label ns shop istio-injection=enabled
k -n shop rollout restart deploy

# READY 2/2, the app and istio-proxy
k -n shop get pod
```

For rules that Pod Security doesn't cover, [OPA Gatekeeper](https://open-policy-agent.github.io/gatekeeper/) runs Rego policies in an admission webhook. A ConstraintTemplate defines the rule and a Constraint applies it to kinds and namespaces, such as allowing only images from one registry. Writing Rego from scratch is slow, so copy a template and its constraint from the [gatekeeper-library](https://github.com/open-policy-agent/gatekeeper-library) and edit the parameters.

```bash
# install the template first, then the constraint that uses it
k apply -f template.yaml
k apply -f constraint.yaml

# the violations of one constraint
k describe k8sallowedrepos allowed-repos
```

**Exam Cue**

| Exam cue | What to remember |
| --- | --- |
| Pod Security modes | `enforce` rejects, `warn` prints, `audit` logs |
| Enforce a profile in a namespace | `kubectl label ns shop pod-security.kubernetes.io/enforce=baseline` |
| Preview the impact | Add `--dry-run=server` to the label command |
| hostPath volume | Blocked by Baseline |
| Save the warnings | `kubectl apply -f pod.yaml &> file` |
| Pod not recreated | `kubectl describe rs`, the event says `forbidden` and why |
| Remove a test label | `kubectl label ns shop <key>-` |
| Restricted profile fields | `runAsNonRoot`, `allowPrivilegeEscalation: false`, drop `ALL`, `seccompProfile` |
| Read-only container | `readOnlyRootFilesystem: true` and an `emptyDir` on the writable path |
| gVisor handler | `runsc` |
| Use a sandbox | `runtimeClassName` in the pod spec |
| Immutable Secret | `kubectl replace --force -f`, then recreate the pods |
| base64 of a value | `echo -n 'value' \| base64`, single quotes for `!` |
| Move or convert an object | Edit its YAML, drop `uid` and `resourceVersion`, create, delete the old one |
| Secret path in etcd | `/registry/secrets/<ns>/<name>` |
| etcd client certificate | `apiserver-etcd-client.crt` and `.key`, paths in the API server manifest |
| Encryption at rest | `EncryptionConfiguration`, `--encryption-provider-config` |
| First provider in the list | Used to write. `identity` first means no encryption |
| Re-encrypt existing Secrets | `kubectl get secrets -A -o json \| kubectl replace -f -` |
| Istio injection | `istio-injection=enabled` on the namespace, then `rollout restart` |
| Gatekeeper objects | ConstraintTemplate (Rego) and Constraint, copy from gatekeeper-library |

(cks-supply-chain)=
## Supply Chain Security (20%)

> *Scan, Sign, and Restrict Images Before They Reach a Node*

Supply chain security is making sure the cluster only runs images that were built safely, scanned, and come from a trusted source.

**» Task: Find which images are free of given CVEs**

[Trivy](https://trivy.dev/) scans an image against public vulnerability databases. A loop with `grep -q` writes only the images where none of the CVEs appear.

```bash
# full report of one image, -q hides the progress output
trivy image -q nginx:1.27-alpine

# images without either CVE, one per line
for i in nginx:1.27-alpine registry.k8s.io/kube-apiserver:v1.35.0 registry.k8s.io/etcd:3.6.0-0; do
  trivy image -q $i | grep -qE "<cve-1>|<cve-2>" || echo $i
done > /opt/clean-images

# only the severities the question asks for
trivy image --severity HIGH,CRITICAL nginx:1.27

# images in use by every pod
k get pods -A -o jsonpath='{..image}' | tr -s '[[:space:]]' '\n' | sort -u
```

**» Task: Generate SBOMs and scan one for vulnerabilities**

An SBOM lists the packages in an image, in the SPDX or CycloneDX format. [bom](https://github.com/kubernetes-sigs/bom) writes SPDX, and [Trivy](https://trivy.dev/latest/docs/supply-chain/sbom/) writes both and also scans an existing SBOM.

```bash
# SPDX JSON with bom
bom generate --image registry.k8s.io/kube-apiserver:v1.35.0 --format json --output /opt/sbom1.json

# CycloneDX or SPDX JSON with trivy
trivy image --format cyclonedx --output /opt/sbom2.json registry.k8s.io/kube-proxy:v1.35.0
trivy image --format spdx-json --output /opt/sbom3.json nginx:1.27

# vulnerabilities of an existing SBOM, saved as JSON
trivy sbom --format json --output /opt/sbom-result.json /opt/sbom-check.json
```

**» Task: Review Dockerfiles and manifests for exposed credentials**

A manual review looks for secrets that end up readable by someone who shouldn't see them. In a `Dockerfile`, every `COPY` and `RUN` adds a layer, so a token copied in one step and deleted in a later one is still in the image. In a manifest, a password written in `env.value` is visible to anyone who can read the Deployment, and a command that echoes a Secret's variables prints them to the logs.

```bash
# list the files, then read each one
ls /opt/review
grep -nE "COPY|ADD|RUN rm|value:|echo \\$" /opt/review/*

# file names with an issue, one per line
echo "Dockerfile-db" >> /opt/review-issues
```

[kubesec](https://kubesec.io/), [KubeLinter](https://docs.kubelinter.io/), and `trivy config` do the same for risky settings, such as privileged containers.

```bash
kubesec scan pod.yaml
kube-linter lint pod.yaml
trivy config .
```

**» Task: Reduce an image's attack surface and roll it out**

A smaller image has fewer packages and fewer CVEs. The usual edits are a pinned or smaller base image, removing packages the app doesn't need, a version constraint on the ones it does, and a non-root `USER`. When the task says not to add lines, change the existing ones.

```dockerfile
# pinned base image
FROM alpine:3.22
# quoted, an unquoted > is a shell redirect and the constraint is lost
RUN apk add --no-cache 'nginx>=1.18.0'
COPY run.sh /run.sh
# the user must already exist in the image
USER appuser
CMD ["/run.sh"]
```

```bash
# build, test, and push as the user the task names, not root
podman build -t registry.example.com/app:v2 .
podman run --rm registry.example.com/app:v2
podman push registry.example.com/app:v2

# roll it out and check the result inside the new pod
k -n shop set image deploy/app app=registry.example.com/app:v2
k -n shop exec deploy/app -- whoami
k -n shop exec deploy/app -- nginx -v
```

**» Task: Enable the ImagePolicyWebhook admission plugin**

The `ImagePolicyWebhook` plugin asks an external service whether each image is allowed. It needs three edits on the API server manifest, which are the plugin added to `--enable-admission-plugins`, the `--admission-control-config-file` flag, and a hostPath volume for the directory with the configuration and the webhook kubeconfig. The `AdmissionConfiguration` is in the [admission controllers page](https://kubernetes.io/docs/reference/access-authn-authz/admission-controllers/#imagepolicywebhook).

```yaml
apiVersion: apiserver.config.k8s.io/v1
kind: AdmissionConfiguration
plugins:
  - name: ImagePolicyWebhook
    configuration:
      imagePolicy:
        kubeConfigFile: /etc/kubernetes/webhook/webhook.yaml   # path inside the API server pod
        allowTTL: 50
        denyTTL: 50
        retryBackoff: 500
        defaultAllow: false            # deny when the webhook is unreachable
```

```bash
# backup, then the plugin, the flag, and the volume
cp /etc/kubernetes/manifests/kube-apiserver.yaml ~/kube-apiserver.yaml
vim /etc/kubernetes/manifests/kube-apiserver.yaml
watch crictl ps

# a denied image and an allowed one
k run test1 --image=registry.example.com/blocked:1.0
k run test2 --image=nginx:1.27
```

With `defaultAllow: false`, a webhook that can't be reached blocks every new pod, including control plane pods. With `true`, the same failure lets every image through, so a passing test doesn't prove the webhook is being called. The webhook's own logs show each request it received.

**» Task: Pull from a private registry, pin by digest, and verify signatures**

A private registry needs a [pull Secret](https://kubernetes.io/docs/tasks/configure-pod-container/pull-image-private-registry/), and pinning an image by digest fixes the exact content. Signatures made with [Sigstore cosign](https://docs.sigstore.dev/) let admission verify the origin.

```bash
# pull Secret, then add imagePullSecrets with name regcred to the ServiceAccount
k -n shop create secret docker-registry regcred --docker-server=registry.example.com --docker-username=<user> --docker-password=<password>
k -n shop edit sa default

# run a Deployment by digest instead of tag
k -n shop set image deployment/web nginx=nginx@sha256:<digest>

# sign and verify
cosign generate-key-pair
cosign sign --key cosign.key registry.example.com/app:1.0
cosign verify --key cosign.pub registry.example.com/app:1.0
```

**Exam Cue**

| Exam cue | What to remember |
| --- | --- |
| Images in use | `kubectl get pods -A -o jsonpath='{..image}'` |
| Scan an image | `trivy image -q nginx:1.27` |
| Image without a CVE | `trivy image -q <img> \| grep -qE "<cve>" \|\| echo <img>` |
| SBOM formats | SPDX and CycloneDX |
| SBOM with bom | `bom generate --image <img> --format json --output <file>` |
| SBOM with trivy | `trivy image --format cyclonedx` or `--format spdx-json` |
| Scan an SBOM | `trivy sbom --format json --output <file> <sbom>` |
| Secret deleted in a later layer | Still in the image |
| Password in `env.value` or echoed | Credential exposure, use a Secret |
| Static manifest analysis | `kubesec scan pod.yaml`, `kube-linter lint pod.yaml`, `trivy config .` |
| Version constraint in `RUN` | Quote it, `'nginx>=1.18.0'` |
| Run as a user | `USER <name>` in the `Dockerfile` |
| External image decisions | `ImagePolicyWebhook` |
| Enable it | `--enable-admission-plugins=...,ImagePolicyWebhook`, `--admission-control-config-file`, and a hostPath volume |
| Webhook down, `defaultAllow: false` | Pods are rejected |
| Webhook down, `defaultAllow: true` | Every image passes |
| Private registry | `kubectl create secret docker-registry`, then `imagePullSecrets` |
| Fix the image content | Reference it by digest, `image@sha256:...` |
| Sign and verify | `cosign sign --key` and `cosign verify --key` |

(cks-runtime)=
## Monitoring, Logging and Runtime Security (20%)

> *Audit Logs Record the API, and Falco Watches the System Calls*

Runtime security is detecting and limiting what happens after a pod starts.

**» Task: Find the pod behind a Falco alert and scale its Deployment to zero**

[Falco](https://falco.org/) watches system calls and raises alerts from rules. Run it in the foreground on the node and filter its output to find the alert. The alert has a container ID, and `crictl` turns that into a pod name and namespace.

```bash
# alerts as they happen, -U prints them without buffering
falco -U | grep "/etc/passwd"

# container ID from the alert, then its pod
crictl ps --id <container-id>
crictl pods --id <pod-id>

# from the control plane, the Deployment behind the pod
k get pod -A | grep <pod-name>
k -n <ns> scale deploy <deployment> --replicas 0
```

**» Task: Write or change a Falco rule and save its output**

Rules live in `/etc/falco/falco_rules.yaml` and the `rules.d` directory, and local changes go in `falco_rules.local.yaml`, so copy a default rule there and edit it. A rule needs `rule`, `desc`, `condition`, `output`, and `priority`, and the field names are in the [supported fields](https://falco.org/docs/reference/rules/supported-fields/) page, or in `falco --list`.

```yaml
- rule: Container opens Kubernetes files
  desc: Container opens Kubernetes files
  condition: evt.type in (open, openat, openat2) and container and fd.name startswith /etc/kubernetes
  output: "k8s_files file=%fd.name container=%container.id"
  priority: WARNING
- rule: Kill syscall
  desc: Kill syscall
  condition: syscall.type = kill
  output: "kill_call signal=%evt.arg.sig pid=%evt.arg.pid container=%container.id"
  priority: INFO
```

```bash
# field names, such as the time with nanoseconds or the user name
falco --list | grep -E "evt.time|user.name"

# run for the time the task asks, then keep the output
timeout 30s falco -U > /opt/falco.log

# a rule that only changes the output still needs Falco restarted when it runs as a service
systemctl restart falco
```

Startup warnings such as `LOAD_NO_EVTTYPE` mean a condition matches too many event types, which costs performance but still works. Adding `evt.type in (...)` to the condition removes it.

**» Task: Find the process that calls a forbidden system call**

Container processes are regular processes on the node, so `strace` attaches to them by PID. `crictl inspect` gives the PID of a pod's container, and `-e trace=kill` shows only that call.

```bash
# where the pods run, then on that node the pod and its container
k -n shop get pod -o wide
crictl pods --name collector1
crictl ps --pod <pod-id>
crictl inspect <container-id> | grep -m1 '"pid"'

# only the kill calls of that process, Ctrl+C after a few seconds
strace -f -p <pid> -e trace=kill

# the Deployment that owns the offending pods
k -n shop scale deploy collector1 --replicas 0
```

**» Task: Change the audit policy and the log rotation**

[Audit logs](https://kubernetes.io/docs/tasks/debug/debug-cluster/audit/) record who did what on the API. A policy sets the level per rule, and the first matching rule wins. It has no `create` command, so copy the policy from the page and edit the rules.

```yaml
apiVersion: audit.k8s.io/v1
kind: Policy
rules:
  - level: Metadata                    # who, what, when, no bodies
    resources:
      - group: ""
        resources: ["secrets"]
  - level: RequestResponse             # full request and response bodies
    userGroups: ["system:nodes"]
  - level: None                        # everything else isn't logged
```

The API server loads the policy with `--audit-policy-file` and writes to `--audit-log-path`, with `--audit-log-maxage`, `--audit-log-maxbackup`, and `--audit-log-maxsize` for rotation. Both paths have to be mounted into the static pod as volumes, and the most common mistake is leaving that out. The policy is read at startup, so a policy change needs the API server restarted, which moving the manifest out and back does.

```bash
# rotation flags, such as --audit-log-maxbackup=1
vim /etc/kubernetes/manifests/kube-apiserver.yaml

# restart after a policy change, and empty the log while it's down
mv /etc/kubernetes/manifests/kube-apiserver.yaml /etc/kubernetes/
watch crictl ps
echo > /var/log/kubernetes/audit/audit.log
mv /etc/kubernetes/kube-apiserver.yaml /etc/kubernetes/manifests/

# only Metadata for Secrets
grep '"resource":"secrets"' /var/log/kubernetes/audit/audit.log | grep -v '"level":"Metadata"' | wc -l
```

**» Task: Find which Secrets an identity read, from the audit log**

Each audit entry is one JSON line, with the user, the verb, and the object. `jq` filters them down to the names, and those are the Secrets to rotate.

```bash
# Secrets one ServiceAccount read
jq -r 'select(.user.username=="system:serviceaccount:shop:ci" and .objectRef.resource=="secrets") | .verb + " " + .objectRef.name' /opt/audit.log | sort -u

# change the password of each one it read
k -n shop edit secret <name>
```

An audit policy that logs Secrets at `RequestResponse` stores their values in the log, so Secrets are usually logged at `Metadata`.

**» Task: Find privileged or writable pods on the cluster**

A container that runs privileged or as root isn't immutable, since it can change the host or its own filesystem.

```bash
# pods that run privileged
k get pods -A -o json | jq -r '.items[] | select(.spec.containers[].securityContext.privileged==true) | .metadata.namespace + "/" + .metadata.name'

# containers without a read-only root filesystem
k get pods -A -o json | jq -r '.items[] | select(.spec.containers[].securityContext.readOnlyRootFilesystem != true) | .metadata.name'
```

**Exam Cue**

| Exam cue | What to remember |
| --- | --- |
| Falco in the foreground | `falco -U \| grep <text>`, on the node |
| Container to pod | `crictl ps --id <id>`, then `crictl pods --id <pod-id>` |
| Falco rules | `/etc/falco/falco_rules.yaml` and `rules.d`, override in `falco_rules.local.yaml` |
| Falco rule fields | `rule`, `desc`, `condition`, `output`, `priority` |
| Falco field names | `falco --list` or the supported fields page |
| Collect for N seconds | `timeout 30s falco -U > file` |
| Falco as a service | `journalctl -u falco`, `systemctl restart falco` after a change |
| Process calling a syscall | `crictl inspect` for the PID, then `strace -f -p <pid> -e trace=kill` |
| Audit levels | `None`, `Metadata`, `Request`, `RequestResponse` |
| Audit rule order | The first match wins |
| Enable auditing | `--audit-policy-file` and `--audit-log-path` |
| Rotation flags | `--audit-log-maxage`, `--audit-log-maxbackup`, `--audit-log-maxsize` |
| Audit change has no effect | The files aren't mounted as `hostPath` volumes, or the API server wasn't restarted |
| Who read a Secret | `jq` on `.user.username` and `.objectRef.resource` |
| Immutable container | `readOnlyRootFilesystem: true`, no `privileged`, not root |
| Find privileged pods | `kubectl get pods -A -o json \| jq` on `securityContext.privileged` |

(cks-cli-cheatsheet)=
## Extra: CKS Tools Cheatsheet

The tool commands the tasks expect, and where to copy what has no `create` command. The context switch, `$x`, and `kubectl explain` from the [CKAD revision](/blog/2026/2026-12-22-ckad-revision.md) apply here too.

```bash
# CIS checks for the control plane or a node, one check
kube-bench run --targets=master --check=1.3.2

# vulnerability scan and SBOM
trivy image -q --severity HIGH,CRITICAL nginx:1.27
bom generate --image nginx:1.27 --format json --output sbom.json
trivy sbom --format json --output result.json sbom.json

# static analysis of a manifest
kubesec scan pod.yaml

# signature check
cosign verify --key cosign.pub registry.example.com/app:1.0

# load an AppArmor profile and list the loaded ones
apparmor_parser -q ./profile
aa-status

# Falco alerts, and a rule's output for 30 seconds
falco -U | grep <text>
timeout 30s falco -U > /opt/falco.log

# system calls of a process, and the process behind a port
strace -f -p <pid> -e trace=kill
ss -plnt | grep <port>

# audit events of one resource
jq 'select(.objectRef.resource=="secrets")' /var/log/kubernetes/audit/audit.log

# container on the node, and its pod
crictl ps --id <id> && crictl pods --id <pod-id>

# kubelet config in use on a node
k get --raw /api/v1/nodes/<node>/proxy/configz
```

| What | Fastest path |
| --- | --- |
| Default deny NetworkPolicy | [Default deny all ingress and egress traffic](https://kubernetes.io/docs/concepts/services-networking/network-policies/#default-deny-all-ingress-and-egress-traffic) |
| CiliumNetworkPolicy | [Policy Language](https://docs.cilium.io/en/stable/security/policy/language/) |
| AppArmor profile and pod | [Restrict a Container's Access to Resources with AppArmor](https://kubernetes.io/docs/tutorials/security/apparmor/) |
| seccomp profile and pod | [Restrict a Container's Syscalls with seccomp](https://kubernetes.io/docs/tutorials/security/seccomp/) |
| Security context fields | [Configure a Security Context for a Pod or Container](https://kubernetes.io/docs/tasks/configure-pod-container/security-context/) |
| Projected ServiceAccount token | [Configure Service Accounts for Pods](https://kubernetes.io/docs/tasks/configure-pod-container/configure-service-account/) |
| CertificateSigningRequest and approver role | [Certificates and Certificate Signing Requests](https://kubernetes.io/docs/reference/access-authn-authz/certificate-signing-requests/) |
| Kubelet config on every node | [Reconfiguring a kubeadm cluster](https://kubernetes.io/docs/tasks/administer-cluster/kubeadm/kubeadm-reconfigure/) |
| API server flags | [kube-apiserver](https://kubernetes.io/docs/reference/command-line-tools-reference/kube-apiserver/) |
| Gatekeeper template and constraint | [gatekeeper-library](https://github.com/open-policy-agent/gatekeeper-library) |
| RuntimeClass | [Runtime Class](https://kubernetes.io/docs/concepts/containers/runtime-class/) |
| EncryptionConfiguration and etcdctl | [Encrypting Confidential Data at Rest](https://kubernetes.io/docs/tasks/administer-cluster/encrypt-data/) |
| Audit policy | [Auditing](https://kubernetes.io/docs/tasks/debug/debug-cluster/audit/) |
| ImagePolicyWebhook | [Admission Controllers](https://kubernetes.io/docs/reference/access-authn-authz/admission-controllers/#imagepolicywebhook) |
| Falco fields | [Supported Fields for Conditions and Outputs](https://falco.org/docs/reference/rules/supported-fields/) |

## References

- [Certified Kubernetes Security Specialist (CKS) (Linux Foundation)](https://training.linuxfoundation.org/certification/certified-kubernetes-security-specialist/)
- [Certified Kubernetes Security Specialist (CKS) (KodeKloud)](https://notes.kodekloud.com/docs/Certified-Kubernetes-Security-Specialist-CKS/index)
- [Ultimate CKS Mock Exam Series (KodeKloud)](https://notes.kodekloud.com/docs/Ultimate-Certified-Kubernetes-Security-Specialist-CKS-Mock-Exam-Series/index)
- [KodeKloud Notes MCP Server (KodeKloud)](https://notes.kodekloud.com/mcp)
- [Frequently Asked Questions CKA, CKAD, and CKS (Linux Foundation)](https://docs.linuxfoundation.org/tc-docs/certification/faq-cka-ckad-cks)
- [Network Policies (Kubernetes)](https://kubernetes.io/docs/concepts/services-networking/network-policies/)
- [Policy Language (Cilium)](https://docs.cilium.io/en/stable/security/policy/language/)
- [Mutual Authentication (Cilium)](https://docs.cilium.io/en/stable/network/servicemesh/mutual-authentication/mutual-authentication/)
- [kube-bench (Aqua Security GitHub)](https://github.com/aquasecurity/kube-bench)
- [Install and Set Up kubectl on Linux (Kubernetes)](https://kubernetes.io/docs/tasks/tools/install-kubectl-linux/)
- [Using RBAC Authorization (Kubernetes)](https://kubernetes.io/docs/reference/access-authn-authz/rbac/)
- [Configure Service Accounts for Pods (Kubernetes)](https://kubernetes.io/docs/tasks/configure-pod-container/configure-service-account/)
- [Certificates and Certificate Signing Requests (Kubernetes)](https://kubernetes.io/docs/reference/access-authn-authz/certificate-signing-requests/)
- [kube-apiserver (Kubernetes)](https://kubernetes.io/docs/reference/command-line-tools-reference/kube-apiserver/)
- [Reconfiguring a kubeadm cluster (Kubernetes)](https://kubernetes.io/docs/tasks/administer-cluster/kubeadm/kubeadm-reconfigure/)
- [Restrict a Container's Access to Resources with AppArmor (Kubernetes)](https://kubernetes.io/docs/tutorials/security/apparmor/)
- [Restrict a Container's Syscalls with seccomp (Kubernetes)](https://kubernetes.io/docs/tutorials/security/seccomp/)
- [dockerd daemon configuration file (Docker)](https://docs.docker.com/reference/cli/dockerd/)
- [Pod Security Admission (Kubernetes)](https://kubernetes.io/docs/concepts/security/pod-security-admission/)
- [Pod Security Standards (Kubernetes)](https://kubernetes.io/docs/concepts/security/pod-security-standards/)
- [Runtime Class (Kubernetes)](https://kubernetes.io/docs/concepts/containers/runtime-class/)
- [Secrets (Kubernetes)](https://kubernetes.io/docs/concepts/configuration/secret/)
- [Encrypting Confidential Data at Rest (Kubernetes)](https://kubernetes.io/docs/tasks/administer-cluster/encrypt-data/)
- [Sidecar Injection (Istio)](https://istio.io/latest/docs/setup/additional-setup/sidecar-injection/)
- [Gatekeeper Library (Open Policy Agent GitHub)](https://github.com/open-policy-agent/gatekeeper-library)
- [SBOM (Trivy)](https://trivy.dev/latest/docs/supply-chain/sbom/)
- [bom (Kubernetes SIGs GitHub)](https://github.com/kubernetes-sigs/bom)
- [Pull an Image from a Private Registry (Kubernetes)](https://kubernetes.io/docs/tasks/configure-pod-container/pull-image-private-registry/)
- [Admission Controllers (Kubernetes)](https://kubernetes.io/docs/reference/access-authn-authz/admission-controllers/)
- [Auditing (Kubernetes)](https://kubernetes.io/docs/tasks/debug/debug-cluster/audit/)
- [Trivy (Aqua Security)](https://trivy.dev/)
- [Falco Rules (Falco)](https://falco.org/docs/concepts/rules/)
- [Supported Fields for Conditions and Outputs (Falco)](https://falco.org/docs/reference/rules/supported-fields/)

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
      "headline": "CKS Revision: The Certified Kubernetes Security Specialist Exam, Domain by Domain",
      "description": "My revision notes for the Certified Kubernetes Security Specialist (CKS) exam, one section per domain, organized around the tasks the exam asks, with the fastest command or documentation example for each one, from kube-bench and AppArmor to Trivy and Falco.",
      "datePublished": "2026-12-24",
      "inLanguage": "en",
      "url": "https://carlosneto.dev/blog/2026/2026-12-24-cks-revision/",
      "mainEntityOfPage": "https://carlosneto.dev/blog/2026/2026-12-24-cks-revision/",
      "keywords": ["Kubernetes", "CKS", "Certified Kubernetes Security Specialist", "Kubernetes Security", "Certification"],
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
        {"@type": "ListItem", "position": 3, "name": "CKS Revision: The Certified Kubernetes Security Specialist Exam, Domain by Domain"}
      ]
    }
  ]
}
</script>
```
