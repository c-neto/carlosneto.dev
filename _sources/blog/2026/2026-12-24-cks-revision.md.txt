---
tags: kubernetes, cncf, certification, exam-revision
date: "2026-12-24"
category: Kubernetes
author: Carlos Neto
title: "CKS Revision: The Certified Kubernetes Security Specialist Exam, Domain by Domain"
description: "My revision notes for the Certified Kubernetes Security Specialist (CKS) exam, one section per domain, with the fastest command or documentation example for each task, from kube-bench and AppArmor to Trivy and Falco."
myst:
  html_meta:
    description: "My revision notes for the Certified Kubernetes Security Specialist (CKS) exam, one section per domain, with the fastest command or documentation example for each task, from kube-bench and AppArmor to Trivy and Falco."
og:title: "CKS Revision: The Certified Kubernetes Security Specialist Exam, Domain by Domain"
og:description: "My revision notes for the Certified Kubernetes Security Specialist (CKS) exam, one section per domain, with the fastest command or documentation example for each task, from kube-bench and AppArmor to Trivy and Falco."
---

*__Publication Date:__ 2026/12/24*

---

# CKS Revision: The Certified Kubernetes Security Specialist Exam, Domain by Domain

This blog post covers my revision for the Certified Kubernetes Security Specialist (CKS) exam, with a one-line summary of what each security control is and the fastest command or documentation example to apply it, plus a cheat sheet of exam cues for each domain.

> _For more details and tips on the CNCF exams, I recommend my other posts [Kubestronaut: My Honest Journey (Including Procrastination and Retake)](/blog/2026/2026-11-15-kubestronaut-journey.md), [Vim for Kubernetes Certification Exams (CKA, CKAD & CKS)](/blog/2026/2026-07-15-vim-kubernetes-exams.md), and [Workstation Setup for Kubernetes Exams (CKA, CKAD & CKS)](/blog/2026/2026-07-09-workstation-setup-kubernetes-exams.md)._

```{toc}
```

(cks-cluster-setup)=
## Cluster Setup (15%)

> *Default Deny, CIS Checks, and Verified Binaries Come Before Anything Else*

Cluster setup is securing the cluster before workloads arrive. A **default-deny** [NetworkPolicy](https://kubernetes.io/docs/concepts/services-networking/network-policies/) in each namespace blocks all traffic, and specific policies open only what is needed. NetworkPolicy has no `create` command, so copy the [default deny example](https://kubernetes.io/docs/concepts/services-networking/network-policies/#default-deny-all-ingress-and-egress-traffic) and set the namespace. A second policy can block egress to `169.254.169.254`, the cloud metadata endpoint that hands out node credentials.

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

[kube-bench](https://github.com/aquasecurity/kube-bench) runs the [CIS Kubernetes Benchmark](https://www.cisecurity.org/benchmark/kubernetes) and prints each failed check with its fix, usually a flag in a static pod manifest or the kubelet configuration.

```bash
# only the failures of the control plane or of the node
kube-bench run --targets=master | grep "\[FAIL\]"
kube-bench run --targets=node | grep "\[FAIL\]"

# one check with its remediation text
kube-bench run --targets=master --check=1.2.1

# fix a control plane flag, the kubelet recreates the static pod
vim /etc/kubernetes/manifests/kube-apiserver.yaml

# fix a kubelet setting, then restart it
vim /var/lib/kubelet/config.yaml
systemctl restart kubelet
```

An Ingress with TLS takes the certificate from a `kubernetes.io/tls` Secret, and `kubectl create ingress` accepts it in the rule.

```bash
# self-signed certificate for the host
openssl req -x509 -nodes -days 365 -newkey rsa:2048 -keyout tls.key -out tls.crt -subj "/CN=shop.example.com"

# TLS Secret, then the Ingress that uses it
kubectl create secret tls web-tls --cert=tls.crt --key=tls.key -n shop
kubectl create ingress web --class=nginx --rule="shop.example.com/*=web:80,tls=web-tls" -n shop
```

Kubernetes binaries are verified against the published checksum before use, since a modified `kubelet` or `kubectl` owns the node. GUI access, such as the Kubernetes Dashboard, stays off or behind authentication, never exposed with a privileged ServiceAccount.

```bash
# compare with the checksum published for the same version
curl -LO https://dl.k8s.io/release/v1.37.1/bin/linux/amd64/kubectl.sha512
echo "$(cat kubectl.sha512)  kubectl" | sha512sum --check
```

**Exam Cue**

| Exam cue | What to remember |
| --- | --- |
| CKS prerequisite | A passed CKA |
| Default deny | Copy from the NetworkPolicy page, `podSelector: {}` with `policyTypes` and no rules |
| Cloud metadata endpoint | `169.254.169.254`, block it with an `ipBlock.except` |
| Run the CIS Benchmark | `kube-bench run --targets=master` or `--targets=node` |
| Only the failures | `kube-bench run ... \| grep "\[FAIL\]"` |
| Fix a kube-bench finding | Edit the static pod manifest or `/var/lib/kubelet/config.yaml` |
| Verify a binary | `echo "$(cat kubectl.sha512)  kubectl" \| sha512sum --check` |
| TLS Secret | `kubectl create secret tls web-tls --cert=tls.crt --key=tls.key` |
| Ingress with TLS | `kubectl create ingress ... --rule="host/*=svc:80,tls=web-tls"` |
| Dashboard | Don't expose it, and don't give it `cluster-admin` |

(cks-cluster-hardening)=
## Cluster Hardening (15%)

> *Least-Privilege RBAC and Quiet ServiceAccounts Shrink What a Token Can Do*

Cluster hardening is reducing what an identity can do to the API. [RBAC](https://kubernetes.io/docs/reference/access-authn-authz/rbac/) grants the smallest set of verbs and resources, and permissions such as `create pods`, `get secrets`, `escalate`, `bind`, and `impersonate` are treated as admin, since each leads to more access.

```bash
# who is bound to what, look for system:anonymous, system:unauthenticated, and wide subjects
kubectl get clusterrolebindings,rolebindings -A -o wide | grep -E "anonymous|unauthenticated|system:authenticated"

# what a ServiceAccount can do
kubectl auth can-i --list --as=system:serviceaccount:shop:web -n shop

# remove a verb or a resource from a Role
kubectl edit role web-role -n shop

# a least-privilege Role and its binding
kubectl create role web-role --verb=get,list --resource=configmaps -n shop
kubectl create rolebinding web-bind --role=web-role --serviceaccount=shop:web -n shop
```

Every pod gets a [ServiceAccount](https://kubernetes.io/docs/concepts/security/service-accounts/) token mounted by default. Pods that don't call the API set `automountServiceAccountToken: false`, and each application gets its own ServiceAccount instead of `default`.

```bash
# own ServiceAccount without the token mount
kubectl create serviceaccount web -n shop
kubectl patch serviceaccount web -n shop -p '{"automountServiceAccountToken": false}'

# use it in a Deployment, the pods restart
kubectl set serviceaccount deployment/web web -n shop

# for a bare pod, add serviceAccountName and automountServiceAccountToken: false to the YAML
kubectl run web --image=nginx --dry-run=client -o yaml > pod.yaml
```

Access to the API is restricted on the kube-apiserver, with `--anonymous-auth=false`, `--authorization-mode=Node,RBAC`, and the `NodeRestriction` admission plugin, which stops a kubelet from changing other nodes. The kubelet has its own settings in `/var/lib/kubelet/config.yaml`, with `authentication.anonymous.enabled: false` and `authorization.mode: Webhook`.

```bash
# current flags of the kube-apiserver
grep -E "anonymous-auth|authorization-mode|enable-admission-plugins" /etc/kubernetes/manifests/kube-apiserver.yaml

# edit the manifest, then wait for the new pod
vim /etc/kubernetes/manifests/kube-apiserver.yaml
watch crictl ps

# kubelet authentication and authorization
grep -A3 -E "anonymous|authorization" /var/lib/kubelet/config.yaml
```

Keeping Kubernetes upgraded closes known CVEs. One of my CKS tasks was a cluster upgrade, which is CKA material, so that preparation still pays off, and the commands are in the [CKA revision](/blog/2026/2026-12-23-cka-revision.md).

**Exam Cue**

| Exam cue | What to remember |
| --- | --- |
| Disable the token mount | `automountServiceAccountToken: false` in the ServiceAccount or pod |
| Disable it on a ServiceAccount | `kubectl patch serviceaccount web -p '{"automountServiceAccountToken": false}'` |
| Pod and ServiceAccount disagree | The pod spec wins |
| Dangerous verbs | `escalate`, `bind`, `impersonate` |
| Dangerous resources | `secrets`, `pods/exec`, creating pods |
| Check permissions | `kubectl auth can-i --list --as=system:serviceaccount:shop:web` |
| Anonymous access | `--anonymous-auth=false` on the kube-apiserver and `authentication.anonymous.enabled` on the kubelet |
| Kubelet limited to its own node | `NodeRestriction` admission plugin |
| kube-apiserver change not applied | It's a static pod, wait for the restart and check `crictl ps` |
| Upgrade the cluster | The CKA procedure, one minor version at a time |

(cks-system-hardening)=
## System Hardening (10%)

> *AppArmor and seccomp Limit What a Container Can Ask the Kernel*

System hardening is reducing what the node and the containers on it can do. On the host that means removing packages, stopping services, closing ports, and giving IAM roles only what they need. For containers it means kernel-level profiles that limit files, capabilities, and system calls.

```bash
# listening ports and the process behind each one
ss -tlnp

# running services, then stop and disable one
systemctl list-units --type=service --state=running
systemctl disable --now <service>

# remove a package the node doesn't need
apt-get purge -y <package>
```

[AppArmor](https://kubernetes.io/docs/tutorials/security/apparmor/) restricts what a program can access, with profiles loaded on each node by `apparmor_parser`. A pod that references a profile that isn't loaded on its node fails to start. The profile and the pod both come from the tutorial, so copy them and change the names.

```bash
# profiles loaded on this node
aa-status

# load a profile from a file, -q hides the output
apparmor_parser -q /etc/apparmor.d/k8s-deny-write

# check from inside the container
kubectl exec web -- cat /proc/1/attr/current
```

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
      securityContext:
        appArmorProfile:
          type: Localhost
          localhostProfile: k8s-deny-write    # must be loaded on the node first
```

```bash
# 2 means a seccomp filter is active, 0 means none
kubectl exec web -- grep Seccomp /proc/1/status

# on the node, the profile directory
ls /var/lib/kubelet/seccomp/profiles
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
| Load an AppArmor profile | `apparmor_parser -q /etc/apparmor.d/<profile>` |
| List loaded profiles | `aa-status` |
| AppArmor in a pod | `securityContext.appArmorProfile` with `type: Localhost`, copy from the tutorial |
| seccomp types | `RuntimeDefault`, `Localhost`, `Unconfined` |
| seccomp profile directory | `/var/lib/kubelet/seccomp` |
| Check seccomp in a container | `grep Seccomp /proc/1/status`, 2 means filtered |
| Pod on a node without the profile | Fails to start |
| Open ports on a node | `ss -tlnp` or `netstat -tlnp` |
| Stop and disable a service | `systemctl disable --now <service>` |
| Docker over TCP | `hosts` in `/etc/docker/daemon.json` or `-H tcp://...` in the unit, not both |
| Docker ports | 2375 plain, 2376 with TLS |

(cks-microservice-vulnerabilities)=
## Minimize Microservice Vulnerabilities (20%)

> *Admission Policies and Sandboxes Contain a Compromised Pod*

This domain is limiting what a compromised pod can do and what pods are allowed to run at all. [Pod Security Admission](https://kubernetes.io/docs/concepts/security/pod-security-admission/) enforces the Privileged, Baseline, or Restricted profile per namespace, with labels on the namespace.

```bash
# enforce the restricted profile, existing pods keep running
kubectl label namespace shop pod-security.kubernetes.io/enforce=restricted --overwrite

# preview which existing pods would break, nothing changes
kubectl label namespace shop pod-security.kubernetes.io/enforce=restricted --overwrite --dry-run=server

# modes besides enforce only warn or audit
kubectl label namespace shop pod-security.kubernetes.io/warn=restricted pod-security.kubernetes.io/audit=restricted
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
        readOnlyRootFilesystem: true       # not required by the profile, keeps the container immutable
        capabilities:
          drop: ["ALL"]
```

For rules that Pod Security doesn't cover, [OPA Gatekeeper](https://open-policy-agent.github.io/gatekeeper/) runs Rego policies in an admission webhook. A ConstraintTemplate defines the rule and a Constraint applies it to kinds and namespaces, such as allowing only images from one registry. Writing Rego from scratch is slow, so copy a template and its constraint from the [gatekeeper-library](https://github.com/open-policy-agent/gatekeeper-library) and edit the parameters.

```bash
# install the template first, then the constraint that uses it
kubectl apply -f template.yaml
kubectl apply -f constraint.yaml

# templates and constraints, and the violations of one constraint
kubectl get constrainttemplates
kubectl get constraints
kubectl describe k8sallowedrepos allowed-repos
```

A [RuntimeClass](https://kubernetes.io/docs/concepts/containers/runtime-class/) runs pods in a sandbox, [gVisor](https://gvisor.dev/) (`runsc`) or [Kata Containers](https://katacontainers.io/), so a kernel exploit doesn't reach the host. The handler has to be configured in the node's container runtime first.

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
  name: untrusted
spec:
  runtimeClassName: gvisor             # runs with a user-space kernel
  containers:
    - name: app
      image: app:1.0
```

```bash
# classes available and the pod's class
kubectl get runtimeclass
kubectl get pod untrusted -o jsonpath='{.spec.runtimeClassName}'

# inside gVisor, dmesg shows gVisor's own boot messages instead of the host's
kubectl exec untrusted -- dmesg | head -3
```

[Secrets](https://kubernetes.io/docs/concepts/configuration/secret/) get [encryption at rest](https://kubernetes.io/docs/tasks/administer-cluster/encrypt-data/) with an `EncryptionConfiguration` file, which has no `create` command, so copy it from that page. Pod-to-pod traffic gets mTLS from a service mesh such as Istio or Cilium.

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
      - identity: {}                                # keeps old, unencrypted Secrets readable
```

```bash
# add --encryption-provider-config=/etc/kubernetes/enc/enc.yaml and mount that directory as a hostPath volume
vim /etc/kubernetes/manifests/kube-apiserver.yaml

# rewrite every Secret so it's stored encrypted
kubectl get secrets -A -o json | kubectl replace -f -

# the value in etcd must start with k8s:enc:aescbc:v1:
ETCDCTL_API=3 etcdctl get /registry/secrets/default/db \
  --endpoints=https://127.0.0.1:2379 \
  --cacert=/etc/kubernetes/pki/etcd/ca.crt \
  --cert=/etc/kubernetes/pki/etcd/server.crt \
  --key=/etc/kubernetes/pki/etcd/server.key | hexdump -C | head
```

**Exam Cue**

| Exam cue | What to remember |
| --- | --- |
| Enforce a profile in a namespace | `kubectl label ns shop pod-security.kubernetes.io/enforce=restricted` |
| Preview the impact | Add `--dry-run=server` to the label command |
| Restricted profile fields | `runAsNonRoot`, `allowPrivilegeEscalation: false`, drop `ALL`, `seccompProfile` |
| Gatekeeper objects | ConstraintTemplate (Rego) and Constraint, copy from gatekeeper-library |
| gVisor handler | `runsc` |
| Use a sandbox | `runtimeClassName` in the pod spec |
| Encryption at rest | `EncryptionConfiguration`, `--encryption-provider-config` |
| First provider in the list | Used to write. `identity` first means no encryption |
| Re-encrypt existing Secrets | `kubectl get secrets -A -o json \| kubectl replace -f -` |
| Check it worked | `etcdctl get /registry/secrets/<ns>/<name>` shows `k8s:enc:aescbc` |
| Pod-to-pod encryption | mTLS with Istio or Cilium |

(cks-supply-chain)=
## Supply Chain Security (20%)

> *Scan, Sign, and Restrict Images Before They Reach a Node*

Supply chain security is making sure the cluster only runs images that were built safely, scanned, and come from a trusted source. A minimal base image, such as distroless, has fewer packages and fewer CVEs, and a multi-stage `Dockerfile` keeps build tools out of the final image. A task can also ask to fix a `Dockerfile` or a manifest, such as pinning the base image tag and adding a non-root `USER`.

[Trivy](https://trivy.dev/) scans images for known vulnerabilities and generates an SBOM, the list of components in the image, in SPDX or CycloneDX. [kubesec](https://kubesec.io/) and [KubeLinter](https://docs.kubelinter.io/) analyze manifests statically for risky settings, such as privileged containers.

```bash
# images in use by every pod, then scan each one
kubectl get pods -A -o jsonpath='{..image}' | tr -s '[[:space:]]' '\n' | sort -u

# only the severities the question asks for
trivy image --severity HIGH,CRITICAL nginx:1.27

# SBOM in CycloneDX or SPDX
trivy image --format cyclonedx -o sbom.json nginx:1.27
trivy image --format spdx-json -o sbom.json nginx:1.27

# manifests and Dockerfiles, misconfigurations
trivy config .

# static analysis of a manifest
kubesec scan pod.yaml
kube-linter lint pod.yaml
```

Images are restricted to trusted registries with an admission policy such as the Gatekeeper constraint above. A private registry needs a pull Secret, and pinning an image by digest fixes the exact content. Signatures made with [Sigstore cosign](https://docs.sigstore.dev/) let admission verify the origin.

```bash
# pull Secret for a private registry, attached to the ServiceAccount the pods use
kubectl create secret docker-registry regcred --docker-server=registry.example.com --docker-username=<user> --docker-password=<password> -n shop
kubectl patch serviceaccount default -n shop -p '{"imagePullSecrets":[{"name":"regcred"}]}'

# run a Deployment by digest instead of tag
kubectl set image deployment/web nginx=nginx@sha256:<digest> -n shop

# sign and verify
cosign generate-key-pair
cosign sign --key cosign.key registry.example.com/app:1.0
cosign verify --key cosign.pub registry.example.com/app:1.0
```

The `ImagePolicyWebhook` admission plugin sends every image decision to an external service. It needs three edits on the kube-apiserver manifest, the plugin in `--enable-admission-plugins`, `--admission-control-config-file`, and a volume for the directory with both files. The `AdmissionConfiguration` is in the [admission controllers page](https://kubernetes.io/docs/reference/access-authn-authz/admission-controllers/#imagepolicywebhook).

```yaml
apiVersion: apiserver.config.k8s.io/v1
kind: AdmissionConfiguration
plugins:
  - name: ImagePolicyWebhook
    configuration:
      imagePolicy:
        kubeConfigFile: /etc/kubernetes/admission/kubeconf   # where the webhook lives
        allowTTL: 50
        denyTTL: 50
        retryBackoff: 500
        defaultAllow: false            # deny when the webhook is unreachable
```

**Exam Cue**

| Exam cue | What to remember |
| --- | --- |
| Images in use | `kubectl get pods -A -o jsonpath='{..image}'` |
| Scan an image | `trivy image --severity HIGH,CRITICAL nginx:1.27` |
| Generate an SBOM | `trivy image --format cyclonedx nginx:1.27` or `--format spdx-json` |
| SBOM formats | SPDX and CycloneDX |
| Static manifest analysis | `kubesec scan pod.yaml`, `kube-linter lint pod.yaml`, `trivy config .` |
| Sign and verify | `cosign sign --key` and `cosign verify --key` |
| Private registry | `kubectl create secret docker-registry`, then `imagePullSecrets` |
| Fix the image content | Reference it by digest, `image@sha256:...` |
| External image decisions | `ImagePolicyWebhook` |
| Enable it | `--enable-admission-plugins=...,ImagePolicyWebhook` and `--admission-control-config-file` |
| Webhook down, `defaultAllow: false` | Pods are rejected |
| Smaller image | Distroless or multi-stage build, no shell or package manager |

(cks-runtime)=
## Monitoring, Logging and Runtime Security (20%)

> *Audit Logs Record the API, and Falco Watches the System Calls*

Runtime security is detecting and limiting what happens after a pod starts. [Falco](https://falco.org/) watches system calls and raises alerts from rules, such as a shell started in a container or a write under `/etc`. Its rules live in `/etc/falco/falco_rules.yaml`, and local changes go in `falco_rules.local.yaml`, so copy a default rule there and edit it.

```yaml
- rule: Shell in container
  desc: A shell was started inside a container
  condition: spawned_process and container and proc.name in (bash, sh)   # macros from the default rules
  output: "shell (time=%evt.time user=%user.name container=%container.name image=%container.image.repository)"
  priority: WARNING
```

```bash
# alerts as they happen, then trigger one from a pod
journalctl -u falco -f
kubectl exec web -- sh

# apply a rule change
vim /etc/falco/falco_rules.local.yaml
systemctl restart falco

# search the alerts of one container
journalctl -u falco --no-pager | grep <container-name>
```

An **immutable** container can't change at runtime, with `readOnlyRootFilesystem: true` and an `emptyDir` only where writes are needed. A container that runs privileged or as root isn't immutable, since it can change the host or its own filesystem.

```bash
# pods that run privileged
kubectl get pods -A -o json | jq -r '.items[] | select(.spec.containers[].securityContext.privileged==true) | .metadata.namespace + "/" + .metadata.name'

# containers without a read-only root filesystem
kubectl get pods -A -o json | jq -r '.items[] | select(.spec.containers[].securityContext.readOnlyRootFilesystem != true) | .metadata.name'

# find a pod's container on the node
crictl ps | grep web
crictl inspect <container-id> | head -30
```

[Audit logs](https://kubernetes.io/docs/tasks/debug/debug-cluster/audit/) record who did what on the API. A policy sets the level per rule, and the first matching rule wins. It has no `create` command, so copy the policy from the page and edit the rules.

```yaml
apiVersion: audit.k8s.io/v1
kind: Policy
omitStages: ["RequestReceived"]
rules:
  - level: RequestResponse             # full request and response bodies
    resources:
      - group: ""
        resources: ["secrets"]
    namespaces: ["prod"]
  - level: Metadata                    # who, what, when, no bodies
    resources:
      - group: ""
        resources: ["pods"]
  - level: None                        # everything else isn't logged
```

The kube-apiserver loads it with `--audit-policy-file` and writes to `--audit-log-path`, with `--audit-log-maxage`, `--audit-log-maxbackup`, and `--audit-log-maxsize` for rotation. Both paths have to be mounted into the static pod as volumes, and the most common mistake is leaving that out.

```bash
# policy and log directories on the node
mkdir -p /etc/kubernetes/audit /var/log/kubernetes/audit

# add the flags, a volume, and a volumeMount for each path
vim /etc/kubernetes/manifests/kube-apiserver.yaml

# wait for the API to come back, if it doesn't the manifest has an error
watch crictl ps

# read the events of one resource
jq 'select(.objectRef.resource=="secrets")' /var/log/kubernetes/audit/audit.log
```

**Exam Cue**

| Exam cue | What to remember |
| --- | --- |
| Falco rules | `/etc/falco/falco_rules.yaml`, override in `falco_rules.local.yaml` |
| Falco output | `journalctl -u falco`, format set in the rule's `output` |
| Apply a Falco rule | Edit the local rules file, then `systemctl restart falco` |
| Immutable container | `readOnlyRootFilesystem: true`, no `privileged`, not root |
| Find privileged pods | `kubectl get pods -A -o json \| jq` on `securityContext.privileged` |
| Audit levels | `None`, `Metadata`, `Request`, `RequestResponse` |
| Audit rule order | The first match wins |
| Enable auditing | `--audit-policy-file` and `--audit-log-path` |
| Rotation flags | `--audit-log-maxage`, `--audit-log-maxbackup`, `--audit-log-maxsize` |
| Audit change has no effect | The files aren't mounted as `hostPath` volumes in the manifest |
| Find a pod's container on the node | `crictl ps` then `crictl inspect` |

(cks-cli-cheatsheet)=
## Extra: CKS Tools Cheatsheet

The tool commands the tasks expect, and where to copy what has no `create` command. The context switch, `$x`, and `kubectl explain` from the [CKAD revision](/blog/2026/2026-12-22-ckad-revision.md) apply here too.

```bash
# CIS checks for the control plane
kube-bench run --targets=master

# vulnerability scan and SBOM
trivy image --severity HIGH,CRITICAL nginx:1.27
trivy image --format spdx-json -o sbom.json nginx:1.27

# static analysis of a manifest
kubesec scan pod.yaml

# signature check
cosign verify --key cosign.pub registry.example.com/app:1.0

# load an AppArmor profile and list the loaded ones
apparmor_parser -q /etc/apparmor.d/k8s-deny-write
aa-status

# Falco alerts
journalctl -u falco -f

# audit events of one resource
jq 'select(.objectRef.resource=="secrets")' /var/log/kubernetes/audit/audit.log

# container on the node
crictl ps && crictl inspect <id>
```

| What | Fastest path |
| --- | --- |
| Default deny NetworkPolicy | [Default deny all ingress and egress traffic](https://kubernetes.io/docs/concepts/services-networking/network-policies/#default-deny-all-ingress-and-egress-traffic) |
| AppArmor profile and pod | [Restrict a Container's Access to Resources with AppArmor](https://kubernetes.io/docs/tutorials/security/apparmor/) |
| seccomp profile and pod | [Restrict a Container's Syscalls with seccomp](https://kubernetes.io/docs/tutorials/security/seccomp/) |
| Security context fields | [Configure a Security Context for a Pod or Container](https://kubernetes.io/docs/tasks/configure-pod-container/security-context/) |
| Gatekeeper template and constraint | [gatekeeper-library](https://github.com/open-policy-agent/gatekeeper-library) |
| RuntimeClass | [Runtime Class](https://kubernetes.io/docs/concepts/containers/runtime-class/) |
| EncryptionConfiguration | [Encrypting Confidential Data at Rest](https://kubernetes.io/docs/tasks/administer-cluster/encrypt-data/) |
| Audit policy | [Auditing](https://kubernetes.io/docs/tasks/debug/debug-cluster/audit/) |
| ImagePolicyWebhook | [Admission Controllers](https://kubernetes.io/docs/reference/access-authn-authz/admission-controllers/#imagepolicywebhook) |

## References

- [Certified Kubernetes Security Specialist (CKS) (Linux Foundation)](https://training.linuxfoundation.org/certification/certified-kubernetes-security-specialist/)
- [Certified Kubernetes Security Specialist (CKS) (KodeKloud)](https://notes.kodekloud.com/docs/Certified-Kubernetes-Security-Specialist-CKS/index)
- [Ultimate CKS Mock Exam Series (KodeKloud)](https://notes.kodekloud.com/docs/Ultimate-Certified-Kubernetes-Security-Specialist-CKS-Mock-Exam-Series/index)
- [KodeKloud Notes MCP Server (KodeKloud)](https://notes.kodekloud.com/mcp)
- [Frequently Asked Questions CKA, CKAD, and CKS (Linux Foundation)](https://docs.linuxfoundation.org/tc-docs/certification/faq-cka-ckad-cks)
- [Network Policies (Kubernetes)](https://kubernetes.io/docs/concepts/services-networking/network-policies/)
- [kube-bench (Aqua Security GitHub)](https://github.com/aquasecurity/kube-bench)
- [Install and Set Up kubectl on Linux (Kubernetes)](https://kubernetes.io/docs/tasks/tools/install-kubectl-linux/)
- [Restrict a Container's Access to Resources with AppArmor (Kubernetes)](https://kubernetes.io/docs/tutorials/security/apparmor/)
- [Restrict a Container's Syscalls with seccomp (Kubernetes)](https://kubernetes.io/docs/tutorials/security/seccomp/)
- [Pod Security Admission (Kubernetes)](https://kubernetes.io/docs/concepts/security/pod-security-admission/)
- [Gatekeeper Library (Open Policy Agent GitHub)](https://github.com/open-policy-agent/gatekeeper-library)
- [Runtime Class (Kubernetes)](https://kubernetes.io/docs/concepts/containers/runtime-class/)
- [Encrypting Confidential Data at Rest (Kubernetes)](https://kubernetes.io/docs/tasks/administer-cluster/encrypt-data/)
- [Pull an Image from a Private Registry (Kubernetes)](https://kubernetes.io/docs/tasks/configure-pod-container/pull-image-private-registry/)
- [Admission Controllers (Kubernetes)](https://kubernetes.io/docs/reference/access-authn-authz/admission-controllers/)
- [Auditing (Kubernetes)](https://kubernetes.io/docs/tasks/debug/debug-cluster/audit/)
- [Trivy (Aqua Security)](https://trivy.dev/)
- [Falco Rules (Falco)](https://falco.org/docs/concepts/rules/)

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
      "description": "My revision notes for the Certified Kubernetes Security Specialist (CKS) exam, one section per domain, with the fastest command or documentation example for each task, from kube-bench and AppArmor to Trivy and Falco.",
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
