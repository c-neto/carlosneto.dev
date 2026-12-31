---
tags: kubernetes, revision
date: "2026-12-29"
author: Carlos Neto
title: "CAPA Revision: Certified Argo Project Associate"
card: "Knowing Argo CD is not knowing Argo. All four projects are on the CAPA."
description: "My revision notes for the Certified Argo Project Associate (CAPA) exam, one section per Argo project, from Argo CD sync waves and Rollouts canaries to Workflows DAGs and Events sensors, with exam cues for each domain."
myst:
  html_meta:
    description: "My revision notes for the Certified Argo Project Associate (CAPA) exam, one section per Argo project, from Argo CD sync waves and Rollouts canaries to Workflows DAGs and Events sensors, with exam cues for each domain."
og:title: "CAPA Revision: Certified Argo Project Associate"
og:description: "My revision notes for the Certified Argo Project Associate (CAPA) exam, one section per Argo project, from Argo CD sync waves and Rollouts canaries to Workflows DAGs and Events sensors, with exam cues for each domain."
---

*__Publication Date:__ 2026/12/29*

---

# CAPA Revision: Certified Argo Project Associate

Revision for the Certified Argo Project Associate (CAPA) exam, with domain summaries, animations, exam cues, and study Q&A.

(capa-argo-cd)=
## Argo CD (34%)

> *The Cluster Pulls Its State from Git and Reverts Anything Else*

[Argo CD](https://argo-cd.readthedocs.io/en/stable/) is a GitOps continuous delivery tool for Kubernetes. It keeps the cluster in the state that a Git repository declares, so a deployment is a commit, cluster credentials stay out of the CI system, and manual changes are detected. The four GitOps principles are in my [KCNA revision](/blog/2026/2026-12-20-kcna-revision.md).

Argo CD runs as a few [components](https://argo-cd.readthedocs.io/en/stable/operator-manual/architecture/), usually in the `argocd` namespace.

| Component | What it does |
| --- | --- |
| API server | Serves the UI, the CLI, and the API, and enforces RBAC |
| Repo server | Clones repositories and renders the manifests |
| Application controller | Compares the rendered manifests with the cluster and syncs |
| ApplicationSet controller | Generates Applications from templates |
| [Redis](https://redis.io/)<br>[Dex](https://dexidp.io/) | Cache<br>Single sign-on with external identity providers |

An **[Application](https://argo-cd.readthedocs.io/en/stable/user-guide/application-specification/)** links a source in Git, a Helm repository, or an OCI registry to a destination cluster and namespace. Its [sync status](https://argo-cd.readthedocs.io/en/stable/core_concepts/) says whether the cluster matches the source, `Synced` or `OutOfSync`. Its [health status](https://argo-cd.readthedocs.io/en/stable/operator-manual/health/) says whether the resources work.

Health is `Healthy`, `Progressing`, `Degraded`, `Suspended`, `Missing`, or `Unknown`. Custom resources can get their own check, written in [Lua](https://www.lua.org/) in the `argocd-cm` ConfigMap.

Let's see an Application with a Helm source in practice.

```yaml
apiVersion: argoproj.io/v1alpha1
kind: Application
metadata:
  name: shop
  namespace: argocd
  finalizers:
    - resources-finalizer.argocd.argoproj.io    # deleting the app also deletes its resources
spec:
  project: default                              # the AppProject that limits it
  source:
    repoURL: https://github.com/example/shop-config
    path: helm/shop
    targetRevision: main                        # branch, tag, or commit
    helm:
      valueFiles: [values-prod.yaml]
    # kustomize:                                # options for a Kustomize source
    #   images: [example/web:2.0]
  destination:
    server: https://kubernetes.default.svc      # the cluster Argo CD runs in
    namespace: shop
  syncPolicy:
    automated:                                  # manual sync without this block
      prune: true                               # delete what was removed from Git
      selfHeal: true                            # revert manual changes in the cluster
    syncOptions:
      - CreateNamespace=true
      - RespectIgnoreDifferences=true           # also leave ignored fields alone on sync
  ignoreDifferences:
    - group: apps
      kind: Deployment
      jsonPointers: ["/spec/replicas"]          # the HPA owns replicas
```

The repo server picks the tool from the source. A `Chart.yaml` means [Helm](https://argo-cd.readthedocs.io/en/stable/user-guide/helm/), a `kustomization.yaml` means [Kustomize](https://argo-cd.readthedocs.io/en/stable/user-guide/kustomize/), and anything else is read as plain YAML or [Jsonnet](https://argo-cd.readthedocs.io/en/stable/user-guide/jsonnet/). Argo CD only runs `helm template` and then manages the resources itself, so `helm ls` doesn't list the release.

Helm values can come from several places. From the strongest to the weakest, they are `parameters`, `valuesObject`, `values`, `valueFiles`, and the chart's own `values.yaml`.

**Reconciliation** is the loop that compares Git with the cluster. It runs about every three minutes, 120 seconds plus up to 60 of jitter (`timeout.reconciliation` in `argocd-cm`), and a [Git webhook](https://argo-cd.readthedocs.io/en/stable/operator-manual/webhook/) triggers it on each push. What happens next depends on the [sync policy](https://argo-cd.readthedocs.io/en/stable/user-guide/auto_sync/).

| Sync policy | What Argo CD does |
| --- | --- |
| No `automated` | Reports `OutOfSync` and waits for a manual sync |
| `automated: {}` | Syncs new commits, keeps removed resources and manual changes |
| `prune: true` | Also deletes resources removed from Git |
| `selfHeal: true` | Also reverts manual changes in the cluster |

A rollback is rejected while automated sync is on, because the next sync would undo it. In GitOps the usual way back is a `git revert`.

[Sync options](https://argo-cd.readthedocs.io/en/stable/user-guide/sync-options/) change how resources are applied, for the whole Application or for one resource through an annotation.

| Sync option | What it does |
| --- | --- |
| `CreateNamespace=true` | Creates the destination namespace |
| `ServerSideApply=true` | Uses [server-side apply](https://kubernetes.io/docs/reference/using-api/server-side-apply/), needed for very large objects |
| `ApplyOutOfSyncOnly=true` | Applies only what changed |
| `Prune=false` | Keeps a resource even when it leaves Git |
| `PruneLast=true` | Prunes after everything else is healthy |

A sync runs in the phases `PreSync`, `Sync`, and `PostSync`, and [sync waves](https://argo-cd.readthedocs.io/en/stable/user-guide/sync-waves/) order the resources inside each phase. The `argocd.argoproj.io/sync-wave` annotation takes a number, 0 by default, and lower waves go first and have to be healthy before the next one starts.

A [resource hook](https://argo-cd.readthedocs.io/en/stable/user-guide/resource_hooks/) is usually a Job that runs in one phase, such as a database migration before the new pods. Let's see one.

```yaml
apiVersion: batch/v1
kind: Job
metadata:
  name: db-migrate
  annotations:
    argocd.argoproj.io/hook: PreSync                         # or Sync, PostSync, SyncFail
    argocd.argoproj.io/hook-delete-policy: HookSucceeded     # default is BeforeHookCreation
    argocd.argoproj.io/sync-wave: "-1"                       # first inside the phase
spec:
  template:
    spec:
      restartPolicy: Never
      containers:
        - name: migrate
          image: example/shop-migrate:2.0
```

An **[AppProject](https://argo-cd.readthedocs.io/en/stable/user-guide/projects/)** limits which repositories, clusters, namespaces, and kinds its Applications can use. The `default` project exists out of the box and allows everything.

An **[ApplicationSet](https://argo-cd.readthedocs.io/en/stable/operator-manual/applicationset/)** creates many Applications from one template and a [generator](https://argo-cd.readthedocs.io/en/stable/operator-manual/applicationset/Generators/), such as `list`, `cluster`, `git`, `matrix`, `merge`, or `pullRequest`. The [app of apps](https://argo-cd.readthedocs.io/en/stable/operator-manual/cluster-bootstrapping/) pattern is an Application whose source holds other Applications, used to bootstrap a cluster.

[`argocd cluster add`](https://argo-cd.readthedocs.io/en/stable/getting_started/) registers another cluster by creating an `argocd-manager` ServiceAccount in it. Clusters and [repositories](https://argo-cd.readthedocs.io/en/stable/operator-manual/declarative-setup/) can also be declared as Secrets with the `argocd.argoproj.io/secret-type` label. Permissions for users are set in [`argocd-rbac-cm`](https://argo-cd.readthedocs.io/en/stable/operator-manual/rbac/).

**Draw It For Me**

<TODO>

**Key Takeaways**

- The repo server renders manifests, and the application controller compares and syncs them.
- Sync status compares with Git, and health status checks whether resources work.
- `prune` deletes what left Git, and `selfHeal` reverts manual changes.
- Helm charts are rendered with `helm template`, so Argo CD owns the lifecycle.
- Phases run in order, and sync waves order resources inside a phase.
- AppProjects restrict Applications, and ApplicationSets generate them.

:::{dropdown} Exam Cue
| Exam cue | What to remember |
| --- | --- |
| Renders Helm and Kustomize | Repo server |
| Compares and syncs | Application controller |
| Serves UI, CLI, and API | API server |
| Sync status | `Synced`, `OutOfSync` |
| Health status | `Healthy`, `Progressing`, `Degraded`, `Suspended`, `Missing`, `Unknown` |
| "Argo CD syncs automatically by default" | False. Sync is manual until `automated` is set |
| Delete resources removed from Git | `prune: true` |
| "Prune is on when sync is automated" | False. `prune` is off by default |
| Revert manual changes | `selfHeal: true` |
| Default reconciliation | About every 3 minutes, `timeout.reconciliation` in `argocd-cm` |
| Sync immediately on push | Git webhook |
| "`helm ls` shows apps deployed by Argo CD" | False. Argo CD only uses `helm template` |
| Strongest Helm value | `parameters` |
| Roll back with auto-sync on | Rejected. Revert in Git or disable auto-sync |
| Ordering | `argocd.argoproj.io/sync-wave`, lower first, 0 by default |
| Hook phases | `PreSync`, `Sync`, `PostSync`, `SyncFail`, `PreDelete`, `PostDelete` |
| Default hook delete policy | `BeforeHookCreation` |
| Ignore a field managed elsewhere | `ignoreDifferences` |
| Custom health check | Lua script in `argocd-cm` |
| Delete an Application and its resources | `resources-finalizer.argocd.argoproj.io` or `argocd app delete` |
| Restrict repos and destinations | AppProject |
| "The `default` project is locked down" | False. It allows any repo, cluster, and kind |
| Generate Applications | ApplicationSet with generators |
| Add a cluster | `argocd cluster add <context>` |
| Initial admin password | Secret `argocd-initial-admin-secret` |
| User permissions | `argocd-rbac-cm` |
:::

**My Doubts**

<TODO>

(capa-argo-rollouts)=
## Argo Rollouts (18%)

> *A Rollout Replaces the Deployment and Can Promote or Abort Based on Metrics*

[Argo Rollouts](https://argo-rollouts.readthedocs.io/en/stable/) is a controller that adds blue/green and canary releases to Kubernetes. A **[Rollout](https://argo-rollouts.readthedocs.io/en/stable/features/specification/)** replaces a Deployment, with the same pod template plus a strategy, so a new version receives traffic gradually and is promoted or aborted based on metrics, which a [Deployment](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/) can't do.

An existing Deployment doesn't have to be rewritten, because [`workloadRef`](https://argo-rollouts.readthedocs.io/en/stable/migrating/) points the Rollout at its pod template.

The **[blue/green](https://argo-rollouts.readthedocs.io/en/stable/features/bluegreen/)** strategy runs the new version next to the old one, behind a `previewService`. Promotion moves the `activeService` to it at once, and the old ReplicaSet is scaled down after `scaleDownDelaySeconds`, 30 by default.

The **[canary](https://argo-rollouts.readthedocs.io/en/stable/features/canary/)** strategy moves traffic in steps. Without a traffic router, the weight is approximated by the number of pods of each version, so 20% of five replicas is one canary pod. With a [traffic router](https://argo-rollouts.readthedocs.io/en/stable/features/traffic-management/), such as Istio, NGINX, the AWS ALB, or the Gateway API through a plugin, the split is exact.

| Canary step | What it does |
| --- | --- |
| `setWeight` | Sends that share of traffic to the new version |
| `pause` | Waits for a `duration`, or for a manual promote when empty |
| `analysis` | Runs an analysis and waits for its result |
| `setCanaryScale` | Sizes the canary apart from the weight, needs a traffic router |
| [`experiment`](https://argo-rollouts.readthedocs.io/en/stable/features/experiment/) | Runs temporary ReplicaSets to compare versions |

Let's see a canary with a traffic router and an analysis step.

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
          image: example/web:2.0
  strategy:
    canary:
      canaryService: web-canary               # pods of the new version
      stableService: web-stable               # pods of the current version
      trafficRouting:
        istio:
          virtualService: {name: web}         # exact weights instead of replica counts
      steps:
        - setWeight: 20
        - pause: {duration: 5m}
        - analysis:
            templates:
              - templateName: success-rate    # a failure aborts back to stable
            args:
              - name: service
                value: web-canary
        - setWeight: 50
        - pause: {}                           # waits for a manual promote
    # blueGreen:
    #   activeService: web-active             # receives production traffic
    #   previewService: web-preview           # reaches the new version for tests
    #   autoPromotionEnabled: false           # waits for a manual promote
```

An **[AnalysisTemplate](https://argo-rollouts.readthedocs.io/en/stable/features/analysis/)** defines the metrics that judge a release, each with a provider such as Prometheus, Datadog, a web call, or a Job. A ClusterAnalysisTemplate does the same for the whole cluster. Each execution creates an **AnalysisRun**, which ends as `Successful`, `Failed`, or `Inconclusive`.

Let's see the template used above.

```yaml
apiVersion: argoproj.io/v1alpha1
kind: AnalysisTemplate
metadata:
  name: success-rate
spec:
  args:
    - name: service
  metrics:
    - name: success-rate
      interval: 1m
      count: 5                                  # five measurements
      successCondition: result[0] >= 0.95
      failureLimit: 2                           # the third failure fails the run, default 0
      provider:
        prometheus:
          address: http://prometheus.monitoring:9090
          query: |
            sum(rate(http_requests_total{service="{{args.service}}",code!~"5.."}[2m])) /
            sum(rate(http_requests_total{service="{{args.service}}"}[2m]))
```

An analysis can run in the background while the steps advance, as one of the steps, or around a blue/green promotion with `prePromotionAnalysis` and `postPromotionAnalysis`. A `Failed` run aborts the rollout and sends traffic back to the stable version. An `Inconclusive` one pauses it for someone to decide.

An aborted Rollout shows as `Degraded` until it is retried, or until its spec goes back to the stable version.

**Draw It For Me**

<TODO>

**Key Takeaways**

- A Rollout is a Deployment with a blue/green or canary strategy.
- Blue/green switches the active Service at once, and canary shifts traffic in steps.
- Without a traffic router, canary weights come from replica counts.
- AnalysisTemplates define the metrics, and AnalysisRuns execute them.
- A failed analysis aborts to the stable version, and an inconclusive one pauses.
- `pause: {}` waits for a manual promote.

:::{dropdown} Exam Cue
| Exam cue | What to remember |
| --- | --- |
| Rollout versus Deployment | Same pod template, plus blue/green or canary strategies |
| "A Deployment supports canary with metrics" | False. It only does rolling updates and recreate |
| Reuse an existing Deployment | `workloadRef` |
| Blue/green Services | `activeService` and `previewService` |
| Manual blue/green promotion | `autoPromotionEnabled: false` |
| Old ReplicaSet after promotion | Scaled down after `scaleDownDelaySeconds`, 30s by default |
| Canary steps | `setWeight`, `pause`, `analysis`, `setCanaryScale`, `experiment` |
| Pause until promoted | `pause: {}` |
| Exact traffic split | `trafficRouting` |
| "Canary requires a service mesh" | False. Without one, replica counts approximate the weight |
| Metrics definition | AnalysisTemplate or ClusterAnalysisTemplate |
| One execution of the analysis | AnalysisRun |
| Failed measurements tolerated by default | 0, set by `failureLimit` |
| Analysis fails | Rollout aborts, traffic goes back to stable |
| Analysis inconclusive | Rollout pauses |
| Promote one step or all | `kubectl argo rollouts promote`, `--full` skips steps and analysis |
| Stop a bad release | `kubectl argo rollouts abort` |
| Watch a rollout | `kubectl argo rollouts get rollout web --watch` |
| Local dashboard | `kubectl argo rollouts dashboard`, port 3100 |
:::

**My Doubts**

<TODO>

(capa-argo-workflows)=
## Argo Workflows (36%)

> *Every Step Is a Pod, Ordered by Steps or a DAG*

[Argo Workflows](https://argo-workflows.readthedocs.io/en/latest/) is a workflow engine for Kubernetes. It runs multi-step jobs, such as CI pipelines, data processing, and machine learning training, where each step is a container in its own pod. Steps scale, retry, and pass data using Kubernetes itself, with no separate job server.

A **[Workflow](https://argo-workflows.readthedocs.io/en/latest/workflow-concepts/)** is a custom resource with an `entrypoint`, `arguments`, and a list of **templates**. A template either does work or orders other templates.

| Template type | What it does |
| --- | --- |
| `container`<br>`script` | Runs a container<br>Runs an inline script in a container |
| `resource` | Creates, applies, patches, or deletes a Kubernetes object |
| `suspend` | Waits for a time or for a manual resume |
| `http`<br>`containerSet`<br>`plugin` | Calls a URL<br>Runs several containers in one pod<br>Runs an executor plugin |
| [`steps`](https://argo-workflows.readthedocs.io/en/latest/walk-through/steps/)<br>[`dag`](https://argo-workflows.readthedocs.io/en/latest/walk-through/dag/) | Ordered lists<br>Tasks with dependencies |

`steps` is a list of lists, where the outer items run in sequence and the inner ones in parallel. In a `dag`, each task names the tasks it depends on, and everything that is ready runs at once.

Let's see a DAG with parameters, artifacts, a loop, and a retry in practice.

```yaml
apiVersion: argoproj.io/v1alpha1
kind: Workflow
metadata:
  generateName: etl-                           # each submit gets a new name
spec:
  entrypoint: main                             # first template to run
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
        command: [sh, -c, "echo {{workflow.parameters.date}} > /tmp/raw.txt"]
      outputs:
        artifacts:
          - name: raw
            path: /tmp/raw.txt                 # uploaded to the artifact repository
    - name: transform
      inputs:
        artifacts:
          - name: raw
            path: /tmp/raw.txt                 # downloaded before the script starts
      retryStrategy:
        limit: 3
        retryPolicy: OnFailure                 # the default
      script:
        image: python:3.13
        command: [python]
        source: print(open("/tmp/raw.txt").read().upper())    # stdout is outputs.result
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

**[Parameters](https://argo-workflows.readthedocs.io/en/latest/walk-through/parameters/)** are strings passed in `arguments` and read with `{{inputs.parameters.x}}`. An [output parameter](https://argo-workflows.readthedocs.io/en/latest/walk-through/output-parameters/) takes its value from a file with `valueFrom.path`, and the standard output of a `script` or `container` is available as `outputs.result`.

**[Artifacts](https://argo-workflows.readthedocs.io/en/latest/walk-through/artifacts/)** are files passed between steps through an [artifact repository](https://argo-workflows.readthedocs.io/en/latest/configure-artifact-repository/), such as S3, MinIO, GCS, or Azure Blob Storage. It is set in the `workflow-controller-configmap` for the cluster, or in an `artifact-repositories` ConfigMap per namespace.

Data processing jobs are mostly fan-out and fan-in. [Loops](https://argo-workflows.readthedocs.io/en/latest/walk-through/loops/) create one pod per item with `withItems` for a fixed list, `withParam` for a JSON list produced by an earlier step, or `withSequence` for a range. A later task collects the outputs, and `parallelism` limits how many pods run at once.

For steps that only list and filter files, a [`data` template](https://argo-workflows.readthedocs.io/en/latest/data-sourcing-and-transformation/) does it without a custom script. [`when`](https://argo-workflows.readthedocs.io/en/latest/walk-through/conditionals/) runs a step only if a condition holds, and [`memoize`](https://argo-workflows.readthedocs.io/en/latest/memoization/) reuses the outputs of a step that already ran with the same key.

A **[WorkflowTemplate](https://argo-workflows.readthedocs.io/en/latest/workflow-templates/)** stores templates in a namespace to be reused, and a [ClusterWorkflowTemplate](https://argo-workflows.readthedocs.io/en/latest/cluster-workflow-templates/) does it for the cluster. A Workflow calls one template with `templateRef`, or runs a whole one with `workflowTemplateRef`.

A **[CronWorkflow](https://argo-workflows.readthedocs.io/en/latest/cron-workflows/)** creates Workflows on a schedule. Its `concurrencyPolicy` is `Allow` by default, `Forbid` skips a run while one is active, and `Replace` stops the old one.

**workflow-controller** reconciles Workflows and creates their pods, and the [Argo Server](https://argo-workflows.readthedocs.io/en/latest/argo-server/) serves the UI and API on port 2746. An [executor](https://argo-workflows.readthedocs.io/en/latest/workflow-executors/) in each pod handles inputs, outputs, and artifacts. The Workflow's ServiceAccount needs to create and patch [`workflowtaskresults`](https://argo-workflows.readthedocs.io/en/latest/workflow-rbac/), or steps can't report their outputs.

**Draw It For Me**

<TODO>

**Key Takeaways**

- Each step of a Workflow runs as a pod.
- Steps are sequential lists of parallel items, and a DAG orders tasks by dependencies.
- Parameters are strings, and artifacts are files in an artifact repository.
- Loops and `parallelism` cover fan-out data processing.
- WorkflowTemplates are reused by reference, and CronWorkflows schedule runs.
- `retryStrategy`, `when`, and `onExit` control how steps run.

:::{dropdown} Exam Cue
| Exam cue | What to remember |
| --- | --- |
| Where each step runs | Its own pod |
| Template types | `container`, `script`, `resource`, `suspend`, `http`, `containerSet`, `plugin`, `steps`, `dag` |
| Steps ordering | Outer list sequential, inner list parallel |
| DAG ordering | `dependencies` or `depends`, with results such as `.Succeeded` |
| First template run | `entrypoint` |
| Small values between steps | Parameters |
| Files between steps | Artifacts, in S3, MinIO, GCS, and others |
| "Artifacts work with no configuration" | False. They need an artifact repository |
| Output of a `script` | `outputs.result`, taken from stdout |
| Output parameter from a file | `valueFrom.path` |
| Loop over a list made by a previous step | `withParam` |
| Other loops | `withItems`, `withSequence` |
| Conditional step | `when` |
| Retries | `retryStrategy`, `retryPolicy` `OnFailure` by default |
| Run at the end, even on failure | `onExit` |
| Time limit | `activeDeadlineSeconds` |
| Wait for approval | `suspend` template, resumed with `argo resume` |
| Background service during steps | `daemon: true` |
| Create a Kubernetes object from a step | `resource` template |
| Reusable templates | WorkflowTemplate and ClusterWorkflowTemplate |
| Scheduled runs | CronWorkflow, `concurrencyPolicy: Allow` by default |
| Limit concurrent pods | `parallelism` |
| Clean up finished runs and pods | `ttlStrategy` and `podGC` |
| "Steps report outputs without RBAC" | False. They need `workflowtaskresults` |
| UI port | 2746 |
:::

**My Doubts**

<TODO>

(capa-argo-events)=
## Argo Events (12%)

> *An EventSource Receives, the EventBus Carries, and a Sensor Triggers*

[Argo Events](https://argoproj.github.io/argo-events/) is an event-driven automation framework for Kubernetes. It receives events from outside, such as a webhook, a file landing in a bucket, or a Kafka message, and triggers actions such as an Argo Workflow, so pipelines start when something happens instead of on a schedule.

It has three custom resources and a controller that turns them into pods.

| Resource | What it does |
| --- | --- |
| [EventSource](https://argoproj.github.io/argo-events/concepts/event_source/) | Connects to external systems and turns what happens into [CloudEvents](https://cloudevents.io/) |
| [EventBus](https://argoproj.github.io/argo-events/concepts/eventbus/) | Carries events from EventSources to Sensors |
| [Sensor](https://argoproj.github.io/argo-events/concepts/sensor/) | Declares the events it depends on and the triggers to fire |

The **EventBus** runs on [JetStream](https://argoproj.github.io/argo-events/eventbus/jetstream/), [Kafka](https://argoproj.github.io/argo-events/eventbus/kafka/), or the deprecated NATS Streaming. It is a namespaced object that somebody has to create, and EventSources and Sensors use the one named `default` unless `eventBusName` says otherwise.

Let's see a Sensor that runs a Workflow when a CSV file is uploaded.

```yaml
apiVersion: argoproj.io/v1alpha1
kind: Sensor
metadata:
  name: on-upload
spec:
  template:
    serviceAccountName: sensor-sa                  # needs RBAC to create Workflows
  dependencies:
    - name: upload
      eventSourceName: minio                       # the EventSource
      eventName: bucket-events                     # one event inside it
      filters:
        data:
          - path: notification.0.s3.object.key
            type: string
            value: ['.*\.csv$']                    # evaluated as a regular expression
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
                arguments:
                  parameters:
                    - name: file
          parameters:
            - src:
                dependencyName: upload
                dataKey: notification.0.s3.object.key      # value from the event
              dest: spec.arguments.parameters.0.value      # field of the Workflow
```

A [trigger](https://argoproj.github.io/argo-events/concepts/trigger/) can submit an Argo Workflow, create or patch a Kubernetes object, call an HTTP endpoint, publish to Kafka or NATS, invoke an AWS Lambda function, or send a Slack message.

[Filters](https://argoproj.github.io/argo-events/sensors/filters/intro/) decide which events count, by their `data`, `context`, `time`, an expression, or a Lua script. When a Sensor has more than one dependency, all of them must arrive, unless a trigger sets [`conditions`](https://argoproj.github.io/argo-events/sensors/trigger-conditions/) with `&&` and `||`.

**Draw It For Me**

<TODO>

**Key Takeaways**

- An EventSource receives external events, the EventBus carries them, and a Sensor triggers actions.
- The EventBus has to exist in the namespace, and `default` is the name looked up.
- Filters decide which events count, and `conditions` combine dependencies.
- Trigger parameters copy event data into the triggered resource.
- The Sensor's ServiceAccount needs RBAC to create what it triggers.

:::{dropdown} Exam Cue
| Exam cue | What to remember |
| --- | --- |
| Receives external events | EventSource |
| Carries events | EventBus |
| Decides and acts | Sensor |
| EventBus implementations | JetStream, Kafka, NATS Streaming (deprecated) |
| "The EventBus is created automatically" | False. It is a resource you create |
| EventBus used when none is named | The one named `default` |
| Event format | CloudEvents |
| Event sources | Webhook, MinIO, Kafka, SNS, SQS, GitHub, calendar, and more |
| Trigger targets | Argo Workflow, Kubernetes object, HTTP, Kafka, Slack, AWS Lambda, and more |
| Several dependencies with no `conditions` | All of them are required |
| Combine dependencies | `conditions` with `&&` and `\|\|` |
| Filter events | `data`, `context`, `time`, expression, and script filters |
| Pass event data to the Workflow | Trigger `parameters` with `src` and `dest` |
| Sensor can't create the Workflow | Missing RBAC on its ServiceAccount |
| "Argo Events runs the pipeline steps" | False. It triggers, and Argo Workflows runs them |
:::

**My Doubts**

<TODO>

(capa-cli-cheatsheet)=
## Extra: Argo CLI Cheatsheet

The commands of the Argo CD, Argo Rollouts, and Argo Workflows CLIs:

```bash
argocd login argocd.example.com                               # Argo CD session
argocd app create shop --repo <url> --path helm/shop --dest-server https://kubernetes.default.svc --dest-namespace shop
argocd app sync shop                                          # manual sync
argocd app get shop --refresh                                 # status after reading Git again
argocd app diff shop                                          # Git versus cluster
argocd app history shop                                       # previous syncs
argocd app rollback shop <history-id>                         # go back to one
argocd app delete shop                                        # cascade delete by default
argocd cluster add prod-context                               # register a cluster
kubectl argo rollouts get rollout web --watch                 # rollout progress
kubectl argo rollouts set image web web=example/web:2.1       # start a release
kubectl argo rollouts promote web                             # next step
kubectl argo rollouts abort web                               # back to stable
kubectl argo rollouts retry rollout web                       # try an aborted release again
kubectl argo rollouts undo web                                # previous revision
argo lint etl.yaml                                            # validate a manifest
argo submit etl.yaml --watch                                  # run a Workflow
argo submit --from workflowtemplate/etl -p date=2026-12-30    # from a template
argo logs @latest                                             # logs of the last run
argo resume <workflow>                                        # continue a suspend step
argo retry <workflow>                                         # rerun the failed steps
argo stop <workflow>                                          # stop and run exit handlers
argo terminate <workflow>                                     # stop without exit handlers
argo cron list                                                # CronWorkflows
```

(capa-annotations)=
## Extra: Argo Annotations and Labels Cheatsheet

The metadata keys that change how Argo behaves:

| Key | What it does |
| --- | --- |
| `argocd.argoproj.io/sync-wave` | Orders resources inside a phase |
| `argocd.argoproj.io/hook` | Turns a resource into a sync hook |
| `argocd.argoproj.io/hook-delete-policy` | Says when the hook is deleted |
| `argocd.argoproj.io/sync-options` | Sync options for one resource, such as `Prune=false` |
| `argocd.argoproj.io/compare-options` | Changes the comparison, such as `IgnoreExtraneous` |
| `argocd.argoproj.io/refresh` | Asks for a `normal` or `hard` refresh of an Application |
| `argocd.argoproj.io/tracking-id` | Marks the resources an Application manages |
| `argocd.argoproj.io/secret-type` (label) | Declares a `cluster` or `repository` Secret |
| `resources-finalizer.argocd.argoproj.io` (finalizer) | Deletes resources with their Application |
| `workflows.argoproj.io/default-artifact-repository` | Default entry of the `artifact-repositories` ConfigMap |

(capa-defaults)=
## Extra: Argo Defaults and Ports Cheatsheet

The values the exam may ask about:

| Setting | Default |
| --- | --- |
| Argo CD reconciliation | 120s plus up to 60s of jitter |
| Sync wave | 0 |
| Hook delete policy | `BeforeHookCreation` |
| Sync, `prune`, `selfHeal` | Manual, off, off |
| Rollout `maxSurge` and `maxUnavailable` | 25% |
| Blue/green `scaleDownDelaySeconds` | 30s |
| Analysis `failureLimit` | 0 |
| Analysis `consecutiveErrorLimit` | 4 |
| Workflow `retryPolicy` | `OnFailure` |
| CronWorkflow `concurrencyPolicy` | `Allow` |
| EventBus name | `default` |
| Argo Server port | 2746 |
| Rollouts dashboard port | 3100 |

## References

- [Certified Argo Project Associate (CAPA) (Linux Foundation)](https://training.linuxfoundation.org/certification/certified-argo-project-associate-capa/)
- [CAPA Curriculum (CNCF)](https://github.com/cncf/curriculum/blob/main/CAPA_Curriculum.pdf)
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
- [Automated Sync Policy (Argo CD)](https://argo-cd.readthedocs.io/en/stable/user-guide/auto_sync/)
- [Sync Waves and Phases (Argo CD)](https://argo-cd.readthedocs.io/en/stable/user-guide/sync-waves/)
- [Helm (Argo CD)](https://argo-cd.readthedocs.io/en/stable/user-guide/helm/)
- [Analysis and Progressive Delivery (Argo Rollouts)](https://argo-rollouts.readthedocs.io/en/stable/features/analysis/)
- [Canary Deployment Strategy (Argo Rollouts)](https://argo-rollouts.readthedocs.io/en/stable/features/canary/)
- [Workflow Concepts (Argo Workflows)](https://argo-workflows.readthedocs.io/en/latest/workflow-concepts/)
- [Workflow RBAC (Argo Workflows)](https://argo-workflows.readthedocs.io/en/latest/workflow-rbac/)
- [EventBus (Argo Events)](https://argoproj.github.io/argo-events/concepts/eventbus/)
- [Data Filters (Argo Events)](https://argoproj.github.io/argo-events/sensors/filters/data/)

```{raw} html
<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@graph": [
    {
      "@type": "BlogPosting",
      "headline": "CAPA Revision: Certified Argo Project Associate",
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
        {"@type": "ListItem", "position": 3, "name": "CAPA Revision: Certified Argo Project Associate"}
      ]
    }
  ]
}
</script>
```
