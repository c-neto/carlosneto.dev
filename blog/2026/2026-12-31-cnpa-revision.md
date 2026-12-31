---
tags: kubernetes, revision
date: "2026-12-31"
author: Carlos Neto
title: "CNPA Revision: Certified Cloud Native Platform Engineering Associate"
card: "Platform engineering is more than a portal. All CNPA domains show why."
description: "My revision notes for the Certified Cloud Native Platform Engineering Associate (CNPA) exam, one section per domain, from golden paths and platform APIs to GitOps, policy as code, and DORA metrics, with exam cues for each domain."
myst:
  html_meta:
    description: "My revision notes for the Certified Cloud Native Platform Engineering Associate (CNPA) exam, one section per domain, from golden paths and platform APIs to GitOps, policy as code, and DORA metrics, with exam cues for each domain."
og:title: "CNPA Revision: Certified Cloud Native Platform Engineering Associate"
og:description: "My revision notes for the Certified Cloud Native Platform Engineering Associate (CNPA) exam, one section per domain, from golden paths and platform APIs to GitOps, policy as code, and DORA metrics, with exam cues for each domain."
---

*__Publication Date:__ 2026/12/31*

---

# CNPA Revision: Certified Cloud Native Platform Engineering Associate

Revision for the Certified Cloud Native Platform Engineering Associate (CNPA) exam, with domain summaries, animations, and exam cues.

(cnpa-fundamentals)=
## Platform Engineering Core Fundamentals (36%)

> *A Platform Is a Product for Developers, and Golden Paths Are Its Features*

Platform engineering is the discipline of building and running an internal platform that gives application teams self-service access to the infrastructure and tools they need. It lowers their **cognitive load**, so they ship features instead of learning every tool, while security, cost, and reliability stay consistent.

The [CNCF Platforms White Paper](https://tag-app-delivery.cncf.io/whitepapers/platforms/) describes the platform as a layer between the application teams and the providers of capabilities, internal or external. Developers consume it through portals, APIs, CLIs, and templates, and behind those interfaces the platform automates the providers.

| Capability | Examples |
| --- | --- |
| Interfaces | Web portals, APIs, CLIs, golden path templates, and docs |
| Automation | Building, testing, delivering, and verifying services |
| Development | Hosted IDEs and remote development environments |
| Runtime services | Compute, network, storage, databases, messaging |
| Cross-cutting | Observability, identity, secrets, security, artifact storage |

The platform is treated as a **product**. Its users are the developers, so the platform team does user research, keeps a roadmap, and measures adoption. A good platform has documentation and onboarding, works by self-service, is secure by default, and stays optional and composable.

A **golden path** is an opinionated, supported way to do a common task, such as creating a service. The **thinnest viable platform** starts as small as possible, even a wiki page of conventions, and grows with demand.

[DevOps](https://dora.dev/capabilities/) is a way of working where development and operations share the responsibility for software, supported by automation and feedback. Platform engineering doesn't replace it. It packages practices such as CI, delivery, infrastructure as code, and monitoring into self-service, so each team doesn't build them alone.

[Team Topologies](https://teamtopologies.com/key-concepts) names four team types and how they interact. A platform team mostly works **as a service**, with **collaboration** while something new is discovered and **facilitating** when the goal is to teach.

| Team type | What it does |
| --- | --- |
| Stream-aligned | Delivers features for one flow of business value |
| Platform | Provides internal services that the others consume |
| Enabling | Coaches teams to gain a capability |
| Complicated-subsystem | Owns a part that needs rare specialist knowledge |

The [Platform Engineering Maturity Model](https://tag-app-delivery.cncf.io/whitepapers/platform-eng-maturity-model/) rates five aspects across four levels. It is a tool to find the next step, and a higher level isn't a goal for every organization.

| Aspect | Provisional | Operational | Scalable | Optimizing |
| --- | --- | --- | --- | --- |
| Investment | Voluntary or temporary | Dedicated team | As product | Enabled ecosystem |
| Adoption | Erratic | Extrinsic push | Intrinsic pull | Participatory |
| Interfaces | Custom processes | Standard tooling | Self-service solutions | Integrated services |
| Operations | By request | Centrally tracked | Centrally enabled | Managed services |
| Measurement | Ad hoc | Consistent collection | Insights | Quantitative and qualitative |

[Declarative management](https://kubernetes.io/docs/concepts/overview/working-with-objects/object-management/) describes the desired state and lets a controller reach it, as `kubectl apply` does with files. Imperative management lists the steps or commands. Platforms prefer declarative resources because they can be versioned, reviewed, and reconciled again after a change.

An **environment** is a place where the application runs with its own configuration and access, such as development, staging, and production. A preview environment is created for a pull request and destroyed after it. The same artifact moves through them, and only the configuration changes.

[Continuous integration](https://dora.dev/capabilities/continuous-integration/) merges small changes often and builds and tests each one. [Continuous delivery](https://dora.dev/capabilities/continuous-delivery/) keeps every change ready to release, and continuous deployment releases it with no manual step. Both are covered in [Continuous Delivery](#cnpa-continuous-delivery).

**Draw It For Me**

<TODO>

**Key Takeaways**

- Platform engineering gives developers self-service and lowers their cognitive load.
- The platform is a product, with developers as its users.
- Golden paths are supported defaults, not mandates.
- DevOps is a way of working, and the platform turns its practices into self-service.
- Team Topologies has stream-aligned, platform, enabling, and complicated-subsystem teams.
- The CNCF maturity model goes from Provisional to Operational, Scalable, and Optimizing.
- Declarative resources describe the desired state, and controllers reconcile it.

:::{dropdown} Exam Cue
| Exam cue | What to remember |
| --- | --- |
| Main goal of a platform | Self-service that reduces developers' cognitive load |
| Platform as a product | Developers are customers, with research, roadmap, and feedback |
| "The platform team builds what it finds interesting" | False. It builds what its users need |
| Golden path | Opinionated, supported, optional way to do a common task |
| "Developers must be forced to use the platform" | False. Adoption should come from it being useful and easy |
| Thinnest viable platform | Start small and grow with demand |
| "Platform engineering replaces DevOps" | False. It scales DevOps practices through self-service |
| Team that delivers features | Stream-aligned |
| Team that coaches others | Enabling |
| Platform team interaction | X-as-a-Service |
| Maturity levels | Provisional, Operational, Scalable, Optimizing |
| Maturity aspects | Investment, adoption, interfaces, operations, measurement |
| Adoption at the Scalable level | Intrinsic pull |
| Declarative versus imperative | Desired state reconciled versus steps executed |
| Continuous delivery versus deployment | Ready to release versus released automatically |
| "Each environment rebuilds the image" | False. Build once and promote the same artifact |
:::

**My Doubts**

<TODO>

(cnpa-developer-experience)=
## IDPs and Developer Experience (8%)

> *The Portal Is the Front Door, and the Platform Is the House Behind It*

An **internal developer platform** (IDP) is the set of tools, APIs, and automation that the platform team provides. An **internal developer portal** is the web interface in front of it, where developers find services, documentation, and templates. A portal with no platform behind it can show information but can't provision anything.

Developer experience is how easy the platform is to use. The same capabilities are reached through the portal, a CLI, or an API, so a developer picks the interface that fits the work and automation uses the API. Self-service replaces the ticket queue.

An **API-driven service catalog** lists what exists and what can be requested, each with an owner, documentation, and an API behind it. [Backstage](/blog/2026/2026-12-30-cba-revision.md) is the best-known portal framework, and its [software catalog](https://backstage.io/docs/features/software-catalog/) and templates cover ownership and creation.

A portal helps adoption when it is where the daily work happens. Good signs are a new developer shipping on the first days, a template that creates a working service in minutes, and documentation next to the code.

[AI and ML](https://www.cncf.io/reports/cloud-native-artificial-intelligence-whitepaper/) help a platform detect anomalies, group related alerts, forecast capacity, and answer questions about the documentation. Changes they suggest still go through the same Git review and [policies](#cnpa-observability-security) as any other change.

**Draw It For Me**

<TODO>

**Key Takeaways**

- The platform is the capabilities, and the portal is an interface to them.
- Self-service works through a portal, a CLI, or an API.
- A service catalog records what exists, who owns it, and how to request more.
- Templates and docs next to the code shorten onboarding and remove tickets.
- AI helps with detection and answers, inside the same controls as other changes.

:::{dropdown} Exam Cue
| Exam cue | What to remember |
| --- | --- |
| Internal developer platform | The capabilities, tools, and automation |
| Internal developer portal | The web interface in front of the platform |
| "A portal is a platform" | False. The portal is one interface to it |
| Portal example | Backstage |
| Self-service interfaces | Portal, CLI, API |
| What self-service replaces | Ticket-based provisioning |
| Find the owner of a service | Service catalog |
| Faster onboarding | Templates, golden paths, and docs next to the code |
| AI in platform automation | Anomaly detection, alert grouping, forecasting, assistants |
| "AI changes can skip policy and review" | False. The same controls apply |
:::

**My Doubts**

<TODO>

(cnpa-platform-apis)=
## Platform APIs and Provisioning Infrastructure (12%)

> *Custom Resources Turn Infrastructure into an API the Platform Reconciles*

A platform API is the contract developers use to ask for a capability, such as a database or a namespace, without knowing how it is built. On Kubernetes, a [CustomResourceDefinition](https://kubernetes.io/docs/concepts/extend-kubernetes/api-extension/custom-resources/) (CRD) adds a new kind to the API, with a schema, and RBAC controls who can use it.

A [controller](https://kubernetes.io/docs/concepts/architecture/controller/) runs a **reconciliation loop**. It observes the actual state, compares it with the desired state, and acts to close the gap, again and again. Drift made by hand is corrected, and a failed step is retried on the next pass.

The [operator pattern](https://kubernetes.io/docs/concepts/extend-kubernetes/operator/) combines a CRD with a controller that holds the operational knowledge of one application, such as how to back up, upgrade, or fail over a database. It is how an external system gets integrated into the Kubernetes API.

[Crossplane](https://docs.crossplane.io/latest/whats-new/) builds platform APIs without writing a controller. A [CompositeResourceDefinition](https://docs.crossplane.io/latest/composition/composite-resource-definitions/) (XRD) defines the API, a [Composition](https://docs.crossplane.io/latest/composition/compositions/) maps it to real resources, and [providers](https://docs.crossplane.io/latest/packages/providers/) add the resources of each cloud.

In Crossplane v2 a developer creates the composite resource directly in a namespace. The claims of earlier versions exist only for backward compatibility. Let's see the API and a request.

```yaml
apiVersion: apiextensions.crossplane.io/v2
kind: CompositeResourceDefinition
metadata:
  name: databases.platform.example.com        # <plural>.<group>
spec:
  scope: Namespaced                           # the default in v2
  group: platform.example.com
  names:
    kind: Database
    plural: databases
  versions:
    - name: v1alpha1
      served: true
      referenceable: true                     # the version Compositions use
      schema:
        openAPIV3Schema:
          type: object
          properties:
            spec:
              type: object
              properties:
                engine: {type: string}
                size: {type: string, enum: [small, large]}   # what developers choose
---
apiVersion: platform.example.com/v1alpha1
kind: Database                                # the developer's request
metadata:
  name: orders-db
  namespace: shop
spec:
  engine: postgres
  size: small                                 # the Composition decides what small means
```

[Cluster API](https://cluster-api.sigs.k8s.io/) applies the same idea to whole Kubernetes clusters. [Terraform](https://developer.hashicorp.com/terraform/intro) also describes infrastructure as code and keeps a state file, but it changes things when someone runs it, while a controller reconciles all the time.

**Draw It For Me**

<TODO>

**Key Takeaways**

- A platform API hides how a capability is built behind a simple contract.
- CRDs define the API, and controllers reconcile it.
- An operator is a controller with the operational knowledge of an application.
- Crossplane uses XRDs for the API and Compositions for the implementation.
- Terraform applies on demand, and controllers reconcile continuously.
- Cluster API manages clusters as Kubernetes resources.

:::{dropdown} Exam Cue
| Exam cue | What to remember |
| --- | --- |
| Extend the Kubernetes API | CRD |
| "A CRD alone provisions a database" | False. A controller has to act on it |
| Reconciliation loop | Observe, compare with desired state, act, repeat |
| Manual change to a managed resource | Reverted by the controller |
| Operator | CRD plus a controller with domain knowledge |
| Crossplane API definition | CompositeResourceDefinition (XRD) |
| Crossplane implementation | Composition |
| Crossplane cloud integration | Providers |
| Developer request in Crossplane v2 | A namespaced composite resource |
| Terraform versus Crossplane | Run on demand versus continuous reconciliation |
| Clusters as resources | Cluster API |
| Self-service with guardrails | A schema that limits the choices, plus RBAC and policy |
:::

**My Doubts**

<TODO>

(cnpa-continuous-delivery)=
## Continuous Delivery and Platform Engineering (16%)

> *GitOps Makes Every Change a Commit the Cluster Reconciles*

Continuous delivery is the automated path from a merged change to production, and the platform offers it as a golden path so teams don't build their own pipelines. A CI pipeline typically checks out the code, runs tests and scans, builds an image, and pushes it to a registry, with [Tekton](https://tekton.dev/) as a Kubernetes-native option.

CI produces one versioned artifact, and CD deploys that artifact through the environments. In a push model the pipeline applies it to the cluster with its own credentials. In a pull model CI only updates the configuration repository, and an agent in the cluster applies the change.

[GitOps](https://opengitops.dev/) is the pull model with four principles. The desired state is declarative, versioned and immutable, pulled automatically by an agent such as [Argo CD](/blog/2026/2026-12-29-capa-revision.md) or [Flux](https://fluxcd.io/), and continuously reconciled. Every change has an author and history, and rollback is a revert.

For several environments, one configuration repository keeps the shared manifests once and the differences per environment, with [Kustomize](https://kustomize.io/) overlays or Helm values. Promotion is a pull request that changes the version in the next environment.

```text
config/
├── base/                          # manifests shared by every environment
└── envs/
    ├── dev/kustomization.yaml     # CI updates the image tag here
    ├── staging/kustomization.yaml # promoted by pull request
    └── prod/kustomization.yaml    # promoted by pull request, with approval
```

| Strategy | How the new version gets traffic |
| --- | --- |
| [Recreate](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/#recreate-deployment) | Old pods stop before new ones start, with downtime |
| [Rolling](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/#rolling-update-deployment) | Pods are replaced gradually |
| Blue/green | All traffic switches at once between two versions |
| Canary | A small share goes first and grows |

**Progressive delivery** automates canaries with metric analysis, through [Argo Rollouts](https://argo-rollouts.readthedocs.io/en/stable/) or [Flagger](https://flagger.app/). [Feature flags](https://openfeature.dev/) separate deploying code from releasing a feature, and OpenFeature is a vendor-neutral API for them.

[Incident response](https://sre.google/sre-book/managing-incidents/) is detecting a problem, assigning clear roles, mitigating it first, often with a rollback, and finding the cause later. A [blameless postmortem](https://sre.google/sre-book/postmortem-culture/) records what happened and what will change. The platform helps with shared alerts, runbooks, and a change history.

**Draw It For Me**

<TODO>

**Key Takeaways**

- CI produces tested artifacts, and CD deploys them through environments.
- GitOps is declarative, versioned and immutable, pulled automatically, and continuously reconciled.
- Environments differ by configuration, and promotion is a pull request.
- Rolling, blue/green, and canary trade speed against risk.
- Feature flags separate deploying from releasing.
- In an incident, mitigate first, then learn from a blameless postmortem.

:::{dropdown} Exam Cue
| Exam cue | What to remember |
| --- | --- |
| What CI produces | A tested, versioned artifact |
| Push versus pull deployment | CI applies to the cluster versus an agent pulls from Git |
| "GitOps needs CI to hold cluster credentials" | False. The agent runs inside and pulls |
| GitOps principles | Declarative, versioned and immutable, pulled automatically, continuously reconciled |
| GitOps tools | Argo CD, Flux |
| Drift | Reverted by reconciliation |
| Rollback in GitOps | Revert the commit |
| Promote between environments | Change the version in Git, by pull request |
| Switch all traffic at once | Blue/green |
| Small share first | Canary |
| Downtime during the update | Recreate |
| Automated canary analysis | Progressive delivery, Argo Rollouts or Flagger |
| Deploy without releasing | Feature flags, OpenFeature |
| Kubernetes-native CI pipelines | Tekton |
| First goal in an incident | Restore the service |
| Blameless postmortem | Looks for causes in the system, not culprits |
:::

**My Doubts**

<TODO>

(cnpa-observability-security)=
## Platform Observability, Security, and Conformance (20%)

> *Policy as Code and Built-In Telemetry Make Every Golden Path Safe by Default*

This domain is making every workload on the platform observable and secure by default, and proving that it complies. The platform builds telemetry, security controls, and policies into its golden paths, so each team gets them without setting them up.

Observability is being able to explain what a system is doing from the data it emits. [OpenTelemetry](/blog/2026/2026-12-19-otca-revision.md) standardizes how that data is produced and collected, and backends store it.

| Signal | What it answers |
| --- | --- |
| [Traces](https://opentelemetry.io/docs/concepts/signals/traces/) | Where a request spent its time across services |
| [Metrics](https://opentelemetry.io/docs/concepts/signals/metrics/) | How much and how often, over time |
| [Logs](https://opentelemetry.io/docs/concepts/signals/logs/) | What a component recorded at a moment |
| [Events](https://kubernetes.io/docs/reference/kubernetes-api/core/event-v1/) | What changed in the cluster, such as a failed scheduling |

The four [golden signals](https://sre.google/sre-book/monitoring-distributed-systems/) are latency, traffic, errors, and saturation. An [SLO](https://sre.google/sre-book/service-level-objectives/) is a target for a measured indicator (SLI), and what is left below 100% is the error budget for risky changes.

**Secure service communication** means that each workload proves its identity and the traffic is encrypted. [Mutual TLS](https://istio.io/latest/docs/concepts/security/#mutual-tls-authentication) does both, usually through a service mesh such as [Istio](https://istio.io/) or [Linkerd](https://linkerd.io/2-edge/features/automatic-mtls/), with [cert-manager](https://cert-manager.io/docs/) or [SPIFFE](https://spiffe.io/) for certificates and identities.

A **policy engine** checks requests at [admission](https://kubernetes.io/docs/reference/access-authn-authz/admission-controllers/) against rules kept in Git, such as no privileged pods. [Kyverno](/blog/2026/2026-12-28-kca-revision.md) writes them in YAML, [OPA Gatekeeper](https://open-policy-agent.github.io/gatekeeper/website/docs/) in Rego, and Kubernetes has [ValidatingAdmissionPolicy](https://kubernetes.io/docs/reference/access-authn-authz/validating-admission-policy/) with CEL.

| Kubernetes control | What it protects |
| --- | --- |
| [RBAC](https://kubernetes.io/docs/reference/access-authn-authz/rbac/) | Who can do what in the API |
| [NetworkPolicy](https://kubernetes.io/docs/concepts/services-networking/network-policies/) | Which pods can talk to each other |
| [Pod Security Standards](https://kubernetes.io/docs/concepts/security/pod-security-standards/) | What a pod may ask for, from Privileged to Restricted |
| [Secrets](https://kubernetes.io/docs/concepts/configuration/secret/) | Sensitive values, base64 encoded, not encrypted by default |
| [ResourceQuota](https://kubernetes.io/docs/concepts/policy/resource-quotas/) | How much a namespace can consume |

In CI/CD, the pipeline scans code and images, for example with [Trivy](https://trivy.dev/), produces an SBOM, signs the artifact with [Sigstore](https://www.sigstore.dev/), and records provenance, which [SLSA](https://slsa.dev/) grades in levels. Secrets come from a manager through the [External Secrets Operator](https://external-secrets.io/), never from Git in plain text.

**Conformance** is proving that the platform meets a standard. [kube-bench](https://github.com/aquasecurity/kube-bench) checks the CIS Kubernetes Benchmark, and [Sonobuoy](https://sonobuoy.io/) runs the tests behind [Certified Kubernetes](https://www.cncf.io/training/certification/software-conformance/). Running checks continuously makes compliance a property of the platform instead of an audit event.

**Draw It For Me**

<TODO>

**Key Takeaways**

- The platform provides telemetry, security, and policy by default in its golden paths.
- OpenTelemetry standardizes signals, and the golden signals are latency, traffic, errors, and saturation.
- Mutual TLS authenticates and encrypts traffic between services.
- Policy engines enforce rules at admission.
- SBOMs, signatures, and provenance protect the supply chain.
- Conformance is checked continuously, as code.

:::{dropdown} Exam Cue
| Exam cue | What to remember |
| --- | --- |
| Observability signals | Traces, metrics, logs, events |
| Follow one request across services | Traces |
| Golden signals | Latency, traffic, errors, saturation |
| Telemetry standard | OpenTelemetry |
| SLI versus SLO | Measurement versus target |
| Encrypt and authenticate service traffic | Mutual TLS, often through a service mesh |
| Policy as code | Kyverno, OPA Gatekeeper, ValidatingAdmissionPolicy |
| Where policies are enforced | Admission control |
| "Kubernetes Secrets are encrypted by default" | False. They are base64 encoded |
| "Pods are isolated from each other by default" | False. Traffic is allowed until a NetworkPolicy selects them |
| Pod Security Standards | Privileged, Baseline, Restricted |
| Software components list | SBOM |
| Image signing | Sigstore cosign |
| Build integrity levels | SLSA |
| Secrets from an external manager | External Secrets Operator |
| Benchmark checks | CIS Benchmark with kube-bench |
| Kubernetes conformance tests | Sonobuoy |
:::

**My Doubts**

<TODO>

(cnpa-measuring)=
## Measuring Your Platform (8%)

> *DORA Measures Delivery, and Adoption Measures Whether the Platform Is Wanted*

Measuring the platform is showing that it delivers value, to developers and to the business. A platform that isn't measured can't show its return, and its roadmap is guesswork. Numbers come with a baseline, so the change after a platform feature is visible.

The [DORA metrics](https://dora.dev/guides/dora-metrics/) measure software delivery, in two groups, throughput and instability.

| Metric | What it measures |
| --- | --- |
| Change lead time | Time from commit to running in production |
| Deployment frequency | How often deployments happen |
| Failed deployment recovery time | Time to recover from a deployment that fails |
| Change fail rate | Share of deployments that need immediate intervention |
| Deployment rework rate | Share of deployments that are unplanned, caused by an incident |

The first three are throughput, and the last two are instability. The exam may still show the older **four keys**, which leave out rework rate and call recovery time to restore service. DORA's research finds that speed and stability tend to go together.

The [SPACE framework](https://queue.acm.org/detail.cfm?id=3454124) measures developer productivity across satisfaction and well-being, performance, activity, communication and collaboration, and efficiency and flow. No single dimension is enough on its own.

Platform metrics add **adoption**, such as how many teams use a golden path, **developer satisfaction** from surveys, time to the first deployment of a new service, tickets avoided, cost, and SLOs for the platform's own services.

**Draw It For Me**

<TODO>

**Key Takeaways**

- DORA measures throughput and instability of software delivery.
- SPACE measures developer productivity in five dimensions.
- Adoption and satisfaction show whether developers want the platform.
- A baseline is needed to show that the platform changed anything.
- The platform's own services need SLOs.

:::{dropdown} Exam Cue
| Exam cue | What to remember |
| --- | --- |
| DORA throughput | Change lead time, deployment frequency, failed deployment recovery time |
| DORA instability | Change fail rate, deployment rework rate |
| Older four keys | Deployment frequency, lead time, change failure rate, time to restore service |
| "Faster delivery means less stability" | False. DORA finds they tend to go together |
| SPACE | Satisfaction, performance, activity, communication and collaboration, efficiency and flow |
| "More commits means more productivity" | False. Activity is only one SPACE dimension |
| Is the platform wanted | Adoption rate and developer satisfaction |
| Onboarding metric | Time to the first deployment of a new service |
| Team efficiency | Fewer tickets and less waiting |
| Platform reliability | SLOs on the platform's services |
:::

**My Doubts**

<TODO>

(cnpa-tools)=
## Extra: Platform Tools Cheatsheet

The projects the exam pairs with each capability:

| Capability | Tools |
| --- | --- |
| Developer portal | Backstage |
| CI pipelines | Tekton |
| GitOps | Argo CD, Flux |
| Progressive delivery | Argo Rollouts, Flagger |
| Feature flags | OpenFeature |
| Infrastructure provisioning | Crossplane, Cluster API |
| Policy | Kyverno, OPA Gatekeeper |
| Runtime security | [Falco](https://falco.org/) |
| Secrets and certificates | External Secrets Operator, cert-manager |
| Workload identity | SPIFFE, SPIRE |
| Service mesh | Istio, Linkerd |
| Telemetry | OpenTelemetry, [Prometheus](https://prometheus.io/), [Jaeger](https://www.jaegertracing.io/), [Fluent Bit](https://fluentbit.io/) |
| Artifact registry | [Harbor](https://goharbor.io/) |
| Signing and scanning | Sigstore, Trivy |

## References

- [Certified Cloud Native Platform Engineering Associate (CNPA) (Linux Foundation)](https://training.linuxfoundation.org/certification/certified-cloud-native-platform-engineering-associate-cnpa/)
- [CNPA Curriculum (CNCF)](https://github.com/cncf/curriculum/blob/main/CNPA_Curriculum.pdf)
- [Prep Course Certified Cloud Native Platform Engineering Associate (CNPA) (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Certified-Cloud-Native-Platform-Engineering-Associate-CNPA/index)
- [CNPA Exam Blueprint (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Certified-Cloud-Native-Platform-Engineering-Associate-CNPA/Pre-requisites/CNPA-Exam-Blueprint/page)
- [KodeKloud Notes MCP Server (KodeKloud)](https://notes.kodekloud.com/mcp)
- [CNCF Platforms White Paper (CNCF TAG App Delivery)](https://tag-app-delivery.cncf.io/whitepapers/platforms/)
- [Platform Engineering Maturity Model (CNCF TAG App Delivery)](https://tag-app-delivery.cncf.io/whitepapers/platform-eng-maturity-model/)
- [Team Topologies Key Concepts (Team Topologies)](https://teamtopologies.com/key-concepts)
- [What's New in Crossplane (Crossplane)](https://docs.crossplane.io/latest/whats-new/)
- [OpenGitOps Principles (OpenGitOps)](https://opengitops.dev/)
- [Managing Incidents (Google SRE Book)](https://sre.google/sre-book/managing-incidents/)
- [Pod Security Standards (Kubernetes)](https://kubernetes.io/docs/concepts/security/pod-security-standards/)
- [DORA's Software Delivery Metrics (DORA)](https://dora.dev/guides/dora-metrics/)
- [The SPACE of Developer Productivity (ACM Queue)](https://queue.acm.org/detail.cfm?id=3454124)

```{raw} html
<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@graph": [
    {
      "@type": "BlogPosting",
      "headline": "CNPA Revision: Certified Cloud Native Platform Engineering Associate",
      "description": "My revision notes for the Certified Cloud Native Platform Engineering Associate (CNPA) exam, one section per domain, from golden paths and platform APIs to GitOps, policy as code, and DORA metrics, with exam cues for each domain.",
      "datePublished": "2026-12-31",
      "inLanguage": "en",
      "url": "https://carlosneto.dev/blog/2026/2026-12-31-cnpa-revision/",
      "mainEntityOfPage": "https://carlosneto.dev/blog/2026/2026-12-31-cnpa-revision/",
      "keywords": ["Platform Engineering", "CNPA", "Certified Cloud Native Platform Engineering Associate", "Internal Developer Platform", "Certification"],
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
        {"@type": "ListItem", "position": 3, "name": "CNPA Revision: Certified Cloud Native Platform Engineering Associate"}
      ]
    }
  ]
}
</script>
```
