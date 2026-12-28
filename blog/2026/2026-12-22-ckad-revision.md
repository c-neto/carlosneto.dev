---
tags: kubernetes, cncf, kubestronaut, certification, exam-revision
date: "2026-12-22"
author: Carlos Neto
title: "CKAD Exam Revision: Certified Kubernetes Application Developer"
card: "On the CKAD, speed matters. Here's the fastest way through each task."
description: "My revision notes for the Certified Kubernetes Application Developer (CKAD) exam, with the theory behind each type of task and the fastest kubectl command or documentation example to solve it."
myst:
  html_meta:
    description: "My revision notes for the Certified Kubernetes Application Developer (CKAD) exam, with the theory behind each type of task and the fastest kubectl command or documentation example to solve it."
og:title: "CKAD Exam Revision: Certified Kubernetes Application Developer"
og:description: "My revision notes for the Certified Kubernetes Application Developer (CKAD) exam, with the theory behind each type of task and the fastest kubectl command or documentation example to solve it."
---

*__Publication Date:__ 2026/12/22*

---

# CKAD Exam Revision: Certified Kubernetes Application Developer

This blog post covers my revision for the Certified Kubernetes Application Developer (CKAD) exam, organized by domain, with the theory that each task depends on, an animated diagram of it, the tasks the exam asks solved with the fastest kubectl command or documentation example, and a cheat sheet of exam cues for each domain.

> _This post assumes the aliases and Vim techniques described in [Vim for Kubernetes Certification Exams (CKA, CKAD & CKS)](/blog/2026/2026-07-15-vim-kubernetes-exams.md) and [Workstation Setup for Kubernetes Exams (CKA, CKAD & CKS)](/blog/2026/2026-07-09-workstation-setup-kubernetes-exams.md)._

```{toc}
```

(ckad-design-build)=
## Application Design and Build (20%)

> *Generate the YAML with kubectl, Then Edit What Has No Flag*

This domain is about choosing what runs an application and what goes in its pod. A pod comes from `kubectl run`, and most controllers come from `kubectl create`. With `--dry-run=client -o yaml` they print the YAML instead of creating, and every field without a flag goes into that file.

**[Pod](https://kubernetes.io/docs/concepts/workloads/pods/)**: it's one or more containers that run on the same node and share the network and the volumes. In each container, [`command` replaces the entrypoint of the image and `args` replaces its arguments](https://kubernetes.io/docs/tasks/inject-data-application/define-command-argument-container/).

**[Container image](https://kubernetes.io/docs/concepts/containers/images/)**: it's built from a `Dockerfile`, and the registry at the start of its name is where a push sends it. [Podman](https://docs.podman.io/en/latest/) takes the same arguments as [Docker](https://docs.docker.com/reference/cli/docker/).

**[Job](https://kubernetes.io/docs/concepts/workloads/controllers/job/)**: it runs pods until enough of them succeed. `completions` is how many must succeed, `parallelism` is how many run at a time, and `backoffLimit` is how many retries it accepts. A [CronJob](https://kubernetes.io/docs/concepts/workloads/controllers/cron-jobs/) creates a Job on a schedule.

**[DaemonSet](https://kubernetes.io/docs/concepts/workloads/controllers/daemonset/)**: it runs one pod per node. A **[StatefulSet](https://kubernetes.io/docs/concepts/workloads/controllers/statefulset/)** gives each replica a stable name (`web-0`, `web-1`) and its own volume.

**[Init container](https://kubernetes.io/docs/concepts/workloads/pods/init-containers/)**: it runs to completion before the app starts, such as writing a file into a volume that both share. That volume is an [`emptyDir`](https://kubernetes.io/docs/concepts/storage/volumes/#emptydir), which lives as long as the pod.

**[Sidecar](https://kubernetes.io/docs/concepts/workloads/pods/sidecar-containers/)**: it runs next to the app for the pod's whole life, and the native form is an init container with `restartPolicy: Always`. A sidecar that runs `tail -f` on a log file puts it in `kubectl logs`, the [streaming sidecar](https://kubernetes.io/docs/concepts/cluster-administration/logging/#streaming-sidecar-container) pattern.

**[PersistentVolumeClaim](https://kubernetes.io/docs/concepts/storage/persistent-volumes/)**: it asks for storage that outlives the pod, and it binds to a PersistentVolume with a matching size, access mode, and class. A claim without a class gets the [default StorageClass](https://kubernetes.io/docs/concepts/storage/persistent-volumes/#class-1) when the cluster has one, and then it never binds to a volume without a class.

**[StorageClass](https://kubernetes.io/docs/concepts/storage/storage-classes/)**: it names the provisioner that creates volumes on demand, so nobody creates the PersistentVolume by hand. When the provisioner doesn't exist yet, the claim stays `Pending`.

**Draw It For Me**

```{animation} /_static/2026/2026-12-22/ckad-revision-build/
Animated revision of the Application Design and Build domain, with the pod, the image, or the volume in the middle and a box with what to remember below. A pod is one or more containers on the same node, with the same network and volumes. In a container, command replaces the entrypoint of the image, and args replaces its arguments. The registry at the start of the image name is where a push sends it. completions is how many pods must succeed, and parallelism is how many run at a time. A DaemonSet runs one pod per node, and a StatefulSet gives each replica a name and a volume. An init container runs to completion before the application starts. A sidecar runs next to the application, and this one puts a log file in kubectl logs. A claim binds to a volume with a matching size, access mode, and class. A StorageClass names the provisioner that creates the volume when a claim asks for it.
```

**» Task: Create a pod with a given container name**

`kubectl run` names the container after the pod, so a different container name means generating the YAML and editing it. What comes after `--` goes to `args`, and with `--command` it goes to `command`.

```bash
# print the YAML instead of creating
export x="--dry-run=client -o yaml"

# pod YAML, the container is named web
k run web --image=nginx:1.27 $x > web.yaml

# rename the container under spec.containers, then create the pod
vim web.yaml
k apply -f web.yaml

# pod that runs sleep 3600 as args
k run busy --image=busybox $x -- sleep 3600

# pod that runs a shell command as command
k run busy --image=busybox $x --command -- sh -c 'touch /tmp/ready && sleep 1d'
```

**» Task: Run a Job a set number of times, some in parallel**

`completions`, `parallelism`, `backoffLimit`, and the label of the Job's pods have no flag. Generate the Job into the file the question names, add them there, and apply it.

```bash
# Job YAML with a shell command
k create job report -n batch --image=busybox:1.36 $x -- sh -c 'sleep 2 && echo done' > /opt/job.yaml

# add completions: 3 and parallelism: 2 under spec, and the pod label under spec.template.metadata.labels
vim /opt/job.yaml
k apply -f /opt/job.yaml

# at most 2 pods run at a time, and COMPLETIONS ends at 3/3
k get job,pod -n batch

# the Events list every pod the Job created
k describe job report -n batch

# CronJob YAML that runs every 5 minutes
k create cronjob hello --image=busybox --schedule="*/5 * * * *" $x -- date > cj.yaml

# run a CronJob once to test it
k create job hello-now --from=cronjob/hello
```

**» Task: Build an image with Docker and Podman, push it, and run it**

The question points to a directory with a `Dockerfile` and usually asks for a change first, such as an `ENV` line. Build from that directory with the full name of the image, then push the same name. Both tools need `sudo` when the task says to run them as root.

```bash
# change the line the question asks for, such as ENV APP_ID=1234
vim /opt/image/Dockerfile

# build from the Dockerfile's directory, tagged with the registry name, then push
cd /opt/image
sudo docker build -t registry.example.com:5000/app:v1-docker .
sudo docker push registry.example.com:5000/app:v1-docker

# the same with Podman
sudo podman build -t registry.example.com:5000/app:v1-podman .
sudo podman push registry.example.com:5000/app:v1-podman

# container running in the background, then its logs into a file
sudo podman run -d --name app registry.example.com:5000/app:v1-podman
sudo podman logs app > /opt/app.log

# export to a tar file, in OCI format when the question asks for it
sudo podman save registry.example.com:5000/app:v1-podman -o /opt/app.tar
sudo podman save --format oci-archive registry.example.com:5000/app:v1-podman -o /opt/app-oci.tar
```

**» Task: Add an init container and a log sidecar to a Deployment**

Edit a copy of the file the question gives. Add the volumes, put both containers under `initContainers`, and mount each volume in the two containers that share it. The blocks to copy are in [Init containers in use](https://kubernetes.io/docs/concepts/workloads/pods/init-containers/#init-containers-in-use) and [Sidecar example](https://kubernetes.io/docs/concepts/workloads/pods/sidecar-containers/#sidecar-example).

```bash
# keep the file the question gives, edit a copy
cp /opt/web.yaml /opt/web-new.yaml
vim /opt/web-new.yaml

# apply, STATUS shows Init while the init containers run, then READY 2/2 with the sidecar
k apply -f /opt/web-new.yaml
k get pod -l app=web

# the page the init container wrote, from a throwaway pod
k get pod -l app=web -o wide
k run tmp --image=nginx:alpine --rm -i --restart=Never -- curl -s <pod-ip>

# the log file, streamed by the sidecar
k logs deploy/web -c log-tail
```

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: web
spec:
  replicas: 1
  selector:
    matchLabels:
      app: web
  template:
    metadata:
      labels:
        app: web
    spec:
      volumes:
        - name: html
          emptyDir: {}                                # lives as long as the pod
        - name: logs
          emptyDir: {}
      initContainers:
        - name: init-html
          image: busybox:1.36
          command: ["sh", "-c", "echo 'hello' > /html/index.html"]   # must finish before the app starts
          volumeMounts:
            - name: html
              mountPath: /html
        - name: log-tail
          image: busybox:1.36
          restartPolicy: Always                       # native sidecar, keeps running with the app
          command: ["sh", "-c", "tail -F /var/log/nginx/access.log"]
          volumeMounts:
            - name: logs
              mountPath: /var/log/nginx
      containers:
        - name: nginx
          image: nginx:1.27
          volumeMounts:
            - name: html
              mountPath: /usr/share/nginx/html        # serves the file the init container wrote
            - name: logs
              mountPath: /var/log/nginx               # same volume, the sidecar reads the log
```

**» Task: Mount a PersistentVolume in a Deployment**

The volume and the claim have no `create` command, so copy them from [Configure a Pod to Use a PersistentVolume for Storage](https://kubernetes.io/docs/tutorials/configuration/configure-persistent-volume-storage/) and change the names, the size, and the access mode. When the question says they have no class, set `storageClassName: ""` on both.

```yaml
apiVersion: v1
kind: PersistentVolume
metadata:
  name: data-pv
spec:
  capacity:
    storage: 2Gi
  accessModes: ["ReadWriteOnce"]
  storageClassName: ""                     # no class, binds only to a claim with no class
  hostPath:
    path: /mnt/data
---
apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: data-pvc
  namespace: shop
spec:
  accessModes: ["ReadWriteOnce"]           # same as the PV
  storageClassName: ""
  resources:
    requests:
      storage: 2Gi                         # at most the PV's capacity
```

```bash
# both must show Bound
k get pv,pvc -n shop

# Deployment YAML, then add the volume and the volumeMount
k create deployment files -n shop --image=httpd:2.4-alpine $x > files.yaml
vim files.yaml

# the mount path shows under Mounts
k describe pod -n shop -l app=files | grep -A2 Mounts
```

The Deployment's pod template gets the claim as a volume and mounts it.

```yaml
    spec:
      volumes:
        - name: data
          persistentVolumeClaim:
            claimName: data-pvc
      containers:
        - name: httpd
          image: httpd:2.4-alpine
          volumeMounts:
            - name: data
              mountPath: /tmp/project-data
```

**» Task: Create a StorageClass and a claim that waits for it**

Copy the example from [Storage Classes](https://kubernetes.io/docs/concepts/storage/storage-classes/), change the name and the provisioner, and use that name in the claim. If the claim stays `Pending`, the question may ask for the event message as proof.

```yaml
apiVersion: storage.k8s.io/v1
kind: StorageClass
metadata:
  name: retain-sc
provisioner: example.com/retainer          # the provisioner the question names
reclaimPolicy: Retain                      # Delete is the default
---
apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: big-claim
  namespace: shop
spec:
  storageClassName: retain-sc
  accessModes: ["ReadWriteOnce"]
  resources:
    requests:
      storage: 3Gi
```

```bash
# Pending, the reason is in the Events
k describe pvc big-claim -n shop | grep -A4 Events

# only the event message, into the file the question names
k get events -n shop --field-selector involvedObject.name=big-claim -o jsonpath='{.items[*].message}' > /opt/pvc-reason
```

**» Task: Run one pod per node, or replicas with stable names**

A DaemonSet has no `create` command, so generate a Deployment and change the kind. For a StatefulSet, copy its [Components example](https://kubernetes.io/docs/concepts/workloads/controllers/statefulset/#components), which already brings the headless Service.

```bash
# start from a Deployment
k create deployment agent --image=nginx $x > ds.yaml

# change to kind: DaemonSet, delete replicas, strategy, and status
vim ds.yaml
```

:::{dropdown} Exam Cue
| Exam cue | What to remember |
| --- | --- |
| Container name different from the pod | Generate with `kubectl run ... $x`, edit `containers[].name` |
| `kubectl run` command or args | `-- sleep 3600` sets args, `--command -- sleep 3600` sets command |
| Run N times, M at once | `completions: N`, `parallelism: M`, no flag for either |
| Label on the Job's pods | `spec.template.metadata.labels` |
| Job retries | `backoffLimit`, 6 by default |
| Test a CronJob now | `kubectl create job x --from=cronjob/hello` |
| Build, push, run with Podman | `podman build -t`, `podman push`, `podman run -d --name` |
| Native sidecar | Init container with `restartPolicy: Always` |
| Share files between containers | A shared `emptyDir` volume |
| PV and PVC with no class | `storageClassName: ""` on both |
| PVC stuck in `Pending` | No PV matches size, access mode, or class, or the provisioner doesn't exist |
| Event message of a resource | `kubectl get events --field-selector involvedObject.name=<name>` |
| DaemonSet | Generated Deployment, `kind: DaemonSet`, no `replicas`, `strategy`, `status` |
| StatefulSet | Copy the StatefulSet page's Components example |
:::


(ckad-deployment)=
## Application Deployment (20%)

> *Deployments Roll Out by Replacing ReplicaSets, and Labels Do Canaries*

Application deployment is getting a new version into the cluster and back out if it fails.

**[Deployment](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/)**: it keeps a number of replicas running. Each change in its pod template creates a new ReplicaSet and keeps the old one as a revision, so a rollback is one command. The pod template is the `metadata` and the `spec` of a pod, and the selector must match its labels.

**[RollingUpdate](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/#rolling-update-deployment)**: it's the default strategy, which replaces pods gradually within `maxSurge` and `maxUnavailable` (25% each by default). **[Recreate](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/#recreate-deployment)** stops every old pod before starting new ones, with downtime.

**Blue/green**: it runs two Deployments and switches the Service selector from one to the other at once. A **[canary](https://kubernetes.io/docs/concepts/workloads/management/#canary-deployments)** runs a second Deployment whose pods carry the label the Service selects, so traffic splits by replica count.

[Helm](https://helm.sh/docs/) installs packaged applications as charts. Each install is a release with its own revisions, and the values change what the chart creates. [Kustomize](https://kubernetes.io/docs/tasks/manage-kubernetes-objects/kustomization/) has no packages or templates. It patches plain YAML through a `kustomization.yaml`, and it's built into kubectl.

**Draw It For Me**

```{animation} /_static/2026/2026-12-22/ckad-revision-deployment/
Animated revision of the Application Deployment domain, with the Deployment or the Service on the left, the pods or the result on the right, and a box with what to remember below. Each change in the pod template creates a new ReplicaSet, and the old one stays as a revision. The pod template is the metadata and spec of a pod, and the selector must match its labels. RollingUpdate replaces the pods gradually, and Recreate stops all of them first. Blue/green runs two Deployments and switches the selector of the Service at once. A canary shares the label that the Service selects, so traffic splits by replica count. Helm installs a chart as a release, and each change is a new revision. Kustomize has no templates. An overlay patches the YAML of the base.
```

**» Task: Update the image and record why**

`kubectl set image` needs the container name, so read it first. The strategy has no flag, so change `spec.strategy` with `kubectl edit deployment web`, and delete the `rollingUpdate` block when switching to `Recreate`.

```bash
# container names, needed by set image
k get deploy web -o jsonpath='{.spec.template.spec.containers[*].name}'

# change the container's image, which starts a rollout
k set image deployment/web nginx=nginx:1.28

# record the reason, shown in rollout history
k annotate deployment/web kubernetes.io/change-cause="nginx 1.28"

# wait until the rollout finishes
k rollout status deployment/web

# new pods with the same spec, and the replica count
k rollout restart deployment/web
k scale deployment/web --replicas=5
```

**» Task: Find the broken revision, roll back, and say what went wrong**

A rollout that never comes online leaves a new ReplicaSet whose pods don't start, usually in `ImagePullBackOff` from a typo in the image. Compare the image of each ReplicaSet, read the error to report in the pod's events, and undo the rollout.

```bash
# revisions, CHANGE-CAUSE is empty unless someone annotated it
k rollout history deploy api -n shop

# image of each revision's ReplicaSet
k get rs -n shop -o wide | grep api

# the pod that doesn't start, and why
k get pod -n shop | grep api
k describe pod <api-pod> -n shop | grep -iE 'image|error'

# what a revision ran
k rollout history deploy api -n shop --revision=3

# back to the previous revision, or to a specific one
k rollout undo deploy api -n shop
k rollout undo deploy api -n shop --to-revision=2

# READY back at the desired count
k get deploy api -n shop
```

**» Task: Turn a single pod into a Deployment**

Generate a Deployment and paste the pod's labels and `spec` under `template`. Then make the selector match those labels, and add extra fields, such as a security context, to the container.

```bash
# Deployment skeleton with the name, namespace, and replicas the question asks for
k create deployment api -n shop --image=placeholder --replicas=3 $x > /opt/api-deploy.yaml

# the pod's YAML, from the cluster or from the file the question gives
k get pod api -n shop -o yaml > api-pod.yaml

# paste the pod's labels and spec under template, then create
vim /opt/api-deploy.yaml
k apply -f /opt/api-deploy.yaml

# delete the single pod once the replicas run
k delete pod api -n shop --force --grace-period=0
```

In Vim, `:set shiftwidth=2` and `Shift+v` with `>` indent a pasted block, as in [Vim for Kubernetes Certification Exams](/blog/2026/2026-07-15-vim-kubernetes-exams.md).

```yaml
spec:
  replicas: 3
  selector:
    matchLabels:
      id: api                              # must match the template labels
  template:
    metadata:
      labels:
        id: api                            # the pod's labels
    spec:                                  # the pod's spec, as it was
      containers:
        - name: api
          image: nginx:1.27
          securityContext:
            allowPrivilegeEscalation: false
            privileged: false
```

**» Task: Move a pod to another namespace**

A pod can't change namespace, so export it, change `metadata.namespace`, and create it again. Delete `status`, `uid`, `resourceVersion`, `creationTimestamp`, and `nodeName`, plus the `kube-api-access` volume and its mount, which the new pod gets back on its own.

```bash
# find the pod by a label or annotation the question mentions
k get pod -n old -o yaml | grep -B5 -A5 my-shop

# export, clean, change the namespace, create
k get pod web-3 -n old -o yaml > web-3.yaml
vim web-3.yaml
k apply -f web-3.yaml

# delete the original once the copy runs
k delete pod web-3 -n old --force --grace-period=0
```

**» Task: Label and annotate pods selected by label**

`kubectl label` and `kubectl annotate` take a label selector, including the set-based form for "this or that".

```bash
# current labels
k get pod -n shop --show-labels

# new label on every pod with type=worker or type=runner
k label pod -n shop -l 'type in (worker,runner)' protected=true

# annotation on every pod that now has the label
k annotate pod -n shop -l protected=true protected="do not delete this pod"
```

**» Task: Release with blue/green or a canary**

For blue/green, create the second Deployment and change the selector of the Service. For a canary, give its pods the label that the Service selects and another one to tell them apart, and choose the replicas from the percentage, such as 4 old pods and 1 new pod for about 20%.

```bash
# green Deployment, its pods get app=web-green
k create deployment web-green --image=nginx:1.28 --replicas=3

# blue/green, point the Service at green and all traffic switches at once
k set selector service web app=web-green

# canary Deployment YAML
k create deployment web-canary --image=nginx:1.28 --replicas=1 $x > canary.yaml

# set selector and pod labels to app: web plus track: canary
vim canary.yaml

# 4 old and 1 canary, about 20% of the traffic
k scale deployment web --replicas=4

# Endpoints lists pods from both versions
k describe service web
```

**» Task: Manage Helm releases**

A typical question removes one release, upgrades another, installs a third with a custom value, and cleans up a release stuck in `pending-install`. `helm show values` has the name of the value.

```bash
# releases of the namespace, with their status and chart version
helm ls -n web

# remove a release
helm uninstall old-api -n web

# newer chart versions, then upgrade to the latest, or to one with --version
helm repo update
helm search repo repo/nginx --versions
helm upgrade api repo/nginx -n web

# find the value name, then install with it
helm show values repo/apache | grep -i replica
helm install site repo/apache -n web --set replicaCount=2

# a broken release, then delete it
helm ls -n web --pending
helm uninstall stuck-app -n web

# revisions and rollback
helm history api -n web
helm rollback api 1 -n web
```

**» Task: Apply a Kustomize overlay**

Nothing generates the `kustomization.yaml`, so write it or copy it from [Declarative Management of Kubernetes Objects Using Kustomize](https://kubernetes.io/docs/tasks/manage-kubernetes-objects/kustomization/). Render the result before applying it.

```yaml
resources:
  - deployment.yaml
namespace: shop                  # set on every resource
images:
  - name: nginx
    newTag: "1.28"               # changes the tag without touching deployment.yaml
```

```bash
# render the manifests to check
k kustomize overlays/prod

# apply the kustomization
k apply -k overlays/prod
```

:::{dropdown} Exam Cue
| Exam cue | What to remember |
| --- | --- |
| Default strategy | `RollingUpdate`, `maxSurge` 25%, `maxUnavailable` 25% |
| Downtime strategy | `Recreate`, set with `kubectl edit` |
| Change the image | `kubectl set image deployment/web nginx=nginx:1.28` |
| Record why it changed | `kubectl annotate ... kubernetes.io/change-cause=...` |
| Image of each revision | `kubectl get rs -o wide` |
| Roll back | `kubectl rollout undo deployment/web --to-revision=N` |
| Pod into a Deployment | Generated Deployment, the pod's labels and spec under `template` |
| Move a pod between namespaces | Export, change the namespace, delete `status`, `uid`, `resourceVersion`, `nodeName` |
| Label pods by selector | `kubectl label pod -l 'type in (a,b)' key=value` |
| Blue/green | `kubectl set selector service web app=web-green` |
| Canary at about 20% | 4 old replicas and 1 new replica behind the same label |
| Find a chart value | `helm show values repo/chart \| grep` |
| Upgrade to a newer chart | `helm upgrade <release> repo/chart`, `--version` for a specific one |
| Release stuck in `pending-install` | `helm ls --pending`, then `helm uninstall` |
| Kustomize | `kubectl kustomize <dir>` to render, `kubectl apply -k <dir>` to apply |
:::


(ckad-environment)=
## Application Environment, Configuration and Security (25%)

> *Configuration Comes from ConfigMaps and Secrets, and Permissions from the ServiceAccount*

This domain is everything an application needs from the cluster besides the image, such as its configuration, credentials, permissions, resource budget, and security settings. It has the largest weight on the exam.

**[ConfigMap](https://kubernetes.io/docs/concepts/configuration/configmap/)**: it holds plain configuration. A **[Secret](https://kubernetes.io/docs/concepts/configuration/secret/)** holds credentials, base64 encoded. A container receives both in the same ways, as variables or as files.

As variables, `envFrom` keeps the key names, and `env` with `secretKeyRef` or `configMapKeyRef` gives one key another name. As a volume, each key becomes one file, so the key decides the file name. Files update when the object changes, and variables only on restart.

**[ServiceAccount](https://kubernetes.io/docs/concepts/security/service-accounts/)**: it's the identity of a pod in the API. Kubernetes no longer creates a token Secret for each one, but it can be created by hand with the annotation `kubernetes.io/service-account.name`.

**[Role and RoleBinding](https://kubernetes.io/docs/reference/access-authn-authz/rbac/)**: they give a ServiceAccount permissions in a namespace (ClusterRole and ClusterRoleBinding for the whole cluster). Every request goes through authentication, then authorization (RBAC), then [admission control](https://kubernetes.io/docs/reference/access-authn-authz/admission-controllers/), which can still change or reject it.

**[Requests and limits](https://kubernetes.io/docs/concepts/configuration/manage-resources-containers/)**: they set each container's budget. The request is what the scheduler reserves on the node, and the limit is the most that the container can use.

**[LimitRange](https://kubernetes.io/docs/concepts/policy/limit-range/)**: it sets defaults and bounds per container in a namespace. A **[ResourceQuota](https://kubernetes.io/docs/concepts/policy/resource-quotas/)** caps the namespace total. With a quota on CPU or memory, a pod that doesn't declare them is rejected, unless a LimitRange fills the defaults.

**[Security context](https://kubernetes.io/docs/tasks/configure-pod-container/security-context/)**: it sets the user, the group, and the privileges. A container-level setting overrides the pod-level one, and capabilities exist only in the container.

**[CustomResourceDefinition](https://kubernetes.io/docs/concepts/extend-kubernetes/api-extension/custom-resources/)** (CRD): it adds a new kind to the API, and an operator is a controller that acts on it.

**Draw It For Me**

```{animation} /_static/2026/2026-12-22/ckad-revision-environment/
Animated revision of the Application Environment, Configuration and Security domain, with the object on the left, the pod or the API that uses it on the right, and a box with what to remember below. A ConfigMap or a Secret reaches the container as variables or as files. envFrom keeps the names of the keys, and env gives one key another name. In a volume the key is the file name. Files follow a change, and variables wait for a restart. The ServiceAccount is the identity of a pod, and its token Secret is created by hand. A Role has the permissions, and a RoleBinding gives them to the ServiceAccount. Every request goes through authentication, then authorization, then admission. The request is what the scheduler reserves, and the limit is the most the container can use. With a quota on memory, a pod without requests is rejected, unless a LimitRange fills them. A setting of the container overrides the one of the pod. A CRD adds a kind to the API, and an operator acts on its objects.
```

**» Task: Create ConfigMaps and Secrets**

Both have `create` commands, with the values in the command, in a file, or in a file of variables. `kubectl set env` puts them into a Deployment as one variable per key, and `--keys` picks only one.

```bash
# ConfigMap from a literal and a file (key app.conf, its content as value)
k create configmap cfg --from-literal=MODE=prod --from-file=app.conf

# ConfigMap with one key per KEY=value line
k create configmap cfg2 --from-env-file=app.env

# Secret from literals
k create secret generic db --from-literal=user=admin --from-literal=password=s3cr3t

# Secret from a YAML file the question gives, in the namespace it asks for
k apply -f /opt/secret2.yaml -n shop

# TLS Secret from a certificate and key
k create secret tls web-tls --cert=tls.crt --key=tls.key

# decode one value of a Secret
k get secret db -o jsonpath='{.data.password}' | base64 -d

# every ConfigMap key as a variable in a Deployment
k set env deployment/web --from=configmap/cfg

# only one key of a Secret
k set env deployment/web --from=secret/db --keys=password
```

**» Task: Serve a file from a ConfigMap under a fixed name**

`--from-file=<key>=<path>` sets the key when it must differ from the original file name, such as `index.html` for nginx. Pods that mount a ConfigMap that doesn't exist stay in `ContainerCreating` with a `FailedMount` event until it does, and the event has the name to create.

```bash
# why the pods don't start
k describe pod -n shop -l app=site | grep -A2 FailedMount

# the key becomes the file name in the volume
k create configmap site-html -n shop --from-file=index.html=/opt/page.html

# restart instead of waiting for the retry
k rollout restart deploy site -n shop

# the page, from a throwaway pod
k run tmp --image=nginx:alpine --rm -i --restart=Never -- curl -s <pod-ip>
```

**» Task: Expose Secret keys as renamed variables and mount another Secret**

Write one `env` entry for each renamed key. The volume version is in [Using ConfigMaps as files from a Pod](https://kubernetes.io/docs/concepts/configuration/configmap/#using-configmaps-as-files-from-a-pod). A pod's `env` and `volumes` can't change in place, so save the edited YAML under the name the question gives and recreate the pod.

```bash
# edit a copy of the pod's YAML
cp /opt/api.yaml /opt/api-new.yaml
vim /opt/api-new.yaml

# delete and create in one step
k replace --force --grace-period=0 -f /opt/api-new.yaml

# check the variables and the mounted files
k exec api -n shop -- env | grep DB_
k exec api -n shop -- ls /tmp/secret2
```

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: api
  namespace: shop
spec:
  serviceAccountName: api                    # the pod's identity for RBAC
  securityContext:
    runAsUser: 1000                          # pod level, applies to all containers
  containers:
    - name: api
      image: api:1.0
      envFrom:
        - configMapRef:
            name: api-config                 # every key becomes a variable, same names
      env:
        - name: APP_MODE                     # variable name, different from the key
          valueFrom:
            configMapKeyRef:
              name: api-mode                 # a ConfigMap with a single key
              key: MODE                      # the key inside it
        - name: DB_USER
          valueFrom:
            secretKeyRef:
              name: db
              key: user                      # one key from a Secret
        - name: DB_PASS
          valueFrom:
            secretKeyRef:
              name: db
              key: password
      volumeMounts:
        - name: secret2
          mountPath: /tmp/secret2            # one file per key
        - name: tmp
          mountPath: /tmp/cache              # the only writable directory
      securityContext:
        readOnlyRootFilesystem: true         # the rest of the filesystem can't be written
        allowPrivilegeEscalation: false      # container level wins over pod level
        capabilities:
          add: ["NET_ADMIN"]                 # capabilities exist only at container level
  volumes:
    - name: secret2
      secret:
        secretName: secret2
    - name: tmp
      emptyDir: {}                           # scratch space for the read-only container
```

**» Task: Read a ServiceAccount's token from its Secret**

Find the Secret by its annotation, then decode the token. `kubectl describe` already shows it decoded.

```bash
# the Secret whose annotation names the ServiceAccount
k get secret -n shop -o yaml | grep -B8 'service-account.name: api'

# the token decoded, into the file the question names
k get secret api-token -n shop -o jsonpath='{.data.token}' | base64 -d > /opt/token
```

**» Task: Run a Deployment under a ServiceAccount with requests and limits**

`kubectl set` writes both the ServiceAccount and the resources into an existing Deployment, and `-c` picks the container.

```bash
# generate the Deployment, rename the container in the YAML if the question asks
k create deployment api -n shop --image=httpd:2.4-alpine --replicas=3 $x > api.yaml
k apply -f api.yaml

# the pods' identity, they restart with it
k set serviceaccount deployment/api api-sa -n shop

# requests and limits for one container
k set resources deployment/api -n shop -c=httpd --requests=memory=20Mi --limits=memory=50Mi

# requests and limits in a pod's YAML
k run web --image=nginx $x | k set resources --local -f - --limits=cpu=500m,memory=256Mi -o yaml > pod.yaml
```

**» Task: Give a ServiceAccount permissions**

All the objects have `create` commands. Create the ServiceAccount, the Role, and the RoleBinding, then test the permission with `kubectl auth can-i`.

```bash
# create the ServiceAccount
k create serviceaccount api -n shop

# Role that reads pods
k create role pod-reader --verb=get,list,watch --resource=pods -n shop

# bind the Role to the ServiceAccount
k create rolebinding api-read --role=pod-reader --serviceaccount=shop:api -n shop

# check the permission, answers yes or no
k auth can-i list pods --as=system:serviceaccount:shop:api -n shop

# short-lived token for the ServiceAccount
k create token api -n shop

# list the enabled admission plugins
grep admission /etc/kubernetes/manifests/kube-apiserver.yaml
```

**» Task: Harden the container's security context**

It has no flag, so copy the fields from [Configure a Security Context for a Pod or Container](https://kubernetes.io/docs/tasks/configure-pod-container/security-context/) or find them with `kubectl explain`. The pod YAML above has the usual ones, including a read-only root filesystem with one writable `emptyDir`.

```bash
# field names under the container's security context
k explain pod.spec.containers.securityContext

# a read-only root filesystem refuses writes outside the emptyDir
k exec api -n shop -- touch /test
```

**» Task: Limit a namespace with a quota or a LimitRange**

The quota has a `create` command. The LimitRange doesn't, so copy it from [Configure Default Memory Requests and Limits for a Namespace](https://kubernetes.io/docs/tasks/administer-cluster/manage-resources/memory-default-namespace/).

```bash
# quota for the namespace
k create quota shop-quota --hard=requests.cpu=2,requests.memory=4Gi,limits.memory=8Gi,pods=10 -n shop

# quota used versus hard
k describe quota -n shop
```

**» Task: Find and use a custom resource**

The CKAD only asks you to find and use them. List the kinds, read the fields with `kubectl explain`, and write the object like any other YAML.

```bash
# installed custom kinds
k get crd

# short name, group, and whether it's namespaced
k api-resources | grep -i crontab

# fields to fill in a custom object
k explain crontab.spec

# custom objects in every namespace
k get crontabs -A
```

:::{dropdown} Exam Cue
| Exam cue | What to remember |
| --- | --- |
| All keys as variables | `envFrom` with `configMapRef` or `secretRef`, names unchanged |
| One key as a variable, or a new name | `env.valueFrom.configMapKeyRef` or `secretKeyRef` |
| Inject into a Deployment fast | `kubectl set env deployment/web --from=configmap/cfg` |
| Config as files | A `configMap` or `secret` volume, one file per key |
| File name from a ConfigMap | The key, set with `--from-file=index.html=/path/page.html` |
| Pods in `ContainerCreating` with `FailedMount` | The ConfigMap or Secret they mount doesn't exist |
| Change `env` or volumes of a pod | `kubectl replace --force -f`, a pod can't change them in place |
| Read a Secret | `kubectl get secret db -o jsonpath='{.data.password}' \| base64 -d` |
| ServiceAccount token Secret | Annotation `kubernetes.io/service-account.name` |
| Pod identity | `serviceAccountName`, or `kubectl set serviceaccount` on a Deployment |
| Disable token mount | `automountServiceAccountToken: false` |
| Check a permission | `kubectl auth can-i <verb> <resource> --as=system:serviceaccount:<ns>:<sa>` |
| Requests and limits | `kubectl set resources -c <container>`, `--local` for a pod's YAML |
| Capabilities and `privileged` | Container level only |
| Pod versus container security context | The container wins |
| Read-only container with one writable directory | `readOnlyRootFilesystem: true` plus an `emptyDir` mounted on that directory |
| Defaults per container in a namespace | LimitRange, copied from the docs |
| Total per namespace | `kubectl create quota --hard=...` |
| Quota on CPU set, pod without requests | Rejected, unless a LimitRange sets defaults |
| Find custom resources | `kubectl get crd`, `kubectl api-resources` |
:::


(ckad-networking)=
## Services and Networking (20%)

> *Services Find Pods by Label, and NetworkPolicies Decide Who Talks*

Services and networking is how an application is reached, inside and outside the cluster, and who is allowed to reach it.

**[Service](https://kubernetes.io/docs/concepts/services-networking/service/)**: it gives a set of pods one stable name and IP, selected by label. `port` is the port of the Service, and `targetPort` is the port the container listens on. From another namespace, the name needs the namespace after it, as in `api-svc.shop`.

A Service selects pods, never the Deployment, so its selector must match the labels under the pod template. The IPs it found are in its [EndpointSlices](https://kubernetes.io/docs/concepts/services-networking/endpoint-slices/). When they are empty, the selector matches nothing.

**[ClusterIP](https://kubernetes.io/docs/concepts/services-networking/service/#type-clusterip)**: it's the default type and works only inside the cluster. **[NodePort](https://kubernetes.io/docs/concepts/services-networking/service/#type-nodeport)** opens a port from 30000 to 32767 on every node, whichever node runs the pod. It sits on top of the ClusterIP, so the cluster IP keeps working.

**[NetworkPolicy](https://kubernetes.io/docs/concepts/services-networking/network-policies/)**: it selects pods by label and lists the traffic allowed. Once a pod is selected for a direction, everything not listed in that direction is denied, DNS included.

In a rule, `podSelector` and `namespaceSelector` in the same `from` or `to` item mean AND, and in separate items they mean OR. A namespace is selected by name with the label `kubernetes.io/metadata.name`.

**[Ingress](https://kubernetes.io/docs/concepts/services-networking/ingress/)**: it routes HTTP by host and path to Services through an ingress controller. `pathType` is `Prefix` or `Exact`, and the class picks the controller.

**Draw It For Me**

```{animation} /_static/2026/2026-12-22/ckad-revision-networking/
Animated revision of the Services and Networking domain, with the client on the left, the Service or the policy in the middle, the pods on the right, and a box with what to remember below. A Service gives a set of pods one stable name and IP. A Service selects pods by label, and its EndpointSlices have the IPs that it found. ClusterIP works only inside the cluster, and NodePort opens a port on every node. Once a policy selects a pod, everything it doesn't list in that direction is denied. Selectors in the same item mean AND, and in separate items they mean OR. An Ingress routes HTTP by host and path to Services.
```

**» Task: Expose a pod and test the Service from inside the cluster**

`kubectl expose` copies the selector from the pod or Deployment, so it's faster than `kubectl create service`, which needs the selector fixed by hand. Test it with a throwaway pod, and save the answer or the logs where the question asks.

```bash
# pod with the label the question asks for
k run api -n shop --image=nginx:1.27 --labels=project=api

# ClusterIP Service on port 3333 to the container's port 80
k expose pod api -n shop --name=api-svc --port=3333 --target-port=80

# the endpoint is the pod IP, empty means the selector matches nothing
k get endpointslice -n shop

# response saved to a file, check it for a "pod tmp deleted" line at the end
k run tmp --image=nginx:alpine --rm -i --restart=Never -- curl -s api-svc.shop:3333 > /opt/svc-test.html

# the request shows in the pod's logs
k logs api -n shop > /opt/svc-test.log

# Deployment with a Service in front of it
k expose deployment web -n shop --name=web-svc --port=9999 --target-port=80
```

**» Task: Fix a Service that has no endpoints**

The usual causes are a selector that doesn't match the pod labels, or a `targetPort` the container doesn't listen on. Connect to a pod IP directly first. If it answers, the pods work and the Service is the problem.

```bash
# the Service times out
k run tmp -n shop --image=nginx:alpine --rm -i --restart=Never -- curl -m 5 api-svc:4444

# a pod IP answers, so the pods work
k get pod -n shop -o wide
k run tmp -n shop --image=nginx:alpine --rm -i --restart=Never -- curl -m 5 <pod-ip>

# Endpoints <none>, compare the selector with the pod labels
k describe service api-svc -n shop
k get pod -n shop --show-labels

# fix the selector, then the endpoints appear
k edit service api-svc -n shop
k get endpointslice -n shop
```

**» Task: Change a ClusterIP Service to NodePort on a fixed port**

`kubectl create service nodeport` takes `--node-port`, but an existing Service only changes with `kubectl edit`.

```bash
# set type: NodePort and nodePort: 30100 under the port
k edit service web -n shop

# PORT(S) shows 8080:30100/TCP
k get service web -n shop

# every node's INTERNAL-IP answers on the port
k get nodes -o wide
curl <node-internal-ip>:30100

# new NodePort Service with a fixed port, selector app=web
k create service nodeport web --tcp=80:8080 --node-port=30080 $x
```

**» Task: Restrict a Deployment's egress to one app, keeping DNS**

There's no `create` command, so copy the [NetworkPolicy resource](https://kubernetes.io/docs/concepts/services-networking/network-policies/#networkpolicy-resource) example and delete what the question doesn't ask for. Write DNS as a separate rule.

```yaml
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: frontend-egress
  namespace: shop
spec:
  podSelector:
    matchLabels:
      app: frontend                    # the pods this policy restricts
  policyTypes: ["Egress"]
  egress:
    - to:                              # rule 1, traffic to the api pods
        - podSelector:
            matchLabels:
              app: api
    - ports:                           # rule 2, a separate item, so OR with rule 1
        - port: 53
          protocol: UDP
        - port: 53
          protocol: TCP
    # writing ports: under rule 1 instead would mean api AND port 53, which blocks both
```

```bash
# the api still answers
k exec -n shop deploy/frontend -- wget -O- -T 5 api:2222

# anything else times out
k exec -n shop deploy/frontend -- wget -O- -T 5 www.example.com
```

**» Task: Route HTTP with an Ingress**

`kubectl create ingress` writes it in one line. A path ending in `*` becomes `pathType: Prefix`, otherwise `Exact`.

```bash
# ingress classes, the value for --class
k get ingressclass

# Ingress with Prefix /
k create ingress web --class=nginx --rule="shop.example.com/*=web:80"

# Ingress with a Prefix path and an Exact path
k create ingress api --class=nginx --rule="shop.example.com/api*=api:8080" --rule="shop.example.com/health=web:80"

# Ingress with TLS from a Secret
k create ingress web-tls --class=nginx --rule="shop.example.com/*=web:80,tls=web-tls"
```

:::{dropdown} Exam Cue
| Exam cue | What to remember |
| --- | --- |
| Expose a pod or Deployment | `kubectl expose <kind> <name> --name=<svc> --port=80 --target-port=8080` |
| `port` versus `targetPort` | The Service port versus the container port |
| Service in another namespace | `<service>.<namespace>`, or `<service>.<namespace>.svc.cluster.local` |
| Test a Service | `kubectl run tmp --image=nginx:alpine --rm -i --restart=Never -- curl -s <svc>:<port>` |
| Service with no endpoints | The selector doesn't match the pod template labels |
| ClusterIP to NodePort | `kubectl edit`, `type: NodePort` and `nodePort` under the port |
| Fixed nodePort | `kubectl create service nodeport web --tcp=80:8080 --node-port=30080` |
| NodePort range | 30000 to 32767 |
| NodePort reachable on | Every node, not only the one running the pod |
| LoadBalancer Service | `kubectl create service loadbalancer web-lb --tcp=80:8080` or `kubectl expose ... --type=LoadBalancer`, `EXTERNAL-IP` stays `<pending>` without a cloud provider |
| Egress policy | Allow UDP and TCP 53 in a separate rule, or DNS breaks |
| Same `to` or `from` item | AND |
| Separate items | OR |
| Default-deny ingress | `podSelector: {}` with `policyTypes: ["Ingress"]` and no rules |
| Namespace by name | `kubernetes.io/metadata.name` label |
| Ingress in one line | `kubectl create ingress <name> --class=<class> --rule="host/path*=svc:port"` |
| Ingress `pathType` | Path ending in `*` is `Prefix`, without it `Exact` |
:::


(ckad-observability)=
## Application Observability and Maintenance (15%)

> *Probes Tell Kubernetes When to Restart and When to Send Traffic*

Observability and maintenance is keeping an application healthy after it's deployed. That means probes so Kubernetes reacts to failures, logs and metrics to see what happens, debugging when a pod doesn't work, and manifests on API versions the cluster still serves.

**[Probes](https://kubernetes.io/docs/concepts/configuration/liveness-readiness-startup-probes/)**: they are checks the kubelet runs. A **liveness** probe restarts the container when it fails, a **readiness** probe stops the Service from sending traffic to the pod while it fails, and a **startup** probe holds the other two until the application has started.

A pod that is `Running` but `0/1` in `READY` is usually failing its readiness probe. The Service still lists it, marked as not ready, and a Service with no ready pod doesn't answer.

**[Logs](https://kubernetes.io/docs/concepts/cluster-administration/logging/)**: `kubectl logs` shows what a container writes to its output, and `--previous` shows the container that crashed. `kubectl top` shows CPU and memory, and needs the [metrics-server](https://kubernetes.io/docs/tasks/debug/debug-cluster/resource-metrics-pipeline/#metrics-server).

**[Ephemeral container](https://kubernetes.io/docs/concepts/workloads/pods/ephemeral-containers/)**: it's a temporary container added to a running pod for debugging, for images that have no shell. It can share the processes of the app.

**[Deprecated APIs](https://kubernetes.io/docs/reference/using-api/deprecation-guide/)**: old versions of an API are removed in later releases, so a manifest on an old `apiVersion` stops applying.

**Draw It For Me**

```{animation} /_static/2026/2026-12-22/ckad-revision-observability/
Animated revision of the Application Observability and Maintenance domain, with the pod and what checks it in the middle, the command or the field below, and a box with what to remember. Startup waits for the application, liveness restarts it, and readiness controls its traffic. A pod that is Running but 0/1 usually fails its readiness probe, and gets no traffic. kubectl logs shows the output of a container, and --previous the one that crashed. An ephemeral container gives you a shell in a pod whose image has none. Old API versions are removed in later releases, so an old manifest stops applying.
```

**» Task: Add a readiness or a liveness probe**

kubectl has no command for probes, so copy the block from [Configure Liveness, Readiness and Startup Probes](https://kubernetes.io/docs/tasks/configure-pod-container/configure-liveness-readiness-startup-probes/) and edit the check and the timings.

```yaml
readinessProbe:
  exec:
    command: ["sh", "-c", "cat /tmp/ready"]   # ready only when the file exists
  initialDelaySeconds: 5         # wait before the first check
  periodSeconds: 10              # 10s by default
livenessProbe:
  tcpSocket:
    port: 80                     # the container port must accept connections
  initialDelaySeconds: 10
  periodSeconds: 15
  failureThreshold: 3            # 3 by default, then the container restarts
startupProbe:
  httpGet:
    path: /healthz
    port: 8080
  failureThreshold: 30           # 30 x 10s gives a slow app five minutes to start
```

```bash
# pod that creates the file the readiness probe checks
k run ready --image=busybox:1.36 $x --command -- sh -c 'touch /tmp/ready && sleep 1d' > ready.yaml

# READY goes from 0/1 to 1/1 after the first successful check
k get pod ready

# probe settings as the kubelet sees them
k describe pod ready | grep -E 'Liveness|Readiness'
```

**» Task: Find why a Service stopped after a rollout**

The connection times out, and the pods are `Running` but not ready. A wrong probe port or path after a rollout is the usual cause, and the question asks for the reason in a file.

```bash
# Running but 0/1, and the Deployment shows 0/4
k get pod,deploy -n shop

# endpoints with Ready false
k describe endpointslice -n shop | grep -B2 -A6 Conditions

# fix the probe port or path, the Deployment rolls out new pods
k edit deploy web -n shop

# the reason, in the file the question names
echo "readinessProbe checked port 82 instead of 80" > /opt/ticket.txt
```

**» Task: Write a list or a status command into a file**

Some questions only ask for output in a file, or for a command someone else runs later. A script file runs in a new shell without the `k` alias, so it must say `kubectl`.

```bash
# the list, straight into the file
k get ns > /opt/namespaces

# a command that prints the pod's status, written with kubectl
echo 'kubectl -n shop get pod web -o jsonpath="{.status.phase}"' > /opt/pod-status.sh

# a command that shows whether every replica runs
echo 'kubectl -n shop get deployment web' > /opt/deploy-status.sh

# run it the way the question will
sh /opt/pod-status.sh
```

**» Task: Read logs and resource usage**

Use `-c` for one container and `--previous` for the one that crashed. When the question asks for the result in a file, redirect the command's output.

```bash
# logs of one container of the pod
k logs web -c app

# logs of the container that crashed
k logs web --previous

# last 50 lines of every container in one pod of the Deployment
k logs deploy/web --all-containers --tail=50

# pods by CPU, highest first
k top pod -n shop --sort-by=cpu

# the pod using the most memory
k top pod -A --sort-by=memory --no-headers | head -1
```

**» Task: Debug a pod that doesn't start**

`kubectl describe` and the events explain why a pod is `Pending`, in `ImagePullBackOff`, or in `CrashLoopBackOff`. When the image has no shell, use `kubectl debug` instead of `kubectl exec`.

```bash
# pod details, Events come last
k describe pod web | tail -20

# events, newest last
k get events -n shop --sort-by=.lastTimestamp

# shell in the container
k exec -it web -- sh

# ephemeral container that shares the app's processes
k debug -it web --image=busybox --target=app

# reach the Service from the terminal
k port-forward svc/web 8080:80
```

**» Task: Update a manifest to a current API version**

Find the current version, change `apiVersion`, and fix the fields that changed with it.

```bash
# current API version of a kind, in the APIVERSION column
k api-resources | grep -i ingress

# GROUP and VERSION of a kind
k explain ingress | head -3

# check whether the cluster still accepts it
k apply -f old.yaml --dry-run=server

# rewrite to a new version, plugin only if installed
k convert -f old.yaml --output-version networking.k8s.io/v1
```

:::{dropdown} Exam Cue
| Exam cue | What to remember |
| --- | --- |
| Restart a stuck container | Liveness probe |
| Stop traffic while not ready | Readiness probe |
| Slow startup | Startup probe |
| Probe types | `httpGet`, `tcpSocket`, `exec`, `grpc` |
| Probe defaults | `periodSeconds` 10, `failureThreshold` 3, `timeoutSeconds` 1 |
| `Running` but `0/1` | The readiness probe fails, check its port or path |
| Endpoints not ready | `kubectl describe endpointslice`, `Ready: false` |
| Command written into a file | `kubectl`, the `k` alias doesn't exist in a script |
| Logs of a crashed container | `kubectl logs <pod> --previous` |
| Logs of one container | `kubectl logs <pod> -c <container>` |
| Pod with the most CPU | `kubectl top pod --sort-by=cpu`, needs metrics-server |
| `Pending` | No node fits, check requests, taints, and PVCs |
| `ImagePullBackOff` | Wrong image name, tag, or registry credentials |
| `CrashLoopBackOff` | The container keeps exiting, check `logs --previous` |
| Debug an image without a shell | `kubectl debug -it <pod> --image=busybox --target=<container>` |
| Current API version of a kind | `kubectl api-resources` or `kubectl explain` |
| Validate an old manifest | `kubectl apply -f old.yaml --dry-run=server` |
:::


(ckad-cli-cheatsheet)=
## Extra: kubectl Exam Workflow Cheatsheet

The commands that save time in every question, whatever the domain:

```bash
# connect to the instance each question names, then exit back to the main terminal
ssh <instance>

# default namespace, stop typing -n
k config set-context --current --namespace=shop

# print YAML, as in k run web --image=nginx $x > pod.yaml
export x="--dry-run=client -o yaml"

# delete at once, as in k delete pod web $now
export now="--force --grace-period=0"

# field names without opening the docs
k explain pod.spec.containers --recursive | less

# back up before changing
k get pod web -o yaml > web.yaml

# edit, an immutable field saves a copy in /tmp
k edit pod web

# recreate the pod from that copy
k replace --force -f /tmp/kubectl-edit-123.yaml

# throwaway pod for tests
k run tmp --image=nginx:alpine --rm -i --restart=Never -- curl -s <svc>:<port>

# run a command in any pod of a Deployment
k exec deploy/web -- env

# answer into a file
k get pods -o jsonpath='{.items[*].metadata.name}' > /opt/pods.txt

# name and image of each pod
k get pods -o custom-columns=NAME:.metadata.name,IMAGE:.spec.containers[0].image
```

The kinds without a `create` command, and where to copy them from:

| Kind | Fastest path |
| --- | --- |
| DaemonSet | `kubectl create deployment ... $x`, then `kind: DaemonSet` without `replicas`, `strategy`, `status` |
| StatefulSet | [StatefulSet Components example](https://kubernetes.io/docs/concepts/workloads/controllers/statefulset/#components) |
| PersistentVolume and PVC | [Configure a Pod to Use a PersistentVolume for Storage](https://kubernetes.io/docs/tutorials/configuration/configure-persistent-volume-storage/) |
| StorageClass | [Storage Classes](https://kubernetes.io/docs/concepts/storage/storage-classes/) |
| Sidecar container | [Sidecar Containers example](https://kubernetes.io/docs/concepts/workloads/pods/sidecar-containers/) |
| Security context | [Configure a Security Context for a Pod or Container](https://kubernetes.io/docs/tasks/configure-pod-container/security-context/) |
| LimitRange | [Configure Default Memory Requests and Limits for a Namespace](https://kubernetes.io/docs/tasks/administer-cluster/manage-resources/memory-default-namespace/) |
| NetworkPolicy | [NetworkPolicy resource example](https://kubernetes.io/docs/concepts/services-networking/network-policies/#networkpolicy-resource) |
| Probes | [Configure Liveness, Readiness and Startup Probes](https://kubernetes.io/docs/tasks/configure-pod-container/configure-liveness-readiness-startup-probes/) |
| Kustomization | [Declarative Management of Kubernetes Objects Using Kustomize](https://kubernetes.io/docs/tasks/manage-kubernetes-objects/kustomization/) |

## References

- [Certified Kubernetes Application Developer (CKAD) (Linux Foundation)](https://training.linuxfoundation.org/certification/certified-kubernetes-application-developer-ckad/)
- [Certified Kubernetes Application Developer (CKAD) (KodeKloud)](https://notes.kodekloud.com/docs/Certified-Kubernetes-Application-Developer-CKAD/index)
- [Ultimate CKAD Mock Exam Series (KodeKloud)](https://notes.kodekloud.com/docs/Ultimate-Certified-Kubernetes-Application-Developer-CKAD-Mock-Exam-Series/index)
- [KodeKloud Notes MCP Server (KodeKloud)](https://notes.kodekloud.com/mcp)
- [kubectl Quick Reference (Kubernetes)](https://kubernetes.io/docs/reference/kubectl/quick-reference/)
- [kubectl create (Kubernetes)](https://kubernetes.io/docs/reference/kubectl/generated/kubectl_create/)
- [Jobs (Kubernetes)](https://kubernetes.io/docs/concepts/workloads/controllers/job/)
- [Init Containers (Kubernetes)](https://kubernetes.io/docs/concepts/workloads/pods/init-containers/)
- [Sidecar Containers (Kubernetes)](https://kubernetes.io/docs/concepts/workloads/pods/sidecar-containers/)
- [Logging Architecture (Kubernetes)](https://kubernetes.io/docs/concepts/cluster-administration/logging/)
- [Persistent Volumes (Kubernetes)](https://kubernetes.io/docs/concepts/storage/persistent-volumes/)
- [Configure a Pod to Use a PersistentVolume for Storage (Kubernetes)](https://kubernetes.io/docs/tutorials/configuration/configure-persistent-volume-storage/)
- [Storage Classes (Kubernetes)](https://kubernetes.io/docs/concepts/storage/storage-classes/)
- [StatefulSets (Kubernetes)](https://kubernetes.io/docs/concepts/workloads/controllers/statefulset/)
- [Deployments (Kubernetes)](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/)
- [Labels and Selectors (Kubernetes)](https://kubernetes.io/docs/concepts/overview/working-with-objects/labels/)
- [Helm Documentation (Helm)](https://helm.sh/docs/)
- [Declarative Management of Kubernetes Objects Using Kustomize (Kubernetes)](https://kubernetes.io/docs/tasks/manage-kubernetes-objects/kustomization/)
- [ConfigMaps (Kubernetes)](https://kubernetes.io/docs/concepts/configuration/configmap/)
- [Secrets (Kubernetes)](https://kubernetes.io/docs/concepts/configuration/secret/)
- [Service Accounts (Kubernetes)](https://kubernetes.io/docs/concepts/security/service-accounts/)
- [Configure a Security Context for a Pod or Container (Kubernetes)](https://kubernetes.io/docs/tasks/configure-pod-container/security-context/)
- [Resource Quotas (Kubernetes)](https://kubernetes.io/docs/concepts/policy/resource-quotas/)
- [Configure Default Memory Requests and Limits for a Namespace (Kubernetes)](https://kubernetes.io/docs/tasks/administer-cluster/manage-resources/memory-default-namespace/)
- [Debug Services (Kubernetes)](https://kubernetes.io/docs/tasks/debug/debug-application/debug-service/)
- [Network Policies (Kubernetes)](https://kubernetes.io/docs/concepts/services-networking/network-policies/)
- [Ingress (Kubernetes)](https://kubernetes.io/docs/concepts/services-networking/ingress/)
- [Configure Liveness, Readiness and Startup Probes (Kubernetes)](https://kubernetes.io/docs/tasks/configure-pod-container/configure-liveness-readiness-startup-probes/)
- [Deprecated API Migration Guide (Kubernetes)](https://kubernetes.io/docs/reference/using-api/deprecation-guide/)

```{raw} html
<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@graph": [
    {
      "@type": "BlogPosting",
      "headline": "CKAD Exam Revision: Certified Kubernetes Application Developer",
      "description": "My revision notes for the Certified Kubernetes Application Developer (CKAD) exam, with the theory behind each type of task and the fastest kubectl command or documentation example to solve it.",
      "datePublished": "2026-12-22",
      "inLanguage": "en",
      "url": "https://carlosneto.dev/blog/2026/2026-12-22-ckad-revision/",
      "mainEntityOfPage": "https://carlosneto.dev/blog/2026/2026-12-22-ckad-revision/",
      "image": "https://carlosneto.dev/_static/2026/2026-12-22/ckad-revision-build/step-1.webp",
      "keywords": ["Kubernetes", "CKAD", "Certified Kubernetes Application Developer", "kubectl", "Certification"],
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
        {"@type": "ListItem", "position": 3, "name": "CKAD Exam Revision: Certified Kubernetes Application Developer"}
      ]
    }
  ]
}
</script>
```
