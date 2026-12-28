---
tags: kubernetes, cncf, certification, exam-revision
date: "2027-01-10"
author: Carlos Neto
title: "CNPE Exam Revision: Certified Cloud Native Platform Engineer"
card: "Fifteen tools, two hours. What the CNPE asks you to do with each one."
description: "My revision notes for the Certified Cloud Native Platform Engineer (CNPE) exam, with the theory behind each type of task and how to solve it, step by step, from the documentation examples."
myst:
  html_meta:
    description: "My revision notes for the Certified Cloud Native Platform Engineer (CNPE) exam, with the theory behind each type of task and how to solve it, step by step, from the documentation examples."
og:title: "CNPE Exam Revision: Certified Cloud Native Platform Engineer"
og:description: "My revision notes for the Certified Cloud Native Platform Engineer (CNPE) exam, with the theory behind each type of task and how to solve it, step by step, from the documentation examples."
---

*__Publication Date:__ 2027/01/10*

---

# CNPE Exam Revision: Certified Cloud Native Platform Engineer

This blog post covers my revision for the Certified Cloud Native Platform Engineer (CNPE) exam, organized by domain, with the theory that each task depends on, an animated diagram of it, the tasks the exam asks solved step by step from the documentation examples, and a cheat sheet of exam cues for each domain.

> _This post assumes the aliases and Vim techniques described in [Vim for Kubernetes Certification Exams (CKA, CKAD & CKS)](/blog/2026/2026-07-15-vim-kubernetes-exams.md) and [Workstation Setup for Kubernetes Exams (CKA, CKAD & CKS)](/blog/2026/2026-07-09-workstation-setup-kubernetes-exams.md)._

```{toc}
```

(cnpe-architecture)=
## Platform Architecture and Infrastructure (15%)

> *A LimitRange Bounds Each Container, a ResourceQuota Bounds the Namespace, and the StorageClass Decides What Happens to the Data*

A platform gives each team a [namespace](https://kubernetes.io/docs/concepts/overview/working-with-objects/namespaces/), and this domain is about what comes with it. The team needs limits on what it can use, storage that behaves the way the application expects, and someone looking at the cost.

**[LimitRange](https://kubernetes.io/docs/concepts/policy/limit-range/)**: it acts on each container. `defaultRequest` and `default` fill in the requests and the limits that a container leaves out, `min` and `max` set the accepted sizes, and `maxLimitRequestRatio` says how many times the limit can be larger than the request. It only acts when a pod is created, so the pods that already run keep what they have.

**[ResourceQuota](https://kubernetes.io/docs/concepts/policy/resource-quotas/)**: it acts on the sum of the namespace. It caps CPU, memory, and requested storage, and also the number of objects, such as pods, Deployments, and Services. When it caps CPU or memory, a pod that doesn't declare them is rejected, which is why a LimitRange with defaults usually comes along.

**[StorageClass](https://kubernetes.io/docs/concepts/storage/storage-classes/)**: it's a storage tier, with the provisioner that creates the volume and how it behaves. A PersistentVolumeClaim picks a tier with `storageClassName`, and gets the default class when it names none.

**[Reclaim policy](https://kubernetes.io/docs/concepts/storage/storage-classes/#reclaim-policy)**: it decides what happens to the volume when the claim is deleted. `Delete`, the default, removes the data too. `Retain` keeps the PersistentVolume, which goes to `Released`.

**[Volume binding mode](https://kubernetes.io/docs/concepts/storage/storage-classes/#volume-binding-mode)**: it decides when the volume is created. `Immediate`, the default, creates it with the claim. `WaitForFirstConsumer` waits for a pod that mounts the claim, so the claim stays `Pending` until then, and that isn't an error.

[OpenCost](https://opencost.io/docs/) turns the use of the cluster into money, by namespace, Deployment, or pod. The cost of a container comes from [what it requests or what it uses, whichever is greater](https://github.com/opencost/opencost/blob/develop/spec/opencost-specv01.md). An idle application with large requests is expensive, and it gets cheaper with fewer replicas or smaller requests.

**Draw It For Me**

<TODO>

**» Task: Give a namespace default resources, size limits, and a budget**

A LimitRange has no `kubectl create` command. Open [Configure Default CPU Requests and Limits for a Namespace](https://kubernetes.io/docs/tasks/administer-cluster/manage-resources/cpu-default-namespace/#create-a-limitrange-and-a-pod), copy the LimitRange into `limits.yaml`, and add the memory and the other fields to the same list item. Keep only the ones the question asks for.

The defaults must respect the other fields. A default limit of 300m over a default request of 100m passes a ratio of 4, and 500m doesn't. The quota doesn't need a file, since `kubectl create quota` takes everything in `--hard`.

```yaml
apiVersion: v1
kind: LimitRange
metadata:
  name: shop-limits
  namespace: shop
spec:
  limits:
    - type: Container
      defaultRequest:                  # request of a container without one
        cpu: 100m
        memory: 128Mi
      default:                         # limit of a container without one
        cpu: 300m
        memory: 256Mi
      min:                             # smaller than this is rejected
        cpu: 50m
        memory: 64Mi
      max:                             # larger than this is rejected
        cpu: "1"
        memory: 1Gi
      maxLimitRequestRatio:
        cpu: "4"                       # the limit is at most 4 times the request
```

```bash
# defaults and sizes for each container
k apply -f limits.yaml

# budget for the sum of the namespace
k create quota shop-quota -n shop --hard=pods=10,requests.cpu=2,requests.memory=2Gi,limits.cpu=4,limits.memory=4Gi

# number of objects and requested storage
k create quota shop-objects -n shop --hard=count/deployments.apps=5,services=3,persistentvolumeclaims=4,requests.storage=10Gi

# both together, with what is already used
k describe ns shop

# a pod without resources receives the defaults
k run test --image=nginx -n shop
k get pod test -n shop -o jsonpath='{.spec.containers[0].resources}'
```

**» Task: Put data on the right storage tier and mount it**

The question describes the tier, such as fast, archival, or data that outlives the claim, and you find the class. `kubectl get sc` shows the reclaim policy and the binding mode of each one. If the data must survive the claim, choose the class with `Retain`.

Copy the claim from [PersistentVolumeClaims](https://kubernetes.io/docs/concepts/storage/persistent-volumes/#persistentvolumeclaims), delete `volumeMode` and `selector`, and change the class, the size, and the access mode. Generate the Deployment with `kubectl create`, then add `volumes` and `volumeMounts` from [Claims As Volumes](https://kubernetes.io/docs/concepts/storage/persistent-volumes/#claims-as-volumes). For two tiers, repeat the claim, the volume, and the mount.

```yaml
apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: orders-data
  namespace: shop
spec:
  storageClassName: standard-retain    # from kubectl get sc
  accessModes:
    - ReadWriteOnce
  resources:
    requests:
      storage: 5Gi
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: orders
  namespace: shop
spec:
  replicas: 1
  selector:
    matchLabels:
      app: orders
  template:
    metadata:
      labels:
        app: orders
    spec:
      containers:
        - name: orders
          image: busybox:1.37
          command: ["sh", "-c", "sleep 1d"]
          volumeMounts:
            - name: data               # same name as the volume below
              mountPath: /var/lib/orders
      volumes:
        - name: data
          persistentVolumeClaim:
            claimName: orders-data
```

```bash
# RECLAIMPOLICY and VOLUMEBINDINGMODE of each class
k get sc

# base of the Deployment
k create deployment orders -n shop --image=busybox:1.37 --dry-run=client -o yaml -- sh -c 'sleep 1d' > orders.yaml

# create both, the claim goes to Bound when the pod mounts it
k apply -f orders.yaml
k get pvc,pod -n shop

# the policy that the volume received
k get pv
```

**» Task: Find the most and the least expensive workloads and act on them**

Ask the [OpenCost API](https://opencost.io/docs/integrations/api/) for `/allocation`, with the period in `window` and the grouping in `aggregate`. Use `namespace` to compare teams and `namespace,controller` to see which Deployment is behind the cost. The command below adds CPU and memory and sorts the result with `yq`, which is installed on every exam host. The OpenCost UI shows the same numbers.

Then do only what the question asks. Fewer replicas and smaller requests are different answers, and `kubectl set resources` with only `--requests` leaves the limits and the replicas alone.

```bash
# cost of each namespace today, CPU plus memory, highest first
curl -sG http://localhost:30904/allocation -d window=today -d aggregate=namespace > cost.json
yq -oy '.data[0] | to_entries | .[] | [.value.cpuCost + .value.ramCost, .key] | @tsv' cost.json | sort -gr

# the same by Deployment, with keys such as shop/deployment:web
curl -sG http://localhost:30904/allocation -d window=today -d aggregate=namespace,controller > cost.json
yq -oy '.data[0] | to_entries | .[] | [.value.cpuCost + .value.ramCost, .key] | @tsv' cost.json | sort -gr

# lower the cost with fewer replicas
k scale deployment web -n shop --replicas=1

# or with smaller requests
k set resources deployment web -n shop --requests=cpu=200m,memory=256Mi

# mark the cheapest namespace
k label ns tools tier=low-cost
k annotate ns tools cost-review=done
```

:::{dropdown} Exam Cue
| Exam cue | What to remember |
| --- | --- |
| Default requests and limits | LimitRange, `defaultRequest` and `default` |
| `default` in a LimitRange | It's the limit, not the request |
| Smallest and largest container | LimitRange, `min` and `max` |
| Limit at most N times the request | `maxLimitRequestRatio` |
| Total of the namespace | ResourceQuota, `requests.cpu`, `limits.cpu`, `requests.memory`, `limits.memory` |
| Number of pods or claims | `pods`, `persistentvolumeclaims`, `services` |
| Number of Deployments | `count/deployments.apps` |
| Total of requested storage | `requests.storage` |
| "must specify limits.memory" | The quota caps it and the pod doesn't declare it, add it or a LimitRange |
| Pod sets only a request above the default limit | Rejected, set the limit too |
| New LimitRange, pods already running | They don't change |
| Data survives the deleted claim | StorageClass with `reclaimPolicy: Retain` |
| Default reclaim policy of a StorageClass | `Delete` |
| Change the reclaim policy of a class | The field is immutable, create another class |
| Claim `Pending` with `WaitForFirstConsumer` | Create the pod that mounts it |
| Cost by namespace | `/allocation?window=today&aggregate=namespace` |
| Cost by Deployment | `aggregate=namespace,controller` |
| CPU plus memory | `cpuCost` + `ramCost`, `totalCost` has everything else too |
| Smaller requests, same limits | `kubectl set resources --requests=...` |
:::

(cnpe-gitops)=
## GitOps and Continuous Delivery (25%)

> *Pipelines Run the Steps, Argo CD Copies Git to the Cluster, and a Rollout Controls Who Gets the New Version*

In [GitOps](https://opengitops.dev/), a repository has the desired state, and a controller keeps the cluster equal to it. Before that, a pipeline builds and tests the application. After it, a progressive rollout decides how fast the users reach the new version.

**[Application](https://argo-cd.readthedocs.io/en/stable/operator-manual/declarative-setup/#applications)**: it tells [Argo CD](https://argo-cd.readthedocs.io/en/stable/) what to deploy and where. `source` is a folder of a Git repository or a chart of a Helm repository, and `destination` is the cluster and the namespace. The Application itself lives in the namespace of Argo CD, usually `argocd`.

**[Automated sync](https://argo-cd.readthedocs.io/en/stable/user-guide/auto_sync/)**: without it, Argo CD shows the difference and waits for someone to sync. With `automated`, a change in Git reaches the cluster by itself. Two options are off by default. `prune` deletes what was removed from Git, and `selfHeal` undoes what someone changed in the cluster.

**[Workflow](https://argo-workflows.readthedocs.io/en/latest/walk-through/steps/)**: it's a pipeline of [Argo Workflows](https://argo-workflows.readthedocs.io/en/latest/), where each step is a pod. `entrypoint` names the template that starts it, and a template with `steps` calls the others in order. An [exit handler](https://argo-workflows.readthedocs.io/en/latest/walk-through/exit-handlers/), in `onExit`, is a template that always runs at the end, even when a step fails.

**[Task and Pipeline](https://tekton.dev/docs/pipelines/pipelines/)**: they are the pieces of [Tekton](https://tekton.dev/docs/). A Task has steps that run in one pod, a Pipeline connects Tasks, and a [PipelineRun](https://tekton.dev/docs/pipelines/pipelineruns/) executes the Pipeline. The Tasks start together unless something orders them, such as `runAfter`.

Each Task is another pod, so it can't see the files of the previous one. A [workspace](https://tekton.dev/docs/pipelines/workspaces/) is the shared volume, declared in the Task and in the Pipeline and bound to a real PVC only in the PipelineRun. Small values go through [results](https://tekton.dev/docs/pipelines/tasks/#emitting-results), and [`when`](https://tekton.dev/docs/pipelines/pipelines/#guard-task-execution-using-when-expressions) skips a Task if a value isn't the expected one.

**[Rollout](https://argo-rollouts.readthedocs.io/en/stable/features/specification/)**: it's the [Argo Rollouts](https://argo-rollouts.readthedocs.io/en/stable/) resource that replaces the rolling update of a Deployment. With [`workloadRef`](https://argo-rollouts.readthedocs.io/en/stable/migrating/#reference-deployment-from-rollout), it reads the pod template from a Deployment and creates its own pods. You keep updating the Deployment, and the Rollout delivers the change.

**[Canary](https://argo-rollouts.readthedocs.io/en/stable/features/canary/)**: the new version gets a part of the traffic, which grows step by step. With [Istio](https://argo-rollouts.readthedocs.io/en/stable/features/traffic-management/istio/), the Rollout edits the weights of a VirtualService, so 10% means 10% of the requests. Without a traffic router, it only approximates the percentage with the number of pods.

**[Blue/green](https://argo-rollouts.readthedocs.io/en/stable/features/bluegreen/)**: all the pods of the new version run next to the old ones. The active Service stays on the old version and the preview Service goes to the new one, until a promotion moves the active Service.

**Draw It For Me**

<TODO>

**» Task: Deploy a Helm chart or a Git folder with an Argo CD Application**

For a chart, copy the first example of [Helm](https://argo-cd.readthedocs.io/en/stable/user-guide/helm/#declarative) into `app.yaml`, change the name, `repoURL`, `chart`, `targetRevision`, and the namespace, and replace `releaseName` with `valuesObject`. A value written as `service.type=NodePort` becomes one level for each dot. For Git, replace `chart` with `path`.

Paste `syncPolicy` from [Automated Sync Policy](https://argo-cd.readthedocs.io/en/stable/user-guide/auto_sync/), with `prune` and `selfHeal` inside `automated`, and enable only what the question asks. `CreateNamespace` goes in `syncOptions`, next to `automated`.

```yaml
apiVersion: argoproj.io/v1alpha1
kind: Application
metadata:
  name: podinfo
  namespace: argocd                    # the namespace of Argo CD
spec:
  project: default
  source:
    repoURL: https://stefanprodan.github.io/podinfo
    chart: podinfo                     # Helm only
    targetRevision: 7.1.0              # version of the chart
    helm:
      valuesObject:                    # same levels as values.yaml
        replicaCount: 2
        service:
          type: NodePort
          nodePort: 30080
    # repoURL: https://github.com/argoproj/argocd-example-apps.git
    # path: guestbook                  # Git only, the folder with the manifests
    # targetRevision: HEAD             # branch, tag, or commit
  destination:
    server: https://kubernetes.default.svc   # the cluster that runs Argo CD
    namespace: shop                    # the namespace of the application
  syncPolicy:
    automated:
      prune: true                      # delete what was removed from Git
      selfHeal: true                   # undo manual changes
    syncOptions:
      - CreateNamespace=true
```

```bash
# create it, then wait for Synced and Healthy
k apply -f app.yaml
k get applications -n argocd

# the reason of a sync that failed
k describe application podinfo -n argocd

# what the Application created
k get all -n shop
```

**» Task: Add a step and an exit handler to a Workflow**

When the question gives the file, add only what is missing. The pieces are in [Steps](https://argo-workflows.readthedocs.io/en/latest/walk-through/steps/) and [Exit handlers](https://argo-workflows.readthedocs.io/en/latest/walk-through/exit-handlers/). A new step takes two edits, the template with the container and the item under `steps` that calls it. An exit handler takes the template and `onExit`, at the same level as `entrypoint`.

The dashes decide the order. An item with `- -` waits for the group above it, and an item with a single `-` runs in parallel inside the same group.

```yaml
apiVersion: argoproj.io/v1alpha1
kind: Workflow
metadata:
  generateName: shop-ci-               # each submission gets a new name
  namespace: argo
spec:
  entrypoint: main
  onExit: report                       # runs at the end, on success or failure
  templates:
    - name: main
      steps:
        - - name: build
            template: build
        - - name: test                 # waits for build
            template: test
          # - name: lint               # one dash, in parallel with test
          #   template: lint
        - - name: announce             # the new step
            template: announce
    - name: build
      container:
        image: alpine:3.20
        command: [echo, "build"]
    - name: test
      container:
        image: alpine:3.20
        command: [echo, "test"]
    - name: announce                   # the template of the new step
      container:
        image: alpine:3.20
        command: [echo, "new version ready"]
    - name: report                     # the template of the exit handler
      container:
        image: alpine:3.20
        command: [echo, "finished with {{workflow.status}}"]
```

```bash
# check the file, then submit it and follow the steps
argo lint ci.yaml
argo submit ci.yaml -n argo --watch

# without the CLI, generateName needs create, apply fails
k create -f ci.yaml

# status of the last one, and the output of its steps
argo get @latest -n argo
argo logs @latest -n argo
```

**» Task: Add a deploy Task to a Tekton Pipeline**

Write the Task first. It declares `params` and `workspaces`, and reads them as `$(params.<name>)` and `$(workspaces.<name>.path)`. The base is the example in [Tasks](https://tekton.dev/docs/pipelines/tasks/#configuring-a-task).

Then open the Pipeline with `kubectl edit` and add the Task to `spec.tasks`. `workspace` is the name declared in the Pipeline, and `name` is the one the Task declared. Use `runAfter` with every Task it has to wait for. For a condition, add `when` with the result of the earlier Task. The syntax is in [Guard Task execution using when expressions](https://tekton.dev/docs/pipelines/pipelines/#guard-task-execution-using-when-expressions).

Last, create a PipelineRun, which binds the workspace to the PVC.

```yaml
apiVersion: tekton.dev/v1
kind: Task
metadata:
  name: release
  namespace: ci
spec:
  params:
    - name: target
      type: string
  workspaces:
    - name: files
  steps:
    - name: apply
      image: registry.k8s.io/kubectl:v1.37.0
      command: ["kubectl"]
      args: ["apply", "-f", "$(workspaces.files.path)/app.yaml", "-n", "$(params.target)"]
---
apiVersion: tekton.dev/v1
kind: Pipeline
metadata:
  name: shop
  namespace: ci
spec:
  workspaces:
    - name: shared
  tasks:
    - name: checkout                   # already there, writes the result "env"
      taskRef:
        name: checkout
      workspaces:
        - name: files
          workspace: shared
    - name: package                    # already there
      runAfter: [checkout]
      taskRef:
        name: package
      workspaces:
        - name: files
          workspace: shared
    - name: release                    # the new Task
      runAfter: [package]              # one or more Tasks to wait for
      when:                            # skipped if the value isn't in the list
        - input: "$(tasks.checkout.results.env)"
          operator: in
          values: ["staging"]
      taskRef:
        name: release
      params:
        - name: target
          value: "$(tasks.checkout.results.env)"   # or a fixed value, such as staging
      workspaces:
        - name: files                  # name in the Task
          workspace: shared            # name in the Pipeline
---
apiVersion: tekton.dev/v1
kind: PipelineRun
metadata:
  generateName: shop-
  namespace: ci
spec:
  pipelineRef:
    name: shop
  workspaces:
    - name: shared                     # name in the Pipeline
      persistentVolumeClaim:
        claimName: shop-files          # the PVC that already exists
```

```bash
# the names that the Pipeline already uses
k get pipeline shop -n ci -o yaml

# the new Task, the edit in the Pipeline, and the run
k apply -f task.yaml
k edit pipeline shop -n ci
k create -f run.yaml

# state of the run and of each Task
k get pipelinerun,taskrun -n ci

# a Task skipped by when shows up in Skipped Tasks
k describe pipelinerun -n ci

# output of a Task
k logs -n ci -l tekton.dev/task=release --all-containers
```

**» Task: Release a Deployment as a canary with Istio weights**

Copy the example from [Reference Deployment From Rollout](https://argo-rollouts.readthedocs.io/en/stable/migrating/#reference-deployment-from-rollout) into `rollout.yaml` and change the Deployment. Then copy `strategy` from [Host-level Traffic Splitting](https://argo-rollouts.readthedocs.io/en/stable/features/traffic-management/istio/#host-level-traffic-splitting) and fill in the two Services, the VirtualService, and the name of its route. Write `steps` in the order of the question. A `pause` without `duration` waits for a promotion.

The Rollout doesn't touch the old pods of the Deployment unless you set `scaleDown`, so without it the two sets run together.

```yaml
apiVersion: argoproj.io/v1alpha1
kind: Rollout
metadata:
  name: web
  namespace: shop
spec:
  replicas: 4
  selector:
    matchLabels:
      app: web                         # same labels as the Deployment
  workloadRef:                         # in place of template
    apiVersion: apps/v1
    kind: Deployment
    name: web
    scaleDown: onsuccess               # removes the Deployment's pods when healthy
  strategy:
    canary:
      canaryService: web-canary        # Service for the new version
      stableService: web-stable        # Service for the current version
      trafficRouting:
        istio:
          virtualService:
            name: web
            routes:
              - primary                # name of the http route in the VirtualService
      steps:
        - setWeight: 10
        - pause: {duration: 1m}
        - setWeight: 60
        - pause: {duration: 1m}
        - setWeight: 100
```

```bash
# name of the route, and the two Services in it
k get virtualservice web -n shop -o yaml

# create it, the first version skips the steps
k apply -f rollout.yaml
k get rollout web -n shop

# release a version, always through the Deployment
k set image deployment/web web=nginx:1.29 -n shop

# steps and weights while it moves
k argo rollouts get rollout web -n shop --watch
k get virtualservice web -n shop -o yaml | grep weight
```

**» Task: Release a Deployment as blue/green with manual promotion**

Keep the file of the previous task and replace `strategy` with the block from [BlueGreen Deployment Strategy](https://argo-rollouts.readthedocs.io/en/stable/features/bluegreen/). Without `autoPromotionEnabled: false`, the promotion happens by itself as soon as the new pods are ready.

```yaml
spec:
  strategy:
    blueGreen:
      activeService: web-active        # what the users reach
      previewService: web-preview      # the new version, for tests
      autoPromotionEnabled: false      # true by default
```

```bash
# create it and release a version, the phase goes to Paused
k apply -f rollout.yaml
k set image deployment/web web=nginx:1.29 -n shop
k get rollout web -n shop -o jsonpath='{.status.phase}'

# different hashes, each Service has its own version
k get svc web-active web-preview -n shop -o wide

# move the users to the new version
k argo rollouts promote web -n shop
```

:::{dropdown} Exam Cue
| Exam cue | What to remember |
| --- | --- |
| Namespace of an Application | `argocd`, the one of the workload goes in `destination` |
| The cluster where Argo CD runs | `https://kubernetes.default.svc` |
| Helm source | `repoURL` + `chart` + `targetRevision`, no `path` |
| Git source | `repoURL` + `path` + `targetRevision` |
| Chart values in the Application | `source.helm.valuesObject` |
| Remove what was deleted in Git | `automated.prune: true`, off by default |
| Undo manual changes | `automated.selfHeal: true`, off by default |
| Create the destination namespace | `syncOptions: [CreateNamespace=true]` |
| Steps in sequence, steps in parallel | `- -` for a new group, `-` in the same group |
| Always run at the end | `onExit: <template>`, in `spec` |
| Result of the Workflow in the exit handler | `{{workflow.status}}` |
| `generateName` | `kubectl create` or `argo submit`, never `apply` |
| Order between Tekton Tasks | `runAfter`, or the use of a result |
| Share files between Tasks | Workspace, bound to a PVC in the PipelineRun |
| Pass a value between Tasks | `$(tasks.<task>.results.<result>)` |
| Run a Task only in one case | `when`, with `input`, `operator`, and `values` |
| Run a Pipeline again | Create another PipelineRun |
| `Forbidden` in the logs of a Task | Permission of the ServiceAccount, in `taskRunTemplate.serviceAccountName` |
| Rollout for an existing Deployment | `workloadRef`, instead of `template` |
| Release a version with `workloadRef` | Change the image of the Deployment |
| Percentage of requests, not of pods | `trafficRouting` |
| Wait 30 seconds, wait for a person | `pause: {duration: 30s}`, `pause: {}` |
| Manual gate in blue/green | `autoPromotionEnabled: false`, then `promote` |
| First version of a Rollout | Goes straight to 100% |
:::

(cnpe-apis)=
## Platform APIs and Self-Service Capabilities (25%)

> *A CRD Defines What the Team Can Ask For, and a Controller or a Template Creates It*

Self-service means that a team writes a small request with a few fields, and the platform creates the rest. There are two ways to do it. One adds a kind to the Kubernetes API, and the other offers a pipeline with parameters.

**[CustomResourceDefinition](https://kubernetes.io/docs/tasks/extend-kubernetes/custom-resources/custom-resource-definitions/)**: it adds a kind to the API. Its schema says which fields exist, which are required, and which values they take, so a wrong request fails in `kubectl apply`. A CRD only validates and stores objects. Nothing is created until a controller reads them.

The [`status` subresource](https://kubernetes.io/docs/tasks/extend-kubernetes/custom-resources/custom-resource-definitions/#status-subresource) splits what the user asks, in `spec`, from what the controller answers, in `status`. Short names, [categories](https://kubernetes.io/docs/tasks/extend-kubernetes/custom-resources/custom-resource-definitions/#categories), and [printer columns](https://kubernetes.io/docs/tasks/extend-kubernetes/custom-resources/custom-resource-definitions/#additional-printer-columns) only change how `kubectl` finds and shows the objects.

[Crossplane](https://docs.crossplane.io/latest/composition/compositions/) gives you the kind and the controller, without code. A [CompositeResourceDefinition](https://docs.crossplane.io/latest/composition/composite-resource-definitions/) (XRD) creates the kind. A composite resource (XR) is a request of that kind. A Composition lists the resources that each XR creates.

**[Patch and Transform](https://docs.crossplane.io/latest/guides/function-patch-and-transform/)**: it's the function that a Composition uses to fill in those resources. Each one has a `base`, the manifest with the fixed values, and `patches` for the rest. `FromCompositeFieldPath` copies a field of the XR to the resource, and `ToCompositeFieldPath` copies in the other direction, usually to the `status` that the user sees.

**[WorkflowTemplate](https://argo-workflows.readthedocs.io/en/latest/workflow-templates/)**: it's a [Workflow](#cnpe-gitops) saved in the cluster, with parameters. Creating it runs nothing. Each submission with other values creates a Workflow, so a team asks for a Deployment without writing the manifest.

**[DAG](https://argo-workflows.readthedocs.io/en/latest/walk-through/dag/)**: it's the other way to order a Workflow. Instead of groups of steps, each task lists the ones it depends on. The tasks without a dependency between them run in parallel.

**Draw It For Me**

<TODO>

**» Task: Create a CRD that validates a sample object**

Open [Create a CustomResourceDefinition](https://kubernetes.io/docs/tasks/extend-kubernetes/custom-resources/custom-resource-definitions/#create-a-customresourcedefinition), copy the example into `crd.yaml`, and change the group, the names, and the properties. `metadata.name` is always `<plural>.<group>`. The same page has the fragments for [validation](https://kubernetes.io/docs/tasks/extend-kubernetes/custom-resources/custom-resource-definitions/#validation), [defaults](https://kubernetes.io/docs/tasks/extend-kubernetes/custom-resources/custom-resource-definitions/#defaulting), and columns.

Mind the levels. `required` sits next to the `properties` that it lists. `subresources` and `additionalPrinterColumns` sit next to `schema`, inside the version. Compare the types with the sample object before applying it, because `"3"` isn't an integer.

```yaml
apiVersion: apiextensions.k8s.io/v1
kind: CustomResourceDefinition
metadata:
  name: databases.platform.example.com # <plural>.<group>
spec:
  group: platform.example.com
  scope: Namespaced
  names:
    kind: Database
    plural: databases
    singular: database
    shortNames: ["db", "dbs"]
    categories: ["platform"]           # kubectl get platform
  versions:
    - name: v1
      served: true                     # the API answers in this version
      storage: true                    # exactly one version stores the objects
      subresources:
        status: {}
      additionalPrinterColumns:
        - name: Engine
          type: string
          jsonPath: .spec.engine
      schema:
        openAPIV3Schema:
          type: object
          properties:
            spec:
              type: object
              required: ["engine", "version"]
              properties:
                engine:
                  type: string
                  enum: ["postgres", "mysql"]
                version:
                  type: string
                  pattern: '^[0-9]+\.[0-9]+$'   # 17.2, quoted in the object
                replicas:
                  type: integer
                  minimum: 1
                  maximum: 5
                  default: 1           # written when the field is missing
                backup:
                  type: boolean
                  default: false
            status:
              type: object
              x-kubernetes-preserve-unknown-fields: true   # any field, or list them
```

```bash
# create the kind, then the sample
k apply -f crd.yaml
k apply -f sample.yaml

# short name, category, and the new column
k get db -A
k get platform -A

# the fields as the API sees them
k explain database.spec

# a wrong value has to fail
sed 's/postgres/oracle/' sample.yaml | k apply --dry-run=server -f -
```

**» Task: Extend a Crossplane Composition with patches and a new resource**

Work inside `resources`, in the step of `function-patch-and-transform`. For a field that comes from the XR, append an item to `patches` of that resource. For a fixed value, such as a label, write it in the `base`. For another resource, add an item with `name`, `base`, and `patches`. The syntax is in [Patch and Transform](https://docs.crossplane.io/latest/guides/function-patch-and-transform/#fromcompositefieldpath).

Read the `base` before writing a path. When it's a `kind: Object` from [provider-kubernetes](https://github.com/crossplane-contrib/provider-kubernetes), the manifest is one level down. The paths then start with `spec.forProvider.manifest`, and the new resource needs the same wrapper.

```yaml
apiVersion: apiextensions.crossplane.io/v1
kind: Composition
metadata:
  name: app
spec:
  compositeTypeRef:                    # the kind that the XRD created
    apiVersion: platform.example.com/v1
    kind: App
  mode: Pipeline
  pipeline:
    - step: resources
      functionRef:
        name: function-patch-and-transform
      input:
        apiVersion: pt.fn.crossplane.io/v1beta1
        kind: Resources
        resources:
          - name: deployment
            base:
              apiVersion: apps/v1
              kind: Deployment
              spec:
                selector:
                  matchLabels:
                    app: web
                template:
                  metadata:
                    labels:
                      app: web
                  spec:
                    containers:
                      - name: web
                        image: nginx
            patches:
              - type: FromCompositeFieldPath
                fromFieldPath: spec.replicas   # in the XR
                toFieldPath: spec.replicas     # with Object, spec.forProvider.manifest.spec.replicas
          - name: service
            base:
              apiVersion: v1
              kind: Service
              metadata:
                name: web-svc
                labels:
                  owner: platform      # fixed value, no patch
              spec:
                selector:
                  app: web
                ports:
                  - port: 80
            patches:
              - type: ToCompositeFieldPath
                fromFieldPath: metadata.name   # in the resource
                toFieldPath: status.service    # in the XR, must exist in the XRD
          - name: settings             # the new resource
            base:
              apiVersion: v1
              kind: ConfigMap
              metadata:
                name: web-settings
            patches:
              - type: FromCompositeFieldPath
                fromFieldPath: spec.image
                toFieldPath: data.image
```

```bash
# fields that the XR accepts, in spec and in status
k get xrd
k get xrd apps.platform.example.com -o yaml

# update the Composition, then create the XR
k apply -f composition.yaml
k apply -f xr.yaml

# SYNCED and READY, then the error when one of them is False
k get apps.platform.example.com -A
k describe apps.platform.example.com -A

# the resources that came out of it
k get deploy,svc,cm -A | grep web
```

**» Task: Offer a Deployment through a WorkflowTemplate**

Write it as a Workflow, change the `kind`, and use `name` instead of `generateName`. The parameters go in `spec.arguments.parameters`, as in [Workflow Templates](https://argo-workflows.readthedocs.io/en/latest/workflow-templates/), and the container reads them as `{{workflow.parameters.<name>}}`. The simplest container for this is `kubectl create deployment`, with each parameter in a flag.

```yaml
apiVersion: argoproj.io/v1alpha1
kind: WorkflowTemplate
metadata:
  name: new-app
  namespace: argo
spec:
  entrypoint: create
  arguments:
    parameters:
      - name: app                      # no value, required in the submission
      - name: namespace
      - name: image
      - name: replicas
        value: "1"                     # default, always a string
  templates:
    - name: create
      container:
        image: registry.k8s.io/kubectl:v1.37.0
        command: [kubectl]
        args:
          - create
          - deployment
          - "{{workflow.parameters.app}}"
          - "--namespace={{workflow.parameters.namespace}}"
          - "--image={{workflow.parameters.image}}"
          - "--replicas={{workflow.parameters.replicas}}"
```

```bash
# save the template, nothing runs yet
k apply -f new-app.yaml

# create a Deployment from it, one -p for each parameter
argo submit -n argo --from workflowtemplate/new-app \
  -p app=api -p namespace=shop -p image=nginx:1.29 -p replicas=2 --watch

# what the Workflow created
k get deployment api -n shop

# Forbidden in the logs, check the ServiceAccount of the pod
argo logs @latest -n argo
k auth can-i create deployments -n shop --as=system:serviceaccount:argo:default
```

**» Task: Run checks in parallel with a DAG**

Copy the example from [DAG](https://argo-workflows.readthedocs.io/en/latest/walk-through/dag/) into `dag.yaml`, change the task names, and write the arrows of the question in `dependencies`. One template with a parameter is enough when every task does the same thing.

```yaml
apiVersion: argoproj.io/v1alpha1
kind: Workflow
metadata:
  generateName: checks-
  namespace: argo
spec:
  entrypoint: main
  templates:
    - name: main
      dag:
        tasks:
          - name: compile              # no dependencies, starts first
            template: say
            arguments:
              parameters: [{name: text, value: compile}]
          - name: unit
            dependencies: [compile]    # unit and scan run in parallel
            template: say
            arguments:
              parameters: [{name: text, value: unit}]
          - name: scan
            dependencies: [compile]
            template: say
            arguments:
              parameters: [{name: text, value: scan}]
          - name: push
            dependencies: [unit, scan] # waits for both
            template: say
            arguments:
              parameters: [{name: text, value: push}]
    - name: say
      inputs:
        parameters:
          - name: text
      container:
        image: alpine:3.20
        command: [echo, "{{inputs.parameters.text}} done"]
```

```bash
# submit it and see the order
argo submit dag.yaml -n argo --watch
argo logs @latest -n argo
```

:::{dropdown} Exam Cue
| Exam cue | What to remember |
| --- | --- |
| `metadata.name` of a CRD | `<plural>.<group>` |
| Version with `served` and `storage` | Only one version can have `storage: true` |
| List of accepted values | `enum` |
| Text with a format | `pattern`, a regular expression with `^` and `$` |
| Lowest and highest number | `minimum` and `maximum` |
| Mandatory fields | `required`, next to `properties` |
| `kubectl get <category>` | `names.categories` |
| Column in `kubectl get` | `additionalPrinterColumns`, with `jsonPath` starting with a dot |
| Status subresource | `subresources: {status: {}}`, inside the version |
| A CRD creates pods | False. It needs a controller |
| XRD, Composition, XR | The kind, the recipe, the request |
| XR field to the resource | `FromCompositeFieldPath` |
| Resource field to the XR | `ToCompositeFieldPath`, and the field must exist in the XRD |
| Fixed label on a composed resource | In the `base` |
| Composed resource with `kind: Object` | Paths start with `spec.forProvider.manifest` |
| Number to text in a patch | Transform `type: convert`, `toType: string` |
| XR with `SYNCED` False | `kubectl describe`, the event names the path that failed |
| Submit a WorkflowTemplate | `argo submit --from workflowtemplate/<name> -p <name>=<value>` |
| Parameter of the whole Workflow | `{{workflow.parameters.<name>}}` |
| Task that waits for two others | `dependencies: [a, b]` |
| ServiceAccount of a Workflow | `default` of its namespace, or `serviceAccountName` |
:::

(cnpe-observability)=
## Observability and Operations (20%)

> *Events Explain Why a Pod Doesn't Start, and Metrics and Traces Depend on the Right Address*

This domain has two kinds of question. In one, something is broken and you find out why. In the other, the tools are already installed, and you connect the application or the dashboard to them.

**[Deployment, ReplicaSet, and pod](https://kubernetes.io/docs/tasks/debug/debug-application/debug-pods/)**: the Deployment creates a ReplicaSet, which creates the pods. Each one has its own events, and the error is in the last one that exists. If there are no pods, the ReplicaSet says who rejected them. If there are pods, their status says where to look.

| What you see | Usual cause |
| --- | --- |
| No pods | A quota, a LimitRange, or a policy rejects them |
| `Pending` | The claim has no volume, or no node has room |
| `ContainerCreating` | A Secret, a ConfigMap, or a claim used as a volume is missing |
| `CreateContainerConfigError` | A Secret, a ConfigMap, or a key used as a variable is missing |
| `CrashLoopBackOff` | The application exits, see `kubectl logs --previous` |
| `Running`, but not ready | The readiness probe fails |

**[Data source and dashboard](https://grafana.com/docs/grafana/latest/datasources/)**: [Grafana](https://grafana.com/docs/grafana/latest/) doesn't store metrics. A data source tells it where [Prometheus](https://prometheus.io/docs/introduction/overview/) is, and each panel of a dashboard sends a PromQL query to a data source. A dashboard is a JSON document, so it can live in Git and be imported.

**[OpenTelemetry variables](https://opentelemetry.io/docs/languages/sdk-configuration/general/)**: an application with the [OpenTelemetry](https://opentelemetry.io/docs/) SDK reads its configuration from `OTEL_*` variables, so connecting it to a backend doesn't change the code. They give the service a name, choose the exporter, and set the address. [Jaeger](https://www.jaegertracing.io/docs/latest/architecture/apis/) receives this protocol, OTLP, directly, on port 4317 for gRPC and 4318 for HTTP.

**[Head sampling](https://opentelemetry.io/docs/concepts/sampling/#head-sampling)**: it decides whether to keep a trace when it starts. `traceidratio` keeps a part of the traces, chosen by the trace ID. With `parentbased_` in front, a service that receives a request follows the decision of the caller, so no trace is cut in the middle.

**Draw It For Me**

<TODO>

**» Task: Bring up a broken Deployment without editing it**

If the Deployment is right, something that it uses is missing or wrong. Read the events, list the Secrets, ConfigMaps, claims, and keys that the Deployment names, and compare them with what exists in the namespace. Create the missing one with the exact name and key.

A claim can't change its class after it's created. Export it, fix `storageClassName`, and recreate it with `kubectl replace --force`, which deletes the old claim.

```bash
# everything in one list, then the events, the newest at the end
k get deploy,rs,pod,pvc,secret,cm -n logs
k get events -n logs --sort-by=.lastTimestamp

# names and keys that the Deployment expects
k get deployment store -n logs -o yaml | grep -iE -A4 'secret|configMap|claimName'

# create what is missing, with the same name and the same key
k create secret generic store-auth -n logs --from-literal=password=change-me
k create configmap store-config -n logs --from-file=store.yaml

# claim with a class that doesn't exist, fix the file before recreating it
k get sc
k get pvc store-data -n logs -o yaml > pvc.yaml
vim pvc.yaml
k replace --force -f pvc.yaml

# pods that read the old value, rollout restart would edit the Deployment
k delete pod -n logs -l app=store
k rollout status deployment store -n logs
```

**» Task: Find out why a Deployment has no pods**

The API accepted the Deployment and refused its pods, so look at the ReplicaSet. The `FailedCreate` event has the rule that rejected the pod and the value it sent. Compare it with the LimitRange and with what is left in the quota, and choose resources that respect both. The quota counts all the replicas, so 3 replicas with a request of 200m need 600m free.

The first error can hide others. After the pods appear, solve what their status shows, such as a claim without a volume, and then what the logs show, such as a wrong password in a Secret. If the question says what you can change, change nothing else.

```bash
# the reason, in the FailedCreate event
k describe rs -n shop | grep -A10 Events

# limits per container, and used against hard in the quota
k describe ns shop

# requests and limits that fit in both
k set resources deployment web -n shop --requests=cpu=100m,memory=128Mi --limits=cpu=200m,memory=256Mi

# now the pods exist, and the next error too
k get pod,pvc -n shop
k describe pod -n shop -l app=web | grep -A10 Events
k logs -n shop -l app=web

# password that the web uses, and the one that the database expects
k get secret web-db -n shop -o jsonpath='{.data.password}' | base64 -d
k exec -n shop deploy/db -- env | grep -i pass

# replace the Secret, then recreate the pods
k create secret generic web-db -n shop --from-literal=password=change-me --dry-run=client -o yaml | k apply -f -
k delete pod -n shop -l app=web
```

**» Task: Connect Grafana to Prometheus and create a dashboard**

Find the Prometheus Service first. The address is `http://<service>.<namespace>.svc.cluster.local:9090`, because Grafana makes the request from inside the cluster, so `localhost` doesn't work.

In the UI, open `Connections`, add a [Prometheus data source](https://grafana.com/docs/grafana/latest/datasources/prometheus/configure/) with the name and the URL, and click `Save & test`. For a new dashboard, add a visualization, choose the data source, paste the query, change the type to `Gauge`, and write the two titles. For a file, use `Dashboards`, `New`, `Import`, and paste the JSON without changing it.

The same can be done with two requests to the [HTTP API](https://grafana.com/docs/grafana/latest/developer-resources/api-reference/http-api/).

```json
{
  "title": "Shop Overview",
  "panels": [
    {
      "type": "gauge",
      "title": "Running Pods",
      "gridPos": {"x": 0, "y": 0, "w": 12, "h": 8},
      "datasource": {"type": "prometheus", "uid": "prom-shop"},
      "targets": [{"refId": "A", "expr": "sum(kube_pod_info)"}]
    }
  ]
}
```

```bash
# Service and port of Prometheus and Grafana
k get svc -n monitoring

# Grafana on localhost, with the user and password of the question
k port-forward -n monitoring svc/grafana 3000:80 &
export GRAFANA=http://admin:password@localhost:3000

# data source, the uid is the one that the panel uses
curl -s $GRAFANA/api/datasources -H 'Content-Type: application/json' \
  -d '{"name":"prom-shop","uid":"prom-shop","type":"prometheus","access":"proxy","url":"http://prometheus-operated.monitoring.svc.cluster.local:9090"}'

# Grafana reaches Prometheus
curl -s $GRAFANA/api/datasources/uid/prom-shop/health

# import a dashboard, the API wants the file inside "dashboard"
yq -oj '{"dashboard": (.id = null), "overwrite": true}' dashboard.json |
  curl -s $GRAFANA/api/dashboards/db -H 'Content-Type: application/json' -d @-

# title and URL of what was created
curl -s "$GRAFANA/api/search?query=shop"
```

**» Task: Send the traces of an application to Jaeger, with attributes and sampling**

Everything is an environment variable, so `kubectl set env` solves it without a file. Find the Service of Jaeger, or of the [Collector](https://opentelemetry.io/docs/collector/) if there is one, and build the address with `http://` and the port of the protocol. List the variables first, because a new `OTEL_RESOURCE_ATTRIBUTES` replaces the old list.

The names and the accepted values are in [General SDK Configuration](https://opentelemetry.io/docs/languages/sdk-configuration/general/) and [OTLP Exporter Configuration](https://opentelemetry.io/docs/languages/sdk-configuration/otlp-exporter/).

```bash
# Service that receives OTLP, and its ports
k get svc -A | grep -iE 'jaeger|otel|collector'

# variables that the Deployment already has
k set env deployment/api -n shop --list

# name, exporter, and address, 4317 for gRPC and 4318 for HTTP
k set env deployment/api -n shop \
  OTEL_SERVICE_NAME=api \
  OTEL_TRACES_EXPORTER=otlp \
  OTEL_EXPORTER_OTLP_ENDPOINT=http://jaeger-collector.tracing.svc.cluster.local:4317 \
  OTEL_EXPORTER_OTLP_PROTOCOL=grpc

# attributes for every span, in a comma-separated list
k set env deployment/api -n shop \
  OTEL_RESOURCE_ATTRIBUTES=service.version=1.4,deployment.environment=staging

# keep 10% of the new traces and follow the decision of the caller
k set env deployment/api -n shop \
  OTEL_TRACES_SAMPLER=parentbased_traceidratio \
  OTEL_TRACES_SAMPLER_ARG=0.1

# errors from the exporter, then look for the service in the Jaeger UI
k logs -n shop deployment/api | grep -iE 'otel|otlp|export'
k port-forward -n tracing svc/jaeger-query 16686
```

:::{dropdown} Exam Cue
| Exam cue | What to remember |
| --- | --- |
| Zero pods, Deployment without errors | `kubectl describe rs`, event `FailedCreate` |
| `exceeded quota` | Requests or limits times the replicas don't fit in what is left |
| `maximum cpu usage per Container` | The LimitRange, lower the limit |
| Claim with the wrong class | Recreate it, `storageClassName` can't be edited |
| `couldn't find key` in the events | The Secret exists, but with another key |
| "Don't modify the Deployment" | Fix what it uses, and delete the pods instead of `rollout restart` |
| Pod that already failed and restarted | `kubectl logs --previous` |
| Address of the data source | `http://<service>.<namespace>.svc.cluster.local:9090` |
| Password of Grafana | In a Secret of its namespace, when the question doesn't give it |
| Panel without data after an import | The name or `uid` of the data source isn't the one in the JSON |
| Number of pods | `sum(kube_pod_info)` |
| Restarts by namespace | `sum by (namespace) (kube_pod_container_status_restarts_total)` |
| Name of the service in Jaeger | `OTEL_SERVICE_NAME`, wins over `service.name` in the attributes |
| OTLP ports | 4317 gRPC, 4318 HTTP |
| Port of the Jaeger UI | 16686 |
| Version or environment in every span | `OTEL_RESOURCE_ATTRIBUTES` |
| Keep 25% and respect the parent | `parentbased_traceidratio`, with `OTEL_TRACES_SAMPLER_ARG=0.25` |
| Default sampler | `parentbased_always_on`, keeps everything |
:::

(cnpe-security)=
## Security and Policy Enforcement (15%)

> *Every Tool Here Checks the Pod Before It Exists, so a Pod That Already Runs Isn't Stopped*

All the tools of this domain work in [admission](https://kubernetes.io/docs/reference/access-authn-authz/admission-controllers/), the moment when the API receives an object and can refuse it. A Deployment can be accepted while its pods are refused, and the reason is in the events of the ReplicaSet.

**[Pod Security Admission](https://kubernetes.io/docs/concepts/security/pod-security-admission/)**: it comes with Kubernetes, and the rules are ready. A label on the namespace chooses one of the [Pod Security Standards](https://kubernetes.io/docs/concepts/security/pod-security-standards/). `privileged` allows everything, `baseline` blocks the known escalations, such as privileged containers and the host's network, and `restricted` also requires a non-root user and no extra capabilities.

The label also has a mode. `enforce` rejects the pod, `warn` shows a message in `kubectl`, and `audit` writes to the audit log. A namespace can enforce one level and warn about a stricter one, which shows what would break before you require it.

[Gatekeeper](https://open-policy-agent.github.io/gatekeeper/website/docs/howto) separates the rule from its use. A ConstraintTemplate has the rule, written in Rego, and creates a new kind. A Constraint is an object of that kind, with the parameters and where they apply. When the template is already in the cluster, you only write the Constraint.

In [Kyverno](https://kyverno.io/docs/introduction/), the rule is YAML, in one resource. `validate` compares the pod with a pattern, and `verifyImages` checks the signature of the images. `failureAction` decides between `Enforce`, which blocks, and `Audit`, the default, which only reports.

**[Keyless signing](https://docs.sigstore.dev/cosign/signing/overview/)**: there is no public key to give to the policy. [Sigstore](https://docs.sigstore.dev/) issues a short-lived certificate to whoever signs, such as a GitHub Actions workflow, and [Rekor](https://docs.sigstore.dev/logging/overview/) keeps a public record. The policy checks the identity in the certificate, with the `issuer` that confirmed it and the `subject` that signed.

**Draw It For Me**

<TODO>

**» Task: Apply Pod Security Standards and fix what violates them**

Everything is a label, and the format is in [Enforce Pod Security Standards with Namespace Labels](https://kubernetes.io/docs/tasks/configure-pod-container/enforce-standards-namespace-labels/). To find the violators, set the label and restart the Deployments, since `warn` also reads the pod template. A dry run of `enforce` gives the same answer for the pods that already run, without changing anything.

The warning names the field to fix. Open the Deployment, remove what `baseline` doesn't accept, such as `privileged: true`, `hostNetwork`, or a `hostPath` volume, and leave the image alone.

```bash
# warn in several namespaces at once
k label ns web api tools pod-security.kubernetes.io/warn=baseline --overwrite

# restart and read the warnings of each one
for ns in web api tools; do echo "== $ns"; k rollout restart deployment -n $ns; done

# the same check for running pods, without changing the namespace
k label ns web pod-security.kubernetes.io/enforce=baseline --overwrite --dry-run=server

# mark the ones with a warning
k label ns tools security=review

# block baseline, and only report restricted
k label ns api --overwrite \
  pod-security.kubernetes.io/enforce=baseline \
  pod-security.kubernetes.io/warn=restricted \
  pod-security.kubernetes.io/audit=restricted

# fix the Deployment, then check that its pods were created
k edit deployment web -n api
k get deploy,rs,pod -n api

# labels of every namespace
k get ns -L pod-security.kubernetes.io/enforce,pod-security.kubernetes.io/warn
```

**» Task: Write a Constraint for a Gatekeeper template**

Open the template that is in the cluster. `names.kind` is the `kind` of your file, and `openAPIV3Schema` has the parameters it accepts. The example below fits the templates of the [Gatekeeper library](https://open-policy-agent.github.io/gatekeeper-library/website/), and the one in the exam can have other fields.

Copy the Constraint from [How to use Gatekeeper](https://open-policy-agent.github.io/gatekeeper/website/docs/howto#constraints), change `kinds` to `Pod`, and add `namespaces`. A regular expression needs `^` and `$`, or `webby` passes as `web`.

```yaml
apiVersion: constraints.gatekeeper.sh/v1beta1
kind: K8sRequiredLabels                # names.kind of the template
metadata:
  name: shop-team-label
spec:
  enforcementAction: deny              # default, or dryrun and warn
  match:
    kinds:
      - apiGroups: [""]                # the core API, where Pod is
        kinds: ["Pod"]
    namespaces: ["shop"]
  parameters:                          # fields from openAPIV3Schema
    labels:
      - key: team
        allowedRegex: "^(web|api|infra)$"
---
apiVersion: constraints.gatekeeper.sh/v1beta1
kind: K8sDisallowedTags
metadata:
  name: shop-no-latest
spec:
  match:
    kinds:
      - apiGroups: [""]
        kinds: ["Pod"]
    namespaces: ["shop"]
  parameters:
    tags: ["latest"]                   # an image without a tag is rejected too
```

```bash
# kind and parameters of the template
k get constrainttemplates
k get constrainttemplate k8srequiredlabels -o yaml | yq '.spec.crd.spec'

# create the Constraints
k apply -f constraints.yaml
k get constraints

# one pod rejected and one accepted, without creating them
k run bad --image=nginx:latest -n shop --dry-run=server
k run good --image=nginx:1.29 --labels=team=web -n shop --dry-run=server

# pods that already break the rule, found by the audit
k describe k8srequiredlabels shop-team-label
```

**» Task: Block pods that run as root with Kyverno**

Check the version first. The `ClusterPolicy` kind is [deprecated since 1.19 and 1.20 rejects it](https://kyverno.io/docs/guides/migration-to-cel/), so the documentation of the installed version matters. Up to 1.19, copy the example from [Validate Rules](https://release-1-18-0.kyverno.io/docs/policy-types/cluster-policy/validate/) and change the pattern.

`runAsNonRoot` can be set in the pod or in each container, and the container wins. The two patterns below cover both cases, and `=(...)` means "if the field exists". Add `namespaces` to `match`, or the policy covers the whole cluster.

```yaml
apiVersion: kyverno.io/v1
kind: ClusterPolicy
metadata:
  name: require-non-root
spec:
  rules:
    - name: run-as-non-root
      match:
        any:
          - resources:
              kinds: ["Pod"]
              namespaces: ["shop"]
      validate:
        failureAction: Enforce         # Audit by default, which blocks nothing
        message: "Set runAsNonRoot to true."
        anyPattern:                    # one of the two is enough
          - spec:                      # set in the pod, no container changes it
              securityContext:
                runAsNonRoot: true
              =(initContainers):
                - =(securityContext):
                    =(runAsNonRoot): true
              containers:
                - =(securityContext):
                    =(runAsNonRoot): true
          - spec:                      # set in every container
              =(initContainers):
                - securityContext:
                    runAsNonRoot: true
              containers:
                - securityContext:
                    runAsNonRoot: true
```

From 1.20 on, the same rule is a [ValidatingPolicy](https://kyverno.io/docs/policy-types/validating-policy/), with a CEL expression in place of the pattern.

```yaml
apiVersion: policies.kyverno.io/v1
kind: ValidatingPolicy
metadata:
  name: require-non-root
spec:
  validationActions: [Deny]            # Audit only reports
  matchConstraints:
    namespaceSelector:
      matchLabels:
        kubernetes.io/metadata.name: shop
    resourceRules:
      - apiGroups: [""]
        apiVersions: ["v1"]
        operations: ["CREATE", "UPDATE"]
        resources: ["pods"]
  validations:
    - message: "Set runAsNonRoot to true."
      expression: >-
        (object.spec.containers + object.spec.?initContainers.orValue([])).all(c,
          c.?securityContext.?runAsNonRoot.orValue(
            object.spec.?securityContext.?runAsNonRoot.orValue(false)))
```

```bash
# version of Kyverno, in the tag of the image
k get deploy -n kyverno -o wide

# create the policy and wait for READY, validatingpolicy from 1.20 on
k apply -f non-root.yaml
k get clusterpolicy

# rejected, then accepted
k run root --image=nginx -n shop --dry-run=server
k run user --image=nginx -n shop --dry-run=server --overrides='{"spec":{"securityContext":{"runAsNonRoot":true}}}'
```

**» Task: Accept only images signed by a trusted pipeline**

The version matters here too. Up to 1.19, copy the example from [Verifying Sigstore bundles](https://release-1-18-0.kyverno.io/docs/policy-types/cluster-policy/verify-images/sigstore/#verifying-sigstore-bundles) and move `attestors` to the same level as `type`, which checks a signature instead of an attestation. Change the image, the issuer, and the subject.

With `type: SigstoreBundle`, `subject` is an exact text, and a `*` in it doesn't work as a wildcard. When the question gives an address that ends in `*`, write it as a regular expression in `subjectRegExp`. The default type, `Cosign`, accepts the wildcard.

```yaml
apiVersion: kyverno.io/v1
kind: ClusterPolicy
metadata:
  name: signed-images
spec:
  background: false
  webhookTimeoutSeconds: 30            # the check calls the registry and Rekor
  rules:
    - name: keyless
      match:
        any:
          - resources:
              kinds: ["Pod"]
              namespaces: ["shop"]
      verifyImages:
        - imageReferences: ["ghcr.io/stefanprodan/*"]
          type: SigstoreBundle         # Cosign by default
          failureAction: Enforce
          attestors:
            - entries:
                - keyless:
                    issuer: https://token.actions.githubusercontent.com
                    subjectRegExp: ^https://github.com/stefanprodan/podinfo/.github/workflows/.*
                    rekor:
                      url: https://rekor.sigstore.dev
```

From 1.20 on, use an [ImageValidatingPolicy](https://kyverno.io/docs/policy-types/image-validating-policy/), with the identity in `attestors` and the check in an expression.

```yaml
apiVersion: policies.kyverno.io/v1
kind: ImageValidatingPolicy
metadata:
  name: signed-images
spec:
  validationActions: [Deny]
  webhookConfiguration:
    timeoutSeconds: 30
  matchConstraints:
    namespaceSelector:
      matchLabels:
        kubernetes.io/metadata.name: shop
    resourceRules:
      - apiGroups: [""]
        apiVersions: ["v1"]
        operations: ["CREATE", "UPDATE"]
        resources: ["pods"]
  matchImageReferences:
    - glob: "ghcr.io/stefanprodan/*"
  attestors:
    - name: github                     # used in the expression below
      cosign:
        keyless:
          identities:
            - issuer: https://token.actions.githubusercontent.com
              subjectRegExp: ^https://github.com/stefanprodan/podinfo/.github/workflows/.*
        ctlog:
          url: https://rekor.sigstore.dev
  validations:
    - message: "The image has no valid signature."
      expression: images.containers.map(image, verifyImageSignatures(image, [attestors.github])).all(e, e > 0)
```

```bash
# create the policy and wait for READY, imagevalidatingpolicy from 1.20 on
k apply -f signed.yaml
k get clusterpolicy

# accepted only with a signature from that repository
k run podinfo --image=ghcr.io/stefanprodan/podinfo:7.1.0 -n shop --dry-run=server
```

:::{dropdown} Exam Cue
| Exam cue | What to remember |
| --- | --- |
| Pod Security label | `pod-security.kubernetes.io/<mode>=<level>`, on the namespace |
| Modes | `enforce`, `warn`, `audit` |
| Levels, from open to strict | `privileged`, `baseline`, `restricted` |
| Find violators without blocking | `warn`, or `enforce` with `--dry-run=server` |
| Deployment accepted, no pods | `enforce` only checks pods, see the ReplicaSet |
| Not allowed in `baseline` | `privileged`, `hostNetwork`, `hostPID`, `hostIPC`, `hostPath`, host ports |
| Required by `restricted` | `runAsNonRoot: true`, `allowPrivilegeEscalation: false`, drop `ALL`, seccomp `RuntimeDefault` |
| `kind` of a Constraint | `spec.crd.spec.names.kind` of the template |
| Parameters of a Constraint | `spec.crd.spec.validation.openAPIV3Schema` of the template |
| Test a Constraint without blocking | `enforcementAction: dryrun` or `warn` |
| Gatekeeper stops the pods that already run | False. The audit only lists them |
| Kyverno blocks | `failureAction: Enforce`, or `spec.validationFailureAction` in old examples |
| Kyverno in one namespace | `match.any[].resources.namespaces` |
| `ClusterPolicy` rejected | Kyverno 1.20 or later, use the `policies.kyverno.io` kinds |
| Keyless signature | `issuer` and `subject`, no public key |
| Issuer of GitHub Actions | `https://token.actions.githubusercontent.com` |
| Sigstore bundle format | `type: SigstoreBundle` |
| Subject with `*` | `subjectRegExp` in a bundle, `subject` accepts it only with `Cosign` |
| Public transparency log | `https://rekor.sigstore.dev` |
:::

(cnpe-workflow)=
## Extra: CNPE Exam Workflow Cheatsheet

The commands that save time in every question, whatever the domain:

```bash
# go to the host of the question, and leave before the next one
ssh <host>
exit

# kinds that the tools of this host added
k api-resources | grep -iE 'argo|tekton|crossplane|kyverno|gatekeeper'

# fields of any of them, without opening the docs
k explain rollout.spec.strategy.canary --recursive

# save the original before editing it
k get rollout web -n shop -o yaml > web-rollout.yaml

# check a file against the API and its policies, without creating anything
k apply -f file.yaml --dry-run=server

# what went wrong in the namespace, the newest at the end
k get events -n shop --sort-by=.lastTimestamp
```

The page to open for each task, and the example to copy. The [exam instructions](https://docs.linuxfoundation.org/tc-docs/certification/important-instructions-cnpe) allow the Kubernetes documentation and the pages linked in the `Quick Reference` box of each question.

| Task | Page and example |
| --- | --- |
| LimitRange | [Default CPU Requests and Limits](https://kubernetes.io/docs/tasks/administer-cluster/manage-resources/cpu-default-namespace/) |
| Claim and mount | [Persistent Volumes](https://kubernetes.io/docs/concepts/storage/persistent-volumes/#persistentvolumeclaims) |
| Cost | [OpenCost API examples](https://opencost.io/docs/integrations/api-examples/) |
| Application | [Helm](https://argo-cd.readthedocs.io/en/stable/user-guide/helm/#declarative)<br>[Automated Sync Policy](https://argo-cd.readthedocs.io/en/stable/user-guide/auto_sync/) |
| Workflow | [Steps](https://argo-workflows.readthedocs.io/en/latest/walk-through/steps/)<br>[DAG](https://argo-workflows.readthedocs.io/en/latest/walk-through/dag/)<br>[Workflow Templates](https://argo-workflows.readthedocs.io/en/latest/workflow-templates/) |
| Tekton | [Pipelines](https://tekton.dev/docs/pipelines/pipelines/)<br>[Workspaces](https://tekton.dev/docs/pipelines/workspaces/) |
| Rollout | [Istio](https://argo-rollouts.readthedocs.io/en/stable/features/traffic-management/istio/)<br>[BlueGreen](https://argo-rollouts.readthedocs.io/en/stable/features/bluegreen/) |
| CRD | [Extend the Kubernetes API with CustomResourceDefinitions](https://kubernetes.io/docs/tasks/extend-kubernetes/custom-resources/custom-resource-definitions/) |
| Composition | [Patch and Transform](https://docs.crossplane.io/latest/guides/function-patch-and-transform/) |
| `OTEL_*` variables | [General SDK Configuration](https://opentelemetry.io/docs/languages/sdk-configuration/general/) |
| Pod Security labels | [Enforce with Namespace Labels](https://kubernetes.io/docs/tasks/configure-pod-container/enforce-standards-namespace-labels/) |
| Constraint | [How to use Gatekeeper](https://open-policy-agent.github.io/gatekeeper/website/docs/howto) |
| Kyverno | [Policy types](https://kyverno.io/docs/policy-types/overview/) |

The [curriculum](https://github.com/cncf/curriculum/tree/main/cnpe) also lists topics that the tasks above don't practice. My other revisions cover them:

| Topic | Where to study it |
| --- | --- |
| mTLS and access between services | [ICA Exam Revision: Istio Certified Associate](/blog/2026/2026-12-27-ica-revision.md) |
| RBAC and operators | [CKA Exam Revision: Certified Kubernetes Administrator](/blog/2026/2026-12-23-cka-revision.md) |
| NetworkPolicy, audit logs, SBOM, and image scanning | [CKS Exam Revision: Certified Kubernetes Security Specialist](/blog/2026/2026-12-24-cks-revision.md) |
| Alerts and PromQL | [PCA Exam Revision: Prometheus Certified Associate](/blog/2026/2026-12-26-pca-revision.md) |
| Collector pipelines | [OTCA Exam Revision: OpenTelemetry Certified Associate](/blog/2026/2026-12-19-otca-revision.md) |
| Deployment metrics (DORA), Flux, and Flagger | [CNPA Exam Revision: Certified Cloud Native Platform Engineering Associate](/blog/2026/2026-12-31-cnpa-revision.md) |

## References

- [Certified Cloud Native Platform Engineer (CNPE) (Linux Foundation)](https://training.linuxfoundation.org/certification/certified-cloud-native-platform-engineer-cnpe/)
- [Important Instructions: CNPE (Linux Foundation)](https://docs.linuxfoundation.org/tc-docs/certification/important-instructions-cnpe)
- [CNPE Curriculum (CNCF)](https://github.com/cncf/curriculum/tree/main/cnpe)
- [Prep Course Certified Cloud Native Platform Engineering (CNPE) (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Certified-Cloud-Native-Platform-Engineering-CNPE/index)
- [KodeKloud Notes MCP Server (KodeKloud)](https://notes.kodekloud.com/mcp)
- [Designing LimitRanges and Quotas (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Certified-Cloud-Native-Platform-Engineering-CNPE/Platform-Architecture-and-Infrastructure/Defaults-Budgets-Designing-LimitRanges-and-Quotas/page)
- [Demo Cost Visibility with OpenCost (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Certified-Cloud-Native-Platform-Engineering-CNPE/Platform-Architecture-and-Infrastructure/Demo-Cost-Visibility-with-OpenCost/page)
- [Demo Tekton Pipelines (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Certified-Cloud-Native-Platform-Engineering-CNPE/GitOps-and-Continuous-Delivery/Demo-Tekton-Pipelines/page)
- [Demo Progressive Delivery with Argo Rollouts (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Certified-Cloud-Native-Platform-Engineering-CNPE/GitOps-and-Continuous-Delivery/Demo-Progressive-Delivery-with-Argo-Rollouts/page)
- [Demo Crossplane Functions (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Certified-Cloud-Native-Platform-Engineering-CNPE/Platform-APIs-and-Self-Service-Capabilities/Demo-Crossplane-Functions/page)
- [Demo Workflow Automation with Argo Workflows (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Certified-Cloud-Native-Platform-Engineering-CNPE/Platform-APIs-and-Self-Service-Capabilities/Demo-Workflow-Automation-with-Argo-Workflows/page)
- [Demo Tracing with OpenTelemetry and Jaeger (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Certified-Cloud-Native-Platform-Engineering-CNPE/Observability-and-Operations/Demo-Tracing-with-OpenTelemetry-and-Jaeger/page)
- [Demo Supply Chain Guardrails with Kyverno (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Certified-Cloud-Native-Platform-Engineering-CNPE/Security-and-Policy-Enforcement/Demo-Supply-Chain-Guardrails-with-Kyverno/page)
- [Limit Ranges (Kubernetes)](https://kubernetes.io/docs/concepts/policy/limit-range/)
- [Resource Quotas (Kubernetes)](https://kubernetes.io/docs/concepts/policy/resource-quotas/)
- [Storage Classes (Kubernetes)](https://kubernetes.io/docs/concepts/storage/storage-classes/)
- [Extend the Kubernetes API with CustomResourceDefinitions (Kubernetes)](https://kubernetes.io/docs/tasks/extend-kubernetes/custom-resources/custom-resource-definitions/)
- [Pod Security Admission (Kubernetes)](https://kubernetes.io/docs/concepts/security/pod-security-admission/)
- [API (OpenCost)](https://opencost.io/docs/integrations/api/)
- [Automated Sync Policy (Argo CD)](https://argo-cd.readthedocs.io/en/stable/user-guide/auto_sync/)
- [Migrating to Rollouts (Argo Rollouts)](https://argo-rollouts.readthedocs.io/en/stable/migrating/)
- [Workflow Templates (Argo Workflows)](https://argo-workflows.readthedocs.io/en/latest/workflow-templates/)
- [Pipelines (Tekton)](https://tekton.dev/docs/pipelines/pipelines/)
- [Function Patch and Transform (Crossplane)](https://docs.crossplane.io/latest/guides/function-patch-and-transform/)
- [HTTP API (Grafana)](https://grafana.com/docs/grafana/latest/developer-resources/api-reference/http-api/)
- [General SDK Configuration (OpenTelemetry)](https://opentelemetry.io/docs/languages/sdk-configuration/general/)
- [APIs (Jaeger)](https://www.jaegertracing.io/docs/latest/architecture/apis/)
- [How to use Gatekeeper (Gatekeeper)](https://open-policy-agent.github.io/gatekeeper/website/docs/howto)
- [Migrating to CEL Policies (Kyverno)](https://kyverno.io/docs/guides/migration-to-cel/)
- [Verify Images with Sigstore, 1.18 (Kyverno)](https://release-1-18-0.kyverno.io/docs/policy-types/cluster-policy/verify-images/sigstore/)

```{raw} html
<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@graph": [
    {
      "@type": "BlogPosting",
      "headline": "CNPE Exam Revision: Certified Cloud Native Platform Engineer",
      "description": "My revision notes for the Certified Cloud Native Platform Engineer (CNPE) exam, with the theory behind each type of task and how to solve it, step by step, from the documentation examples.",
      "datePublished": "2027-01-10",
      "inLanguage": "en",
      "url": "https://carlosneto.dev/blog/2027/2027-01-10-cnpe-revision/",
      "mainEntityOfPage": "https://carlosneto.dev/blog/2027/2027-01-10-cnpe-revision/",
      "keywords": ["CNPE", "Certified Cloud Native Platform Engineer", "Platform Engineering", "Kubernetes", "Certification"],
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
        {"@type": "ListItem", "position": 3, "name": "CNPE Exam Revision: Certified Cloud Native Platform Engineer"}
      ]
    }
  ]
}
</script>
```
