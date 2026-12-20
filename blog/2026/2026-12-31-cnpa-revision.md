---
tags: kubernetes, cncf, certification, exam-revision
date: "2026-12-31"
category: Kubernetes
author: Carlos Neto
title: "CNPA Revision: The Certified Cloud Native Platform Engineering Associate Exam, Domain by Domain"
description: "My revision notes for the Certified Cloud Native Platform Engineering Associate (CNPA) exam, one section per domain, from golden paths and platform APIs to GitOps, policy as code, and DORA metrics, with exam cues for each domain."
myst:
  html_meta:
    description: "My revision notes for the Certified Cloud Native Platform Engineering Associate (CNPA) exam, one section per domain, from golden paths and platform APIs to GitOps, policy as code, and DORA metrics, with exam cues for each domain."
og:title: "CNPA Revision: The Certified Cloud Native Platform Engineering Associate Exam, Domain by Domain"
og:description: "My revision notes for the Certified Cloud Native Platform Engineering Associate (CNPA) exam, one section per domain, from golden paths and platform APIs to GitOps, policy as code, and DORA metrics, with exam cues for each domain."
---

*__Publication Date:__ 2026/12/31*

---

# CNPA Revision: The Certified Cloud Native Platform Engineering Associate Exam, Domain by Domain

This blog post covers my revision for the Certified Cloud Native Platform Engineering Associate (CNPA) exam, with a short summary of every exam domain plus its key takeaways, examples, an animated diagram, a cheat sheet of exam cues, and the questions and answers that came up while I studied.

```{toc}
```

(cnpa-fundamentals)=
## Platform Engineering Core Fundamentals (36%)

> *A Platform Is a Product for Developers, and Golden Paths Are Its Features*

Platform engineering is the discipline of building and running an internal platform that gives application teams self-service access to the infrastructure and tools they need. It lowers their **cognitive load**, so they ship features instead of learning every tool, while the platform team keeps security, cost, and reliability consistent behind the scenes.

The platform is treated as a **product**. Its users are the developers, so the platform team does user research, keeps a roadmap, and measures adoption, and teams use it because it's the easiest path, not because it's mandatory. A **golden path** is an opinionated, supported way to do a common task, such as creating a service, that stays optional.

The **thinnest viable platform** starts as small as possible, even a wiki page of conventions, and grows with demand. [Team Topologies](https://teamtopologies.com/key-concepts) names the teams around it. **Stream-aligned** teams deliver features, the **platform** team serves them **as a service**, **enabling** teams coach, and **complicated-subsystem** teams own specialist areas.

The [CNCF Platforms White Paper](https://tag-app-delivery.cncf.io/whitepapers/platforms/) describes the platform's capabilities, and the [Platform Engineering Maturity Model](https://tag-app-delivery.cncf.io/whitepapers/platform-eng-maturity-model/) rates five aspects, investment, adoption, interfaces, operations, and measurement, across four levels, **Provisional**, **Operational**, **Scalable**, and **Optimizing**.

Platforms are built on **declarative** configuration, where you describe the desired state and a controller reconciles it, rather than imperative scripts that list steps. Kubernetes is the usual foundation, since its control loops reconcile any resource the platform defines.

**Draw It For Me**

<TODO>

**Key Takeaways**

- Platform engineering gives developers self-service and lowers their cognitive load.
- The platform is a product, with developers as its users.
- Golden paths are supported defaults, not mandates.
- Team Topologies separates stream-aligned, platform, enabling, and complicated-subsystem teams.
- The CNCF maturity model goes from Provisional to Operational, Scalable, and Optimizing.

**Exam Cue**

| Exam cue | What to remember |
| --- | --- |
| Main goal of a platform | Self-service that reduces developers' cognitive load |
| Platform as a product | Developers are customers, with research, roadmap, and feedback |
| Golden path | Opinionated, supported, optional way to do a common task |
| "Developers must be forced to use the platform" | False. Adoption should come from it being the easiest path |
| Thinnest viable platform | Start small and grow with demand |
| Team that delivers features | Stream-aligned |
| Platform team interaction | X-as-a-Service |
| Team that coaches others | Enabling |
| Maturity levels | Provisional, Operational, Scalable, Optimizing |
| Maturity aspects | Investment, adoption, interfaces, operations, measurement |
| Declarative versus imperative | Desired state reconciled versus steps executed |
| DevOps versus platform engineering | A culture versus a team that productizes the shared tooling |

**My Doubts**

<TODO>

(cnpa-developer-experience)=
## IDPs and Developer Experience (8%)

> *The Portal Is the Front Door, and the Platform Is the House Behind It*

An **internal developer platform** (IDP) is the full set of tools, APIs, and automation the platform team provides. An **internal developer portal** is the user interface in front of it, where developers find services, documentation, and templates, with [Backstage](/blog/2026/2026-12-30-cba-revision.md) as the best-known example. A portal without a platform behind it is only a catalog.

Developer experience is how easy the platform is to use. Developers reach it through a portal, a CLI, or an API, the same capabilities through each interface. Good experience means fast onboarding, templates that create a working service in minutes, documentation next to the code, and fewer tickets waiting on another team.

**Draw It For Me**

<TODO>

**Key Takeaways**

- The platform is the capabilities, and the portal is the interface to them.
- Backstage is the common portal framework.
- Self-service works through a portal, a CLI, or an API.
- Templates and docs-like-code shorten onboarding and remove tickets.

**Exam Cue**

| Exam cue | What to remember |
| --- | --- |
| Internal developer platform | The capabilities, tools, and automation |
| Internal developer portal | The UI in front of the platform |
| Portal example | Backstage |
| Self-service interfaces | Portal, CLI, API |
| Ticket-based provisioning | The anti-pattern self-service replaces |
| Faster onboarding | Templates, golden paths, and documentation next to the code |

**My Doubts**

<TODO>

(cnpa-platform-apis)=
## Platform APIs and Provisioning Infrastructure (12%)

> *Custom Resources Turn Infrastructure into an API the Platform Reconciles*

A platform API is the contract developers use to ask for capabilities, such as a database or a namespace, without knowing how they're built. On Kubernetes, the API is a **CustomResourceDefinition** (CRD), and a **controller** or **operator** reconciles each custom resource into real infrastructure, continuously correcting drift.

[Crossplane](https://docs.crossplane.io/) builds these APIs for cloud infrastructure. A **CompositeResourceDefinition** (XRD) defines the API, a **Composition** maps it to provider resources, such as an RDS instance plus its security group, and developers create a claim or composite resource. Let's see a developer's request in practice.

```yaml
apiVersion: platform.example.com/v1alpha1
kind: Database                         # an API defined by the platform team's XRD
metadata:
  name: orders-db
  namespace: shop
spec:
  engine: postgres
  size: small                          # the Composition decides what small means
  writeConnectionSecretToRef:
    name: orders-db-conn               # credentials land in a Secret for the app
```

Terraform also provisions infrastructure as code, but it applies changes when someone runs it, while Crossplane and other controllers reconcile all the time. [Cluster API](https://cluster-api.sigs.k8s.io/) applies the same idea to whole Kubernetes clusters, and GitOps tools apply these resources from Git, as covered in [Continuous Delivery](#cnpa-continuous-delivery).

**Draw It For Me**

<TODO>

**Key Takeaways**

- A platform API hides how a capability is built behind a simple contract.
- On Kubernetes, CRDs define the API and controllers reconcile it.
- Crossplane uses XRDs for the API and Compositions for the implementation.
- Terraform applies on demand, and controllers reconcile continuously.
- Cluster API manages clusters as Kubernetes resources.

**Exam Cue**

| Exam cue | What to remember |
| --- | --- |
| Extend the Kubernetes API | CRD plus a controller |
| Operator | A controller with domain knowledge for an application |
| Crossplane API definition | CompositeResourceDefinition (XRD) |
| Crossplane implementation | Composition |
| Crossplane cloud integration | Providers |
| Terraform versus Crossplane | Run on demand versus continuous reconciliation |
| Clusters as resources | Cluster API |
| Credentials for the app | A Secret written by the provisioning controller |

**My Doubts**

<TODO>

(cnpa-continuous-delivery)=
## Continuous Delivery and Platform Engineering (16%)

> *GitOps Makes Every Change a Commit the Cluster Reconciles*

Continuous delivery is the automated path from a merged change to production, and the platform provides it as a golden path so teams don't build their own pipelines. CI builds and tests each change into an artifact, and CD deploys it through environments.

[GitOps](https://opengitops.dev/) is the platform's usual CD model. The desired state is declarative, versioned and immutable in Git, pulled automatically by an agent such as [Argo CD](/blog/2026/2026-12-29-capa-revision.md) or Flux, and continuously reconciled, so drift is reverted and every change has an audit trail.

Deployment strategies reduce the risk of each release. **Rolling** replaces pods gradually, **blue/green** switches all traffic at once, and **canary** shifts a small share first. **Progressive delivery** automates canaries with metric analysis, through Argo Rollouts or Flagger, and **feature flags**, standardized by [OpenFeature](https://openfeature.dev/), separate deploying code from releasing a feature. [Tekton](https://tekton.dev/) runs CI pipelines as Kubernetes resources.

**Draw It For Me**

<TODO>

**Key Takeaways**

- CI produces tested artifacts, and CD deploys them through environments.
- GitOps is declarative, versioned and immutable, pulled automatically, and continuously reconciled.
- Rolling, blue/green, and canary trade speed against risk.
- Progressive delivery automates canaries with metrics.
- Feature flags separate deploying from releasing.

**Exam Cue**

| Exam cue | What to remember |
| --- | --- |
| GitOps principles | Declarative, versioned and immutable, pulled automatically, continuously reconciled |
| GitOps tools | Argo CD, Flux |
| Push versus pull deployment | CI applies to the cluster versus an agent pulls from Git |
| Drift | Reverted by reconciliation |
| Switch all traffic at once | Blue/green |
| Small share first | Canary |
| Automated canary analysis | Progressive delivery, Argo Rollouts or Flagger |
| Deploy without releasing | Feature flags, OpenFeature |
| Kubernetes-native CI pipelines | Tekton |
| Rollback in GitOps | Revert the commit |

**My Doubts**

<TODO>

(cnpa-observability-security)=
## Platform Observability, Security, and Conformance (20%)

> *Policy as Code and Built-In Telemetry Make Every Golden Path Safe by Default*

This domain is making every workload on the platform observable and secure by default, and proving it complies. The platform bakes telemetry, security controls, and policies into its golden paths, so each team gets them without setting them up.

For observability, [OpenTelemetry](/blog/2026/2026-12-19-otca-revision.md) standardizes how traces, metrics, and logs are produced, and backends such as Prometheus store them. The four **golden signals** are latency, traffic, errors, and saturation.

For security, **policy as code** with [Kyverno](/blog/2026/2026-12-28-kca-revision.md) or OPA Gatekeeper enforces rules at admission, such as no privileged pods. The supply chain is protected with SBOMs, signatures from Sigstore, and SLSA levels. Secrets come from a manager such as Vault through the External Secrets Operator, and RBAC and namespaces separate tenants.

**Conformance** is proving the platform meets a standard, such as the CIS Benchmark checked by kube-bench or the [Certified Kubernetes](https://www.cncf.io/training/certification/software-conformance/) conformance program. Running these checks continuously, as code, is what turns compliance from an audit event into a property of the platform.

**Draw It For Me**

<TODO>

**Key Takeaways**

- The platform provides telemetry, security, and policy by default in its golden paths.
- OpenTelemetry standardizes signals, and the golden signals are latency, traffic, errors, and saturation.
- Policy as code enforces rules at admission with Kyverno or Gatekeeper.
- SBOMs, Sigstore, and SLSA protect the supply chain.
- Conformance is checked continuously, as code.

**Exam Cue**

| Exam cue | What to remember |
| --- | --- |
| Golden signals | Latency, traffic, errors, saturation |
| Telemetry standard | OpenTelemetry |
| Policy as code | Kyverno, OPA Gatekeeper |
| Where policies are enforced | Admission control |
| Software components list | SBOM |
| Image signing | Sigstore cosign |
| Build integrity levels | SLSA |
| Secrets from an external manager | External Secrets Operator with Vault or a cloud provider |
| Tenant separation | Namespaces, RBAC, NetworkPolicies, quotas |
| Benchmark checks | CIS Benchmark with kube-bench |
| Kubernetes conformance | Certified Kubernetes program, Sonobuoy tests |

**My Doubts**

<TODO>

(cnpa-measuring)=
## Measuring Your Platform (8%)

> *DORA Measures Delivery, and Adoption Measures Whether the Platform Is Wanted*

Measuring the platform is proving it delivers value, to developers and to the business. A platform that isn't measured can't show its return, and its roadmap is guesswork.

The [DORA metrics](https://dora.dev/guides/dora-metrics/) measure software delivery. **Deployment frequency** and **lead time for changes** show speed, and **change failure rate** and **time to restore service** show stability. The [SPACE framework](https://queue.acm.org/detail.cfm?id=3454124) measures developer productivity across satisfaction, performance, activity, communication and collaboration, and efficiency and flow.

Platform metrics add **adoption**, such as how many teams use the golden paths, **developer satisfaction** from surveys, time to onboard a new service, and SLOs for the platform's own services.

**Draw It For Me**

<TODO>

**Key Takeaways**

- DORA measures speed with deployment frequency and lead time, and stability with change failure rate and time to restore.
- SPACE measures developer productivity in five dimensions.
- Adoption and satisfaction show whether developers want the platform.
- The platform's own services need SLOs.

**Exam Cue**

| Exam cue | What to remember |
| --- | --- |
| DORA speed metrics | Deployment frequency, lead time for changes |
| DORA stability metrics | Change failure rate, time to restore service |
| SPACE | Satisfaction, performance, activity, communication and collaboration, efficiency and flow |
| Is the platform wanted | Adoption rate and developer satisfaction |
| Onboarding metric | Time to the first deployment of a new service |
| Platform reliability | SLOs on the platform's services |
| "More activity means more productivity" | False. Activity alone is one of five SPACE dimensions |

**My Doubts**

<TODO>

## References

- [Certified Cloud Native Platform Engineering Associate (CNPA) (Linux Foundation)](https://training.linuxfoundation.org/certification/certified-cloud-native-platform-engineering-associate-cnpa/)
- [Prep Course Certified Cloud Native Platform Engineering Associate (CNPA) (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Certified-Cloud-Native-Platform-Engineering-Associate-CNPA/index)
- [CNPA Exam Blueprint (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Certified-Cloud-Native-Platform-Engineering-Associate-CNPA/Pre-requisites/CNPA-Exam-Blueprint/page)
- [KodeKloud Notes MCP Server (KodeKloud)](https://notes.kodekloud.com/mcp)
- [CNCF Platforms White Paper (CNCF TAG App Delivery)](https://tag-app-delivery.cncf.io/whitepapers/platforms/)
- [Platform Engineering Maturity Model (CNCF TAG App Delivery)](https://tag-app-delivery.cncf.io/whitepapers/platform-eng-maturity-model/)
- [Team Topologies Key Concepts (Team Topologies)](https://teamtopologies.com/key-concepts)
- [Crossplane Concepts (Crossplane)](https://docs.crossplane.io/)
- [OpenGitOps Principles (OpenGitOps)](https://opengitops.dev/)
- [OpenFeature (OpenFeature)](https://openfeature.dev/)
- [DORA's Software Delivery Metrics (DORA)](https://dora.dev/guides/dora-metrics/)
- [The SPACE of Developer Productivity (ACM Queue)](https://queue.acm.org/detail.cfm?id=3454124)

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
      "headline": "CNPA Revision: The Certified Cloud Native Platform Engineering Associate Exam, Domain by Domain",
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
        {"@type": "ListItem", "position": 3, "name": "CNPA Revision: The Certified Cloud Native Platform Engineering Associate Exam, Domain by Domain"}
      ]
    }
  ]
}
</script>
```
