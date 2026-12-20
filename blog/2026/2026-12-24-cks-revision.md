---
tags: kubernetes, cncf, certification, exam-revision
date: "2026-12-24"
category: Kubernetes
author: Carlos Neto
title: "CKS Revision: The Certified Kubernetes Security Specialist Exam, Domain by Domain"
description: "My revision notes for the Certified Kubernetes Security Specialist (CKS) exam, one section per domain, from kube-bench and AppArmor to Trivy and Falco, with exam cues and the tool commands I needed."
myst:
  html_meta:
    description: "My revision notes for the Certified Kubernetes Security Specialist (CKS) exam, one section per domain, from kube-bench and AppArmor to Trivy and Falco, with exam cues and the tool commands I needed."
og:title: "CKS Revision: The Certified Kubernetes Security Specialist Exam, Domain by Domain"
og:description: "My revision notes for the Certified Kubernetes Security Specialist (CKS) exam, one section per domain, from kube-bench and AppArmor to Trivy and Falco, with exam cues and the tool commands I needed."
---

*__Publication Date:__ 2026/12/24*

---

# CKS Revision: The Certified Kubernetes Security Specialist Exam, Domain by Domain

This blog post covers my revision for the Certified Kubernetes Security Specialist (CKS) exam, with a short summary of every exam domain plus its key takeaways, examples, an animated diagram, a cheat sheet of exam cues, and the questions and answers that came up while I studied.

```{toc}
```

(cks-cluster-setup)=
## Cluster Setup (15%)

> *Default Deny, CIS Checks, and Verified Binaries Come Before Anything Else*

The CKS is a hands-on exam about securing a Kubernetes cluster, its nodes, and its workloads, in a terminal with the documentation of Kubernetes and the allowed tools open. It covers many tools, none of them deeply, and the CKA must be passed before you can take it. I failed my first attempt with 66% against a 67% passing score and passed the retake with 81%, as I wrote in [Kubestronaut: My Honest Journey (Including Procrastination and Retake)](/blog/2026/2026-11-15-kubestronaut-journey.md).

Cluster setup is securing the cluster before workloads arrive. A **default-deny** [NetworkPolicy](https://kubernetes.io/docs/concepts/services-networking/network-policies/) in each namespace blocks all traffic, and specific policies open only what is needed. A policy can also block egress to `169.254.169.254`, the cloud metadata endpoint that hands out node credentials.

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

[kube-bench](https://github.com/aquasecurity/kube-bench) runs the [CIS Kubernetes Benchmark](https://www.cisecurity.org/benchmark/kubernetes) and prints each failed check with its fix, usually a flag in a static pod manifest or the kubelet configuration. An [Ingress with TLS](https://kubernetes.io/docs/concepts/services-networking/ingress/#tls) takes the certificate from a `kubernetes.io/tls` Secret.

Kubernetes binaries are verified against the published checksum with `sha512sum` before use, since a modified `kubelet` or `kubectl` owns the node. GUI access, such as the Kubernetes Dashboard, stays off or behind authentication, never exposed with a privileged ServiceAccount.

**Draw It For Me**

<TODO>

**Key Takeaways**

- A default-deny NetworkPolicy blocks all traffic, and specific policies open what's needed.
- Blocking `169.254.169.254` keeps pods away from node credentials.
- kube-bench checks the CIS Benchmark and shows the fix for each failure.
- Binaries are checked with `sha512sum` against the release checksums.
- Ingress TLS comes from a `kubernetes.io/tls` Secret.

**Exam Cue**

| Exam cue | What to remember |
| --- | --- |
| CKS prerequisite | A passed CKA |
| Default deny | `podSelector: {}` with `policyTypes` and no rules |
| Cloud metadata endpoint | `169.254.169.254`, block it with an `ipBlock.except` |
| Run the CIS Benchmark | `kube-bench run --targets=master,node` |
| Fix a kube-bench finding | Edit the static pod manifest or `/var/lib/kubelet/config.yaml` |
| Verify a binary | `sha512sum kubelet` and compare with the release `.sha512` file |
| TLS Secret | `kubectl create secret tls web-tls --cert=tls.crt --key=tls.key` |
| Ingress TLS | `spec.tls` with `hosts` and `secretName` |
| Dashboard | Don't expose it, and don't give it `cluster-admin` |

**My Doubts**

> **Which certification do I need before the CKS?**
> *The CKA. You have to pass it before you can sit the CKS. One of my CKS tasks was a cluster upgrade, which is CKA material, so that preparation still pays off.*

(cks-cluster-hardening)=
## Cluster Hardening (15%)

> *Least-Privilege RBAC and Quiet ServiceAccounts Shrink What a Token Can Do*

Cluster hardening is reducing what an identity can do to the API. [RBAC](https://kubernetes.io/docs/reference/access-authn-authz/rbac/) grants the smallest set of verbs and resources, and permissions such as `create pods`, `get secrets`, `escalate`, `bind`, and `impersonate` are treated as admin, since each leads to more access.

Every pod gets a [ServiceAccount](https://kubernetes.io/docs/concepts/security/service-accounts/) token mounted by default. Pods that don't call the API set `automountServiceAccountToken: false`, and each application gets its own ServiceAccount instead of `default`.

```yaml
apiVersion: v1
kind: ServiceAccount
metadata:
  name: web
  namespace: shop
automountServiceAccountToken: false    # pods can still override it in their spec
```

Access to the API is restricted on the kube-apiserver, with `--anonymous-auth=false`, `--authorization-mode=Node,RBAC`, and the `NodeRestriction` admission plugin, which stops a kubelet from changing other nodes. Keeping Kubernetes upgraded closes known CVEs, and the upgrade path is the one from my [CKA revision](/blog/2026/2026-12-23-cka-revision.md).

**Draw It For Me**

<TODO>

**Key Takeaways**

- RBAC grants the fewest verbs and resources an identity needs.
- `create pods`, `get secrets`, `escalate`, `bind`, and `impersonate` are effectively admin.
- Pods that don't call the API don't mount a token.
- The kube-apiserver runs with anonymous auth off, `Node,RBAC`, and `NodeRestriction`.

**Exam Cue**

| Exam cue | What to remember |
| --- | --- |
| Disable the token mount | `automountServiceAccountToken: false` in the ServiceAccount or pod |
| Pod and ServiceAccount disagree | The pod spec wins |
| Dangerous verbs | `escalate`, `bind`, `impersonate` |
| Dangerous resources | `secrets`, `pods/exec`, creating pods |
| Check permissions | `kubectl auth can-i --list --as=system:serviceaccount:shop:web` |
| Anonymous access | `--anonymous-auth=false` |
| Kubelet limited to its own node | `NodeRestriction` admission plugin |
| kube-apiserver change not applied | It's a static pod, wait for the restart and check `crictl ps` |

**My Doubts**

<TODO>

(cks-system-hardening)=
## System Hardening (10%)

> *AppArmor and seccomp Limit What a Container Can Ask the Kernel*

System hardening is reducing what the node and the containers on it can do. On the host that means removing packages, stopping services, closing ports, and giving IAM roles only what they need. For containers it means kernel-level profiles that limit files, capabilities, and system calls.

[AppArmor](https://kubernetes.io/docs/tutorials/security/apparmor/) restricts what a program can access, with profiles loaded on each node by `apparmor_parser`. [seccomp](https://kubernetes.io/docs/tutorials/security/seccomp/) restricts which system calls a container can make. `RuntimeDefault` uses the runtime's profile, and `Localhost` loads one from `/var/lib/kubelet/seccomp`.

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

On my first attempt I got stuck on a task to configure Docker to expose the runtime over TCP instead of the Unix socket, and that cost me the time I needed for the last tasks. The daemon reads its listeners from `hosts` in `/etc/docker/daemon.json` or from `-H` in the systemd unit, and the two conflict if both are set.

**Draw It For Me**

<TODO>

**Key Takeaways**

- AppArmor profiles restrict file and capability access, and seccomp restricts system calls.
- AppArmor profiles must be loaded on the node before a pod uses them.
- seccomp `Localhost` profiles live under `/var/lib/kubelet/seccomp`.
- Hardening the host means fewer packages, services, open ports, and IAM permissions.
- Docker's listeners come from `daemon.json` or the unit's `-H`, never both.

**Exam Cue**

| Exam cue | What to remember |
| --- | --- |
| Load an AppArmor profile | `apparmor_parser -q /etc/apparmor.d/<profile>` |
| List loaded profiles | `aa-status` |
| AppArmor in a pod | `securityContext.appArmorProfile` with `type: Localhost` |
| seccomp types | `RuntimeDefault`, `Localhost`, `Unconfined` |
| seccomp profile directory | `/var/lib/kubelet/seccomp` |
| Pod on a node without the profile | Fails to start |
| Open ports on a node | `ss -tlnp` or `netstat -tlnp` |
| Stop and disable a service | `systemctl disable --now <service>` |
| Docker over TCP | `hosts` in `/etc/docker/daemon.json` or `-H tcp://...` in the unit, not both |
| Docker ports | 2375 plain, 2376 with TLS |

**My Doubts**

<TODO>

(cks-microservice-vulnerabilities)=
## Minimize Microservice Vulnerabilities (20%)

> *Admission Policies and Sandboxes Contain a Compromised Pod*

This domain is limiting what a compromised pod can do and what pods are allowed to run at all. [Pod Security Admission](https://kubernetes.io/docs/concepts/security/pod-security-admission/) enforces the Privileged, Baseline, or Restricted profile per namespace, with labels such as `pod-security.kubernetes.io/enforce: restricted`.

For rules that Pod Security doesn't cover, [OPA Gatekeeper](https://open-policy-agent.github.io/gatekeeper/) runs Rego policies in an admission webhook. A ConstraintTemplate defines the rule and a Constraint applies it to kinds and namespaces, such as allowing only images from one registry.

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

A [RuntimeClass](https://kubernetes.io/docs/concepts/containers/runtime-class/) runs pods in a sandbox, [gVisor](https://gvisor.dev/) (`runsc`) or [Kata Containers](https://katacontainers.io/), so a kernel exploit doesn't reach the host. [Secrets](https://kubernetes.io/docs/concepts/configuration/secret/) get [encryption at rest](https://kubernetes.io/docs/tasks/administer-cluster/encrypt-data/), and pod-to-pod traffic gets mTLS from a service mesh such as Istio or Cilium.

**Draw It For Me**

<TODO>

**Key Takeaways**

- Pod Security Admission enforces the Pod Security Standards per namespace.
- Gatekeeper uses a ConstraintTemplate for the rule and a Constraint to apply it.
- A RuntimeClass runs untrusted pods in gVisor or Kata.
- Secrets need encryption at rest, and traffic between pods needs mTLS.

**Exam Cue**

| Exam cue | What to remember |
| --- | --- |
| Enforce a profile in a namespace | `pod-security.kubernetes.io/enforce: restricted` label |
| Gatekeeper objects | ConstraintTemplate (Rego) and Constraint |
| gVisor handler | `runsc` |
| Use a sandbox | `runtimeClassName` in the pod spec |
| Encryption at rest | `EncryptionConfiguration`, `--encryption-provider-config` |
| First provider in the list | Used to write. `identity` first means no encryption |
| Re-encrypt existing Secrets | `kubectl get secrets -A -o json \| kubectl replace -f -` |
| Pod-to-pod encryption | mTLS with Istio or Cilium |

**My Doubts**

<TODO>

(cks-supply-chain)=
## Supply Chain Security (20%)

> *Scan, Sign, and Restrict Images Before They Reach a Node*

Supply chain security is making sure the cluster only runs images that were built safely, scanned, and come from a trusted source. A minimal base image, such as distroless, has fewer packages and fewer CVEs, and a multi-stage `Dockerfile` keeps build tools out of the final image.

[Trivy](https://trivy.dev/) scans images for known vulnerabilities and generates an SBOM, the list of components in the image, in SPDX or CycloneDX. [kubesec](https://kubesec.io/) and [KubeLinter](https://docs.kubelinter.io/) analyze manifests statically for risky settings, such as privileged containers.

Images are restricted to trusted registries with an admission policy, and signed with [Sigstore cosign](https://docs.sigstore.dev/) so admission can verify them. The `ImagePolicyWebhook` admission plugin sends every image decision to an external service, configured with an `AdmissionConfiguration` file.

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

**Draw It For Me**

<TODO>

**Key Takeaways**

- Minimal and multi-stage images reduce what can be exploited.
- Trivy scans images and produces SBOMs.
- kubesec and KubeLinter catch risky manifests before they're applied.
- Admission restricts registries, and cosign signatures prove the image's origin.
- `ImagePolicyWebhook` with `defaultAllow: false` denies when the webhook is down.

**Exam Cue**

| Exam cue | What to remember |
| --- | --- |
| Scan an image | `trivy image --severity HIGH,CRITICAL nginx:1.27` |
| Generate an SBOM | `trivy image --format cyclonedx nginx:1.27` or `bom generate` |
| SBOM formats | SPDX and CycloneDX |
| Static manifest analysis | `kubesec scan pod.yaml`, KubeLinter |
| Sign and verify | `cosign sign` and `cosign verify` |
| External image decisions | `ImagePolicyWebhook` |
| Enable it | `--enable-admission-plugins=...,ImagePolicyWebhook` and `--admission-control-config-file` |
| Webhook down, `defaultAllow: false` | Pods are rejected |
| Smaller image | Distroless or multi-stage build, no shell or package manager |

**My Doubts**

<TODO>

(cks-runtime)=
## Monitoring, Logging and Runtime Security (20%)

> *Audit Logs Record the API, and Falco Watches the System Calls*

Runtime security is detecting and limiting what happens after a pod starts. [Falco](https://falco.org/) watches system calls and raises alerts from rules, such as a shell started in a container or a write under `/etc`. Its rules live in `/etc/falco/falco_rules.yaml`, and local changes go in `falco_rules.local.yaml`.

An **immutable** container can't change at runtime, with `readOnlyRootFilesystem: true` and an `emptyDir` only where writes are needed. A container that runs privileged or as root isn't immutable, since it can change the host or its own filesystem.

[Audit logs](https://kubernetes.io/docs/tasks/debug/debug-cluster/audit/) record who did what on the API. A policy sets the level per rule, and the first matching rule wins. Let's see an audit policy in practice.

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

The kube-apiserver loads it with `--audit-policy-file` and writes to `--audit-log-path`, with `--audit-log-maxage`, `--audit-log-maxbackup`, and `--audit-log-maxsize` for rotation. Both paths have to be mounted into the static pod as volumes.

**Draw It For Me**

<TODO>

**Key Takeaways**

- Falco detects suspicious behavior from system calls.
- Immutable containers use a read-only root filesystem and no privileges.
- The first matching audit rule wins.
- Audit levels go from `None` to `Metadata`, `Request`, and `RequestResponse`.
- The audit policy and log paths must be mounted into the kube-apiserver pod.

**Exam Cue**

| Exam cue | What to remember |
| --- | --- |
| Falco rules | `/etc/falco/falco_rules.yaml`, override in `falco_rules.local.yaml` |
| Falco output | Logs or `journalctl -u falco`, format set in the rule's `output` |
| Immutable container | `readOnlyRootFilesystem: true`, no `privileged`, not root |
| Audit levels | `None`, `Metadata`, `Request`, `RequestResponse` |
| Audit rule order | The first match wins |
| Enable auditing | `--audit-policy-file` and `--audit-log-path` |
| Rotation flags | `--audit-log-maxage`, `--audit-log-maxbackup`, `--audit-log-maxsize` |
| Audit change has no effect | The files aren't mounted as `hostPath` volumes in the manifest |
| Find a pod's container on the node | `crictl ps` then `crictl inspect` |

**My Doubts**

<TODO>

(cks-cli-cheatsheet)=
## Extra: CKS Tools Cheatsheet

The tool commands the tasks expect:

```bash
kube-bench run --targets=master                                   # CIS checks for the control plane
trivy image --severity HIGH,CRITICAL nginx:1.27                   # vulnerability scan
trivy image --format spdx-json -o sbom.json nginx:1.27            # SBOM
kubesec scan pod.yaml                                             # static analysis of a manifest
cosign verify --key cosign.pub registry.example.com/app:1.0       # signature check
apparmor_parser -q /etc/apparmor.d/k8s-deny-write                 # load a profile
aa-status                                                         # loaded profiles
sha512sum kubelet                                                 # compare with the release checksum
journalctl -u falco -f                                            # Falco alerts
cat /var/log/kubernetes/audit/audit.log | jq 'select(.objectRef.resource=="secrets")'  # audit events
crictl ps && crictl inspect <id>                                  # container on the node
```

## References

- [Certified Kubernetes Security Specialist (CKS) (Linux Foundation)](https://training.linuxfoundation.org/certification/certified-kubernetes-security-specialist/)
- [Certified Kubernetes Security Specialist (CKS) (KodeKloud)](https://notes.kodekloud.com/docs/Certified-Kubernetes-Security-Specialist-CKS/index)
- [Ultimate CKS Mock Exam Series (KodeKloud)](https://notes.kodekloud.com/docs/Ultimate-Certified-Kubernetes-Security-Specialist-CKS-Mock-Exam-Series/index)
- [KodeKloud Notes MCP Server (KodeKloud)](https://notes.kodekloud.com/mcp)
- [Frequently Asked Questions CKA, CKAD, and CKS (Linux Foundation)](https://docs.linuxfoundation.org/tc-docs/certification/faq-cka-ckad-cks)
- [Network Policies (Kubernetes)](https://kubernetes.io/docs/concepts/services-networking/network-policies/)
- [kube-bench (Aqua Security GitHub)](https://github.com/aquasecurity/kube-bench)
- [Restrict a Container's Access to Resources with AppArmor (Kubernetes)](https://kubernetes.io/docs/tutorials/security/apparmor/)
- [Restrict a Container's Syscalls with seccomp (Kubernetes)](https://kubernetes.io/docs/tutorials/security/seccomp/)
- [Pod Security Admission (Kubernetes)](https://kubernetes.io/docs/concepts/security/pod-security-admission/)
- [Runtime Class (Kubernetes)](https://kubernetes.io/docs/concepts/containers/runtime-class/)
- [Encrypting Confidential Data at Rest (Kubernetes)](https://kubernetes.io/docs/tasks/administer-cluster/encrypt-data/)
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
      "description": "My revision notes for the Certified Kubernetes Security Specialist (CKS) exam, one section per domain, from kube-bench and AppArmor to Trivy and Falco, with exam cues and the tool commands I needed.",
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
