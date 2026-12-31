---
tags: kubernetes, revision
date: "2026-12-28"
author: Carlos Neto
title: "KCA Revision: Kyverno Certified Associate"
card: "All KCA domains. Reading policies is easy, writing them is where it counts."
description: "My revision notes for the Kyverno Certified Associate (KCA) exam, one section per domain, from validate, mutate, and generate rules to policy reports, exceptions, and the Kyverno CLI, with exam cues for each domain."
myst:
  html_meta:
    description: "My revision notes for the Kyverno Certified Associate (KCA) exam, one section per domain, from validate, mutate, and generate rules to policy reports, exceptions, and the Kyverno CLI, with exam cues for each domain."
og:title: "KCA Revision: Kyverno Certified Associate"
og:description: "My revision notes for the Kyverno Certified Associate (KCA) exam, one section per domain, from validate, mutate, and generate rules to policy reports, exceptions, and the Kyverno CLI, with exam cues for each domain."
---

*__Publication Date:__ 2026/12/28*

---

# KCA Revision: Kyverno Certified Associate

Revision for the Kyverno Certified Associate (KCA) exam, with domain summaries, animations, exam cues, and study Q&A.

(kca-fundamentals)=
## Fundamentals of Kyverno (18%)

> *Policies Are Kubernetes Resources, Written in YAML Instead of Rego*

[Kyverno](https://kyverno.io/docs/introduction/) is a policy engine built for Kubernetes. It validates, mutates, generates, and deletes resources and verifies image signatures, with policies that are Kubernetes resources written in YAML. Teams manage them with `kubectl` and GitOps like any other manifest, while [OPA Gatekeeper](https://open-policy-agent.github.io/gatekeeper/website/docs/) asks for [Rego](https://www.openpolicyagent.org/docs/policy-language).

**[Admission controllers](https://kubernetes.io/docs/reference/access-authn-authz/admission-controllers/)** check API requests after authentication and authorization, before the object is stored in etcd. Mutating ones run first and can change the object, then validating ones accept or reject it. Kyverno plugs into both as [admission webhooks](https://kubernetes.io/docs/reference/access-authn-authz/extensible-admission-controllers/), and it also scans resources that already exist.

A **[ClusterPolicy](https://release-1-19-0.kyverno.io/docs/policy-types/cluster-policy/overview/)** applies to the whole cluster and a **Policy** to one namespace. Each has a list of rules, and each rule has a `match`, an optional `exclude`, and one action, `validate`, `mutate`, `generate`, or `verifyImages`. Cleanup has its own kinds, covered in [Writing Policies](#kca-writing-policies).

The curriculum speaks of rules, preconditions, and JSON patches, which belong to `ClusterPolicy`, so this post writes policies that way. Kyverno 1.19 [deprecated it](https://kyverno.io/docs/installation/upgrading/) and [1.20 stopped running it](https://kyverno.io/blog/2026/11/12/announcing-kyverno-release-1.20/), replacing it with [CEL policy types](https://kyverno.io/docs/policy-types/overview/) in `policies.kyverno.io/v1`.

| `ClusterPolicy` feature | CEL policy type |
| --- | --- |
| `validate` rules | [ValidatingPolicy](https://kyverno.io/docs/policy-types/validating-policy/) |
| `mutate` rules | [MutatingPolicy](https://kyverno.io/docs/policy-types/mutating-policy/) |
| `generate` rules | [GeneratingPolicy](https://kyverno.io/docs/policy-types/generating-policy/) |
| `verifyImages` rules | [ImageValidatingPolicy](https://kyverno.io/docs/policy-types/image-validating-policy/) |
| CleanupPolicy | [DeletingPolicy](https://kyverno.io/docs/policy-types/deleting-policy/) |

Kyverno is split into four [controllers](https://release-1-19-0.kyverno.io/docs/guides/high-availability/), each one a Deployment.

| Controller | What it does |
| --- | --- |
| Admission | Handles webhook requests and manages the webhook configurations and certificates |
| Background | Runs `generate` rules and mutations of existing resources |
| Reports | Runs background scans and writes policy reports |
| Cleanup | Deletes resources for cleanup policies and TTL labels |

An [OCI image](https://github.com/opencontainers/image-spec) is a container image in the standard format, a manifest, a configuration, and layers, stored in a registry. A policy can read that manifest and configuration with the [`imageRegistry` context](https://release-1-19-0.kyverno.io/docs/policy-types/cluster-policy/external-data-sources/#variables-from-image-registries), for example to reject images that run as root, and `verifyImages` checks their signatures.

**Draw It For Me**

<TODO>

**Key Takeaways**

- Kyverno policies are Kubernetes resources in YAML, with no Rego.
- Admission runs mutating webhooks first and validating ones after, and Kyverno plugs into both.
- ClusterPolicy is cluster-wide, and Policy is namespaced.
- Each rule matches resources and does one thing, validate, mutate, generate, or verify images.
- Kyverno 1.20 replaced `ClusterPolicy` with CEL policy types.
- Admission, background, reports, and cleanup are separate controllers.

:::{dropdown} Exam Cue
| Exam cue | What to remember |
| --- | --- |
| Policy language | YAML, with JMESPath and CEL expressions. No Rego |
| "Kyverno policies are written in Rego" | False. Gatekeeper uses Rego, Kyverno uses YAML |
| Where it runs in the API flow | Admission webhooks, after authentication and authorization |
| Admission order | Mutating webhooks, then validating |
| Rule types | `validate`, `mutate`, `generate`, `verifyImages` |
| "One rule can validate and mutate" | False. One action per rule |
| Cluster-wide versus namespaced | ClusterPolicy versus Policy |
| Rule structure | `match`, optional `exclude`, one action |
| Existing resources | Background scans, `background: true` by default |
| Kyverno versus Gatekeeper | YAML, resource generation, and image verification versus Rego |
| Controllers | Admission, background, reports, cleanup |
| Image metadata in a policy | `imageRegistry` context |
| `ClusterPolicy` status | Deprecated in 1.19, not executed from 1.20 |
:::

**My Doubts**

<TODO>

(kca-installation)=
## Installation, Configuration, and Upgrades (18%)

> *Helm Installs Kyverno, and Three Replicas Keep the Webhook Available*

Installing Kyverno is deploying its four controllers, their RBAC, its CRDs, and its ConfigMaps. The usual way is the [Helm chart](https://kyverno.io/docs/installation/installation/) in the `kyverno` namespace. Kyverno creates and updates its webhook configurations from the installed policies, so nobody edits them by hand.

Let's see a highly available installation.

```bash
helm repo add kyverno https://kyverno.github.io/kyverno/
helm repo update
helm install kyverno kyverno/kyverno -n kyverno --create-namespace \
  --set admissionController.replicas=3 \
  --set backgroundController.replicas=2 \
  --set cleanupController.replicas=2 \
  --set reportsController.replicas=2
helm install kyverno-policies kyverno/kyverno-policies -n kyverno   # Pod Security policies
helm upgrade kyverno kyverno/kyverno -n kyverno                     # CRDs come with the chart
```

[High availability](https://release-1-19-0.kyverno.io/docs/guides/high-availability/) needs at least three admission controller replicas, and all of them serve requests. The reports and background controllers use leader election, so their extra replicas only cover failures.

It matters because a webhook with [`failurePolicy: Fail`](https://kubernetes.io/docs/reference/access-authn-authz/extensible-admission-controllers/#failure-policy), the default, rejects matching requests while Kyverno is down. `Ignore` lets them through unchecked.

These are the [CRDs](https://kubernetes.io/docs/concepts/extend-kubernetes/api-extension/custom-resources/) the exam asks about.

| CRD | Holds |
| --- | --- |
| [`ClusterPolicy`<br>`Policy`](https://release-1-19-0.kyverno.io/docs/policy-types/cluster-policy/overview/) | Rules, cluster-wide or namespaced |
| [`ClusterCleanupPolicy`<br>`CleanupPolicy`](https://release-1-19-0.kyverno.io/docs/policy-types/cleanup-policy/) | Scheduled deletions |
| [`PolicyException`](https://release-1-19-0.kyverno.io/docs/guides/exceptions/) | Resources that skip a rule |
| [`ClusterPolicyReport`<br>`PolicyReport`](https://release-1-19-0.kyverno.io/docs/guides/reports/) | Policy results |
| `UpdateRequest` | Internal queue of generate and mutate-existing work |

**[RBAC](https://release-1-19-0.kyverno.io/docs/installation/customization/#role-based-access-controls)** gives each controller its own ServiceAccount and an [aggregated ClusterRole](https://kubernetes.io/docs/reference/access-authn-authz/rbac/#aggregated-clusterroles). The defaults leave out custom resources and security critical ones, so a rule that generates them fails until you add a ClusterRole with the controller's label.

Let's see how to let generate rules manage Deployments.

```yaml
apiVersion: rbac.authorization.k8s.io/v1
kind: ClusterRole
metadata:
  name: kyverno:create-deployments
  labels:
    rbac.kyverno.io/aggregate-to-background-controller: "true"   # or admission, reports, cleanup
rules:
  - apiGroups: ["apps"]
    resources: ["deployments"]
    verbs: ["create", "update", "delete"]                        # the view role already grants reads
```

**[Container flags](https://release-1-19-0.kyverno.io/docs/installation/customization/#container-flags)** change how a controller behaves, and the [chart values](https://github.com/kyverno/kyverno/blob/release-1.19/charts/kyverno/README.md) set the common ones, such as `features.policyExceptions.enabled`.

| Flag | Default | Controls |
| --- | --- | --- |
| `enablePolicyException` | `false` | Whether PolicyExceptions work |
| `exceptionNamespace` | none | Where exceptions are accepted |
| `backgroundScanInterval` | `1h` | How often reports rescan |
| `webhookTimeout` | `10` | Webhook timeout in seconds |
| `forceFailurePolicyIgnore` | `false` | Forces `failurePolicy` to `Ignore` |

The **[`kyverno` ConfigMap](https://release-1-19-0.kyverno.io/docs/installation/customization/#configmap-keys)** holds settings that load without a restart. `resourceFilters` lists what Kyverno ignores, `excludeGroups` skips requests from some groups, and `webhooks` excludes namespaces from the webhooks, `kube-system` and `kyverno` by default.

[Upgrades](https://kyverno.io/docs/installation/upgrading/) go through `helm upgrade`, after reading the release notes of every minor version you skip. An installation from YAML manifests can't be upgraded directly, and the upgrade to 1.20 stops while legacy policies still exist.

**Draw It For Me**

<TODO>

**Key Takeaways**

- Helm installs Kyverno into the `kyverno` namespace with its CRDs.
- Kyverno manages its own webhook configurations.
- `failurePolicy: Fail` blocks requests when Kyverno is down, so production needs three admission replicas.
- Each controller has its own ServiceAccount, and permissions are added with labeled ClusterRoles.
- Container flags change controller behavior, and the `kyverno` ConfigMap sets filters and exclusions.
- Upgrades go through Helm, after reading the release notes.

:::{dropdown} Exam Cue
| Exam cue | What to remember |
| --- | --- |
| Install method | Helm chart `kyverno/kyverno`, namespace `kyverno` |
| Pod Security policies as a chart | `kyverno/kyverno-policies` |
| HA admission controller | Three replicas, all serving requests |
| Reports and background controllers | Leader election, one replica works at a time |
| "More background replicas speed up generation" | False. Only the leader does the work |
| Kyverno down, `failurePolicy: Fail` | Matching requests are rejected |
| Kyverno down, `failurePolicy: Ignore` | Requests pass unchecked |
| Default `failurePolicy` | `Fail` |
| Ignore some kinds or namespaces globally | `resourceFilters` in the `kyverno` ConfigMap |
| Who creates the webhook configurations | Kyverno itself |
| Permission over a custom resource | ClusterRole with `rbac.kyverno.io/aggregate-to-<controller>: "true"` |
| Generate rule can't create the resource | The background controller is missing permission |
| Turn on PolicyExceptions | `features.policyExceptions.enabled=true` in Helm |
| Webhook timeout | 10s by default, from 1 to 30 |
| Upgrade from a YAML manifest | Not supported. Uninstall and install again |
:::

**My Doubts**

<TODO>

(kca-writing-policies)=
## Writing Policies (32%)

> *Patterns Validate, Patches Mutate, and Generate Rules Create What's Missing*

A **rule** is a `match` that picks resources plus one action that says what happens to them. Writing policies is choosing that action and feeding it with data.

A **[validate](https://release-1-19-0.kyverno.io/docs/policy-types/cluster-policy/validate/)** rule accepts or rejects a resource with a `pattern`, an `anyPattern` (at least one matches), [`deny`](https://release-1-19-0.kyverno.io/docs/policy-types/cluster-policy/validate/#deny-rules) conditions, a [`podSecurity`](https://release-1-19-0.kyverno.io/docs/policy-types/cluster-policy/validate/#pod-security) profile, or CEL expressions. [`failureAction`](https://release-1-19-0.kyverno.io/docs/policy-types/cluster-policy/validate/#failure-action) blocks the request (`Enforce`) or only reports it (`Audit`, the default).

A [pattern](https://release-1-19-0.kyverno.io/docs/policy-types/cluster-policy/validate/#patterns) mirrors the resource, with `*` and `?` as [wildcards](https://release-1-19-0.kyverno.io/docs/policy-types/cluster-policy/validate/#wildcards) and `>`, `<`, `!`, `|`, and `-` as [operators](https://release-1-19-0.kyverno.io/docs/policy-types/cluster-policy/validate/#operators). [Anchors](https://release-1-19-0.kyverno.io/docs/policy-types/cluster-policy/validate/#anchors) make parts of it conditional.

| Anchor | Name | Meaning |
| --- | --- | --- |
| `(key)` | Conditional | If it matches, apply the rest of the pattern |
| `=(key)` | Equality | Check only when the field exists |
| `^(list)` | Existence | At least one element matches |
| `<(key)` | Global | If it doesn't match, skip the whole rule |
| `X(key)` | Negation | The field must not exist |

**[Preconditions](https://release-1-19-0.kyverno.io/docs/policy-types/cluster-policy/preconditions/)** decide whether a rule runs at all, while `deny` conditions decide whether to block. Both use `any` and `all` blocks with operators such as `Equals`, `NotEquals`, `AnyIn`, `AllNotIn`, and `GreaterThan`.

A **[mutate](https://release-1-19-0.kyverno.io/docs/policy-types/cluster-policy/mutate/)** rule changes a resource before validation. It takes a [strategic merge patch](https://release-1-19-0.kyverno.io/docs/policy-types/cluster-policy/mutate/#strategic-merge-patch), which looks like the resource and supports `+()` to add a value only when it's missing, or an [RFC 6902 JSON patch](https://release-1-19-0.kyverno.io/docs/policy-types/cluster-policy/mutate/#rfc-6902-jsonpatch) with `add`, `replace`, and `remove`.

JSON patches don't support conditional anchors and aren't autogenerated for Pod controllers. To change resources that already exist, [`targets`](https://release-1-19-0.kyverno.io/docs/policy-types/cluster-policy/mutate/#mutate-existing-resources) and `mutateExistingOnPolicyUpdate` hand the work to the background controller.

A **[generate](https://release-1-19-0.kyverno.io/docs/policy-types/cluster-policy/generate/)** rule creates a resource when another one appears, such as a default deny [NetworkPolicy](https://kubernetes.io/docs/concepts/services-networking/network-policies/) in every new namespace. The content comes from inline `data`, from a `clone` of one resource, or from a `cloneList` of several.

With `synchronize: true`, Kyverno reverts edits to the generated resource and deletes it when its trigger goes away. `generateExisting` covers resources created before the policy.

A **[verifyImages](https://release-1-19-0.kyverno.io/docs/policy-types/cluster-policy/verify-images/overview/)** rule checks signatures and attestations with [Sigstore Cosign](https://docs.sigstore.dev/) keys or keyless identities, or with [Notary](https://notaryproject.dev/) certificates. By default it rejects unverified images, replaces tags with digests (`mutateDigest`), and demands a digest.

**[Variables](https://release-1-19-0.kyverno.io/docs/policy-types/cluster-policy/variables/)** are written as `{{ }}` and come from the request or from a rule's [`context`](https://release-1-19-0.kyverno.io/docs/policy-types/cluster-policy/external-data-sources/), which reads a ConfigMap, an API call, an image registry, or a global context entry. [JMESPath](https://release-1-19-0.kyverno.io/docs/policy-types/cluster-policy/jmespath/) transforms them, and [`foreach`](https://release-1-19-0.kyverno.io/docs/policy-types/cluster-policy/validate/#foreach) repeats a check for each item of a list.

Let's see the rule types together in practice.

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
    - name: trusted-registry
      match:
        any:
          - resources:
              kinds: ["Pod"]
      context:
        - name: allowed                    # reads a ConfigMap
          configMap:
            name: registry-config
            namespace: kyverno
      validate:
        failureAction: Enforce
        message: "Images must come from the allowed registry."
        foreach:
          - list: "request.object.spec.containers"           # once per container
            deny:
              conditions:
                all:
                  - key: "{{ element.image }}"
                    operator: NotEquals
                    value: "{{ allowed.data.registry }}/*"   # wildcard match
    - name: default-pull-policy
      match:
        any:
          - resources:
              kinds: ["Pod"]
      preconditions:                       # the rule runs only when true
        all:
          - key: "{{ request.operation || 'BACKGROUND' }}"
            operator: Equals
            value: CREATE
      mutate:
        patchStrategicMerge:
          spec:
            containers:
              - (name): "*"                # conditional anchor, every container
                +(imagePullPolicy): IfNotPresent             # adds only when missing
    - name: add-owner
      match:
        any:
          - resources:
              kinds: ["ConfigMap"]
              namespaces: ["shop"]
      mutate:
        patchesJson6902: |-
          - op: add                        # add, replace, or remove
            path: /data/owner
            value: payments
    - name: default-deny
      match:
        any:
          - resources:
              kinds: ["Namespace"]
      generate:
        apiVersion: networking.k8s.io/v1
        kind: NetworkPolicy
        name: default-deny
        namespace: "{{request.object.metadata.name}}"        # variable from the request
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
        - imageReferences: ["registry.example.com/*"]        # no variables here
          failureAction: Enforce
          attestors:
            - entries:
                - keys:
                    publicKeys: |-
                      -----BEGIN PUBLIC KEY-----
                      ...
                      -----END PUBLIC KEY-----
```

Rules written for Pods are [autogenerated](https://release-1-19-0.kyverno.io/docs/policy-types/cluster-policy/autogen/) for Deployments, StatefulSets, DaemonSets, ReplicaSets, Jobs, and CronJobs. Autogen is skipped when the rule filters by `names`, `selector`, or `annotations`, and the `pod-policies.kyverno.io/autogen-controllers` annotation changes or disables it.

[CEL](https://kubernetes.io/docs/reference/using-api/cel/) is the expression language of Kubernetes admission. A `ClusterPolicy` takes it in [`validate.cel`](https://release-1-19-0.kyverno.io/docs/policy-types/cluster-policy/validate/#common-expression-language-cel), and the newer policy types are written entirely in it. Let's see the label check as a ValidatingPolicy.

```yaml
apiVersion: policies.kyverno.io/v1
kind: ValidatingPolicy
metadata:
  name: require-team-label
spec:
  validationActions: ["Deny"]              # or Audit, Warn
  matchConstraints:                        # replaces match
    resourceRules:
      - apiGroups: [""]
        apiVersions: ["v1"]
        resources: ["pods"]
        operations: ["CREATE", "UPDATE"]
  validations:
    - expression: "has(object.metadata.labels) && 'team' in object.metadata.labels"
      message: "Pods need a team label."
```

A **[cleanup policy](https://release-1-19-0.kyverno.io/docs/policy-types/cleanup-policy/)**, a `CleanupPolicy` in a namespace or a `ClusterCleanupPolicy`, deletes matching resources on a cron schedule. The [`cleanup.kyverno.io/ttl`](https://release-1-19-0.kyverno.io/docs/policy-types/cleanup-policy/#cleanup-label) label deletes a single resource after a duration, without any policy.

The cleanup controller needs permission to delete the kind. Let's see a cleanup policy.

```yaml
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

**Draw It For Me**

<TODO>

**Key Takeaways**

- `failureAction` is `Audit` by default, and `Enforce` blocks the request.
- Anchors make patterns conditional, and `+()` adds a value only when it's missing.
- Preconditions decide whether a rule runs, and `deny` decides whether it blocks.
- Generate rules create resources from `data` or by cloning, and `synchronize` keeps them updated.
- Variables come from the request, ConfigMaps, API calls, registries, and global context.
- Pod rules are autogenerated for the controllers that create pods.
- Cleanup policies delete on a schedule, and the TTL label expires one resource.

:::{dropdown} Exam Cue
| Exam cue | What to remember |
| --- | --- |
| Default `failureAction` | `Audit` |
| Block violations | `failureAction: Enforce` |
| Different action per namespace | `failureActionOverrides`, ClusterPolicy only |
| OR between patterns | `anyPattern` |
| Conditions instead of a pattern | `deny` with `conditions` |
| Pod Security Standards in Kyverno | `validate.podSecurity` with a `level` and `version` |
| `match.any` versus `match.all` | OR versus AND |
| Conditional anchor | `(key)` |
| Equality anchor | `=(key)`, only when the field exists |
| Existence anchor | `^(list)`, at least one element matches |
| Global anchor | `<(key)`, skips the rule when it doesn't match |
| Negation anchor | `X(key)`, the field must not exist |
| Add if not present | `+(key)`, in mutate rules |
| Any non-empty value | `"?*"` |
| Numbers and ranges | `">=2"`, `"1-5"` |
| Mutate methods | `patchStrategicMerge`, `patchesJson6902` |
| "A JSON patch supports anchors" | False. Use preconditions |
| Mutation and validation order | Mutation runs first |
| Generate sources | `data`, `clone`, `cloneList` |
| Default `synchronize` | `false` |
| A synced resource is deleted by hand | Kyverno recreates it |
| Keep generated resources after deleting the policy | `orphanDownstreamOnPolicyDelete: true` |
| Resources older than the policy | `generateExisting`, or `mutateExistingOnPolicyUpdate` with `targets` |
| Variable from the request | `{{request.object.metadata.name}}` |
| External data | `context` with `configMap`, `apiCall`, `imageRegistry`, `globalReference` |
| Run a rule only sometimes | `preconditions` |
| Loop over containers | `foreach` with `list: "request.object.spec.containers"` |
| Turn off autogen | `pod-policies.kyverno.io/autogen-controllers: none` |
| Image signatures | `verifyImages` with Cosign keys, keyless, or Notary |
| `mutateDigest` default | `true`, tags become digests |
| Scheduled deletion | `CleanupPolicy` or `ClusterCleanupPolicy` with `schedule` |
| Delete one resource after a time | Label `cleanup.kyverno.io/ttl: "24h"` |
| CEL replacement for validate rules | ValidatingPolicy |
:::

**My Doubts**

<TODO>

(kca-applying-policies)=
## Applying Policies (10%)

> *Admission Checks New Requests, Background Scans Check What Already Exists*

Applying a policy is creating it in the cluster so it reaches resources. After `kubectl apply`, the `READY` column of `kubectl get clusterpolicy` shows that Kyverno registered the webhooks for it.

At **admission**, Kyverno checks each matching request as it arrives. In the **background**, the reports controller rescans existing resources every hour, which is the way to judge what was created before the policy. Both are on by default.

A background scan never blocks, since the resource already exists. Rules that depend on who sent the request, through `request.userInfo`, `subjects`, `roles`, or `clusterRoles`, must set `background: false`, because there is no request to read.

[Policy settings](https://release-1-19-0.kyverno.io/docs/policy-types/cluster-policy/policy-settings/) apply to every rule of a policy.

| Setting | Default | Controls |
| --- | --- | --- |
| `admission` | `true` | Checks requests |
| `background` | `true` | Scans existing resources |
| `applyRules` | `All` | `One` stops at the first matching rule |
| `webhookConfiguration.failurePolicy` | `Fail` | What happens when Kyverno doesn't answer |
| `webhookConfiguration.timeoutSeconds` | `10` | Webhook timeout, from 1 to 30 |

**[Resource selection](https://release-1-19-0.kyverno.io/docs/policy-types/cluster-policy/match-exclude/)** is done by `match` and `exclude`, under `any` (OR) or `all` (AND). Inside `resources`, `kinds` is mandatory, and `names`, `namespaces`, `selector`, `namespaceSelector`, `annotations`, and `operations` narrow it. A resource is processed when it matches and isn't excluded.

Let's see the filters together.

```yaml
match:
  any:
    - resources:
        kinds: ["apps/v1/Deployment"]      # group, version, and kind
        namespaces: ["prod-*"]             # wildcards work
        selector:
          matchLabels: {tier: critical}
        operations: ["DELETE"]
exclude:
  any:
    - clusterRoles: ["cluster-admin"]      # needs background: false
```

**Draw It For Me**

<TODO>

**Key Takeaways**

- Admission checks new requests, and background scans check existing resources.
- Background scans only report, they never block.
- Rules that depend on who sent the request need `background: false`.
- `match` picks resources, `exclude` removes some, and `kinds` is mandatory.

:::{dropdown} Exam Cue
| Exam cue | What to remember |
| --- | --- |
| Check resources that already exist | Background scan, `background: true` |
| Default for `admission` and `background` | Both `true` |
| "A background scan deletes or blocks violations" | False. It only reports |
| How often background scans run | Every hour, `backgroundScanInterval` |
| `request.userInfo` in a rule | Needs `background: false` |
| `any` versus `all` | OR versus AND |
| Mandatory field under `resources` | `kinds` |
| Only the first matching rule | `applyRules: One` |
| Is the policy ready | `kubectl get clusterpolicy`, `READY` column |
| Try a policy without blocking anyone | `failureAction: Audit`, then read the reports |
:::

**My Doubts**

<TODO>

(kca-policy-management)=
## Policy Management (10%)

> *Reports Show What Policies Found, and Exceptions Let Named Resources Through*

Policy management is running policies over time, reading what they found, letting through what can't comply, and watching how Kyverno performs.

A **[policy report](https://release-1-19-0.kyverno.io/docs/guides/reports/)** is a CRD with the results for one resource, owned by it. Namespaced resources get a `PolicyReport`, and cluster-scoped ones a `ClusterPolicyReport`. Each result is `pass`, `fail`, `warn`, `error`, or `skip`.

`skip` means a precondition, anchor, or exception bypassed the rule. A request blocked by `Enforce` creates no resource, so it has no report. Look for it in Kubernetes events or metrics.

| `failureAction` with `background: true` | New resource | Existing resource |
| --- | --- | --- |
| `Enforce` | Only passes | Reported |
| `Audit` | Reported | Reported |

```bash
k get policyreport -A                                          # one report per namespaced resource
k get clusterpolicyreport                                      # cluster-scoped resources
k get policyreport -n shop -o yaml | grep -B3 'result: fail'   # failing results
k get events -A --field-selector reason=PolicyViolation        # violations as events
```

A **[PolicyException](https://release-1-19-0.kyverno.io/docs/guides/exceptions/)** lets matching resources skip specific rules without changing the policy. It is disabled by default, and `exceptionNamespace` limits where exceptions are accepted, so only trusted teams can grant them.

Let's see an exception for the label rule.

```yaml
apiVersion: kyverno.io/v2
kind: PolicyException
metadata:
  name: allow-node-exporter
  namespace: kyverno-exceptions            # must be an allowed exception namespace
spec:
  exceptions:
    - policyName: shop-baseline
      ruleNames:
        - require-team-label
        - autogen-require-team-label       # the autogen rule for DaemonSets
  match:
    any:
      - resources:
          kinds: ["Pod", "DaemonSet"]
          namespaces: ["monitoring"]
          names: ["node-exporter*"]
```

**[Metrics](https://release-1-19-0.kyverno.io/docs/guides/monitoring/)** are exposed in the [Prometheus](https://prometheus.io/docs/introduction/overview/) format by each controller, through a Service on port 8000.

| Metric | Tells |
| --- | --- |
| [`kyverno_policy_results`](https://release-1-19-0.kyverno.io/docs/reference/metrics/#policy-and-rule-execution) | Rule results, from admission or background scans |
| `kyverno_policy_rule_info_total` | Which rules exist and their mode |
| `kyverno_policy_execution_duration_seconds` | How long rules take |
| `kyverno_admission_review_duration_seconds` | Latency added to API requests |
| `kyverno_admission_requests_total` | Requests Kyverno received |

**Draw It For Me**

<TODO>

**Key Takeaways**

- A policy report belongs to one resource, and requests blocked at admission don't get one.
- Results are `pass`, `fail`, `warn`, `error`, or `skip`.
- A PolicyException skips named rules without editing the policy.
- Exceptions are disabled by default, and their namespace should be restricted.
- Each controller exposes Prometheus metrics on port 8000.

:::{dropdown} Exam Cue
| Exam cue | What to remember |
| --- | --- |
| Namespaced results | `PolicyReport` |
| Cluster-scoped results | `ClusterPolicyReport` |
| Result values | `pass`, `fail`, `warn`, `error`, `skip` |
| "A blocked request appears in a PolicyReport" | False. Check events and metrics |
| Why a result is `skip` | Precondition, anchor, or exception |
| Turn `fail` into `warn` | `policies.kyverno.io/scored: "false"` |
| Skip a rule for some resources | PolicyException |
| "PolicyExceptions work out of the box" | False. They are disabled by default |
| Restrict where exceptions live | `exceptionNamespace` |
| Exempt controls of a Pod Security rule | `podSecurity.exclude`, or `podSecurity` in the exception |
| Exception for a Deployment | Include the `autogen-` rule names |
| Metrics port | 8000 |
| Rule latency metric | `kyverno_policy_execution_duration_seconds` |
:::

**My Doubts**

<TODO>

(kca-cli)=
## Kyverno CLI (12%)

> *The CLI Tests Policies Before They Reach the Cluster*

The **[Kyverno CLI](https://kyverno.io/docs/kyverno-cli/reference/kyverno/)** is a binary that runs the Kyverno engine outside the cluster, so policies are tested in CI before they are applied. [`apply`](https://kyverno.io/docs/kyverno-cli/reference/kyverno_apply/) runs policies on resources, [`test`](https://kyverno.io/docs/kyverno-cli/reference/kyverno_test/) compares results with expected ones, and [`jp`](https://release-1-19-0.kyverno.io/docs/kyverno-cli/reference/kyverno_jp_query/) evaluates JMESPath.

It installs with [Homebrew](https://brew.sh/), with [Krew](https://krew.sigs.k8s.io/) as a `kubectl` plugin, or from the [releases page](https://github.com/kyverno/kyverno/releases). Homebrew and Krew give the latest version, which no longer runs `ClusterPolicy`, so take a 1.19 binary for the policies in this post.

```bash
brew install kyverno                                              # or: kubectl krew install kyverno
kyverno version
kyverno apply policy.yaml --resource pod.yaml                     # policy against a file
kyverno apply policy.yaml --cluster                               # against the live cluster
kyverno apply policy.yaml --resource pod.yaml -p                  # prints a policy report
kyverno apply mutate.yaml --resource pod.yaml -o out/             # writes mutated resources
kyverno apply policy.yaml --resource pod.yaml -f values.yaml      # values for variables
kyverno apply policy.yaml --resource pod.yaml -e exception.yaml   # with a PolicyException
kyverno test .                                                    # every kyverno-test.yaml under the dir
kyverno test . --fail-only                                        # shows only failures
kyverno jp query "spec.containers[].image" -i pod.yaml            # evaluates JMESPath
kyverno create test                                               # scaffolds a test file
```

A test declares the policies, the resources, and the expected result of each rule. Let's see one.

```{code-block} yaml
:caption: kyverno-test.yaml

apiVersion: cli.kyverno.io/v1alpha1
kind: Test
metadata:
  name: shop-baseline
policies:
  - shop-baseline.yaml
resources:
  - pods.yaml
results:
  - policy: shop-baseline
    rule: require-team-label
    resources: ["web-without-team"]        # names inside pods.yaml
    kind: Pod
    result: fail                           # pass, fail, or skip
```

**Draw It For Me**

<TODO>

**Key Takeaways**

- `kyverno apply` runs policies against files or the live cluster.
- `kyverno test` compares results with the expected ones in `kyverno-test.yaml`.
- A values file supplies the variables that would come from the cluster.
- `kyverno jp` debugs JMESPath expressions.
- The CLI version has to run the policy type you wrote.

:::{dropdown} Exam Cue
| Exam cue | What to remember |
| --- | --- |
| Install the CLI | Homebrew, Krew, or a release binary |
| As a kubectl plugin | `kubectl kyverno` |
| Test a policy on a file | `kyverno apply policy.yaml --resource pod.yaml` |
| Test against the cluster | `kyverno apply policy.yaml --cluster` |
| "`apply` installs the policy in the cluster" | False. It only evaluates it |
| See the report | `-p` or `--policy-report` |
| Save mutated output | `-o <dir>` |
| Variables for a policy | `-f` with a values file, or `--set` |
| Declarative tests | `kyverno test <dir>` with `kyverno-test.yaml` |
| Expected result field | `result` per policy, rule, and resource |
| JMESPath debugging | `kyverno jp query` |
| Used in pipelines | Yes, to test policies before applying them |
:::

**My Doubts**

<TODO>

(kca-annotations)=
## Extra: Kyverno Annotations and Labels Cheatsheet

The annotations and labels that change how Kyverno behaves:

| Key | Where | What it does |
| --- | --- | --- |
| `pod-policies.kyverno.io/autogen-controllers` | Policy annotation | Picks the controllers autogen covers, or `none` |
| `policies.kyverno.io/scored` | Policy annotation | `"false"` turns `fail` into `warn` in reports |
| `policies.kyverno.io/category`<br>`policies.kyverno.io/severity` | Policy annotations | Copied to each report result |
| `cleanup.kyverno.io/ttl` | Resource label | Deletes the resource after a duration |
| `rbac.kyverno.io/aggregate-to-<controller>` | ClusterRole label | Adds permissions to a controller |

(kca-defaults)=
## Extra: Kyverno Defaults Cheatsheet

The `ClusterPolicy` era defaults the exam asks about:

| Setting | Default |
| --- | --- |
| `failureAction` | `Audit` |
| `failurePolicy` | `Fail` |
| `admission`<br>`background` | `true` |
| `applyRules` | `All` |
| Webhook timeout | 10s, from 1 to 30 |
| `backgroundScanInterval` | `1h` |
| `synchronize`<br>`generateExisting`<br>`orphanDownstreamOnPolicyDelete` | `false` |
| `required`<br>`mutateDigest`<br>`verifyDigest` | `true` |
| `enablePolicyException` | `false` |
| Metrics port | 8000 |
| Namespaces outside the webhooks | `kube-system`<br>`kyverno` |

## References

- [Kyverno Certified Associate (KCA) (Linux Foundation)](https://training.linuxfoundation.org/certification/kyverno-certified-associate-kca/)
- [KCA Curriculum (CNCF)](https://github.com/cncf/curriculum/blob/main/KCA_Curriculum.pdf)
- [Prep Course Kyverno Certified Associate (KCA) (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Kyverno-Certified-Associate-KCA-Certification/index)
- [KodeKloud Notes MCP Server (KodeKloud)](https://notes.kodekloud.com/mcp)
- [Kyverno Architecture Part 1 (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Kyverno-Certified-Associate-KCA-Certification/Kyverno-Introduction/Kyverno-Architecture-Part-1/page)
- [Failure Action (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Kyverno-Certified-Associate-KCA-Certification/Validate-Rules/Failure-Action/page)
- [Patterns Anchors Part 1 (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Kyverno-Certified-Associate-KCA-Certification/Validate-Rules/Patterns-Anchors-Part-1/page)
- [Strategic Merge Patch (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Kyverno-Certified-Associate-KCA-Certification/Mutate-Rules/Strategic-Merge-Patch/page)
- [Data Source Synchronization Effect (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Kyverno-Certified-Associate-KCA-Certification/Generate-Rules/Data-Source-Syncronization-Effect/page)
- [Variables from Image Registries (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Kyverno-Certified-Associate-KCA-Certification/External-Data-Sources/Variables-from-Image-Registeries/page)
- [Verify Image Attestations (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Kyverno-Certified-Associate-KCA-Certification/ImageVerify-Rules/Verify-Image-Attestations/page)
- [Policy Exceptions (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Kyverno-Certified-Associate-KCA-Certification/Policy-Exceptions/Policy-Exceptions/page)
- [Cleanup Label (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Kyverno-Certified-Associate-KCA-Certification/Cleanup-Policies/Cleanup-Label/page)
- [PolicyReport from Background Scan (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Kyverno-Certified-Associate-KCA-Certification/Reporting/PolicyReport-from-Background-Scan/page)
- [test Command (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Kyverno-Certified-Associate-KCA-Certification/Kyverno-CLI/test-Command/page)
- [Introduction (Kyverno)](https://kyverno.io/docs/introduction/)
- [Installation (Kyverno)](https://kyverno.io/docs/installation/installation/)
- [Upgrading Kyverno (Kyverno)](https://kyverno.io/docs/installation/upgrading/)
- [Announcing Kyverno 1.20 (Kyverno)](https://kyverno.io/blog/2026/11/12/announcing-kyverno-release-1.20/)
- [ClusterPolicy Overview (Kyverno)](https://release-1-19-0.kyverno.io/docs/policy-types/cluster-policy/overview/)
- [Policy Types (Kyverno)](https://kyverno.io/docs/policy-types/overview/)
- [Policy Exceptions (Kyverno)](https://release-1-19-0.kyverno.io/docs/guides/exceptions/)
- [Policy Reports (Kyverno)](https://release-1-19-0.kyverno.io/docs/guides/reports/)
- [Kyverno CLI (Kyverno)](https://kyverno.io/docs/kyverno-cli/reference/kyverno/)

```{raw} html
<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@graph": [
    {
      "@type": "BlogPosting",
      "headline": "KCA Revision: Kyverno Certified Associate",
      "description": "My revision notes for the Kyverno Certified Associate (KCA) exam, one section per domain, from validate, mutate, and generate rules to policy reports, exceptions, and the Kyverno CLI, with exam cues for each domain.",
      "datePublished": "2026-12-28",
      "inLanguage": "en",
      "url": "https://carlosneto.dev/blog/2026/2026-12-28-kca-revision/",
      "mainEntityOfPage": "https://carlosneto.dev/blog/2026/2026-12-28-kca-revision/",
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
        {"@type": "ListItem", "position": 3, "name": "KCA Revision: Kyverno Certified Associate"}
      ]
    }
  ]
}
</script>
```
