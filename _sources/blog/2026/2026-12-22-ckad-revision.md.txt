---
tags: kubernetes, cncf, certification, exam-revision
date: "2026-12-22"
category: Kubernetes
author: Carlos Neto
title: "CKAD Revision: The Certified Kubernetes Application Developer Exam, Domain by Domain"
description: "My revision notes for the Certified Kubernetes Application Developer (CKAD) exam, one section per domain, with the fastest kubectl command or documentation example for each task."
myst:
  html_meta:
    description: "My revision notes for the Certified Kubernetes Application Developer (CKAD) exam, one section per domain, with the fastest kubectl command or documentation example for each task."
og:title: "CKAD Revision: The Certified Kubernetes Application Developer Exam, Domain by Domain"
og:description: "My revision notes for the Certified Kubernetes Application Developer (CKAD) exam, one section per domain, with the fastest kubectl command or documentation example for each task."
---

*__Publication Date:__ 2026/12/22*

---

# CKAD Revision: The Certified Kubernetes Application Developer Exam, Domain by Domain

This blog post covers my revision for the Certified Kubernetes Application Developer (CKAD) exam, with a one-line summary of what each resource is and the fastest kubectl command or documentation example to create it, plus each domain's key takeaways, an animated diagram, a cheat sheet of exam cues, and the questions and answers that came up while I studied.

```{toc}
```

(ckad-design-build)=
## Application Design and Build (20%)

> *Generate the YAML with kubectl, Then Edit What Has No Flag*

A [Deployment](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/) runs stateless replicas, a [Job](https://kubernetes.io/docs/concepts/workloads/controllers/job/) runs until it succeeds, and a [CronJob](https://kubernetes.io/docs/concepts/workloads/controllers/cron-jobs/) creates Jobs on a schedule. All three have a `create` command, a pod comes from `kubectl run`, and `--dry-run=client -o yaml` prints the YAML instead of creating. Fields without a flag, such as a Job's `completions`, `parallelism`, and `backoffLimit`, go into the generated file.

```bash
export x="--dry-run=client -o yaml"                     # print the YAML instead of creating
kubectl run web --image=nginx $x > pod.yaml             # edit pod.yaml, then kubectl apply -f pod.yaml
kubectl run busy --image=busybox $x -- sleep 3600       # after --, it sets args
kubectl run busy --image=busybox $x --command -- sleep 3600   # with --command, it sets command
kubectl create deployment web --image=nginx:1.27 --replicas=3 --port=80 $x > web.yaml   # container named nginx
kubectl create job pi --image=busybox $x -- sh -c 'echo done' > job.yaml   # add completions, parallelism, backoffLimit
kubectl create cronjob hello --image=busybox --schedule="*/5 * * * *" $x -- date > cj.yaml
kubectl create job hello-now --from=cronjob/hello        # run a CronJob once to test it
```

A [DaemonSet](https://kubernetes.io/docs/concepts/workloads/controllers/daemonset/) runs one pod per node and has no `create` command. The fastest path is a generated Deployment with the kind changed.

```bash
kubectl create deployment agent --image=nginx $x > ds.yaml
vim ds.yaml                                              # kind: DaemonSet, delete replicas, strategy, and status
```

A [StatefulSet](https://kubernetes.io/docs/concepts/workloads/controllers/statefulset/) gives each replica a stable name (`web-0`, `web-1`) and its own volume through `volumeClaimTemplates`. It has no `create` command either. Copy the [Components example](https://kubernetes.io/docs/concepts/workloads/controllers/statefulset/#components), which already brings the headless Service, and change the name, labels, image, replicas, and `storageClassName`.

An `emptyDir` volume lives as long as the pod and shares files between its containers. A [PersistentVolumeClaim](https://kubernetes.io/docs/concepts/storage/persistent-volumes/) asks for storage that outlives the pod, bound to a PersistentVolume made by hand or by a StorageClass. Neither has a `create` command, so copy the PV, PVC, and pod from [Configure a Pod to Use a PersistentVolume for Storage](https://kubernetes.io/docs/tasks/configure-pod-container/configure-persistent-volume-storage/) and edit the size, `accessModes`, and `storageClassName`.

```bash
kubectl get pv,pvc                                       # STATUS Bound means the claim found a volume
kubectl get storageclass                                 # (default) is used when the PVC sets no class
```

A pod can hold more than one container, sharing the network and volumes. An [init container](https://kubernetes.io/docs/concepts/workloads/pods/init-containers/) runs to completion before the app starts, such as waiting for a database. A [sidecar](https://kubernetes.io/docs/concepts/workloads/pods/sidecar-containers/) runs next to the app for its whole life, such as a log shipper. Generate the pod with `kubectl run`, then copy the container block and edit it into this.

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: web
spec:
  initContainers:
    - name: wait-db
      image: busybox
      command: ["sh", "-c", "until nc -z db 5432; do sleep 2; done"]   # must finish before the app starts
    - name: log-shipper
      image: busybox
      restartPolicy: Always                       # native sidecar, keeps running with the app
      command: ["sh", "-c", "tail -F /var/log/app/app.log"]
      volumeMounts:
        - name: logs
          mountPath: /var/log/app
  containers:
    - name: app
      image: nginx:1.27
      volumeMounts:
        - name: logs
          mountPath: /var/log/app                 # same volume, both containers see the file
  volumes:
    - name: logs
      emptyDir: {}                                # lives as long as the pod
```

`podman build` or `docker build` creates the image from the `Dockerfile` the question points to, and both take the same arguments.

```bash
podman build -t app:1.0 .                                # Dockerfile in the current directory
podman build -t app:1.0 -f Dockerfile.prod .             # another file name
podman images | grep app                                 # confirm the tag
podman save app:1.0 -o /root/app.tar                     # export to a tar file
podman save --format oci-archive app:1.0 -o app.tar      # OCI format, when the question asks for it
```

**Draw It For Me**

<TODO>

**Key Takeaways**

- `--dry-run=client -o yaml` generates the YAML of every kind with a `create` command.
- A DaemonSet is a generated Deployment with a new kind and without `replicas`, `strategy`, and `status`.
- StatefulSets, PersistentVolumes, and PVCs come from documentation examples.
- Init containers finish before the app starts, and sidecars are init containers with `restartPolicy: Always`.
- `emptyDir` lives as long as the pod, and a PVC outlives it.

**Exam Cue**

| Exam cue | What to remember |
| --- | --- |
| Run once until it succeeds | `kubectl create job`, then add `completions`, `parallelism`, `backoffLimit` |
| Job retries | `backoffLimit`, 6 by default |
| Run on a schedule | `kubectl create cronjob --schedule="*/5 * * * *"` |
| Test a CronJob now | `kubectl create job x --from=cronjob/hello` |
| `kubectl run` command or args | `-- sleep 3600` sets args, `--command -- sleep 3600` sets command |
| DaemonSet | Generated Deployment, `kind: DaemonSet`, no `replicas`, `strategy`, `status` |
| StatefulSet | Copy the StatefulSet page's Components example |
| PV and PVC | Copy from Configure a Pod to Use a PersistentVolume for Storage |
| PVC stuck in `Pending` | No PV or StorageClass matches size, access mode, or class |
| Prepare before the app starts | Init container |
| Native sidecar | Init container with `restartPolicy: Always` |
| Share files between containers | A shared `emptyDir` volume |
| Build and export an image | `podman build -t app:1.0 .`, `podman save app:1.0 -o app.tar` |

**My Doubts**

<TODO>

(ckad-deployment)=
## Application Deployment (20%)

> *Deployments Roll Out by Replacing ReplicaSets, and Labels Do Canaries*

Application deployment is getting a new version into the cluster and back out if it fails. A Deployment creates a new ReplicaSet for each change and keeps the old one, so a rollback is one command.

```bash
kubectl get deploy web -o jsonpath='{.spec.template.spec.containers[*].name}'   # container name for set image
kubectl set image deployment/web nginx=nginx:1.28        # container=image, starts a rollout
kubectl annotate deployment/web kubernetes.io/change-cause="nginx 1.28"   # shows in rollout history
kubectl rollout status deployment/web                    # wait until it finishes
kubectl rollout history deployment/web --revision=2      # what revision 2 ran
kubectl rollout undo deployment/web --to-revision=1      # back to revision 1
kubectl rollout restart deployment/web                   # new pods, same spec
kubectl scale deployment/web --replicas=5
```

**RollingUpdate**, the default strategy, replaces pods gradually within `maxSurge` and `maxUnavailable` (25% each by default). **Recreate** stops every old pod before starting new ones, with downtime. Neither has a flag, so change `spec.strategy` with `kubectl edit deployment web`, and delete the `rollingUpdate` block when switching to Recreate.

A **blue/green** release runs two Deployments and switches the Service selector from one to the other at once. A **canary** runs a second Deployment whose pods carry the label the Service selects, so traffic splits by replica count, such as 4 old pods and 1 new pod for about 20%.

```bash
kubectl create deployment web-green --image=nginx:1.28 --replicas=3   # its pods get app=web-green
kubectl set selector service web app=web-green           # blue/green, all traffic switches at once
kubectl create deployment web-canary --image=nginx:1.28 --replicas=1 $x > canary.yaml
vim canary.yaml                                          # selector and pod labels app: web plus track: canary
kubectl scale deployment web --replicas=4                # 4 old and 1 canary, about 20%
kubectl describe service web                             # Endpoints lists both versions
```

[Helm](https://helm.sh/docs/) installs packaged applications as charts, and each install is a release with its own revisions. The question gives the repository and the chart, and `helm show values` finds the name of the value to change.

```bash
helm repo add repo <url> && helm repo update             # register the repository
helm search repo nginx --versions                        # find the chart and its versions
helm show values repo/nginx | grep -i replica            # find the value name
helm install web repo/nginx -n web --create-namespace --set replicaCount=2   # or -f values.yaml
helm upgrade web repo/nginx -n web --set image.tag=1.28
helm history web -n web                                  # revisions of the release
helm rollback web 1 -n web                               # back to revision 1
helm list -A                                             # releases in every namespace
helm get values web -n web                               # values the release used
```

[Kustomize](https://kubernetes.io/docs/tasks/manage-kubernetes-objects/kustomization/) patches plain YAML through a `kustomization.yaml`, and it's built into kubectl. Nothing generates the file, so write it or copy it from that page.

```yaml
resources:
  - deployment.yaml
namespace: shop                  # set on every resource
images:
  - name: nginx
    newTag: "1.28"               # changes the tag without touching deployment.yaml
```

```bash
kubectl kustomize overlays/prod                          # render to check
kubectl apply -k overlays/prod                           # apply
```

**Draw It For Me**

<TODO>

**Key Takeaways**

- A rollout creates a new ReplicaSet and keeps the old one for rollbacks.
- RollingUpdate is the default, and Recreate has downtime.
- Blue/green switches the Service selector, and a canary splits traffic by replica count.
- Helm installs charts with values, and Kustomize patches plain YAML.

**Exam Cue**

| Exam cue | What to remember |
| --- | --- |
| Default strategy | `RollingUpdate`, `maxSurge` 25%, `maxUnavailable` 25% |
| Downtime strategy | `Recreate`, set with `kubectl edit` |
| Change the image | `kubectl set image deployment/web nginx=nginx:1.28` |
| Record why it changed | `kubectl annotate ... kubernetes.io/change-cause=...` |
| Roll back | `kubectl rollout undo deployment/web --to-revision=N` |
| Blue/green | `kubectl set selector service web app=web-green` |
| Canary at about 20% | 4 old replicas and 1 new replica behind the same label |
| Find a chart value | `helm show values repo/chart \| grep` |
| Helm upgrade and rollback | `helm upgrade` and `helm rollback <release> <revision>` |
| Helm list across namespaces | `helm list -A` |
| Kustomize | `kubectl kustomize <dir>` to render, `kubectl apply -k <dir>` to apply |

**My Doubts**

<TODO>

(ckad-environment)=
## Application Environment, Configuration and Security (25%)

> *Configuration Comes from ConfigMaps and Secrets, and Permissions from the ServiceAccount*

This domain is everything an application needs from the cluster besides the image, such as its configuration, credentials, permissions, resource budget, and security settings. It has the largest weight on the exam.

A [ConfigMap](https://kubernetes.io/docs/concepts/configuration/configmap/) holds plain configuration and a [Secret](https://kubernetes.io/docs/concepts/configuration/secret/) holds credentials, base64 encoded. Both have `create` commands, and `kubectl set env` puts them into a Deployment as one variable per key.

```bash
kubectl create configmap cfg --from-literal=MODE=prod --from-file=app.conf   # key app.conf, content as value
kubectl create configmap cfg2 --from-env-file=app.env    # one key per KEY=value line
kubectl create secret generic db --from-literal=password=s3cr3t
kubectl create secret tls web-tls --cert=tls.crt --key=tls.key
kubectl get secret db -o jsonpath='{.data.password}' | base64 -d   # decode a value
kubectl set env deployment/web --from=configmap/cfg      # every key as a variable
kubectl set env deployment/web --from=secret/db --keys=password    # one key only
kubectl run api --image=nginx --env=MODE=prod $x        # a literal variable in a pod
```

For a pod, or when the question asks for `envFrom` or files, edit the generated YAML. Files from a volume update when the object changes, and variables only on restart. The volume version is in [Using ConfigMaps as files from a Pod](https://kubernetes.io/docs/concepts/configuration/configmap/#using-configmaps-as-files-from-a-pod).

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: api
spec:
  serviceAccountName: api                    # the pod's identity for RBAC
  securityContext:
    runAsUser: 1000                          # pod level, applies to all containers
  containers:
    - name: api
      image: api:1.0
      envFrom:
        - configMapRef:
            name: api-config                 # every key becomes a variable
      env:
        - name: DB_PASSWORD
          valueFrom:
            secretKeyRef:
              name: db
              key: password                  # one key from a Secret
      volumeMounts:
        - name: config
          mountPath: /etc/api                # one file per key
      securityContext:
        allowPrivilegeEscalation: false      # container level wins over pod level
        capabilities:
          add: ["NET_ADMIN"]                 # capabilities exist only at container level
  volumes:
    - name: config
      configMap:
        name: api-config
```

A [ServiceAccount](https://kubernetes.io/docs/concepts/security/service-accounts/) is the pod's identity, and a Role and RoleBinding give it permissions in a namespace (ClusterRole and ClusterRoleBinding for the whole cluster). Every request goes through authentication, then authorization (RBAC), then [admission control](https://kubernetes.io/docs/reference/access-authn-authz/admission-controllers/), which can still change or reject it.

```bash
kubectl create serviceaccount api -n shop
kubectl set serviceaccount deployment/web api -n shop    # pods restart with the new identity
kubectl create role pod-reader --verb=get,list,watch --resource=pods -n shop
kubectl create rolebinding api-read --role=pod-reader --serviceaccount=shop:api -n shop
kubectl auth can-i list pods --as=system:serviceaccount:shop:api -n shop   # yes or no
kubectl create token api -n shop                         # short-lived token for the ServiceAccount
grep admission /etc/kubernetes/manifests/kube-apiserver.yaml   # enabled admission plugins
```

A [security context](https://kubernetes.io/docs/tasks/configure-pod-container/security-context/) sets the user, group, and privileges, and a container-level setting overrides the pod-level one. It has no flag, so copy the fields from that page or find them with `kubectl explain pod.spec.containers.securityContext`.

Requests and limits set each container's budget. `kubectl set resources` writes them into a Deployment, and with `--local` into a generated pod.

```bash
kubectl set resources deployment/web --requests=cpu=250m,memory=128Mi --limits=memory=256Mi
kubectl run web --image=nginx $x | kubectl set resources --local -f - --limits=cpu=500m,memory=256Mi -o yaml > pod.yaml
kubectl create quota shop-quota --hard=requests.cpu=2,requests.memory=4Gi,limits.memory=8Gi,pods=10 -n shop
kubectl describe quota -n shop                           # used versus hard
```

A [LimitRange](https://kubernetes.io/docs/concepts/policy/limit-range/) sets defaults and bounds per container in a namespace, and a [ResourceQuota](https://kubernetes.io/docs/concepts/policy/resource-quotas/) caps the namespace total. With a quota on CPU or memory, a pod that doesn't declare them is rejected, unless a LimitRange fills the defaults. LimitRange has no `create` command, so copy it from [Configure Default Memory Requests and Limits for a Namespace](https://kubernetes.io/docs/tasks/administer-cluster/manage-resources/memory-default-namespace/).

A [CustomResourceDefinition](https://kubernetes.io/docs/concepts/extend-kubernetes/api-extension/custom-resources/) (CRD) adds a new kind to the API, and an operator is a controller that acts on it. The CKAD only asks you to find and use them.

```bash
kubectl get crd                                          # installed custom kinds
kubectl api-resources | grep -i crontab                  # short name, group, and whether it's namespaced
kubectl explain crontab.spec                             # fields to fill in a custom object
kubectl get crontabs -A
```

**Draw It For Me**

<TODO>

**Key Takeaways**

- ConfigMaps and Secrets reach containers as variables, `envFrom`, or files.
- `kubectl set env --from` creates one variable per key, and `envFrom` needs a YAML edit.
- Files from a volume update, and variables only change on restart.
- The ServiceAccount is the pod's identity, and RBAC gives it permissions.
- A container's security context overrides the pod's.
- LimitRange works per container, and ResourceQuota per namespace.

**Exam Cue**

| Exam cue | What to remember |
| --- | --- |
| All keys as variables | `envFrom` with `configMapRef` or `secretRef` |
| One key as a variable | `env.valueFrom.configMapKeyRef` or `secretKeyRef` |
| Inject into a Deployment fast | `kubectl set env deployment/web --from=configmap/cfg` |
| Config as files | A `configMap` or `secret` volume |
| Read a Secret | `kubectl get secret db -o jsonpath='{.data.password}' \| base64 -d` |
| Pod identity | `serviceAccountName`, or `kubectl set serviceaccount` on a Deployment |
| Disable token mount | `automountServiceAccountToken: false` |
| Check a permission | `kubectl auth can-i <verb> <resource> --as=system:serviceaccount:<ns>:<sa>` |
| Capabilities | Container level only |
| Pod versus container security context | The container wins |
| Requests and limits | `kubectl set resources`, `--local` for a pod's YAML |
| Defaults per container in a namespace | LimitRange, copied from the docs |
| Total per namespace | `kubectl create quota --hard=...` |
| Quota on CPU set, pod without requests | Rejected, unless a LimitRange sets defaults |
| Find custom resources | `kubectl get crd`, `kubectl api-resources` |

**My Doubts**

<TODO>

(ckad-networking)=
## Services and Networking (20%)

> *Services Find Pods by Label, and NetworkPolicies Decide Who Talks*

Services and networking is how an application is reached, inside and outside the cluster, and who is allowed to reach it. A [Service](https://kubernetes.io/docs/concepts/services-networking/service/) gives a set of pods one stable name and IP, selected by label, and `targetPort` is the port the container listens on. **ClusterIP**, the default, works only inside the cluster, and **NodePort** opens a port from 30000 to 32767 on every node.

```bash
kubectl expose deployment web --port=80 --target-port=8080        # ClusterIP, selector copied from the Deployment
kubectl expose deployment web --port=80 --target-port=8080 --type=NodePort --name=web-np
kubectl create service nodeport web --tcp=80:8080 --node-port=30080 $x   # fixed nodePort, selector app=web
kubectl run web --image=nginx --port=80 --expose          # pod and Service in one line
kubectl run tmp --image=busybox --rm -it --restart=Never -- wget -qO- -T 2 web.shop:80   # test from inside
```

A Service with no endpoints usually has a selector that doesn't match the pod labels, or a `targetPort` the container doesn't listen on.

```bash
kubectl describe service web                             # empty Endpoints means no pod matches
kubectl get pods --show-labels                           # compare with the Service selector
kubectl label pod web-abc app=web --overwrite            # fix the pod side
kubectl set selector service web app=web                 # or fix the Service side
```

An [Ingress](https://kubernetes.io/docs/concepts/services-networking/ingress/) routes HTTP by host and path to Services through an ingress controller. `kubectl create ingress` writes it in one line, and a path ending in `*` becomes `pathType: Prefix`, otherwise `Exact`.

```bash
kubectl get ingressclass                                 # the value for --class
kubectl create ingress web --class=nginx --rule="shop.example.com/*=web:80"   # Prefix /
kubectl create ingress api --class=nginx --rule="shop.example.com/api*=api:8080" --rule="shop.example.com/health=web:80"   # Prefix and Exact
kubectl create ingress web-tls --class=nginx --rule="shop.example.com/*=web:80,tls=web-tls"   # TLS from a Secret
```

A [NetworkPolicy](https://kubernetes.io/docs/concepts/services-networking/network-policies/) selects pods by label and lists the traffic allowed. Once a pod is selected for a direction, everything not listed in that direction is denied. There's no `create` command, so copy the [NetworkPolicy resource](https://kubernetes.io/docs/concepts/services-networking/network-policies/#networkpolicy-resource) example and delete what the question doesn't ask for.

```yaml
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: db-allow-api
  namespace: shop
spec:
  podSelector:
    matchLabels:
      app: db                          # the pods this policy protects
  policyTypes: ["Ingress"]
  ingress:
    - from:
        - podSelector:
            matchLabels:
              app: api                 # same item as below, so AND
          namespaceSelector:
            matchLabels:
              kubernetes.io/metadata.name: shop
        # - ipBlock:                   # a separate item, so OR
        #     cidr: 10.0.0.0/16
      ports:
        - protocol: TCP
          port: 5432
```

```bash
kubectl run tmp -n shop -l app=api --image=busybox --rm -it --restart=Never -- nc -zv -w 2 db 5432   # allowed label
kubectl run tmp -n shop --image=busybox --rm -it --restart=Never -- nc -zv -w 2 db 5432              # should time out
```

**Draw It For Me**

<TODO>

**Key Takeaways**

- A Service selects pods by label, and `targetPort` is the container's port.
- `kubectl expose` copies the selector from the Deployment.
- ClusterIP is internal, NodePort opens a port on every node, and Ingress routes HTTP.
- A selected pod denies everything not listed in the directions of its policy.
- Selectors in the same `from` item are AND, and separate items are OR.

**Exam Cue**

| Exam cue | What to remember |
| --- | --- |
| Expose a Deployment | `kubectl expose deployment web --port=80 --target-port=8080` |
| Fixed nodePort | `kubectl create service nodeport web --tcp=80:8080 --node-port=30080` |
| Service with no endpoints | The selector doesn't match the pod labels |
| `port` versus `targetPort` | The Service port versus the container port |
| NodePort range | 30000 to 32767 |
| Ingress in one line | `kubectl create ingress <name> --class=<class> --rule="host/path*=svc:port"` |
| Ingress `pathType` | Path ending in `*` is `Prefix`, without it `Exact` |
| Ingress needs | An ingress controller and an `ingressClassName` |
| Default-deny ingress | `podSelector: {}` with `policyTypes: ["Ingress"]` and no rules |
| Same `from` item | AND |
| Separate `from` items | OR |
| Allow DNS on egress | UDP and TCP 53 to `kube-system` |
| Namespace by name | `kubernetes.io/metadata.name` label |
| Test a policy | Throwaway pod with `-l` set to the allowed label |

**My Doubts**

<TODO>

(ckad-observability)=
## Application Observability and Maintenance (15%)

> *Probes Tell Kubernetes When to Restart and When to Send Traffic*

Observability and maintenance is keeping an application healthy after it's deployed. That means probes so Kubernetes reacts to failures, logs and metrics to see what happens, debugging when a pod doesn't start, and manifests on API versions the cluster still serves.

[Probes](https://kubernetes.io/docs/concepts/configuration/liveness-readiness-startup-probes/) are checks the kubelet runs. A **liveness** probe restarts the container when it fails, a **readiness** probe removes the pod from the Service endpoints while it fails, and a **startup** probe holds the other two until the application has started. kubectl has no command for probes, so copy the block from [Configure Liveness, Readiness and Startup Probes](https://kubernetes.io/docs/tasks/configure-pod-container/configure-liveness-readiness-startup-probes/) and edit the path, port, and timings.

```yaml
livenessProbe:
  httpGet:
    path: /healthz
    port: 8080
  initialDelaySeconds: 5         # wait before the first check
  periodSeconds: 10              # 10s by default
  failureThreshold: 3            # 3 by default, then the container restarts
readinessProbe:
  tcpSocket:
    port: 8080                   # failing removes the pod from the Service, no restart
startupProbe:
  exec:
    command: ["cat", "/tmp/ready"]
  failureThreshold: 30           # 30 x 10s gives a slow app five minutes to start
```

`kubectl logs` shows a container's output, and `kubectl top` shows CPU and memory when the metrics-server is installed. When the question asks for the result in a file, redirect the command's output.

```bash
kubectl logs web -c app                                  # one container of the pod
kubectl logs web --previous                              # the container that crashed
kubectl logs deploy/web --all-containers --tail=50
kubectl logs web > /opt/web.log                          # save to the file the question names
kubectl top pod -n shop --sort-by=cpu                    # highest CPU first
kubectl top pod -A --sort-by=memory --no-headers | head -1   # the pod using the most memory
```

`kubectl describe` and the events explain why a pod is `Pending`, in `ImagePullBackOff`, or in `CrashLoopBackOff`. When the image has no shell, `kubectl debug` adds an ephemeral container next to it.

```bash
kubectl describe pod web | tail -20                      # Events come last
kubectl get events -n shop --sort-by=.lastTimestamp      # newest last
kubectl exec -it web -- sh                               # shell in the container
kubectl debug -it web --image=busybox --target=app       # ephemeral container sharing the app's processes
kubectl port-forward svc/web 8080:80                     # reach the Service from the terminal
```

[Deprecated APIs](https://kubernetes.io/docs/reference/using-api/deprecation-guide/) are removed in later versions, so a manifest on an old `apiVersion` stops applying. Find the current version, change `apiVersion`, and fix the fields that changed with it.

```bash
kubectl api-resources | grep -i ingress                  # APIVERSION column has the current one
kubectl explain ingress | head -3                        # GROUP and VERSION at the top
kubectl apply -f old.yaml --dry-run=server               # does the cluster still accept it?
kubectl convert -f old.yaml --output-version networking.k8s.io/v1   # plugin, only if installed
```

**Draw It For Me**

<TODO>

**Key Takeaways**

- Liveness restarts the container, and readiness removes the pod from the Service.
- A startup probe protects slow applications from the liveness probe.
- Probes have no kubectl command and come from the documentation example.
- `kubectl logs --previous` shows the crashed container's output.
- `kubectl describe` and events explain `Pending`, `ImagePullBackOff`, and `CrashLoopBackOff`.
- `kubectl apply --dry-run=server` shows whether the cluster still accepts a manifest.

**Exam Cue**

| Exam cue | What to remember |
| --- | --- |
| Restart a stuck container | Liveness probe |
| Stop traffic while not ready | Readiness probe |
| Slow startup | Startup probe |
| Probe types | `httpGet`, `tcpSocket`, `exec`, `grpc` |
| Probe defaults | `periodSeconds` 10, `failureThreshold` 3, `timeoutSeconds` 1 |
| Logs of a crashed container | `kubectl logs <pod> --previous` |
| Logs of one container | `kubectl logs <pod> -c <container>` |
| Pod with the most CPU | `kubectl top pod --sort-by=cpu`, needs metrics-server |
| `Pending` | No node fits, check requests, taints, and PVCs |
| `ImagePullBackOff` | Wrong image name, tag, or registry credentials |
| `CrashLoopBackOff` | The container keeps exiting, check `logs --previous` |
| Debug an image without a shell | `kubectl debug -it <pod> --image=busybox --target=<container>` |
| Current API version of a kind | `kubectl api-resources` or `kubectl explain` |
| Validate an old manifest | `kubectl apply -f old.yaml --dry-run=server` |

**My Doubts**

<TODO>

(ckad-cli-cheatsheet)=
## Extra: kubectl Exam Workflow Cheatsheet

The commands that save time in every question, whatever the domain:

```bash
kubectl config use-context <context>                     # each question gives one, run it first
kubectl config set-context --current --namespace=shop    # stop typing -n
export do="--dry-run=client -o yaml"                     # kubectl run web --image=nginx $x > pod.yaml
export now="--force --grace-period=0"                    # kubectl delete pod web $now
kubectl explain pod.spec.containers --recursive | less   # field names without opening the docs
kubectl get pod web -o yaml > web.yaml                   # back up before changing
kubectl edit pod web                                     # immutable field? it saves a copy in /tmp
kubectl replace --force -f /tmp/kubectl-edit-123.yaml    # recreate the pod from that copy
kubectl run tmp --image=busybox --rm -it --restart=Never -- sh   # throwaway pod for tests
kubectl get pods -o jsonpath='{.items[*].metadata.name}' > /opt/pods.txt   # answer into a file
kubectl get pods -o custom-columns=NAME:.metadata.name,IMAGE:.spec.containers[0].image
```

The kinds without a `create` command, and where to copy them from:

| Kind | Fastest path |
| --- | --- |
| DaemonSet | `kubectl create deployment ... $x`, then `kind: DaemonSet` without `replicas`, `strategy`, `status` |
| StatefulSet | [StatefulSet Components example](https://kubernetes.io/docs/concepts/workloads/controllers/statefulset/#components) |
| PersistentVolume and PVC | [Configure a Pod to Use a PersistentVolume for Storage](https://kubernetes.io/docs/tasks/configure-pod-container/configure-persistent-volume-storage/) |
| Sidecar container | [Sidecar Containers example](https://kubernetes.io/docs/concepts/workloads/pods/sidecar-containers/) |
| Security context | [Configure a Security Context for a Pod or Container](https://kubernetes.io/docs/tasks/configure-pod-container/security-context/) |
| LimitRange | [Configure Default Memory Requests and Limits for a Namespace](https://kubernetes.io/docs/tasks/administer-cluster/manage-resources/memory-default-namespace/) |
| NetworkPolicy | [NetworkPolicy resource example](https://kubernetes.io/docs/concepts/services-networking/network-policies/#networkpolicy-resource) |
| Probes | [Configure Liveness, Readiness and Startup Probes](https://kubernetes.io/docs/tasks/configure-pod-container/configure-liveness-readiness-startup-probes/) |
| Kustomization | [Declarative Management of Kubernetes Objects Using Kustomize](https://kubernetes.io/docs/tasks/manage-kubernetes-objects/kustomization/) |

Vim and the workstation matter as much as the commands, and I covered them in [Vim for Kubernetes Certification Exams](/blog/2026/2026-07-15-vim-kubernetes-exams.md) and [Workstation Setup for Kubernetes Exams](/blog/2026/2026-07-09-workstation-setup-kubernetes-exams.md).

## References

- [Certified Kubernetes Application Developer (CKAD) (Linux Foundation)](https://training.linuxfoundation.org/certification/certified-kubernetes-application-developer-ckad/)
- [Certified Kubernetes Application Developer (CKAD) (KodeKloud)](https://notes.kodekloud.com/docs/Certified-Kubernetes-Application-Developer-CKAD/index)
- [Ultimate CKAD Mock Exam Series (KodeKloud)](https://notes.kodekloud.com/docs/Ultimate-Certified-Kubernetes-Application-Developer-CKAD-Mock-Exam-Series/index)
- [KodeKloud Notes MCP Server (KodeKloud)](https://notes.kodekloud.com/mcp)
- [kubectl Quick Reference (Kubernetes)](https://kubernetes.io/docs/reference/kubectl/quick-reference/)
- [kubectl create (Kubernetes)](https://kubernetes.io/docs/reference/kubectl/generated/kubectl_create/)
- [StatefulSets (Kubernetes)](https://kubernetes.io/docs/concepts/workloads/controllers/statefulset/)
- [Configure a Pod to Use a PersistentVolume for Storage (Kubernetes)](https://kubernetes.io/docs/tasks/configure-pod-container/configure-persistent-volume-storage/)
- [Sidecar Containers (Kubernetes)](https://kubernetes.io/docs/concepts/workloads/pods/sidecar-containers/)
- [Init Containers (Kubernetes)](https://kubernetes.io/docs/concepts/workloads/pods/init-containers/)
- [Jobs (Kubernetes)](https://kubernetes.io/docs/concepts/workloads/controllers/job/)
- [Deployments (Kubernetes)](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/)
- [Helm Documentation (Helm)](https://helm.sh/docs/)
- [Declarative Management of Kubernetes Objects Using Kustomize (Kubernetes)](https://kubernetes.io/docs/tasks/manage-kubernetes-objects/kustomization/)
- [ConfigMaps (Kubernetes)](https://kubernetes.io/docs/concepts/configuration/configmap/)
- [Configure a Security Context for a Pod or Container (Kubernetes)](https://kubernetes.io/docs/tasks/configure-pod-container/security-context/)
- [Resource Quotas (Kubernetes)](https://kubernetes.io/docs/concepts/policy/resource-quotas/)
- [Configure Default Memory Requests and Limits for a Namespace (Kubernetes)](https://kubernetes.io/docs/tasks/administer-cluster/manage-resources/memory-default-namespace/)
- [Network Policies (Kubernetes)](https://kubernetes.io/docs/concepts/services-networking/network-policies/)
- [Ingress (Kubernetes)](https://kubernetes.io/docs/concepts/services-networking/ingress/)
- [Configure Liveness, Readiness and Startup Probes (Kubernetes)](https://kubernetes.io/docs/tasks/configure-pod-container/configure-liveness-readiness-startup-probes/)
- [Deprecated API Migration Guide (Kubernetes)](https://kubernetes.io/docs/reference/using-api/deprecation-guide/)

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
      "headline": "CKAD Revision: The Certified Kubernetes Application Developer Exam, Domain by Domain",
      "description": "My revision notes for the Certified Kubernetes Application Developer (CKAD) exam, one section per domain, with the fastest kubectl command or documentation example for each task.",
      "datePublished": "2026-12-22",
      "inLanguage": "en",
      "url": "https://carlosneto.dev/blog/2026/2026-12-22-ckad-revision/",
      "mainEntityOfPage": "https://carlosneto.dev/blog/2026/2026-12-22-ckad-revision/",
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
        {"@type": "ListItem", "position": 3, "name": "CKAD Revision: The Certified Kubernetes Application Developer Exam, Domain by Domain"}
      ]
    }
  ]
}
</script>
```
