---
tags: kyverno, kubernetes, certification, exam-revision
date: "2026-12-29"
category: Kubernetes
author: Carlos Neto
title: "KCA Revision: The Kyverno Certified Associate Exam, Domain by Domain"
description: "My revision notes for the Kyverno Certified Associate (KCA) exam, one section per domain, from validate, mutate, and generate rules to policy reports, exceptions, and the Kyverno CLI, with exam cues for each domain."
myst:
  html_meta:
    description: "My revision notes for the Kyverno Certified Associate (KCA) exam, one section per domain, from validate, mutate, and generate rules to policy reports, exceptions, and the Kyverno CLI, with exam cues for each domain."
og:title: "KCA Revision: The Kyverno Certified Associate Exam, Domain by Domain"
og:description: "My revision notes for the Kyverno Certified Associate (KCA) exam, one section per domain, from validate, mutate, and generate rules to policy reports, exceptions, and the Kyverno CLI, with exam cues for each domain."
---

*__Publication Date:__ 2026/12/29*

---

# KCA Revision: The Kyverno Certified Associate Exam, Domain by Domain

This blog post covers my revision for the Kyverno Certified Associate (KCA) exam, with a short summary of every exam domain plus its key takeaways, examples, an animated diagram, a cheat sheet of exam cues, and the questions and answers that came up while I studied.

```{toc}
```

(kca-fundamentals)=
## Fundamentals of Kyverno (18%)

> *Policies Are Kubernetes Resources, So No New Language Is Needed*

[Kyverno](https://kyverno.io/docs/introduction/) is a policy engine built for Kubernetes. It validates, mutates, generates, and cleans up resources, and verifies image signatures, with policies written as Kubernetes YAML. Unlike OPA Gatekeeper, which uses Rego, there's no new language, and the same `kubectl` tools manage the policies.

Kyverno runs as an admission webhook, so the kube-apiserver sends it each request after authentication and authorization. It also runs **background scans** on resources that already exist and records the results in **policy reports**.

A [ClusterPolicy](https://kyverno.io/docs/writing-policies/policy-settings/) applies to the whole cluster and a **Policy** to one namespace. Each policy has rules, and each rule has a `match`, an optional `exclude`, and one action, `validate`, `mutate`, `generate`, or `verifyImages`. Cleanup has its own kinds, covered in [Policy Management](#kca-policy-management).

Kyverno is split into controllers. The **admission controller** handles webhook requests, the **background controller** runs generate and mutate-existing rules, the **reports controller** writes policy reports, and the **cleanup controller** deletes resources on schedule.

**Draw It For Me**

<TODO>

**Key Takeaways**

- Kyverno policies are Kubernetes YAML, with no separate language.
- Kyverno runs as an admission webhook and also scans existing resources in the background.
- ClusterPolicy is cluster-wide, and Policy is namespaced.
- Each rule matches resources and does one thing, validate, mutate, generate, or verify images.
- Admission, background, reports, and cleanup are separate controllers.

**Exam Cue**

| Exam cue | What to remember |
| --- | --- |
| Policy language | YAML, plus JMESPath and CEL expressions. No Rego |
| Where it runs in the API flow | Admission webhooks, after authentication and authorization |
| Rule types | `validate`, `mutate`, `generate`, `verifyImages`, plus cleanup policies |
| Cluster-wide versus namespaced | ClusterPolicy versus Policy |
| Rule structure | `match`, optional `exclude`, one action |
| Existing resources | Background scans, `background: true` by default |
| Kyverno versus Gatekeeper | YAML policies, mutation, and generation built in versus Rego |
| Controllers | Admission, background, reports, cleanup |

**My Doubts**

<TODO>

(kca-installation)=
## Installation, Configuration, and Upgrades (18%)

> *Helm Installs Kyverno, and Three Replicas Keep the Webhook Available*

Installing Kyverno means deploying its controllers, CRDs, and webhook configurations, usually with the [Helm chart](https://kyverno.io/docs/installation/methods/) into the `kyverno` namespace. Kyverno creates and updates its own webhook configurations from the installed policies, so they don't need manual edits.

If Kyverno is down, a webhook with `failurePolicy: Fail` blocks every matching request in the cluster, so production runs the admission controller with three replicas for [high availability](https://kyverno.io/docs/installation/methods/#high-availability-installation). `Ignore` lets requests through unchecked while Kyverno is unavailable.

```bash
helm repo add kyverno https://kyverno.github.io/kyverno/
helm install kyverno kyverno/kyverno -n kyverno --create-namespace \
  --set admissionController.replicas=3 \
  --set backgroundController.replicas=2 \
  --set cleanupController.replicas=2 \
  --set reportsController.replicas=2
helm upgrade kyverno kyverno/kyverno -n kyverno      # CRDs come with the chart
```

The `kyverno` ConfigMap holds global settings, such as `resourceFilters`, which lists kinds and namespaces Kyverno ignores, and `webhooks`, which excludes namespaces from the webhook. Container flags set features such as policy exceptions, and the controllers expose Prometheus metrics. Upgrades go through Helm, one minor version at a time, after checking the release notes.

**Draw It For Me**

<TODO>

**Key Takeaways**

- Helm installs Kyverno into the `kyverno` namespace with its CRDs.
- Kyverno manages its own webhook configurations.
- `failurePolicy: Fail` blocks requests when Kyverno is down, so production needs three admission replicas.
- The `kyverno` ConfigMap sets resource filters and webhook exclusions.

**Exam Cue**

| Exam cue | What to remember |
| --- | --- |
| Install method | Helm chart `kyverno/kyverno`, namespace `kyverno` |
| HA admission controller | Three replicas |
| Kyverno down, `failurePolicy: Fail` | Matching requests are rejected |
| Kyverno down, `failurePolicy: Ignore` | Requests pass unchecked |
| Default `failurePolicy` | `Fail` |
| Ignore some kinds or namespaces globally | `resourceFilters` in the `kyverno` ConfigMap |
| Who creates the webhook configurations | Kyverno itself |
| Webhook timeout | `webhookTimeoutSeconds`, 10s by default |
| Monitoring | Prometheus metrics from each controller |

**My Doubts**

<TODO>

(kca-writing-policies)=
## Writing Policies (32%)

> *Patterns Validate, Patches Mutate, and Generate Rules Create What's Missing*

Writing policies is the heaviest domain, and it covers each rule type and the tools that pick resources and data. A **validate** rule checks a resource against a `pattern`, an `anyPattern` (OR), `deny` conditions, `podSecurity` profiles, or CEL expressions, and `failureAction` decides whether a violation is blocked (`Enforce`) or only reported (`Audit`, the default).

Patterns use **wildcards** (`*`, `?`), **operators** (`>`, `<`, `!`, `|`, and `-` for ranges), and **anchors**. A conditional anchor `()` applies the rest only if it matches, equality `=()` checks a field only if present, existence `^()` requires one element of a list to match, global `<()` makes the whole rule depend on it, and negation `X()` forbids a field.

A **mutate** rule changes resources with `patchStrategicMerge` or `patchesJson6902`, and the add-if-not-present anchor `+()` sets a default only when it's missing. `mutateExistingOnPolicyUpdate` and `targets` change resources that already exist, through the background controller.

A **generate** rule creates a resource when another appears, such as a default-deny NetworkPolicy in every new namespace, from inline `data` or by `clone` or `cloneList` from a source. `synchronize: true` keeps the generated resource in line with the policy or source.

**verifyImages** checks image signatures and attestations with Cosign keys, keyless identities, or Notary certificates, and can pin tags to digests. Let's see the rule types together in practice.

```yaml
apiVersion: kyverno.io/v1
kind: ClusterPolicy
metadata:
  name: shop-baseline
spec:
  background: true                         # also scans existing resources
  rules:
    - name: require-team-label
      match:
        any:                               # any is OR, all is AND
          - resources:
              kinds: ["Pod"]               # autogen extends it to Deployments, Jobs, and others
      exclude:
        any:
          - resources:
              namespaces: ["kube-system"]
      validate:
        failureAction: Enforce             # Audit by default
        message: "Pods need a team label."
        pattern:
          metadata:
            labels:
              team: "?*"                   # any non-empty value
          spec:
            =(hostNetwork): false          # checked only if present
    - name: default-pull-policy
      match:
        any:
          - resources:
              kinds: ["Pod"]
      mutate:
        patchStrategicMerge:
          spec:
            containers:
              - (name): "*"                # conditional anchor, every container
                +(imagePullPolicy): IfNotPresent   # adds only when missing
    - name: default-deny
      match:
        any:
          - resources:
              kinds: ["Namespace"]
      generate:
        apiVersion: networking.k8s.io/v1
        kind: NetworkPolicy
        name: default-deny
        namespace: "{{request.object.metadata.name}}"   # variable from the request
        synchronize: true                  # keeps it in line with the policy
        data:
          spec:
            podSelector: {}
            policyTypes: ["Ingress", "Egress"]
    - name: signed-images
      match:
        any:
          - resources:
              kinds: ["Pod"]
      verifyImages:
        - imageReferences: ["registry.example.com/*"]
          attestors:
            - entries:
                - keys:
                    publicKeys: |-
                      -----BEGIN PUBLIC KEY-----
                      ...
                      -----END PUBLIC KEY-----
```

[Variables](https://kyverno.io/docs/writing-policies/variables/) come from the request (`request.object`, `request.userInfo`), from a ConfigMap or an API call in the rule's `context`, from an image registry, or from a global context entry. [JMESPath](https://kyverno.io/docs/writing-policies/jmespath/) queries and transforms them, `preconditions` decide whether a rule runs, and `foreach` repeats a rule for each item of a list, such as each container.

Rules written for Pods are **autogenerated** for Deployments, StatefulSets, DaemonSets, Jobs, and CronJobs, so a violation is caught at the controller instead of on each pod. The `pod-policies.kyverno.io/autogen-controllers` annotation changes or turns this off.

**Draw It For Me**

<TODO>

**Key Takeaways**

- `failureAction` is `Audit` by default, and `Enforce` blocks the request.
- Anchors make patterns conditional, and `+()` adds a value only when it's missing.
- Generate rules create resources from `data` or by cloning, and `synchronize` keeps them updated.
- Variables come from the request, ConfigMaps, API calls, registries, and global context.
- Pod rules are autogenerated for the controllers that create pods.

**Exam Cue**

| Exam cue | What to remember |
| --- | --- |
| Default `failureAction` | `Audit` |
| Block violations | `failureAction: Enforce` |
| Different action per namespace | `failureActionOverrides` |
| OR between patterns | `anyPattern` |
| Conditions instead of a pattern | `deny` with `conditions` |
| Pod Security Standards in Kyverno | `validate.podSecurity` with a `level` and `version` |
| `match.any` versus `match.all` | OR versus AND |
| Conditional anchor | `(field)` |
| Equality anchor | `=(field)`, only if present |
| Existence anchor | `^(list)`, at least one element matches |
| Global anchor | `<(field)` |
| Negation anchor | `X(field)`, the field must not exist |
| Add if not present | `+(field)` |
| Any non-empty value | `"?*"` |
| Mutate methods | `patchStrategicMerge`, `patchesJson6902` |
| Generate sources | `data`, `clone`, `cloneList` |
| Keep generated resources updated | `synchronize: true` |
| Variable from the request | `{{request.object.metadata.name}}` |
| External data | `context` with `configMap`, `apiCall`, `imageRegistry`, `globalReference` |
| Run a rule only sometimes | `preconditions` |
| Loop over containers | `foreach` with `list: "request.object.spec.containers"` |
| Turn off autogen | `pod-policies.kyverno.io/autogen-controllers: none` |
| Image signatures | `verifyImages` with Cosign keys, keyless, or Notary |

**My Doubts**

<TODO>

(kca-applying-policies)=
## Applying Policies (10%)

> *Admission Checks New Requests, Background Scans Check What Already Exists*

Applying policies is how a policy reaches resources. At **admission**, Kyverno checks each create or update request as it arrives. In the **background**, it periodically re-evaluates resources that already exist, which is the only way to catch resources created before the policy. Both are on by default, with `admission: true` and `background: true`.

Background scans never block, since the resource already exists, so their results only go to reports. A rule that depends on `request.userInfo` can't run in the background, because there is no request to read it from.

[Policy reports](https://kyverno.io/docs/policy-reports/) are CRDs, a `PolicyReport` per namespace and a `ClusterPolicyReport` for cluster-scoped resources. Each result is `pass`, `fail`, `warn`, `error`, or `skip`, linked to the policy, rule, and resource.

```bash
kubectl get policyreport -A                                   # one per namespace
kubectl get clusterpolicyreport                               # cluster-scoped resources
kubectl get policyreport -n shop -o yaml | grep -B3 'result: fail'   # failing results
kubectl get events -n shop --field-selector reason=PolicyViolation   # violations as events
```

**Draw It For Me**

<TODO>

**Key Takeaways**

- Admission checks new requests, and background scans check existing resources.
- Background scans only report, they never block.
- Rules that use `request.userInfo` can't run in the background.
- PolicyReports are per namespace, and ClusterPolicyReports cover cluster-scoped resources.

**Exam Cue**

| Exam cue | What to remember |
| --- | --- |
| Check resources that already exist | Background scan, `background: true` |
| Default for `admission` and `background` | Both `true` |
| Background scan blocks a resource | Never. It only reports |
| `request.userInfo` in a background rule | Not allowed |
| Namespaced results | `PolicyReport` |
| Cluster-scoped results | `ClusterPolicyReport` |
| Result values | `pass`, `fail`, `warn`, `error`, `skip` |
| Violation visible to users | Kubernetes events and the admission error message |

**My Doubts**

<TODO>

(kca-policy-management)=
## Policy Management (10%)

> *Exceptions Skip a Rule for Named Resources, and Cleanup Policies Delete on Schedule*

Policy management is running policies over time, with exceptions for the resources that legitimately can't comply and cleanup for resources that should expire. A [PolicyException](https://kyverno.io/docs/exceptions/) lets named resources skip specific rules of a policy without changing the policy itself.

Exceptions have to be enabled with `--enablePolicyException`, and `--exceptionNamespace` limits where they can be created, so only trusted teams can grant them. A `podSecurity` rule can also exempt specific controls or images.

```yaml
apiVersion: kyverno.io/v2
kind: PolicyException
metadata:
  name: allow-monitoring-hostnetwork
  namespace: kyverno-exceptions            # must be an allowed exception namespace
spec:
  exceptions:
    - policyName: shop-baseline
      ruleNames: ["require-team-label"]
  match:
    any:
      - resources:
          kinds: ["Pod"]
          namespaces: ["monitoring"]
          names: ["node-exporter-*"]
---
apiVersion: kyverno.io/v2
kind: ClusterCleanupPolicy
metadata:
  name: delete-old-debug-pods
spec:
  schedule: "0 * * * *"                    # cron, every hour
  match:
    any:
      - resources:
          kinds: ["Pod"]
          selector:
            matchLabels: {purpose: debug}
  conditions:
    all:
      - key: "{{ time_since('', '{{ target.metadata.creationTimestamp }}', '') }}"
        operator: GreaterThan
        value: 24h
```

[Cleanup policies](https://kyverno.io/docs/policy-types/cleanup-policy/), a `CleanupPolicy` per namespace or a `ClusterCleanupPolicy`, delete matching resources on a cron schedule. For one-off resources, the `cleanup.kyverno.io/ttl` label deletes a resource after a duration, such as `24h`, without any policy.

**Draw It For Me**

<TODO>

**Key Takeaways**

- A PolicyException skips named rules for matching resources without editing the policy.
- Exceptions must be enabled, and their namespaces restricted.
- Cleanup policies delete matching resources on a cron schedule.
- The `cleanup.kyverno.io/ttl` label expires a single resource.

**Exam Cue**

| Exam cue | What to remember |
| --- | --- |
| Skip a rule for some resources | PolicyException |
| Enable exceptions | `--enablePolicyException` |
| Restrict where exceptions live | `--exceptionNamespace` |
| Exempt controls in Pod Security rules | `podSecurity.exclude` |
| Scheduled deletion | `CleanupPolicy` or `ClusterCleanupPolicy` with `schedule` |
| Delete one resource after a time | Label `cleanup.kyverno.io/ttl: "24h"` |
| Who runs cleanup | The cleanup controller |

**My Doubts**

<TODO>

(kca-cli)=
## Kyverno CLI (12%)

> *The CLI Tests Policies Before They Reach the Cluster*

The [Kyverno CLI](https://kyverno.io/docs/kyverno-cli/) runs policies outside the cluster, so they can be tested in CI before being applied. `kyverno apply` applies policies to resource files or to a live cluster and prints the result, and `kyverno test` runs declared test cases with expected results.

A test is a `kyverno-test.yaml` file that lists policies, resources, and the expected result per rule and resource. `kyverno jp` evaluates JMESPath expressions, useful for debugging variables, and the CLI also works as a `kubectl` plugin.

```bash
kyverno apply policy.yaml --resource pod.yaml                 # policy against a file
kyverno apply policy.yaml --cluster                           # against the live cluster
kyverno apply policy.yaml --resource pod.yaml -p              # prints the policy report
kyverno apply mutate.yaml --resource pod.yaml -o out/         # writes mutated resources
kyverno apply policy.yaml --resource pod.yaml --values-file values.yaml   # variables for context
kyverno test .                                                # runs every kyverno-test.yaml under the dir
kyverno jp query "spec.containers[].image" -i pod.yaml        # evaluates JMESPath
kyverno create test                                           # scaffolds a test file
```

**Draw It For Me**

<TODO>

**Key Takeaways**

- `kyverno apply` runs policies against files or the live cluster.
- `kyverno test` compares results with the expected ones in `kyverno-test.yaml`.
- `--values-file` supplies the variables that would come from the cluster.
- `kyverno jp` debugs JMESPath expressions.

**Exam Cue**

| Exam cue | What to remember |
| --- | --- |
| Test a policy on a file | `kyverno apply policy.yaml --resource pod.yaml` |
| Test against the cluster | `kyverno apply policy.yaml --cluster` |
| See the report | `-p` or `--policy-report` |
| Save mutated output | `-o <dir>` |
| Variables for `context` | `--values-file` |
| Declarative tests | `kyverno test <dir>` with `kyverno-test.yaml` |
| Expected result field | `result: pass` or `fail` per policy, rule, and resource |
| JMESPath debugging | `kyverno jp` |
| Used in pipelines | Yes, to test policies before applying them |

**My Doubts**

<TODO>

## References

- [Kyverno Certified Associate (KCA) (Linux Foundation)](https://training.linuxfoundation.org/certification/kyverno-certified-associate-kca/)
- [Prep Course Kyverno Certified Associate (KCA) (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Kyverno-Certified-Associate-KCA-Certification/index)
- [KodeKloud Notes MCP Server (KodeKloud)](https://notes.kodekloud.com/mcp)
- [Kyverno Architecture Part 1 (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Kyverno-Certified-Associate-KCA-Certification/Kyverno-Introduction/Kyverno-Architecture-Part-1/page)
- [Failure Action (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Kyverno-Certified-Associate-KCA-Certification/Validate-Rules/Failure-Action/page)
- [Patterns Anchors Part 1 (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Kyverno-Certified-Associate-KCA-Certification/Validate-Rules/Patterns-Anchors-Part-1/page)
- [Strategic Merge Patch (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Kyverno-Certified-Associate-KCA-Certification/Mutate-Rules/Strategic-Merge-Patch/page)
- [Data Source Synchronization Effect (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Kyverno-Certified-Associate-KCA-Certification/Generate-Rules/Data-Source-Syncronization-Effect/page)
- [Verify Image Attestations (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Kyverno-Certified-Associate-KCA-Certification/ImageVerify-Rules/Verify-Image-Attestations/page)
- [Policy Exceptions (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Kyverno-Certified-Associate-KCA-Certification/Policy-Exceptions/Policy-Exceptions/page)
- [Cleanup Label (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Kyverno-Certified-Associate-KCA-Certification/Cleanup-Policies/Cleanup-Label/page)
- [PolicyReport from Background Scan (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Kyverno-Certified-Associate-KCA-Certification/Reporting/PolicyReport-from-Background-Scan/page)
- [test Command (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Kyverno-Certified-Associate-KCA-Certification/Kyverno-CLI/test-Command/page)
- [Introduction (Kyverno)](https://kyverno.io/docs/introduction/)
- [Installation Methods (Kyverno)](https://kyverno.io/docs/installation/methods/)
- [Validate Rules (Kyverno)](https://kyverno.io/docs/writing-policies/validate/)
- [Mutate Rules (Kyverno)](https://kyverno.io/docs/writing-policies/mutate/)
- [Generate Rules (Kyverno)](https://kyverno.io/docs/writing-policies/generate/)
- [Policy Exceptions (Kyverno)](https://kyverno.io/docs/exceptions/)
- [Policy Reports (Kyverno)](https://kyverno.io/docs/policy-reports/)
- [Kyverno CLI (Kyverno)](https://kyverno.io/docs/kyverno-cli/)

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
      "headline": "KCA Revision: The Kyverno Certified Associate Exam, Domain by Domain",
      "description": "My revision notes for the Kyverno Certified Associate (KCA) exam, one section per domain, from validate, mutate, and generate rules to policy reports, exceptions, and the Kyverno CLI, with exam cues for each domain.",
      "datePublished": "2026-12-29",
      "inLanguage": "en",
      "url": "https://carlosneto.dev/blog/2026/2026-12-29-kca-revision/",
      "mainEntityOfPage": "https://carlosneto.dev/blog/2026/2026-12-29-kca-revision/",
      "keywords": ["Kyverno", "KCA", "Kyverno Certified Associate", "Kubernetes Policy", "Certification"],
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
        {"@type": "ListItem", "position": 3, "name": "KCA Revision: The Kyverno Certified Associate Exam, Domain by Domain"}
      ]
    }
  ]
}
</script>
```
