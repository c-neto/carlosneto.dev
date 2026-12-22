---
tags: kubernetes, cncf, certification, exam-revision
date: "2026-12-22"
category: Kubernetes
author: Carlos Neto
title: "CKAD Revision: The Certified Kubernetes Application Developer Exam, Domain by Domain"
description: "My revision notes for the Certified Kubernetes Application Developer (CKAD) exam, one section per domain, from multi-container pods to probes, with exam cues and the imperative commands that save time."
myst:
  html_meta:
    description: "My revision notes for the Certified Kubernetes Application Developer (CKAD) exam, one section per domain, from multi-container pods to probes, with exam cues and the imperative commands that save time."
og:title: "CKAD Revision: The Certified Kubernetes Application Developer Exam, Domain by Domain"
og:description: "My revision notes for the Certified Kubernetes Application Developer (CKAD) exam, one section per domain, from multi-container pods to probes, with exam cues and the imperative commands that save time."
---

*__Publication Date:__ 2026/12/22*

---

# CKAD Revision: The Certified Kubernetes Application Developer Exam, Domain by Domain

This blog post covers my revision for the Certified Kubernetes Application Developer (CKAD) exam, with a short summary of every exam domain plus its key takeaways, examples, an animated diagram, a cheat sheet of exam cues, and the questions and answers that came up while I studied.

```{toc}
```

(ckad-design-build)=
## Application Design and Build (20%)

> *Pick the Workload Kind First, Then the Containers Inside It*

The CKAD is a hands-on exam about deploying and running applications on a working cluster, in a terminal, with the Kubernetes documentation open. It's the simplest of the three hands-on exams, and the "developer" in the name means someone who deploys an application, not someone who writes code, as I wrote in [Kubestronaut: My Honest Journey (Including Procrastination and Retake)](/blog/2026/2026-11-15-kubestronaut-journey.md).

Application design is choosing the workload kind that matches how the application runs. A [Deployment](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/) runs stateless replicas, a [StatefulSet](https://kubernetes.io/docs/concepts/workloads/controllers/statefulset/) gives each replica a stable name and its own volume, a [DaemonSet](https://kubernetes.io/docs/concepts/workloads/controllers/daemonset/) runs one pod per node, a [Job](https://kubernetes.io/docs/concepts/workloads/controllers/job/) runs to completion, and a [CronJob](https://kubernetes.io/docs/concepts/workloads/controllers/cron-jobs/) creates Jobs on a schedule.

A pod can hold more than one container, sharing the network and volumes. An [init container](https://kubernetes.io/docs/concepts/workloads/pods/init-containers/) runs to completion before the app starts, such as waiting for a database. A [sidecar](https://kubernetes.io/docs/concepts/workloads/pods/sidecar-containers/) runs next to the app for its whole life, such as a log shipper, and is declared as an init container with `restartPolicy: Always`.

Let's see a pod with an init container, a sidecar, and a shared volume in practice.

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

Building images is part of the domain. A `Dockerfile` defines the layers, `docker build -t app:1.0 .` or `podman build` creates the image, and `docker save` exports it to a tar file. A Job's `completions` sets how many successful runs it needs, `parallelism` how many run at once, and `backoffLimit` how many retries before it fails.

**Draw It For Me**

<TODO>

**Key Takeaways**

- Deployments run stateless replicas, StatefulSets give stable identity, and DaemonSets run one pod per node.
- Jobs run to completion, and CronJobs create Jobs on a schedule.
- Init containers finish before the app starts, and sidecars run alongside it.
- Containers in a pod share the network and the volumes.
- `emptyDir` lives as long as the pod.

**Exam Cue**

| Exam cue | What to remember |
| --- | --- |
| Run something once until it succeeds | Job |
| Run on a schedule | CronJob, `schedule: "*/5 * * * *"` |
| Job retries | `backoffLimit`, 6 by default |
| Job runs needed and at once | `completions` and `parallelism` |
| Stable name and volume per replica | StatefulSet |
| Prepare before the app starts | Init container |
| Native sidecar | Init container with `restartPolicy: Always` |
| Share files between containers | A shared `emptyDir` volume |
| Build an image | `docker build -t name:tag .` or `podman build` |
| Export an image to a file | `docker save name:tag -o file.tar` |

**My Doubts**

<TODO>

(ckad-deployment)=
## Application Deployment (20%)

> *Deployments Roll Out by Replacing ReplicaSets, and Labels Do Canaries*

Application deployment is getting a new version into the cluster and back out if it fails. A Deployment does it by creating a new ReplicaSet and shifting pods to it, and a Service picks pods by label, so changing labels and replica counts is enough to build blue/green and canary releases.

The default strategy is **RollingUpdate**, which replaces pods gradually within `maxSurge` and `maxUnavailable` (25% each by default). **Recreate** stops every old pod before starting new ones, with downtime. Every rollout keeps the old ReplicaSet, so `kubectl rollout undo` returns to it.

A **blue/green** release runs two Deployments, blue and green, and switches the Service selector from one to the other at once. A **canary** runs a second Deployment with the same label the Service selects, so traffic splits by replica count, such as 4 old pods and 1 new pod for about 20%.

```yaml
apiVersion: v1
kind: Service
metadata:
  name: web
spec:
  selector:
    app: web                     # canary, both Deployments carry app: web, traffic splits by pods
    # version: blue              # blue/green, change to green to switch all traffic at once
  ports:
    - port: 80
      targetPort: 8080
```

[Helm](https://helm.sh/docs/) installs packaged applications as charts, with `helm install`, `helm upgrade`, `helm rollback`, and values overridden with `--set` or `-f`. [Kustomize](https://kubectl.docs.kubernetes.io/references/kustomize/) patches plain YAML with a `kustomization.yaml`, applied with `kubectl apply -k`.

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
| Downtime strategy | `Recreate` |
| Change the image | `kubectl set image deployment/web nginx=nginx:1.28` |
| Rollout state and history | `kubectl rollout status` and `kubectl rollout history` |
| Roll back | `kubectl rollout undo deployment/web`, `--to-revision=N` |
| Blue/green | Switch the Service selector |
| Canary at about 20% | 4 old replicas and 1 new replica behind the same label |
| Helm upgrade and rollback | `helm upgrade` and `helm rollback <release> <revision>` |
| Helm list across namespaces | `helm list -A` |
| Kustomize | `kubectl apply -k <dir>` |

**My Doubts**

<TODO>

(ckad-environment)=
## Application Environment, Configuration and Security (25%)

> *Configuration Comes from ConfigMaps and Secrets, and Permissions from the ServiceAccount*

This domain is everything an application needs from the cluster besides the image, such as its configuration, credentials, permissions, resource budget, and the security settings it runs with. It has the largest weight on the exam.

A [ConfigMap](https://kubernetes.io/docs/concepts/configuration/configmap/) holds plain configuration and a [Secret](https://kubernetes.io/docs/concepts/configuration/secret/) holds credentials, base64 encoded. Both reach a container as single variables (`env.valueFrom`), as all keys at once (`envFrom`), or as files in a volume. Files update when the object changes, and variables only on restart.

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
      securityContext:
        allowPrivilegeEscalation: false      # container level wins over pod level
        capabilities:
          add: ["NET_ADMIN"]                 # capabilities exist only at container level
      resources:
        requests:
          cpu: 250m
          memory: 128Mi
        limits:
          memory: 256Mi
```

A [ServiceAccount](https://kubernetes.io/docs/concepts/security/service-accounts/) is the pod's identity, and a Role and RoleBinding give it permissions. A [security context](https://kubernetes.io/docs/tasks/configure-pod-container/security-context/) sets the user, group, and privileges, and a container-level setting overrides the pod-level one.

Requests and limits set each container's budget. A [LimitRange](https://kubernetes.io/docs/concepts/policy/limit-range/) sets defaults and bounds per container in a namespace, and a [ResourceQuota](https://kubernetes.io/docs/concepts/policy/resource-quotas/) caps the total of the namespace. With a quota on CPU or memory, every pod must declare them or it's rejected.

A [CustomResourceDefinition](https://kubernetes.io/docs/concepts/extend-kubernetes/api-extension/custom-resources/) (CRD) adds a new kind to the API, and an operator is a controller that acts on it. For the CKAD, you only need to find and use them, with `kubectl get crd` and `kubectl explain`.

**Draw It For Me**

<TODO>

**Key Takeaways**

- ConfigMaps and Secrets reach containers as variables, `envFrom`, or files.
- Files from a volume update, and variables only change on restart.
- The ServiceAccount is the pod's identity, and RBAC gives it permissions.
- A container's security context overrides the pod's.
- LimitRange works per container, and ResourceQuota per namespace.

**Exam Cue**

| Exam cue | What to remember |
| --- | --- |
| All keys as variables | `envFrom` with `configMapRef` or `secretRef` |
| One key as a variable | `env.valueFrom.configMapKeyRef` or `secretKeyRef` |
| Config as files | A `configMap` or `secret` volume |
| Secret from literals | `kubectl create secret generic db --from-literal=password=x` |
| Pod identity | `serviceAccountName` |
| Disable token mount | `automountServiceAccountToken: false` |
| Capabilities | Container level only |
| Pod versus container security context | The container wins |
| Run as a user | `runAsUser: 1000` |
| Defaults per container in a namespace | LimitRange |
| Total per namespace | ResourceQuota |
| Quota on CPU set, pod without requests | Rejected |
| Find custom resources | `kubectl get crd`, `kubectl api-resources` |

**My Doubts**

<TODO>

(ckad-networking)=
## Services and Networking (20%)

> *Services Find Pods by Label, and NetworkPolicies Decide Who Talks*

Services and networking is how an application is reached, inside and outside the cluster, and who is allowed to reach it. A [Service](https://kubernetes.io/docs/concepts/services-networking/service/) gives a set of pods one stable name and IP, selected by label, and `targetPort` is the port the container listens on.

**ClusterIP**, the default, works only inside the cluster. **NodePort** opens a port from 30000 to 32767 on every node. An [Ingress](https://kubernetes.io/docs/concepts/services-networking/ingress/) routes HTTP by host and path to Services through an ingress controller, and `pathType` is `Prefix` or `Exact`.

A [NetworkPolicy](https://kubernetes.io/docs/concepts/services-networking/network-policies/) selects pods by label and lists the traffic allowed. As soon as a pod is selected for a direction, everything not listed in that direction is denied. Let's see one in practice.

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

**Draw It For Me**

<TODO>

**Key Takeaways**

- A Service selects pods by label, and `targetPort` is the container's port.
- ClusterIP is internal, NodePort opens a port on every node, and Ingress routes HTTP.
- A selected pod denies everything not listed in the directions of its policy.
- Selectors in the same `from` item are AND, and separate items are OR.

**Exam Cue**

| Exam cue | What to remember |
| --- | --- |
| Service with no endpoints | The selector doesn't match the pod labels |
| `port` versus `targetPort` | The Service port versus the container port |
| Expose a Deployment | `kubectl expose deployment web --port=80 --target-port=8080` |
| NodePort range | 30000 to 32767 |
| Ingress `pathType` | `Prefix` or `Exact` |
| Ingress needs | An ingress controller and an `ingressClassName` |
| Default-deny ingress | `podSelector: {}` with `policyTypes: ["Ingress"]` and no rules |
| Same `from` item | AND |
| Separate `from` items | OR |
| Allow DNS on egress | UDP and TCP 53 to `kube-system` |
| Namespace by name | `kubernetes.io/metadata.name` label |

**My Doubts**

<TODO>

(ckad-observability)=
## Application Observability and Maintenance (15%)

> *Probes Tell Kubernetes When to Restart and When to Send Traffic*

Observability and maintenance is keeping an application healthy after it's deployed. That means probes so Kubernetes reacts to failures, logs and metrics to see what happens, and debugging when a pod doesn't start. It also includes keeping manifests on API versions the cluster still serves.

[Probes](https://kubernetes.io/docs/concepts/configuration/liveness-readiness-startup-probes/) are checks the kubelet runs. A **liveness** probe restarts the container when it fails, a **readiness** probe removes the pod from the Service endpoints while it fails, and a **startup** probe holds the other two until the application has started. Each one runs `httpGet`, `tcpSocket`, `exec`, or `grpc`.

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

`kubectl logs` shows a container's output, `-c` picks a container and `--previous` shows the crashed one. `kubectl top` needs the metrics-server. `kubectl describe` and `kubectl get events` explain why a pod is `Pending`, in `ImagePullBackOff`, or in `CrashLoopBackOff`.

[Deprecated APIs](https://kubernetes.io/docs/reference/using-api/deprecation-guide/) are removed in later versions, so a manifest on an old `apiVersion` stops applying. `kubectl api-resources` and `kubectl explain` show the current version, and the `kubectl convert` plugin rewrites the manifest.

**Draw It For Me**

<TODO>

**Key Takeaways**

- Liveness restarts the container, and readiness removes the pod from the Service.
- A startup probe protects slow applications from the liveness probe.
- `kubectl logs --previous` shows the crashed container's output.
- `kubectl describe` and events explain `Pending`, `ImagePullBackOff`, and `CrashLoopBackOff`.
- Deprecated API versions stop working after removal, and `kubectl convert` rewrites them.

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
| CPU and memory usage | `kubectl top pod`, needs metrics-server |
| `Pending` | No node fits, check requests, taints, and PVCs |
| `ImagePullBackOff` | Wrong image name, tag, or registry credentials |
| `CrashLoopBackOff` | The container keeps exiting, check logs |
| Current API version of a kind | `kubectl api-resources` or `kubectl explain` |
| Rewrite an old manifest | `kubectl convert -f old.yaml --output-version apps/v1` |

**My Doubts**

<TODO>

(ckad-cli-cheatsheet)=
## Extra: kubectl Imperative Cheatsheet

The imperative commands that generate YAML faster than writing it, which is how I saved time in the hands-on exams:

```bash
export do="--dry-run=client -o yaml"                                    # alias used in every generator below
kubectl run web --image=nginx --port=80 $do > pod.yaml                  # pod
kubectl create deployment web --image=nginx --replicas=3 $do            # Deployment
kubectl create job pi --image=perl -- perl -e 'print 1'                 # Job
kubectl create cronjob hello --image=busybox --schedule="*/1 * * * *" -- date  # CronJob
kubectl create configmap cfg --from-literal=MODE=prod --from-file=app.conf     # ConfigMap
kubectl create secret generic db --from-literal=password=s3cr3t         # Secret
kubectl create serviceaccount api                                       # ServiceAccount
kubectl create role pod-reader --verb=get,list --resource=pods          # Role
kubectl create rolebinding api-read --role=pod-reader --serviceaccount=shop:api  # RoleBinding
kubectl expose deployment web --port=80 --target-port=8080 --type=NodePort      # Service
kubectl create ingress web --rule="shop.example.com/*=web:80"           # Ingress
kubectl set image deployment/web nginx=nginx:1.28                       # new version
kubectl scale deployment web --replicas=5                               # scale
kubectl auth can-i list pods --as=system:serviceaccount:shop:api        # check RBAC
kubectl exec -it web -- sh                                              # shell in a pod
kubectl run tmp --image=busybox --rm -it --restart=Never -- wget -qO- web:80   # test a Service
```

Vim and the workstation matter as much as the commands, and I covered them in [Vim for Kubernetes Certification Exams](/blog/2026/2026-07-15-vim-kubernetes-exams.md) and [Workstation Setup for Kubernetes Exams](/blog/2026/2026-07-09-workstation-setup-kubernetes-exams.md).

## References

- [Certified Kubernetes Application Developer (CKAD) (Linux Foundation)](https://training.linuxfoundation.org/certification/certified-kubernetes-application-developer-ckad/)
- [Certified Kubernetes Application Developer (CKAD) (KodeKloud)](https://notes.kodekloud.com/docs/Certified-Kubernetes-Application-Developer-CKAD/index)
- [Ultimate CKAD Mock Exam Series (KodeKloud)](https://notes.kodekloud.com/docs/Ultimate-Certified-Kubernetes-Application-Developer-CKAD-Mock-Exam-Series/index)
- [KodeKloud Notes MCP Server (KodeKloud)](https://notes.kodekloud.com/mcp)
- [Sidecar Containers (Kubernetes)](https://kubernetes.io/docs/concepts/workloads/pods/sidecar-containers/)
- [Init Containers (Kubernetes)](https://kubernetes.io/docs/concepts/workloads/pods/init-containers/)
- [Jobs (Kubernetes)](https://kubernetes.io/docs/concepts/workloads/controllers/job/)
- [Deployments (Kubernetes)](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/)
- [ConfigMaps (Kubernetes)](https://kubernetes.io/docs/concepts/configuration/configmap/)
- [Configure a Security Context for a Pod or Container (Kubernetes)](https://kubernetes.io/docs/tasks/configure-pod-container/security-context/)
- [Resource Quotas (Kubernetes)](https://kubernetes.io/docs/concepts/policy/resource-quotas/)
- [Network Policies (Kubernetes)](https://kubernetes.io/docs/concepts/services-networking/network-policies/)
- [Liveness, Readiness, and Startup Probes (Kubernetes)](https://kubernetes.io/docs/concepts/configuration/liveness-readiness-startup-probes/)
- [Deprecated API Migration Guide (Kubernetes)](https://kubernetes.io/docs/reference/using-api/deprecation-guide/)
- [kubectl Quick Reference (Kubernetes)](https://kubernetes.io/docs/reference/kubectl/quick-reference/)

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
      "description": "My revision notes for the Certified Kubernetes Application Developer (CKAD) exam, one section per domain, from multi-container pods to probes, with exam cues and the imperative commands that save time.",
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
