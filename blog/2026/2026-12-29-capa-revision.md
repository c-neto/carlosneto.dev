---
tags: argo, kubernetes, certification, exam-revision
date: "2026-12-29"
category: Kubernetes
author: Carlos Neto
title: "CAPA Revision: The Certified Argo Project Associate Exam, Domain by Domain"
description: "My revision notes for the Certified Argo Project Associate (CAPA) exam, one section per Argo project, from Argo CD sync waves and Rollouts canaries to Workflows DAGs and Events sensors, with exam cues for each domain."
myst:
  html_meta:
    description: "My revision notes for the Certified Argo Project Associate (CAPA) exam, one section per Argo project, from Argo CD sync waves and Rollouts canaries to Workflows DAGs and Events sensors, with exam cues for each domain."
og:title: "CAPA Revision: The Certified Argo Project Associate Exam, Domain by Domain"
og:description: "My revision notes for the Certified Argo Project Associate (CAPA) exam, one section per Argo project, from Argo CD sync waves and Rollouts canaries to Workflows DAGs and Events sensors, with exam cues for each domain."
---

*__Publication Date:__ 2026/12/29*

---

# CAPA Revision: The Certified Argo Project Associate Exam, Domain by Domain

This blog post covers my revision for the Certified Argo Project Associate (CAPA) exam, with a short summary of every exam domain plus its key takeaways, examples, an animated diagram, a cheat sheet of exam cues, and the questions and answers that came up while I studied.

```{toc}
```

(capa-argo-cd)=
## Argo CD (34%)

> *The Cluster Pulls Its State from Git and Reverts Anything Else*

[Argo CD](https://argo-cd.readthedocs.io/) is a GitOps continuous delivery tool for Kubernetes. It watches Git repositories and keeps the cluster in the state they declare, so a deployment is a commit, the cluster credentials never leave the cluster, and manual changes are detected and reverted. The four GitOps principles are in my [KCNA revision](/blog/2026/2026-12-20-kcna-revision.md).

Argo CD runs as a few components. The **API server** serves the UI, CLI, and API, the **repo server** clones repositories and renders manifests from plain YAML, Helm, Kustomize, or Jsonnet, and the **application controller** compares the rendered state with the cluster and syncs it. Redis caches, Dex handles SSO, and the ApplicationSet controller generates Applications.

An [Application](https://argo-cd.readthedocs.io/en/stable/user-guide/application-specification/) links a source in Git to a destination cluster and namespace. Its **sync status** says whether the cluster matches Git (`Synced` or `OutOfSync`), and its **health status** says whether the resources work (`Healthy`, `Progressing`, `Degraded`, `Suspended`, `Missing`, `Unknown`).

Let's see an Application with its sync options in practice.

```yaml
apiVersion: argoproj.io/v1alpha1
kind: Application
metadata:
  name: shop
  namespace: argocd
spec:
  project: default                             # an AppProject limits repos and destinations
  source:
    repoURL: https://github.com/example/shop-config
    path: helm/shop
    targetRevision: main
    helm:
      valueFiles: [values-prod.yaml]
  destination:
    server: https://kubernetes.default.svc     # the cluster Argo CD runs in
    namespace: shop
  syncPolicy:
    automated:                                 # manual sync without this block
      prune: true                              # deletes what was removed from Git
      selfHeal: true                           # reverts manual changes in the cluster
    syncOptions:
      - CreateNamespace=true
  ignoreDifferences:
    - group: apps
      kind: Deployment
      jsonPointers: ["/spec/replicas"]         # the HPA owns replicas
```

Argo CD polls Git every three minutes by default (`timeout.reconciliation` in `argocd-cm`), and a Git webhook makes it sync right away. **Sync waves** order resources with the `argocd.argoproj.io/sync-wave` annotation, lowest first and 0 by default, and **sync hooks** run Jobs at `PreSync`, `Sync`, `PostSync`, `SyncFail`, or `PostDelete`.

An [AppProject](https://argo-cd.readthedocs.io/en/stable/user-guide/projects/) restricts which repositories, clusters, namespaces, and kinds its Applications can use. An [ApplicationSet](https://argo-cd.readthedocs.io/en/stable/operator-manual/applicationset/) creates many Applications from a template and a generator, such as one per cluster or per directory in Git. Other clusters are added with `argocd cluster add`.

**Draw It For Me**

<TODO>

**Key Takeaways**

- The repo server renders manifests, and the application controller syncs them.
- Sync status compares with Git, and health status checks whether resources work.
- `prune` deletes what left Git, and `selfHeal` reverts manual changes.
- Sync waves order resources, and hooks run Jobs around the sync.
- AppProjects restrict Applications, and ApplicationSets generate them.

**Exam Cue**

| Exam cue | What to remember |
| --- | --- |
| Renders Helm and Kustomize | Repo server |
| Compares and syncs | Application controller |
| Sync status | `Synced`, `OutOfSync` |
| Health status | `Healthy`, `Progressing`, `Degraded`, `Suspended`, `Missing`, `Unknown` |
| Delete resources removed from Git | `prune: true` |
| Revert manual changes | `selfHeal: true` |
| Default polling interval | 3 minutes, `timeout.reconciliation` in `argocd-cm` |
| Sync immediately on push | Git webhook |
| Ordering | `argocd.argoproj.io/sync-wave`, lower first, 0 by default |
| Hook phases | `PreSync`, `Sync`, `PostSync`, `SyncFail`, `PostDelete` |
| Hook cleanup | `argocd.argoproj.io/hook-delete-policy` |
| Ignore a field managed elsewhere | `ignoreDifferences` |
| Custom health check | Lua script in `argocd-cm` |
| Restrict repos and destinations | AppProject, `default` exists out of the box |
| Generate Applications | ApplicationSet with list, cluster, git, matrix, or merge generators |
| Add a cluster | `argocd cluster add <context>` |
| Initial admin password | Secret `argocd-initial-admin-secret` |
| RBAC | `argocd-rbac-cm` |

**My Doubts**

<TODO>

(capa-argo-rollouts)=
## Argo Rollouts (18%)

> *A Rollout Replaces the Deployment and Promotes Only When the Metrics Agree*

[Argo Rollouts](https://argoproj.github.io/argo-rollouts/) is a controller that adds blue/green and canary releases to Kubernetes. A **Rollout** replaces a Deployment with the same pod template plus a strategy, so a new version gets traffic gradually and is promoted or rolled back based on metrics, which a Deployment can't do.

The **blue/green** strategy runs the new version next to the old one behind a `previewService`, and promotion switches the `activeService` to it at once. The **canary** strategy shifts traffic in steps, with `setWeight` and `pause`. Without a traffic router, the weight is approximated by replica counts, and with one, such as Istio, NGINX, the AWS ALB, or the Gateway API, it's exact.

```yaml
apiVersion: argoproj.io/v1alpha1
kind: Rollout
metadata:
  name: web
spec:
  replicas: 5
  selector:
    matchLabels: {app: web}
  template:                                   # same as a Deployment's
    metadata:
      labels: {app: web}
    spec:
      containers:
        - name: web
          image: web:2.0
  strategy:
    canary:
      canaryService: web-canary
      stableService: web-stable
      trafficRouting:
        istio:
          virtualService: {name: web}         # exact weights instead of replica counts
      steps:
        - setWeight: 20
        - pause: {duration: 5m}
        - analysis:
            templates:
              - templateName: success-rate    # fails, so the rollout aborts to stable
        - setWeight: 50
        - pause: {}                           # waits for a manual promote
    # blueGreen:
    #   activeService: web-active
    #   previewService: web-preview
    #   autoPromotionEnabled: false
```

An [AnalysisTemplate](https://argoproj.github.io/argo-rollouts/features/analysis/) defines metrics with a provider, such as Prometheus, Datadog, a web call, or a Job, plus a `successCondition` and a `failureLimit`. Each run creates an **AnalysisRun**, and when it fails, the Rollout aborts and sends all traffic back to the stable version.

**Draw It For Me**

<TODO>

**Key Takeaways**

- A Rollout is a Deployment with a blue/green or canary strategy.
- Blue/green switches the active Service at once, and canary shifts traffic in steps.
- Without a traffic router, canary weights come from replica counts.
- AnalysisTemplates define the metrics, and a failed AnalysisRun aborts to stable.
- `pause: {}` waits for a manual promote.

**Exam Cue**

| Exam cue | What to remember |
| --- | --- |
| Rollout versus Deployment | Same pod template, plus blue/green or canary strategies |
| Reuse an existing Deployment | `workloadRef` |
| Blue/green Services | `activeService` and `previewService` |
| Manual blue/green promotion | `autoPromotionEnabled: false` |
| Old ReplicaSet after promotion | Scaled down after `scaleDownDelaySeconds`, 30s by default |
| Canary steps | `setWeight`, `pause`, `analysis`, `setCanaryScale` |
| Pause until promoted | `pause: {}` |
| Exact traffic split | `trafficRouting` with Istio, NGINX, ALB, SMI, or Gateway API |
| Without traffic routing | Weight approximated by replicas |
| Metrics definition | AnalysisTemplate or ClusterAnalysisTemplate |
| One execution of the analysis | AnalysisRun |
| Analysis fails | Rollout aborts, traffic goes back to stable |
| Promote or abort | `kubectl argo rollouts promote` and `abort` |
| Watch a rollout | `kubectl argo rollouts get rollout web --watch` |

**My Doubts**

<TODO>

(capa-argo-workflows)=
## Argo Workflows (36%)

> *Every Step Is a Pod, Ordered by Steps or a DAG*

[Argo Workflows](https://argo-workflows.readthedocs.io/) is a workflow engine for Kubernetes. It runs multi-step jobs, such as CI pipelines, data processing, or machine learning training, where each step is a container in its own pod, so the steps scale, retry, and pass data with Kubernetes resources instead of a separate job server.

A **Workflow** is a CRD with an `entrypoint` and a list of **templates**. Templates that do work are `container`, `script`, `resource` (creates a Kubernetes object), `http`, and `containerSet`, and `suspend` waits for a time or for approval. Templates that order the work are **steps**, a list of lists where outer items run in sequence and inner items in parallel, and **dag**, where each task lists the tasks it depends on.

Let's see a DAG with parameters, artifacts, a loop, and a retry in practice.

```yaml
apiVersion: argoproj.io/v1alpha1
kind: Workflow
metadata:
  generateName: etl-
spec:
  entrypoint: main
  serviceAccountName: argo-workflow            # needs RBAC to report results
  arguments:
    parameters:
      - name: date
        value: "2026-12-30"
  onExit: notify                               # runs whatever the result
  templates:
    - name: main
      dag:
        tasks:
          - name: extract
            template: extract
          - name: transform
            depends: extract.Succeeded         # or dependencies: [extract]
            template: transform
            arguments:
              artifacts:
                - name: raw
                  from: "{{tasks.extract.outputs.artifacts.raw}}"
          - name: load
            depends: transform
            template: load
            withItems: [eu, us]                # one pod per item, in parallel
            arguments:
              parameters:
                - name: region
                  value: "{{item}}"
    - name: extract
      container:
        image: busybox
        command: [sh, -c, "echo data > /tmp/raw.txt"]
      outputs:
        artifacts:
          - name: raw
            path: /tmp/raw.txt                 # uploaded to the artifact repository
    - name: transform
      inputs:
        artifacts:
          - name: raw
            path: /tmp/raw.txt
      retryStrategy:
        limit: 3
        retryPolicy: OnFailure                 # the default
      script:
        image: python:3.13
        command: [python]
        source: print(open("/tmp/raw.txt").read().upper())
    - name: load
      inputs:
        parameters:
          - name: region
      container:
        image: busybox
        command: [echo, "{{inputs.parameters.region}}"]
    - name: notify
      container:
        image: busybox
        command: [echo, "{{workflow.status}}"]
```

**Parameters** are strings passed in `arguments` and read with `{{inputs.parameters.x}}`, and an output parameter can come from a file with `valueFrom.path`. **Artifacts** are files stored in an artifact repository, such as S3 or MinIO, configured in a ConfigMap. Loops use `withItems`, `withParam`, or `withSequence`, and `when` runs a step only if a condition holds.

A [WorkflowTemplate](https://argo-workflows.readthedocs.io/en/latest/workflow-templates/) stores reusable templates in a namespace, a ClusterWorkflowTemplate in the whole cluster, and both are called with `templateRef`. A [CronWorkflow](https://argo-workflows.readthedocs.io/en/latest/cron-workflows/) runs a Workflow on a schedule, with a `concurrencyPolicy`.

The **workflow controller** reconciles Workflows and creates the pods, the **Argo Server** serves the UI and API on port 2746, and an **executor** in each pod handles inputs, outputs, and artifacts. The Workflow's ServiceAccount needs permission to create `workflowtaskresults`, or steps can't report their outputs.

**Draw It For Me**

<TODO>

**Key Takeaways**

- Each step of a Workflow runs as a pod.
- Steps are sequential lists of parallel items, and a DAG orders tasks by dependencies.
- Parameters are strings, and artifacts are files in an artifact repository.
- WorkflowTemplates are reused with `templateRef`, and CronWorkflows schedule runs.
- `retryStrategy`, `when`, loops, and `onExit` control how steps run.

**Exam Cue**

| Exam cue | What to remember |
| --- | --- |
| Where each step runs | Its own pod |
| Template types | `container`, `script`, `resource`, `suspend`, `http`, `containerSet`, `steps`, `dag` |
| Steps ordering | Outer list sequential, inner list parallel |
| DAG ordering | `dependencies` or `depends`, with results such as `.Succeeded` |
| First template run | `entrypoint` |
| Small values between steps | Parameters |
| Files between steps | Artifacts, in S3, MinIO, GCS, and others |
| Output parameter from a file | `valueFrom.path` |
| Loops | `withItems`, `withParam`, `withSequence` |
| Conditional step | `when` |
| Retries | `retryStrategy`, `retryPolicy` `Always`, `OnFailure` (default), `OnError`, `OnTransientError` |
| Run at the end, always | `onExit` |
| Time limit | `activeDeadlineSeconds` or `timeout` |
| Wait for approval | `suspend` template, resumed with `argo resume` |
| Background service during steps | `daemon: true` |
| Reusable templates | WorkflowTemplate and ClusterWorkflowTemplate, via `templateRef` |
| Scheduled runs | CronWorkflow |
| Limit concurrent pods | `parallelism` |
| UI port | 2746 |

**My Doubts**

<TODO>

(capa-argo-events)=
## Argo Events (12%)

> *An EventSource Receives, the EventBus Carries, and a Sensor Triggers*

[Argo Events](https://argoproj.github.io/argo-events/) is an event-driven automation framework for Kubernetes. It receives events from outside, such as a webhook, a file landing in S3, or a Kafka message, and triggers actions in the cluster, such as an Argo Workflow, so pipelines start from events instead of a schedule.

An **EventSource** connects to an external system and turns what happens there into CloudEvents. The **EventBus**, NATS JetStream by default and also Kafka, carries the events, and a Sensor uses the EventBus named `default` unless told otherwise. A **Sensor** declares the events it depends on and the triggers to fire when they arrive.

```yaml
apiVersion: argoproj.io/v1alpha1
kind: Sensor
metadata:
  name: on-upload
spec:
  template:
    serviceAccountName: sensor-sa              # needs RBAC to create Workflows
  dependencies:
    - name: upload
      eventSourceName: minio                   # the EventSource
      eventName: bucket-events
      filters:
        data:
          - path: notification.0.s3.object.key
            type: string
            value: ["*.csv"]
  triggers:
    - template:
        name: run-etl
        argoWorkflow:
          operation: submit
          source:
            resource:
              apiVersion: argoproj.io/v1alpha1
              kind: Workflow
              metadata: {generateName: etl-}
              spec:
                workflowTemplateRef: {name: etl}
        parameters:
          - src:
              dependencyName: upload
              dataKey: notification.0.s3.object.key   # passes the file name in
            dest: spec.arguments.parameters.0.value
```

Triggers can create an Argo Workflow, any Kubernetes resource, an HTTP request, a Kafka message, or a Slack message. `conditions` combine dependencies with `&&` and `||`, filters check the event's data, context, or time, and `parameters` copy values from the event into the triggered resource.

**Draw It For Me**

<TODO>

**Key Takeaways**

- An EventSource receives external events, the EventBus carries them, and a Sensor triggers actions.
- The EventBus is NATS JetStream by default, and Sensors use the one named `default`.
- Filters decide which events count, and `conditions` combine dependencies.
- Trigger parameters copy event data into the triggered resource.
- The Sensor's ServiceAccount needs RBAC to create what it triggers.

**Exam Cue**

| Exam cue | What to remember |
| --- | --- |
| Receives external events | EventSource |
| Carries events | EventBus |
| Decides and acts | Sensor |
| EventBus implementations | NATS JetStream (default), Kafka |
| EventBus a Sensor uses | The one named `default`, unless `eventBusName` is set |
| Event format | CloudEvents |
| Event sources | Webhook, S3 and MinIO, Kafka, SNS, SQS, GitHub, calendar, and more |
| Trigger targets | Argo Workflow, Kubernetes resource, HTTP, Kafka, Slack, and more |
| Combine dependencies | `conditions` with `&&` and `\|\|` |
| Filter events | `filters` on `data`, `context`, `time`, or `exprs` |
| Pass event data to the Workflow | Trigger `parameters` with `src` and `dest` |
| Sensor can't create the Workflow | Missing RBAC on its ServiceAccount |

**My Doubts**

<TODO>

(capa-cli-cheatsheet)=
## Extra: Argo CLI Cheatsheet

The commands each project's CLI uses:

```bash
argocd login argocd.example.com                               # Argo CD session
argocd app create shop --repo <url> --path helm/shop --dest-server https://kubernetes.default.svc --dest-namespace shop
argocd app sync shop                                          # manual sync
argocd app get shop                                           # sync and health status
argocd app diff shop                                          # Git versus cluster
argocd app rollback shop <history-id>                         # previous sync
argocd cluster add prod-context                               # register a cluster
kubectl argo rollouts get rollout web --watch                 # rollout progress
kubectl argo rollouts promote web                             # next step or full promotion
kubectl argo rollouts abort web                               # back to stable
kubectl argo rollouts dashboard                               # local UI
argo submit etl.yaml --watch                                  # run a Workflow
argo submit --from workflowtemplate/etl -p date=2026-12-30    # from a template
argo list && argo get @latest && argo logs @latest            # inspect runs
argo resume <workflow>                                        # continue a suspend step
argo cron list                                                # CronWorkflows
```

## References

- [Certified Argo Project Associate (CAPA) (Linux Foundation)](https://training.linuxfoundation.org/certification/certified-argo-project-associate-capa/)
- [Prep Course Certified Argo Project Associate (CAPA) (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Certified-Argo-Project-Associate-CAPA/index)
- [KodeKloud Notes MCP Server (KodeKloud)](https://notes.kodekloud.com/mcp)
- [ArgoCD Architecture Core Components (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Certified-Argo-Project-Associate-CAPA/ArgoCD/ArgoCD-Architecture-Core-Components/page)
- [SyncWaves (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Certified-Argo-Project-Associate-CAPA/ArgoCD/SyncWaves/page)
- [ApplicationSet (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Certified-Argo-Project-Associate-CAPA/ArgoCD/ApplicationSet/page)
- [Canary Deployment (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Certified-Argo-Project-Associate-CAPA/Argo-Rollouts/Canary-Deployment/page)
- [Analysis Template and AnalysisRun (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Certified-Argo-Project-Associate-CAPA/Argo-Rollouts/Analysis-Template-and-AnalysisRun/page)
- [Argo Workflow DAG (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Certified-Argo-Project-Associate-CAPA/Argo-Workflow/Argo-Workflow-DAG/page)
- [Argo Workflow Artifacts (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Certified-Argo-Project-Associate-CAPA/Argo-Workflow/Argo-Workflow-Artifacts/page)
- [WorkflowTemplates (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Certified-Argo-Project-Associate-CAPA/Argo-Workflow/WorkflowTemplates/page)
- [Argo Events Architecture (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Certified-Argo-Project-Associate-CAPA/Argo-Events/Argo-Events-Architecture/page)
- [Sensor (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Certified-Argo-Project-Associate-CAPA/Argo-Events/Sensor/page)
- [Argo CD Documentation (Argo CD)](https://argo-cd.readthedocs.io/)
- [Sync Waves and Phases (Argo CD)](https://argo-cd.readthedocs.io/en/stable/user-guide/sync-waves/)
- [Argo Rollouts (Argo)](https://argoproj.github.io/argo-rollouts/)
- [Analysis and Progressive Delivery (Argo Rollouts)](https://argoproj.github.io/argo-rollouts/features/analysis/)
- [Argo Workflows (Argo)](https://argo-workflows.readthedocs.io/)
- [Argo Events (Argo)](https://argoproj.github.io/argo-events/)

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
      "headline": "CAPA Revision: The Certified Argo Project Associate Exam, Domain by Domain",
      "description": "My revision notes for the Certified Argo Project Associate (CAPA) exam, one section per Argo project, from Argo CD sync waves and Rollouts canaries to Workflows DAGs and Events sensors, with exam cues for each domain.",
      "datePublished": "2026-12-29",
      "inLanguage": "en",
      "url": "https://carlosneto.dev/blog/2026/2026-12-29-capa-revision/",
      "mainEntityOfPage": "https://carlosneto.dev/blog/2026/2026-12-29-capa-revision/",
      "keywords": ["Argo", "CAPA", "Certified Argo Project Associate", "GitOps", "Certification"],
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
        {"@type": "ListItem", "position": 3, "name": "CAPA Revision: The Certified Argo Project Associate Exam, Domain by Domain"}
      ]
    }
  ]
}
</script>
```
