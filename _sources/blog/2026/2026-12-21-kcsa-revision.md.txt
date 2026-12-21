---
tags: kubernetes, cncf, certification, exam-revision
date: "2026-12-21"
category: Kubernetes
author: Carlos Neto
title: "KCSA Revision: The Kubernetes and Cloud Native Security Associate Exam, Domain by Domain"
description: "My revision notes for the Kubernetes and Cloud Native Security Associate (KCSA) exam, one section per domain, from the 4Cs to compliance frameworks, with exam cues for each domain."
myst:
  html_meta:
    description: "My revision notes for the Kubernetes and Cloud Native Security Associate (KCSA) exam, one section per domain, from the 4Cs to compliance frameworks, with exam cues for each domain."
og:title: "KCSA Revision: The Kubernetes and Cloud Native Security Associate Exam, Domain by Domain"
og:description: "My revision notes for the Kubernetes and Cloud Native Security Associate (KCSA) exam, one section per domain, from the 4Cs to compliance frameworks, with exam cues for each domain."
---

*__Publication Date:__ 2026/12/21*

---

# KCSA Revision: The Kubernetes and Cloud Native Security Associate Exam, Domain by Domain

This blog post covers my revision for the Kubernetes and Cloud Native Security Associate (KCSA) exam, with a short summary of every exam domain plus its key takeaways, examples, an animated diagram, a cheat sheet of exam cues, and the questions and answers that came up while I studied.

```{toc}
```

(kcsa-overview)=
## Overview of Cloud Native Security (14%)

> *Security Comes in Layers, from the Cloud to the Code*

Cloud native security is the practice of protecting every layer an application depends on, from the cloud account to the code. The [4Cs](https://kubernetes.io/docs/concepts/security/overview/) model names those layers, Cloud, Cluster, Container, and Code, and each one can only be as secure as the layer around it. The KCSA asks about these concepts, not about commands, and questions like what an SBOM is were the gaps that made me want this exam, as I wrote in [Kubestronaut: My Honest Journey (Including Procrastination and Retake)](/blog/2026/2026-11-15-kubestronaut-journey.md).

**Defense in depth** puts controls on every layer, so one failure doesn't expose everything. On the cloud layer that means IAM, network segmentation, and a provider that follows the [shared responsibility model](https://aws.amazon.com/compliance/shared-responsibility-model/), where the provider secures the infrastructure and you secure what you run on it.

Containers share the host kernel, so isolation matters. Namespaces and cgroups separate processes, and a sandboxed runtime such as [gVisor](https://gvisor.dev/) or [Kata Containers](https://katacontainers.io/) adds a user-space kernel or a lightweight VM between the container and the host, selected with a [RuntimeClass](https://kubernetes.io/docs/concepts/containers/runtime-class/).

Images are the main artifact. A private registry, image scanning, signing with [Sigstore cosign](https://docs.sigstore.dev/), and pinning images by digest make sure the cluster runs only what was built and checked. On the code layer, secure coding, dependency scanning, and TLS between services close the model.

**Draw It For Me**

```{animation} /_static/2026/2026-12-21/kcsa-revision-overview/
Animated revision of the Overview of Cloud Native Security domain, with the 4Cs nested on the left, the defense in depth controls of each layer on the right, and a box with what to remember below. Cloud native security protects every layer an app depends on, from the cloud account to the code. The 4Cs wrap each other, so a layer is only as secure as the layer around it. Defense in depth puts a control on every layer, so one failure doesn't expose everything. On the cloud layer, the provider secures the infrastructure, and you secure what runs on it. Containers share the host kernel. Namespaces isolate their processes and cgroups limit their resources. gVisor adds a user-space kernel and Kata a lightweight VM between the container and the host. Images are the main artifact. Scan them, sign them with cosign, and pin them by digest. On the code layer, secure coding, dependency scanning, and TLS between services close the model. An SBOM lists the components inside an artifact, so you know what an image contains.
```

**Key Takeaways**

- The 4Cs are Cloud, Cluster, Container, and Code, each wrapping the next.
- Defense in depth puts a control on every layer.
- The cloud provider secures the infrastructure, and you secure what runs on it.
- Sandboxed runtimes such as gVisor and Kata isolate containers from the host kernel.
- Signed, scanned images pinned by digest protect the artifact.

**Exam Cue**

| Exam cue | What to remember |
| --- | --- |
| The 4Cs | Cloud, Cluster, Container, Code |
| Outer layer compromised | Inner layers can't make up for it |
| Shared responsibility | Provider secures the infrastructure. You secure workloads and data |
| Stronger container isolation | gVisor or Kata Containers, through a RuntimeClass |
| Immutable image reference | The digest, `image@sha256:...` |
| Image signing | Sigstore cosign |
| SBOM | Software Bill of Materials, the list of components in an artifact |

**My Doubts**

<TODO>

(kcsa-components)=
## Kubernetes Cluster Component Security (22%)

> *Every Component Needs TLS, Authentication, and the Least Exposure*

Cluster component security is hardening each piece of the control plane and the nodes so none of them becomes the way in. The [kube-apiserver](https://kubernetes.io/docs/concepts/security/controlling-access/) is the front door, so it gets TLS, anonymous access turned off, and the `Node,RBAC` authorization modes instead of `AlwaysAllow`.

**etcd** holds every object, Secrets included, so only the kube-apiserver should reach it, over mutual TLS on port 2379 (peers use 2380). Secrets are only base64 in etcd until you turn on [encryption at rest](https://kubernetes.io/docs/tasks/administer-cluster/encrypt-data/) with an `EncryptionConfiguration`.

The **kubelet** API on port 10250 can run commands in pods, so it needs `anonymous-auth: false` and `authorization: Webhook`, and the read-only port 10255 stays off. The **kube-controller-manager** and **kube-scheduler** bind to `127.0.0.1` and turn profiling off. The container runtime socket is root on the node, so a pod that mounts it controls the host.

Let's see a hardened kubelet configuration in practice.

```yaml
apiVersion: kubelet.config.k8s.io/v1beta1
kind: KubeletConfiguration
authentication:
  anonymous:
    enabled: false                     # no unauthenticated calls to 10250
  webhook:
    enabled: true                      # checks tokens with the kube-apiserver
authorization:
  mode: Webhook                        # AlwaysAllow lets anyone with access run commands
readOnlyPort: 0                        # turns 10255 off
protectKernelDefaults: true
```

On the client side, the [kubeconfig](https://kubernetes.io/docs/concepts/configuration/organize-cluster-access-kubeconfig/) holds credentials, so it's protected like a password. `kubectl proxy` opens the API on `127.0.0.1:8001` with your credentials, and binding it to another address exposes them. [Pod Security](https://kubernetes.io/docs/concepts/security/pod-security-standards/) and NetworkPolicies, covered in [Kubernetes Security Fundamentals](#kcsa-fundamentals), protect the workloads on top.

**Draw It For Me**

```{animation} /_static/2026/2026-12-21/kcsa-revision-components/
Animated revision of the Kubernetes Cluster Component Security domain, with the clients on the left, the control plane in the middle, node-1 on the right, and a box with what to remember below. The kube-apiserver is the front door. It needs TLS, anonymous access off, and Node,RBAC authorization. Only the kube-apiserver reaches etcd, over mutual TLS on 2379. Peers talk on 2380. Secrets are only base64 in etcd until an EncryptionConfiguration turns on encryption at rest. The kubelet API on 10250 runs commands in pods, so it needs anonymous auth off and Webhook authorization. A hardened kubelet configuration does both and turns the read-only port 10255 off. The controller manager and the scheduler bind to 127.0.0.1 and turn profiling off. The container runtime socket is root on the node, so a pod that mounts it controls the host. A kubeconfig holds credentials, yours and kube-proxy's, so protect it like a password. kubectl proxy opens the API on 127.0.0.1:8001 with your credentials. Another address exposes them.
```

**Key Takeaways**

- Only the kube-apiserver talks to etcd, over mutual TLS.
- Secrets are base64 in etcd until encryption at rest is configured.
- The kubelet needs anonymous auth off and Webhook authorization.
- The controller manager and scheduler bind to localhost.
- Mounting the container runtime socket gives control of the node.

**Exam Cue**

| Exam cue | What to remember |
| --- | --- |
| Who talks to etcd | Only the kube-apiserver |
| etcd ports | 2379 for clients, 2380 for peers |
| "Secrets are encrypted in etcd by default" | False. They're base64 until encryption at rest is set |
| Encryption at rest | `EncryptionConfiguration`, passed with `--encryption-provider-config` |
| Kubelet API | 10250, needs `anonymous-auth=false` and `authorization-mode=Webhook` |
| Kubelet read-only port | 10255, turn it off |
| kube-apiserver authorization modes | `Node,RBAC`, never `AlwaysAllow` |
| Controller manager and scheduler | Bind to `127.0.0.1`, `--profiling=false` |
| `kubectl proxy` | `127.0.0.1:8001`, uses your credentials |
| Container runtime socket in a pod | Full control of the node |
| kube-proxy | Keep its kubeconfig and metrics port private |

**My Doubts**

<TODO>

(kcsa-fundamentals)=
## Kubernetes Security Fundamentals (22%)

> *Authentication, RBAC, and Admission Decide What Reaches the Cluster*

Kubernetes security fundamentals are the built-in controls every cluster has. They decide who can call the API, what they can do, which pods are allowed to run, and what they can reach. Every API request passes [authentication](https://kubernetes.io/docs/reference/access-authn-authz/authentication/), then [authorization](https://kubernetes.io/docs/reference/access-authn-authz/authorization/), then [admission control](https://kubernetes.io/docs/reference/access-authn-authz/admission-controllers/).

Kubernetes has no user objects. People authenticate with client certificates or OIDC tokens, and pods with ServiceAccount tokens. [RBAC](https://kubernetes.io/docs/reference/access-authn-authz/rbac/) grants permissions with Roles and ClusterRoles bound to subjects, and everything not granted is denied, so least privilege means the smallest set of verbs and resources.

[Pod Security Standards](https://kubernetes.io/docs/concepts/security/pod-security-standards/) define three profiles. **Privileged** has no restrictions, **Baseline** blocks known escalations such as privileged containers and host namespaces, and **Restricted** also requires non-root and dropped capabilities. [Pod Security Admission](https://kubernetes.io/docs/concepts/security/pod-security-admission/) applies them per namespace with labels.

```yaml
apiVersion: v1
kind: Namespace
metadata:
  name: shop
  labels:
    pod-security.kubernetes.io/enforce: baseline     # rejects violating pods
    pod-security.kubernetes.io/warn: restricted      # warns the user, allows the pod
    pod-security.kubernetes.io/audit: restricted     # records it in the audit log
```

A [security context](https://kubernetes.io/docs/tasks/configure-pod-container/security-context/) sets `runAsNonRoot`, `readOnlyRootFilesystem`, `allowPrivilegeEscalation: false`, and dropped capabilities per pod or container. A [NetworkPolicy](https://kubernetes.io/docs/concepts/services-networking/network-policies/) restricts traffic, and without one everything is allowed. A [ResourceQuota](https://kubernetes.io/docs/concepts/policy/resource-quotas/) and a LimitRange cap what a namespace can consume, which stops one tenant from starving the others.

[Secrets](https://kubernetes.io/docs/concepts/configuration/secret/) hold credentials, base64 encoded, not encrypted. [Auditing](https://kubernetes.io/docs/tasks/debug/debug-cluster/audit/) records who did what on the API, with a policy that sets a level per rule, from `None` to `Metadata`, `Request`, and `RequestResponse`.

**Draw It For Me**

```{animation} /_static/2026/2026-12-21/kcsa-revision-fundamentals/
Animated revision of the Kubernetes Security Fundamentals domain, with the subjects on the left, the kube-apiserver stages in the middle, the shop namespace on the right, and a box with what to remember below. Every API request passes authentication, then authorization, then admission control. Kubernetes has no user objects. People use certificates or OIDC tokens, and pods ServiceAccount tokens. RBAC grants verbs on resources through Roles and bindings. Everything not granted is denied. Pod Security Standards are Privileged, Baseline, and Restricted, applied to a namespace with labels. With enforce baseline, a privileged pod is rejected. warn and audit only report Restricted violations. A security context makes the container non-root, read-only, and without extra capabilities. Without a NetworkPolicy all traffic is allowed. Once one selects db, only web reaches it. A ResourceQuota and a LimitRange cap what a namespace consumes, so one tenant can't starve the others. Secrets hold credentials as base64, which is an encoding, not encryption. Auditing records who did what on the API, with a level per rule from None to RequestResponse.
```

**Key Takeaways**

- Every API request is authenticated, authorized, then admitted.
- Kubernetes has no user objects, and RBAC denies everything not granted.
- Pod Security Standards are Privileged, Baseline, and Restricted, applied with namespace labels.
- A security context makes containers non-root, read-only, and without extra capabilities.
- Secrets are only base64, and audit logs record who did what.

**Exam Cue**

| Exam cue | What to remember |
| --- | --- |
| Request order in the API | Authentication, authorization, admission |
| "Kubernetes stores users" | False. Users come from certificates or an identity provider |
| RBAC default | Deny. Only granted verbs are allowed |
| Pod Security profiles | Privileged, Baseline, Restricted |
| "Which profile blocks privileged containers" | Baseline, and Restricted |
| Pod Security Admission modes | `enforce`, `audit`, `warn` |
| Pod Security replaced | PodSecurityPolicy, removed in 1.25 |
| Non-root container | `runAsNonRoot: true` |
| Block escalation | `allowPrivilegeEscalation: false` |
| Secret encoding | base64, not encryption |
| Audit levels | `None`, `Metadata`, `Request`, `RequestResponse` |
| Audit stages | `RequestReceived`, `ResponseStarted`, `ResponseComplete`, `Panic` |
| Limit a namespace's consumption | ResourceQuota and LimitRange |

**My Doubts**

<TODO>

(kcsa-threat-model)=
## Kubernetes Threat Model (16%)

> *Attacks Cross Trust Boundaries, So Controls Sit on Them*

A threat model is a map of what an attacker could do to the cluster, where they would get in, and what they would go after. It starts from the **trust boundaries**, the points where data passes between parts with different privileges, such as a user to the kube-apiserver, a pod to the node, or one namespace to another.

The KCSA groups attacks in categories. **Persistence** keeps access after a restart, through a malicious DaemonSet, a CronJob, or a static pod. **Denial of service** exhausts CPU, memory, or the API, which quotas and limits contain. **Malicious code execution** comes from a vulnerable application or an untrusted image.

A **compromised container** tries to break out through privileged mode, host mounts, or the runtime socket. An **attacker on the network** sniffs or spoofs traffic between pods, which mTLS and NetworkPolicies stop. **Access to sensitive data** goes after Secrets, etcd, or the kubeconfig. **Privilege escalation** turns a small foothold into cluster admin, often through overly broad RBAC, such as permission to create pods or read Secrets.

**Draw It For Me**

```{animation} /_static/2026/2026-12-21/kcsa-revision-threat-model/
Animated revision of the Kubernetes Threat Model domain, with the outside of the cluster on the left, the control plane in the middle, node-1 on the right, the trust boundaries as dashed lines, and a box with what to remember below. A threat model maps what an attacker could do, where they would get in, and what they would go after. Trust boundaries are where privileges change, such as user to API, pod to node, or namespace to namespace. Persistence keeps access after a restart, through a malicious DaemonSet, a CronJob, or a static pod. Denial of service exhausts CPU, memory, or the API. Quotas, limits, and rate limits contain it. Malicious code execution comes from a vulnerable application or an untrusted image. A compromised container escapes through privileged mode, host mounts, or the runtime socket. An attacker on the network sniffs or spoofs traffic between pods. mTLS and NetworkPolicies stop it. Access to sensitive data goes after Secrets, etcd, and kubeconfig files. Privilege escalation turns a foothold into cluster admin, often through permission to create pods.
```

**Key Takeaways**

- Trust boundaries are where privileges change, and controls belong there.
- Persistence uses workloads that come back, such as DaemonSets, CronJobs, and static pods.
- Quotas and limits contain denial of service.
- Privileged pods, host mounts, and the runtime socket are the usual container escapes.
- Broad RBAC, such as creating pods or reading Secrets, leads to privilege escalation.

**Exam Cue**

| Exam cue | What to remember |
| --- | --- |
| Trust boundary | Where data crosses between different privilege levels |
| Persistence | Malicious DaemonSet, CronJob, static pod, or modified image |
| Denial of service mitigation | ResourceQuota, LimitRange, API rate limits |
| Container escape paths | `privileged: true`, `hostPath`, host namespaces, runtime socket |
| Attacker on the network | mTLS and NetworkPolicies |
| Sensitive data targets | Secrets, etcd, kubeconfig files |
| "Create pods" permission | Can lead to escalation by mounting Secrets or running privileged |
| Malicious code execution | Untrusted images or a vulnerable application |

**My Doubts**

<TODO>

(kcsa-platform)=
## Platform Security (16%)

> *Admission Blocks Bad Workloads and Falco Catches Bad Behavior*

Platform security is the set of tools around the cluster that protect what runs on it, covering images, admission, runtime, and the traffic between services. It catches what the built-in controls don't, such as a vulnerable image or a shell opened inside a running container.

Image security starts with a minimal base image, such as distroless or Alpine, which has fewer packages to attack. [Trivy](https://trivy.dev/) scans images for known CVEs, and the private registry and signatures make sure only checked images reach the cluster.

[Admission controllers](https://kubernetes.io/docs/reference/access-authn-authz/admission-controllers/) intercept API requests after authorization. Mutating ones change the object first, then validating ones accept or reject it. [OPA Gatekeeper](https://open-policy-agent.github.io/gatekeeper/) and [Kyverno](https://kyverno.io/) use these webhooks to enforce policies, such as allowing only images from a trusted registry, and `ImagePolicyWebhook` delegates image decisions to an external service.

[Falco](https://falco.org/) watches system calls at runtime and alerts on suspicious behavior, such as a shell in a container or a write to `/etc`. Its rules have a `condition`, an `output`, and a `priority`.

```yaml
- rule: Shell in container
  desc: A shell was started inside a container
  condition: spawned_process and container and proc.name in (bash, sh)   # syscall-based
  output: "Shell in container (user=%user.name container=%container.name)"
  priority: WARNING
```

A service mesh such as Istio encrypts traffic between pods with mTLS, where both sides present certificates, unlike one-way TLS where only the server does. Kubernetes has its own PKI, and the [certificates API](https://kubernetes.io/docs/reference/access-authn-authz/certificate-signing-requests/) signs client certificates through a CertificateSigningRequest.

**Draw It For Me**

```{animation} /_static/2026/2026-12-21/kcsa-revision-platform/
Animated revision of the Platform Security domain, with the images on the left, the kube-apiserver admission stages in the middle, node-1 on the right, and a box with what to remember below. Platform security protects what runs on the cluster, from images and admission to runtime and traffic. A minimal base image such as distroless or Alpine has fewer packages to attack. Trivy scans the image for known CVEs, and the private registry and signatures keep only checked images. Admission controllers run after authorization. Mutating ones change the object, then validating ones decide. Gatekeeper and Kyverno enforce policies through webhooks, such as only images from a trusted registry. Falco watches system calls at runtime and alerts on a shell in a container or a write to /etc. Istio encrypts traffic between pods with mTLS. Both sides present certificates, unlike one-way TLS. Kubernetes has its own PKI, and the certificates API signs client certificates through a CSR.
```

**Key Takeaways**

- Minimal base images and Trivy scans reduce known vulnerabilities.
- Mutating admission runs before validating admission.
- Gatekeeper and Kyverno enforce policies through admission webhooks.
- Falco detects suspicious behavior from system calls at runtime.
- mTLS authenticates both sides, and one-way TLS only the server.

**Exam Cue**

| Exam cue | What to remember |
| --- | --- |
| Image vulnerability scanner | Trivy |
| Smaller attack surface | Distroless or minimal base images |
| Admission order | Mutating, then validating |
| Policy engines | OPA Gatekeeper (Rego) and Kyverno (YAML) |
| External image check | `ImagePolicyWebhook` |
| Runtime threat detection | Falco, from syscalls |
| Falco rule fields | `rule`, `desc`, `condition`, `output`, `priority` |
| One-way TLS versus mTLS | Only the server proves identity versus both sides |
| Sign a client certificate in the cluster | CertificateSigningRequest |
| Istio security | mTLS between workloads, identities from `istiod` |

**My Doubts**

<TODO>

(kcsa-compliance)=
## Compliance and Security Frameworks (10%)

> *Benchmarks and Frameworks Turn Security into a Checklist*

Compliance is proving that the cluster follows a known set of rules, from a regulation or an industry benchmark. Security frameworks give the rules and the threat models, and tools check them automatically so the proof doesn't depend on manual reviews.

The [CIS Kubernetes Benchmark](https://www.cisecurity.org/benchmark/kubernetes) lists hardening checks for every component, and [kube-bench](https://github.com/aquasecurity/kube-bench) runs them. Regulations such as PCI DSS, HIPAA, and GDPR set the requirements, and NIST frameworks organize the controls.

For threat modeling, **STRIDE** classifies threats as Spoofing, Tampering, Repudiation, Information disclosure, Denial of service, and Elevation of privilege. [MITRE ATT&CK](https://attack.mitre.org/matrices/enterprise/containers/) catalogs real attacker tactics and techniques, with a matrix for containers.

Supply chain compliance proves where software came from. An **SBOM** lists the components of an artifact, in SPDX or CycloneDX format. [SLSA](https://slsa.dev/) defines levels of build integrity, [in-toto](https://in-toto.io/) attests every step of the pipeline, and Sigstore signs the results.

**Draw It For Me**

```{animation} /_static/2026/2026-12-21/kcsa-revision-compliance/
Animated revision of the Compliance and Security Frameworks domain, with the rules on the left, the threat modeling frameworks in the middle, the supply chain on the right, and a box with what to remember below. Compliance proves the cluster follows a known set of rules, from a regulation or an industry benchmark. The CIS Kubernetes Benchmark lists hardening checks for every component, and kube-bench runs them. Regulations such as PCI DSS, HIPAA, and GDPR set the requirements, and NIST frameworks organize controls. STRIDE classifies threats in six categories, one for each letter. MITRE ATT&CK catalogs real attacker tactics and techniques, with a matrix for containers. An SBOM lists the components of an artifact, in SPDX or CycloneDX format. SLSA sets levels of build integrity, in-toto attests each pipeline step, and Sigstore signs the results.
```

**Key Takeaways**

- The CIS Benchmark lists hardening checks, and kube-bench runs them.
- STRIDE classifies threats, and MITRE ATT&CK catalogs real techniques.
- An SBOM lists the components of an artifact, in SPDX or CycloneDX.
- SLSA, in-toto, and Sigstore prove how and where software was built.

**Exam Cue**

| Exam cue | What to remember |
| --- | --- |
| Run the CIS Benchmark | kube-bench |
| STRIDE | Spoofing, Tampering, Repudiation, Information disclosure, Denial of service, Elevation of privilege |
| Catalog of attacker techniques | MITRE ATT&CK |
| SBOM formats | SPDX and CycloneDX |
| Build integrity levels | SLSA |
| Attest every pipeline step | in-toto |
| Payment card data | PCI DSS |
| Health data | HIPAA |
| Personal data in the EU | GDPR |

**My Doubts**

<TODO>

(kcsa-ports)=
## Extra: Kubernetes Ports Cheatsheet

The component ports the exam asks about:

| Port | What listens |
| --- | --- |
| 6443 | kube-apiserver |
| 2379<br>2380 | etcd clients and etcd peers |
| 10250 | kubelet API |
| 10255 | kubelet read-only, turn it off |
| 10257 | kube-controller-manager |
| 10259 | kube-scheduler |
| 30000-32767 | NodePort Services |

## References

- [Kubernetes and Cloud Native Security Associate (KCSA) (Linux Foundation)](https://training.linuxfoundation.org/certification/kubernetes-and-cloud-native-security-associate-kcsa/)
- [Kubernetes and Cloud Native Security Associate (KCSA) (KodeKloud)](https://notes.kodekloud.com/docs/Kubernetes-and-Cloud-Native-Security-Associate-KCSA/index)
- [KodeKloud Notes MCP Server (KodeKloud)](https://notes.kodekloud.com/mcp)
- [The 4Cs of Cloud Native Security (KodeKloud)](https://notes.kodekloud.com/docs/Kubernetes-and-Cloud-Native-Security-Associate-KCSA/Overview-of-Cloud-Native-Security/The-4Cs-of-Cloud-Native-Security/page)
- [Kubernetes Isolation Techniques (KodeKloud)](https://notes.kodekloud.com/docs/Kubernetes-and-Cloud-Native-Security-Associate-KCSA/Overview-of-Cloud-Native-Security/Kubernetes-Isolation-Techniques/page)
- [Securing Etcd (KodeKloud)](https://notes.kodekloud.com/docs/Kubernetes-and-Cloud-Native-Security-Associate-KCSA/Kubernetes-Cluster-Component-Security/Securing-Etcd/page)
- [Securing the Kubelet (KodeKloud)](https://notes.kodekloud.com/docs/Kubernetes-and-Cloud-Native-Security-Associate-KCSA/Kubernetes-Cluster-Component-Security/Securing-the-Kubelet/page)
- [Pod Security Standards and Pod Security Admissions (KodeKloud)](https://notes.kodekloud.com/docs/Kubernetes-and-Cloud-Native-Security-Associate-KCSA/Kubernetes-Security-Fundamentals/Pod-Security-Standards-Pod-Security-Admissions/page)
- [Kubernetes Auditing (KodeKloud)](https://notes.kodekloud.com/docs/Kubernetes-and-Cloud-Native-Security-Associate-KCSA/Kubernetes-Security-Fundamentals/Kubernets-Auditing/page)
- [Kubernetes Trust Boundaries and Data Flow (KodeKloud)](https://notes.kodekloud.com/docs/Kubernetes-and-Cloud-Native-Security-Associate-KCSA/Kubernetes-Threat-Model/Kubernetes-Trust-Boundaries-and-Data-Flow/page)
- [Privilege Escalation (KodeKloud)](https://notes.kodekloud.com/docs/Kubernetes-and-Cloud-Native-Security-Associate-KCSA/Kubernetes-Threat-Model/Privilege-Escalation/page)
- [Admission Controllers (KodeKloud)](https://notes.kodekloud.com/docs/Kubernetes-and-Cloud-Native-Security-Associate-KCSA/Platform-Security/Admission-Controllers/page)
- [Use Falco to Detect Threats (KodeKloud)](https://notes.kodekloud.com/docs/Kubernetes-and-Cloud-Native-Security-Associate-KCSA/Platform-Security/Use-Falco-to-Detect-Threats/page)
- [Threat Modelling Frameworks (KodeKloud)](https://notes.kodekloud.com/docs/Kubernetes-and-Cloud-Native-Security-Associate-KCSA/Compliance-and-Security-Frameworks/Threat-Modelling-Frameworks/page)
- [Supply Chain Compliance (KodeKloud)](https://notes.kodekloud.com/docs/Kubernetes-and-Cloud-Native-Security-Associate-KCSA/Compliance-and-Security-Frameworks/Supply-Chain-Compliance/page)
- [Overview of Cloud Native Security (Kubernetes)](https://kubernetes.io/docs/concepts/security/overview/)
- [Pod Security Standards (Kubernetes)](https://kubernetes.io/docs/concepts/security/pod-security-standards/)
- [Encrypting Confidential Data at Rest (Kubernetes)](https://kubernetes.io/docs/tasks/administer-cluster/encrypt-data/)
- [Auditing (Kubernetes)](https://kubernetes.io/docs/tasks/debug/debug-cluster/audit/)
- [CIS Kubernetes Benchmark (CIS)](https://www.cisecurity.org/benchmark/kubernetes)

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
      "headline": "KCSA Revision: The Kubernetes and Cloud Native Security Associate Exam, Domain by Domain",
      "description": "My revision notes for the Kubernetes and Cloud Native Security Associate (KCSA) exam, one section per domain, from the 4Cs to compliance frameworks, with exam cues for each domain.",
      "datePublished": "2026-12-21",
      "inLanguage": "en",
      "url": "https://carlosneto.dev/blog/2026/2026-12-21-kcsa-revision/",
      "mainEntityOfPage": "https://carlosneto.dev/blog/2026/2026-12-21-kcsa-revision/",
      "keywords": ["Kubernetes", "KCSA", "Kubernetes Security", "Cloud Native Security", "Certification"],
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
        {"@type": "ListItem", "position": 3, "name": "KCSA Revision: The Kubernetes and Cloud Native Security Associate Exam, Domain by Domain"}
      ]
    }
  ]
}
</script>
```
