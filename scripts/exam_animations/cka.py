from common import *

DATE = "2026-12-23"
L = [("active", ACCENT), ("works", GREEN), ("broken", RED)]
L2 = [("active", ACCENT), ("second path", TEAL)]


# ---------------------------------------------------------------- architecture
def a_kubeadm(c, k):
    c.panel(20, 90, 1160, 540, "A new cluster")
    c.box(50, 150, 330, 120, "cp01", "the control plane node", "kubeadm init", st=at(k, 1))
    c.box(50, 390, 330, 120, "node01", "a worker", "kubeadm join, with a token", st=at(k, 2))
    c.box(480, 270, 240, 120, "CNI plugin", "gives the pods", "a network", st=at(k, 3, "teal"))
    ready = k >= 3
    c.arrow([(215, 390), (215, 270)], at(k, 2))
    c.arrow([(480, 310), (430, 310), (430, 210), (380, 210)], at(k, 3, "teal"))
    c.arrow([(480, 350), (430, 350), (430, 450), (380, 450)], at(k, 3, "teal"))
    s, col = ("Ready   ", GREEN) if ready else ("NotReady", RED)
    rows = ["$ kubectl get nodes", ("NAME     STATUS", MUTED), [("cp01     ", INK), (s, col)]]
    if k >= 2:
        rows.append([("node01   ", INK), (s, col)])
    c.code(800, 245, 350, rows, step=32, h=170, size=15)


def a_static(c, k):
    c.panel(20, 90, 1160, 540, "Node cp01")
    c.code(50, 150, 400, ["/etc/kubernetes/manifests", "  etcd.yaml", "  kube-apiserver.yaml", "  kube-controller-manager.yaml",
                          "  kube-scheduler.yaml"], step=34, h=192, hl=(1, 2, 3, 4) if k == 1 else ())
    c.box(540, 190, 200, 110, "kubelet", "watches the", "directory", st=pick(k <= 2))
    c.arrow([(450, 245), (540, 245)], pick(k == 1))
    for i, n in enumerate(("etcd", "kube-apiserver", "kube-controller-manager", "kube-scheduler")):
        y = 135 + i * 62
        c.box(850, y, 300, 50, n, st=at(k, 2, "green"), size=15.5)
        c.arrow([(740, 245), (795, 245), (795, y + 25), (850, y + 25)], at(k, 2, "green"))
    c.code(50, 440, 520, ["/etc/kubernetes/pki", "  apiserver.crt    # expires after one year"], step=34, h=90,
           hl=(1,) if k == 3 else ())
    c.box(630, 440, 520, 90, "certificates", "kubeadm issues them and can renew them", st=at(k, 3, "teal"))
    c.arrow([(630, 485), (570, 485)], at(k, 3, "teal"))


def a_ha(c, k):
    c.panel(20, 90, 1160, 540, "Three control plane nodes")
    c.box(50, 280, 230, 120, "kubectl, workers", "use one address", mono=False)
    c.box(390, 280, 290, 120, "load balancer", "lb.example.com:6443", st="on", mono=False, sub_mono=True)
    c.arrow([(280, 340), (390, 340)], "on")
    for i in range(3):
        y = 135 + i * 150
        dead = k == 2 and i == 0
        c.box(850, y, 300, 110, f"cp0{i + 1}", "kube-apiserver, etcd", *([("down", RED)] if dead else []),
              st="red" if dead else "green" if k == 2 else "idle")
        c.arrow([(680, 340), (765, 340), (765, y + 55), (850, y + 55)] if i != 1 else [(680, 340), (850, 340)],
                "dim" if dead else "green" if k == 2 else "on")
    if k == 2:
        note(c, 605, "The cluster still answers with one node down.", GREEN, True)


def a_upgrade(c, k):
    c.panel(20, 90, 1160, 540, "From 1.36 to 1.37")
    steps = (("control plane", "cp01", 1), ("each worker", "node01, then node02", 2), ("new node", "node03", 3))
    for i, (n, who, when) in enumerate(steps):
        x = 50 + i * 373
        done = k >= when
        ver = "v1.37.1" if done else "not joined" if i == 2 else "v1.36.0"
        c.box(x, 160, 354, 130, n, who, (ver, GREEN if done else MUTED), mono=False, st=at(k, when, "green"))
        if i:
            c.arrow([(x - 19, 225), (x, 225)], at(k, when, "green"), head=False)
    c.box(50, 370, 354, 110, "kubeadm upgrade apply", "on the first one", st=at(k, 1), size=15.5)
    c.box(423, 370, 354, 110, "kubeadm upgrade node", "drain it, upgrade it, uncordon it", st=at(k, 2), size=15.5)
    c.box(796, 370, 354, 110, "kubeadm join", "it has nothing to upgrade,", "only the right packages", st=at(k, 3), size=15.5)
    for i in range(3):
        c.arrow([(227 + i * 373, 370), (227 + i * 373, 290)], at(k, i + 1))
    note(c, 560, "1.36 to 1.38 takes two upgrades.")


def a_etcd(c, k):
    c.panel(20, 90, 1160, 540, "Backup and restore")
    c.box(50, 160, 300, 120, "etcd", "/var/lib/etcd", "every object of the cluster", st=at(k, 1), sub_size=13.5)
    c.box(450, 160, 300, 120, "/opt/backup.db", "the snapshot", st=pick(k <= 2, other="idle"))
    c.box(850, 160, 300, 120, "new directory", "/var/lib/etcd-restored", st=at(k, 2, "teal"))
    c.arrow([(350, 220), (450, 220)], at(k, 1))
    c.arrow([(750, 220), (850, 220)], at(k, 2, "teal"))
    c.text(400, 208, "save", 14, ACCENT if k == 1 else MUTED, "middle")
    c.text(800, 208, "restore", 14, at(k, 2, TEAL, FAINT, MUTED), "middle")
    new = k >= 3
    c.code(50, 370, 700, ["# /etc/kubernetes/manifests/etcd.yaml", "  - hostPath:",
                          [("      path: ", INK), ("/var/lib/etcd-restored" if new else "/var/lib/etcd", GREEN if new else INK)],
                          "    name: etcd-data"], step=33, h=152, hl=(2,) if new else ())
    c.box(850, 386, 300, 120, "kubelet", "restarts etcd with", "the restored data", st=at(k, 3, "green"))
    c.arrow([(750, 446), (850, 446)], at(k, 3, "green"))


def a_kubeconfig(c, k):
    yaml(c, k, "kubeconfig", ["clusters:", "  - name: kubernetes", "users:", "  - name: jane", "    user:",
                              "      client-certificate-data: LS0t...", "contexts:", "  - name: jane", "    context:",
                              "      cluster: kubernetes", "      user: jane", "current-context: jane"],
         [(0, 1), (2, 3, 4, 5), (6, 7, 8, 9, 10), (11,)],
         (("clusters", "where, the address and the CA"), ("users", "who, the certificate in base64"),
          ("contexts", "one cluster with one user"), ("current-context", "the pair that kubectl uses now")), step=35)


def a_rbac(c, k):
    table(c, k, "Which role with which binding", ("the permissions", "the binding", "where they apply"),
          (("Role", "RoleBinding", ("one namespace", "green")), ("ClusterRole", "ClusterRoleBinding", ("the whole cluster", "green")),
           ("ClusterRole", "RoleBinding", ("one namespace", "green")), ("Role", "ClusterRoleBinding", ("not possible", "red"))),
          (320, 360, 340), mono=(0, 1), arrows=True, x_gap=40, h=88, gap=20)


def a_csr(c, k):
    c.panel(20, 90, 1160, 540, "A certificate for jane")
    chain(c, k, 170, (("jane.csr", "/CN=jane,", "the user name"), ("CSR object", "the file in base64,", "sent to the API"),
                      ("approve", "kubectl certificate", "approve jane"), ("jane.crt", "signed by the CA", "of the cluster")),
          h=130, gap=50)
    c.code(50, 380, 700, [("$ kubectl create clusterrolebinding jane-nodes \\", INK if k >= 5 else FAINT),
                          ("    --clusterrole=node-reader --user=jane", INK if k >= 5 else FAINT)], step=32, h=92)
    c.box(800, 380, 350, 92, "RBAC", "the CN is the name in --user", st=pick(k >= 5, "green", "dim"))
    c.arrow([(750, 426), (800, 426)], pick(k >= 5, "green", "dim"))
    note(c, 560, "Kubernetes has no object for users.", MUTED)


def a_identity(c, k):
    c.panel(20, 90, 1160, 540, "Pod api-client calls the API")
    pod(c, 50, 140, 470, 250, "pod api-client")
    c.box(80, 170, 410, 80, "curl", "https://kubernetes.default", sub_mono=True, st="on")
    c.box(80, 275, 410, 78, "token and ca.crt", "under /var/run/secrets/kubernetes.io/serviceaccount", mono=False,
          st=at(k, 2, "teal"), sub_size=13)
    c.box(820, 150, 330, 100, "kube-apiserver", "the kubernetes Service", st="on")
    ok = k >= 2
    c.arrow([(490, 210), (820, 210)], "green" if ok else "red", dash=not ok)
    c.text(665, 198, "with the token" if ok else "without a token", 14, GREEN if ok else RED, "middle", True)
    c.box(820, 300, 330, 100, "200" if ok else "403", ("system:serviceaccount:shop:api-client" if ok else "system:anonymous", GREEN if ok
          else RED), ("if RBAC allows it" if ok else "", MUTED), st="green" if ok else "red", color=GREEN if ok else RED, sub_mono=True, sub_size=13)
    c.arrow([(985, 250), (985, 300)], "green" if ok else "red")
    c.code(50, 450, 1100, ['curl --cacert $SA/ca.crt -H "Authorization: Bearer $(cat $SA/token)" \\',
                           "  https://kubernetes.default/api/v1/secrets"] if ok else
           ["curl -k https://kubernetes.default/api/v1/secrets", ""], step=32, h=92)


def a_extend(c, k):
    c.panel(20, 90, 1160, 540, "Two ways to extend a cluster")
    c.box(50, 150, 340, 120, "CRD", "adds a kind to the API,", "such as ClusterIssuer", st=at(k, 1))
    c.box(470, 150, 340, 120, "operator", "acts on the objects,", "such as cert-manager", st=at(k, 1))
    c.arrow([(390, 210), (470, 210)], at(k, 1))
    for i, (n, a, b) in enumerate((("CNI", "networking", "/etc/cni/net.d"), ("CSI", "storage", "kubectl get csidrivers"),
                                   ("CRI", "the container runtime", "crictl info"))):
        c.box(50 + i * 373, 380, 354, 130, n, a, (b, TEAL if k >= 2 else FAINT), st=at(k, 2, "teal"))
    c.text(600, 350, "interfaces that a plugin implements", 15, TEAL if k >= 2 else FAINT, "middle", True)


def a_kustomize(c, k):
    c.panel(20, 90, 1160, 540, "One base, two overlays")
    gone = k >= 3
    c.box(50, 260, 260, 150, "base", "Deployment api", ("HorizontalPodAutoscaler", GREEN if k == 2 else MUTED),
          ("ConfigMap removed" if gone else "ConfigMap old-config", RED if gone else MUTED), st=pick(k <= 3))
    for i, n in enumerate(("staging", "prod")):
        y = 150 + i * 240
        c.box(430, y, 250, 120, n, "its own patches", ("max 4 replicas" if i == 0 else "max 8 replicas", TEAL), st=at(k, 1, "teal"))
        c.arrow([(310, 335), (370, 335), (370, y + 60), (430, y + 60)], pick(k <= 2))
        c.box(850, y, 300, 120, f"api-{n}", "the namespace in the cluster",
              ("old-config is still there" if gone else "gets everything from the base", RED if gone else MUTED),
              st="red" if gone else at(k, 2, "green"))
        c.arrow([(680, y + 60), (850, y + 60)], at(k, 2, "green") if not gone else "idle")
    c.text(765, 320, "apply -k", 14, MUTED, "middle", mono=True)
    if k >= 4:
        note(c, 600, "Delete it yourself with kubectl delete in each namespace.", RED, True)


ARCH = {
    "name": "cka-revision-architecture", "date": DATE,
    "kicker": "DOMAIN 4 · CLUSTER ARCHITECTURE, INSTALLATION AND CONFIGURATION · 25%", "legend": L2[:1] + [("works", GREEN), ("broken", RED)],
    "lead": "Animated revision of the Cluster Architecture, Installation and Configuration domain, with the nodes, the files, or "
            "the objects in the middle and a box with what to remember below.",
    "steps": [
        Step("kubeadm init creates the control plane, join adds nodes, and the CNI makes them Ready.", a_kubeadm, 3,
             ("NotReady right after the install", "It usually means that the CNI plugin is missing.")),
        Step("The control plane runs as static pods, and kubeadm issues its certificates for one year.", a_static, 3,
             ("Edit the manifest, and the kubelet restarts the pod", "Don't leave a copy of a manifest in that directory.")),
        Step("A high availability control plane has more than one node behind a load balancer.", a_ha, 2,
             ("--control-plane-endpoint", "Every node and every kubeconfig uses the address of the load balancer.")),
        Step("An upgrade goes one minor version at a time, the control plane first, then each worker.", a_upgrade, 3,
             ("A new node only joins", "Install the packages at the version of the control plane before kubeadm join.")),
        Step("A backup of the cluster is a snapshot of etcd, and a restore goes to a new directory.", a_etcd, 3,
             ("A restore has two parts", "Write the snapshot to a new directory, then point the etcd manifest to it."),
             {1: [[(350, 220), (450, 220)]], 2: [([(750, 220), (850, 220)], TEAL)]}),
        Step("A kubeconfig has clusters, users, and the contexts that pair them.", a_kubeconfig, 4,
             ("--kubeconfig reads any file", "Add --raw to see the certificate data that kubectl config view hides.")),
        Step("The binding decides where the permissions of a role apply.", a_rbac, 4,
             ("A ClusterRole with a RoleBinding", "It's one set of permissions that you can reuse in each namespace.")),
        Step("A CertificateSigningRequest gives a new user a certificate signed by the cluster.", a_csr, 5,
             ("The CN is the user name", "The certificate says who it is, and RBAC says what it can do.")),
        Step("A pod reaches the API with the token of its ServiceAccount.", a_identity, 2,
             ("403 for system:anonymous", "The request had no token. With one, RBAC looks at the ServiceAccount.")),
        Step("A CRD adds a kind to the API, and CNI, CSI, and CRI plug in the network, storage, and runtime.", a_extend, 2,
             ("Know where to look", "The CNI configuration is on the node, and the CSI drivers are in the API.")),
        Step("Kustomize builds each overlay from the base, and it keeps no state.", a_kustomize, 4,
             ("Adding reaches every overlay, removing doesn't delete", "Check with kubectl kustomize and kubectl diff before "
              "you apply.")),
    ],
}


# ---------------------------------------------------------------- workloads
def w_scheduler(c, k):
    c.panel(20, 90, 1160, 540, "A pod that asks for 2 CPUs")
    c.box(50, 280, 200, 120, "gpu-job", "cpu 2", ("Pending" if k < 4 else "Running", ACCENT if k < 4 else GREEN), st=pick(k < 4, "on", "green"))
    c.text(480, 140, "1  filter", 15, ACCENT if k in (1, 2) else MUTED, "middle", True)
    c.text(905, 140, "2  score", 15, ACCENT if k == 3 else MUTED if k > 3 else FAINT, "middle", True)
    rows = (("node01", "1 CPU free", "doesn't fit", 0), ("node02", "a taint it doesn't tolerate", "filtered out", 0),
            ("node03", "4 CPUs free", "fits", 60), ("node04", "8 CPUs free", "fits", 85))
    for i, (n, why, res, sc) in enumerate(rows):
        y = 160 + i * 112
        seen = k >= 2
        ok = sc > 0
        c.box(330, y, 300, 92, n, why, *([(res, GREEN if ok else RED)] if seen else []),
              st=("green" if ok else "red") if k == 2 else ("idle" if ok or not seen else "dim") if k != 1 else "on")
        if ok:
            best = n == "node04"
            c.box(790, y, 230, 92, "best score" if best and k >= 3 else "lower score" if k >= 3 else "", mono=False, center=True,
                  st=pick(k >= 3, "green" if best else "idle", "dim"), size=15.5)
            c.arrow([(630, y + 46), (790, y + 46)], at(k, 3))
    if k >= 4:
        c.text(905, 230, "The pod goes to node04.", 15, GREEN, "middle", True)
        c.text(905, 256, "With no node left, it stays Pending.", 14, RED, "middle")


def w_taint(c, k):
    c.panel(20, 90, 1160, 540, "Two nodes, one with a taint")
    c.box(50, 170, 300, 120, "web", "no toleration", st=at(k, 1, "red"))
    c.box(50, 390, 300, 120, "gpu-job", "tolerates dedicated=gpu", st=at(k, 2, "green"))
    c.box(780, 170, 370, 120, "node01", ("dedicated=gpu:NoSchedule", RED), "the taint", sub_mono=False, st="on")
    c.box(780, 390, 370, 120, "node02", "no taint", st="idle")
    c.arrow([(350, 210), (780, 210)], at(k, 1, "red"), dash=True)
    c.text(565, 198, "kept away", 14, at(k, 1, RED, FAINT, MUTED), "middle", True)
    if k >= 2:
        c.arrow([(350, 430), (560, 430), (560, 250), (780, 250)], at(k, 2, "green"))
        c.text(575, 350, "allowed", 14, GREEN if k == 2 else MUTED, "start", True)
    if k >= 3:
        c.arrow([(350, 470), (780, 470)], "teal")
        c.text(665, 458, "it can also go here", 14, TEAL, "middle", True)


def w_affinity(c, k):
    c.panel(20, 90, 1160, 540, "The labels of the node")
    rows = (("nodeSelector", "disktype: ssd", "one label match"), ("required", "gpu In [nvidia]", "a hard rule, or it stays Pending"),
            ("preferred", "zone In [a], weight 50", "a preference, any node if none matches"))
    for i, (n, r, w) in enumerate(rows):
        y = 150 + i * 145
        c.box(50, y, 420, 115, n, r, w, st=at(k, i + 1, "teal" if i == 2 else "on"))
    nodes = (("node01", "disktype=ssd", "gpu=nvidia"), ("node02", "disktype=ssd", "no gpu"), ("node03", "disktype=hdd", "no gpu"))
    good = {1: (1, 1, 0), 2: (1, 0, 0), 3: (1, 1, 1)}[k]
    for i, (n, a, b) in enumerate(nodes):
        y = 150 + i * 145
        c.box(800, y, 350, 115, n, a, b, sub_mono=True, st="green" if good[i] else "dim")
        c.arrow([(470, 207 + (k - 1) * 145), (640, 207 + (k - 1) * 145), (640, y + 57), (800, y + 57)],
                ("teal" if k == 3 else "green") if good[i] else "dim")


def w_anti(c, k):
    c.panel(20, 90, 1160, 540, "Deployment important, 3 replicas and two workers")
    c.code(50, 140, 480, ["podAntiAffinity:", "  labelSelector:", "    matchLabels:", "      id: important",
                          "  topologyKey: kubernetes.io/hostname"], step=32, h=182, hl=(3,) if k == 1 else (4,))
    for i in range(2):
        y = 140 + i * 160
        c.rect(640, y, 510, 135, WHITE, LINE, 14)
        c.text(656, y + 26, f"node0{i + 1}", 14, MUTED, bold=True)
        c.box(665, y + 42, 225, 74, "pod", "id: important", sub_mono=True, st="green")
        c.box(905, y + 42, 220, 74, "" if k < 2 else "refused", *([] if k < 2 else ["the same label"]), mono=False,
              st="red" if k == 2 else "dim")
    c.box(640, 480, 510, 90, "third pod", ("Pending", RED if k >= 3 else FAINT), mono=False, st=at(k, 3, "red"))
    c.box(50, 390, 480, 110, "topologySpreadConstraints", "maxSkew: 1", "the same result", sub_mono=False, st=at(k, 4, "teal"))


def w_priority(c, k):
    c.panel(20, 90, 1160, 540, "A cluster with no room left")
    c.box(50, 180, 310, 130, "critical", "priorityClassName: high", ("Pending" if k == 1 else "Running", ACCENT if k == 1 else GREEN),
          st=pick(k == 1, "on", "green"), sub_mono=False)
    c.rect(560, 140, 590, 400, WHITE, LINE, 14)
    c.text(576, 166, "node01", 14, MUTED, bold=True)
    c.box(590, 185, 530, 90, "critical" if k >= 2 else "batch", "value 1000000" if k >= 2 else "value 0",
          st=pick(k >= 2, "green", "red"))
    c.box(590, 300, 530, 90, "api", "value 1000000", st="idle")
    c.box(590, 415, 530, 90, "web", "value 1000000", st="idle")
    c.arrow([(360, 230), (590, 230)], pick(k >= 2, "green", "on"))
    c.text(460, 218, "takes its place" if k >= 2 else "preempts", 14, GREEN if k >= 2 else ACCENT, "middle", True)
    c.box(50, 400, 310, 110, "batch", ("Pending" if k >= 2 else "", RED), "waits for a node with room" if k >= 2 else "",
          st=pick(k >= 2, "red", "dim"))


def w_qos(c, k):
    table(c, k, "Who the kubelet evicts first", ("class", "requests and limits", "when memory runs out"),
          (("BestEffort", "none at all", ("goes first", "red")), ("Burstable", "some of them", ("goes next", "on")),
           ("Guaranteed", "equal, in every container", ("goes last", "green"))), (300, 420, 300), h=115, gap=25, x_gap=40,
          arrows=True)


def w_static(c, k):
    c.panel(20, 90, 1160, 540, "Two pods without the scheduler")
    c.box(50, 150, 420, 110, "static-web.yaml", "in /etc/kubernetes/manifests of node01", st=at(k, 1))
    c.box(560, 150, 220, 110, "kubelet", "creates it", st=at(k, 1))
    c.box(870, 150, 280, 110, "static-web-node01", "a static pod", st=at(k, 1, "green"), size=15.5)
    c.arrow([(470, 205), (560, 205)], at(k, 1))
    c.arrow([(780, 205), (870, 205)], at(k, 1, "green"))
    c.box(50, 340, 420, 110, "nodeName: node01", "written in the pod", st=at(k, 2))
    c.box(870, 340, 280, 110, "web", "runs on node01", st=at(k, 2, "green"))
    c.arrow([(470, 395), (870, 395)], at(k, 2, "green"))
    c.box(560, 490, 220, 100, "kube-scheduler", "never sees them", st=pick(k >= 3, "red", "dim"))


def w_controller(c, k):
    c.panel(20, 90, 1160, 540, "Who creates the pods")
    rows = (("Deployment web", "web-7d9c5b8f6-x2x4q", "a random name"), ("StatefulSet db", "db-0, db-1", "a number, in order"),
            ("DaemonSet agent", "agent-k7k2p", "one on each node that accepts it"))
    for i, (a, b, d) in enumerate(rows):
        y = 140 + i * 125
        st = at(k, i + 1)
        c.box(50, y, 330, 100, a, "the controller", st=st)
        c.box(500, y, 650, 100, b, d, st=st)
        c.arrow([(380, y + 50), (500, y + 50)], st)
    c.code(50, 525, 1100, [("$ kubectl scale sts db -n shop --replicas=1", INK if k >= 4 else FAINT)], h=60, hl=())
    if k >= 4:
        c.text(1130, 552, "# delete a pod, and it comes back", 14.5, MUTED, "end", mono=True)


def w_hpa(c, k):
    c.panel(20, 90, 1160, 540, "HorizontalPodAutoscaler web, target 70%")
    c.box(50, 160, 280, 120, "metrics-server", "measures the CPU", "of each pod", st=at(k, 1, "teal"))
    c.box(460, 160, 280, 120, "HPA web", "compares it with", "the CPU request", st=pick(k <= 2))
    c.box(870, 160, 280, 120, "Deployment web", ("4 replicas" if k >= 3 else "2 replicas", GREEN if k >= 3 else INK),
          "between 2 and 10", st=at(k, 3, "green"))
    c.arrow([(330, 220), (460, 220)], at(k, 1, "teal"))
    c.arrow([(740, 220), (870, 220)], at(k, 3, "green"))
    use = {1: ("cpu: <unknown>/70%", RED)}.get(k, ("cpu: 140%/70%", RED) if k == 2 else ("cpu: 70%/70%", GREEN))
    c.code(50, 370, 1100, ["$ kubectl get hpa", [("web   Deployment/web   ", INK), use]], step=34, h=94, size=15.5)
    c.box(50, 505, 1100, 84, "requests.cpu", "without it, a percentage has nothing to compare with, and the target stays <unknown>",
          st=pick(k == 1, "red", "idle"))


WORK = {
    "name": "cka-revision-workloads", "date": DATE, "kicker": "DOMAIN 3 · WORKLOADS AND SCHEDULING · 15%", "legend": L,
    "lead": "Animated revision of the Workloads and Scheduling domain, with the pod or its rule on the left, the nodes on the "
            "right, and a box with what to remember below.",
    "steps": [
        Step("The scheduler filters out the nodes that can't take the pod, and scores the rest.", w_scheduler, 4,
             ("Pending means that no node passed the filter", "kubectl describe pod says which rule each node failed.")),
        Step("A taint keeps pods away, and a toleration allows a pod without attracting it.", w_taint, 3,
             ("A toleration isn't enough to choose a node", "Add a nodeSelector or an affinity to send the pod there.")),
        Step("Node affinity places pods by the labels of the node, as a hard rule or a preference.", w_affinity, 3,
             ("nodeSelector for one label, affinity for the rest", "A hard rule that no node matches leaves the pod Pending.")),
        Step("Pod anti-affinity keeps two pods with the same label off the same node.", w_anti, 4,
             ("topologyKey: kubernetes.io/hostname", "It means one per node. With more replicas than nodes, the extra one waits.")),
        Step("A PriorityClass lets an important pod take the place of a less important one.", w_priority, 2,
             ("Priority is for the scheduler", "It evicts lower pods only when the important one doesn't fit anywhere.")),
        Step("The Quality of Service class decides which pods the kubelet evicts first.", w_qos, 3,
             ("The class comes from the requests and limits", "You don't set it. Read it in status.qosClass.")),
        Step("The kubelet creates a static pod by itself, and nodeName also skips the scheduler.", w_static, 3,
             ("They run even without the scheduler", "The name of a static pod ends with the name of the node.")),
        Step("The controller creates the pods and brings them back, so it's what you scale.", w_controller, 4,
             ("Read ownerReferences when the name doesn't tell", "The number at the end of the name is a StatefulSet.")),
        Step("The autoscaler adds replicas when the usage passes a percentage of the CPU request.", w_hpa, 3,
             ("It needs metrics-server and a CPU request", "2 pods at 140% become 4 pods at about 70%."),
             {3: [([(740, 220), (870, 220)], GREEN)]}),
    ],
}


# ---------------------------------------------------------------- networking
def n_stable(c, k):
    c.panel(20, 90, 1160, 540, "Service web-svc in the namespace shop")
    c.box(50, 270, 220, 120, "client", "knows only", "the Service", mono=False)
    c.box(400, 270, 280, 120, "web-svc", "10.96.40.12,", "always the same", st="on")
    c.arrow([(270, 330), (400, 330)], "on")
    new = k >= 2
    c.box(850, 160, 300, 110, "web", "10.244.1.7", ("deleted" if new else "Running", RED if new else GREEN), st=pick(new, "dim", "green"))
    c.box(850, 400, 300, 110, "web", "10.244.2.9" if new else "", ("a new pod, a new IP" if new else "", GREEN), st=pick(new, "green", "dim"))
    c.arrow([(680, 310), (765, 310), (765, 215), (850, 215)], pick(new, "dim", "on"))
    c.arrow([(680, 350), (765, 350), (765, 455), (850, 455)], pick(new, "green", "dim"))


def n_types(c, k):
    table(c, k, "Types of Service", ("type", "what it adds", "who reaches it"),
          (("ClusterIP", "a virtual IP, the default", "pods in the cluster"), ("NodePort", "a port on every node", "anyone who reaches a node"),
           ("LoadBalancer", "an external IP from the cloud", "clients outside the cluster"), ("clusterIP: None", "headless, no virtual IP",
                                                                              "DNS returns the pod IPs")),
          (280, 420, 360), h=95, gap=20)


def n_proxy(c, k):
    c.panel(20, 90, 1160, 540, "The node node01")
    c.box(50, 150, 240, 120, "kube-apiserver", "Services and", "their endpoints", st=pick(k == 1))
    c.box(400, 150, 260, 120, "kube-proxy", "one on every node", st="on")
    c.arrow([(290, 210), (400, 210)], pick(k == 1))
    c.box(790, 150, 360, 120, "iptables", "rules with the name of", "the Service in a comment", st=at(k, 2, "teal"))
    c.arrow([(660, 210), (790, 210)], at(k, 2, "teal"))
    c.code(50, 320, 1100, [("$ iptables-save | grep web-svc", INK if k >= 2 else FAINT),
                           ('-A KUBE-SERVICES -d 10.96.40.12/32 ... --comment "shop/web-svc cluster IP"', TEAL if k >= 2 else FAINT)],
           step=32, h=92)
    c.box(50, 470, 240, 110, "a pod", "calls 10.96.40.12", mono=False, st=at(k, 3))
    c.box(400, 470, 260, 110, "the kernel", "changes the address", "to a pod IP", mono=False, st=at(k, 3))
    c.box(790, 470, 360, 110, "pod web", "10.244.1.7", st=at(k, 3, "green"))
    c.arrow([(290, 525), (400, 525)], at(k, 3))
    c.arrow([(660, 525), (790, 525)], at(k, 3, "green"))


def n_cidr(c, k):
    c.panel(20, 90, 1160, 540, "The range of the Service IPs")
    new = k >= 2
    c.box(50, 150, 340, 110, "kube-apiserver", "--service-cluster-ip-range", sub_mono=True, st=pick(k == 2), sub_size=13)
    c.box(50, 300, 340, 110, "kube-controller-manager", "--service-cluster-ip-range", sub_mono=True, st=pick(k == 2), sub_size=13)
    c.box(50, 450, 340, 110, "ServiceCIDR", "new-range" if new else "kubernetes", sub_mono=True, st=pick(k == 2, "teal", "idle"))
    c.box(520, 290, 250, 130, "range", ("11.96.0.0/12" if new else "10.96.0.0/12", ACCENT), sub_mono=True, st="on")
    for y in (205, 355, 505):
        c.arrow([(390, y), (455, y), (455, 355), (520, 355)] if y != 355 else [(390, 355), (520, 355)], pick(k == 2))
    c.box(890, 180, 260, 120, "web-svc", ("10.96.40.12", INK), "keeps its IP" if new else "", st=pick(k >= 3, "idle", "idle"))
    c.box(890, 410, 260, 120, "web-svc2" if k >= 3 else "", ("11.96.0.25" if k >= 3 else "", GREEN), "created after the change" if k >= 3 else "",
          st=pick(k >= 3, "green", "dim"))
    c.arrow([(770, 335), (830, 335), (830, 240), (890, 240)], pick(k == 1, "on", "idle"))
    c.arrow([(770, 375), (830, 375), (830, 470), (890, 470)], pick(k >= 3, "green", "dim"))


def n_dns(c, k):
    c.panel(20, 90, 1160, 540, "The name of a Service")
    parts = [("web-svc", ACCENT), (".", MUTED), ("shop", TEAL), (".svc.", MUTED), ("cluster.local", GREEN)]
    c.rect(50, 130, 1100, 74, "#f3f4f6", LINE, 8)
    c.text(600, 176, parts, 24, anchor="middle", mono=True, bold=True)
    for i, (a, b, st) in enumerate((("the Service", "web-svc", "on"), ("the namespace", "shop", "teal"), ("the zone", "cluster.local", "green"))):
        c.box(50 + i * 373, 230, 354, 80, a, b, mono=False, sub_mono=True, center=True, st=pick(k == 1, st))
    two = k >= 3
    c.code(50, 345, 700, [("# ConfigMap coredns in kube-system", MUTED), ".:53 {",
                          [("    kubernetes ", INK), ("custom-domain " if two else "", ACCENT), ("cluster.local", GREEN),
                           (" in-addr.arpa ip6.arpa", INK)], "    forward . /etc/resolv.conf", "}"], step=33, h=186,
           hl=(2,) if k >= 2 else ())
    c.box(810, 345, 340, 84, "CoreDNS", "answers for these zones", st=pick(k == 2))
    c.box(810, 447, 340, 84, "custom-domain", "the same Service, a second name", st=pick(k >= 3, "green", "dim"))
    c.text(600, 585, "Back the ConfigMap up first. A syntax error takes the DNS of the cluster down.", 15, RED if two else FAINT, "middle")


def n_gateway(c, k):
    c.panel(20, 90, 565, 540, "Ingress")
    c.panel(615, 90, 565, 540, "Gateway API")
    c.box(50, 250, 505, 150, "Ingress web", "host, TLS, paths, and Services,", "all in one object", st=pick(k == 1), center=True)
    c.box(640, 145, 515, 130, "Gateway main", "listeners and TLS", ("the operator owns it", ACCENT if k >= 2 else FAINT), st=at(k, 2))
    c.box(640, 345, 515, 130, "HTTPRoute web", "hostnames, paths, and backends", ("the application team owns it", TEAL if k >= 3 else FAINT),
          st=at(k, 3, "teal"))
    c.arrow([(897, 345), (897, 275)], at(k, 3, "teal"))
    c.text(912, 316, "parentRefs", 14, at(k, 3, TEAL, FAINT, MUTED), mono=True)
    c.text(302, 540, "one team for everything", 15, MUTED, "middle")
    c.text(897, 540, "two teams, two objects", 15, MUTED if k >= 3 else FAINT, "middle")


def n_match(c, k):
    c.panel(20, 90, 1160, 540, "HTTPRoute web, two rules for /auto")
    c.code(400, 135, 420, ["- matches:", "    - path:", "        value: /auto", "      headers:", "        - name: user-agent",
                           "          value: mobile"], step=30, h=196, hl=(1, 2, 3, 4, 5) if k == 1 else ())
    c.code(400, 400, 420, ["- matches:", "    - path:", "        value: /auto"], step=30, h=108, hl=(1, 2) if k == 2 else ())
    c.box(50, 170, 260, 110, "/auto", "user-agent: mobile", st=pick(k == 1), sub_mono=True)
    c.box(50, 400, 260, 110, "/auto", "any other client", st=at(k, 2, "teal"))
    c.box(910, 175, 240, 110, "web-mobile", "port 80", st=pick(k == 1, "green"))
    c.box(910, 400, 240, 110, "web-desktop", "port 80", st=at(k, 2, "teal"))
    c.arrow([(310, 225), (400, 225)], pick(k == 1))
    c.arrow([(820, 230), (910, 230)], pick(k == 1, "green"))
    c.arrow([(310, 455), (400, 455)], at(k, 2, "teal"))
    c.arrow([(820, 455), (910, 455)], at(k, 2, "teal"))
    c.text(610, 362, "path AND header", 14, ACCENT, "middle", True)
    if k >= 3:
        note(c, 575, "The match with more headers wins, even when it's written last.", ACCENT, True)


def n_policy(c, k):
    c.panel(20, 90, 1160, 540, "The policy backend-egress")
    c.box(50, 280, 240, 130, "backend", "selected by", "the policy", st="on")
    rows = (("db1", "1111", 1), ("db2", "2222", 2), ("vault", "3333", 3))
    for i, (n, p, w) in enumerate(rows):
        y = 130 + i * 155
        bad = i == 2
        st = at(k, w, "red" if bad else "green", after="red" if bad else "green")
        c.box(470, y, 270, 115, "no rule" if bad else f"rule {i + 1}", *([] if bad else [f"to {n}", f"AND port {p}"]), mono=False, st=st)
        c.box(890, y, 260, 115, n, f"port {p}", st=st)
        pts = [(290, 312 + i * 30), (380, 312 + i * 30), (380, y + 57), (470, y + 57)] if i != 1 else [(290, 342), (470, 342)]
        c.arrow(pts, st, dash=bad)
        c.arrow([(740, y + 57), (890, y + 57)], st, dash=bad)
    c.text(605, 270, "OR", 15, MUTED, "middle", True)
    if k >= 4:
        note(c, 600, "One rule with both databases and both ports would also allow db2 on 1111.", RED, True)


NET = {
    "name": "cka-revision-networking", "date": DATE, "kicker": "DOMAIN 5 · SERVICES AND NETWORKING · 20%", "legend": L,
    "lead": "Animated revision of the Services and Networking domain, with the client on the left, the Service, the route, or the "
            "policy in the middle, the pods on the right, and a box with what to remember below.",
    "steps": [
        Step("The IP of a pod changes with the pod, and the IP of the Service stays the same.", n_stable, 2,
             ("Clients use the Service, never the pod IP", "The pod IPs come from the CNI plugin."),
             {1: [[(270, 330), (400, 330)], [(680, 310), (765, 310), (765, 215), (850, 215)]],
              2: [[(270, 330), (400, 330)], ([(680, 350), (765, 350), (765, 455), (850, 455)], GREEN)]}),
        Step("The type of the Service decides who can reach it.", n_types, 4,
             ("Without a selector, nobody fills the endpoints", "Create the EndpointSlices of that Service by hand.")),
        Step("kube-proxy turns each Service into rules on the node, and the kernel follows them.", n_proxy, 3,
             ("iptables is the default mode", "Delete the Service, and its rules disappear."),
             {3: [[(290, 525), (400, 525)], ([(660, 525), (790, 525)], GREEN)]}),
        Step("A new Service range only reaches the Services created after the change.", n_cidr, 3,
             ("Two flags and one object", "Change both static pod manifests, then create a ServiceCIDR with the new range.")),
        Step("CoreDNS gives each Service a name, and its Corefile lists the zones it answers.", n_dns, 3,
             ("A second domain is one more word", "Add it to the kubernetes line, then restart CoreDNS.")),
        Step("An Ingress is one object, and the Gateway API splits the work in two.", n_gateway, 3,
             ("From Ingress to HTTPRoute", "Each path becomes a rule, and parentRefs names the Gateway.")),
        Step("In an HTTPRoute, a path and a header in the same match mean AND.", n_match, 3,
             ("Same item for AND, a separate item for OR", "The order of the rules doesn't decide between these two.")),
        Step("Each egress rule pairs its destination with its port, and separate rules mean OR.", n_policy, 4,
             ("db1 on 1111 and db2 on 2222 need two rules", "The policy only works with a CNI plugin that enforces it.")),
    ],
}


# ---------------------------------------------------------------- storage
def s_bind(c, k):
    c.panel(20, 90, 1160, 540, "From the pod to the disk")
    st = pick(k >= 3, "green", "on")
    c.box(50, 170, 260, 120, "pod", "mounts the claim", st=at(k, 1, "on"))
    c.box(445, 170, 310, 120, "PersistentVolumeClaim", "a request for storage", st=pick(k >= 3, "green", at(k, 1)), size=16)
    c.box(890, 170, 260, 120, "PersistentVolume", "a piece of storage", st=pick(k >= 3, "green", at(k, 2, "teal")), size=16)
    c.arrow([(310, 230), (445, 230)], at(k, 1))
    c.arrow([(755, 230), (890, 230)], pick(k >= 3, "green", "dim"))
    if k >= 3:
        c.text(822, 218, "Bound", 14, GREEN, "middle", True)
    for i, (a, b) in enumerate((("size", "at least what the claim asks"), ("access mode", "the same"), ("StorageClass", "the same, or none on both"))):
        c.box(50 + i * 373, 400, 354, 110, a, b, mono=False, center=True, st=pick(k >= 3, "green", "dim"))


def s_class(c, k):
    c.panel(20, 90, 1160, 540, "StorageClass fast")
    chain(c, k, 150, (("data", "a claim for 10Gi", "from fast"), ("fast", "the StorageClass"), ("ebs.csi.aws.com", "the CSI driver", "creates the disk"),
                      ("PersistentVolume", "10Gi,", ("Bound", GREEN))), h=120, gap=50)
    c.box(50, 390, 330, 120, "another claim", "names no class", mono=False, st=pick(k >= 5, other="dim"))
    c.box(520, 390, 330, 120, "the default class", "is-default-class: \"true\"", mono=False, sub_mono=True, st=pick(k >= 5, "teal", "dim"))
    c.arrow([(380, 450), (520, 450)], pick(k >= 5, "teal", "dim"))
    c.code(900, 390, 250, [("$ kubectl get sc", INK if k >= 5 else FAINT), ("fast (default)", TEAL if k >= 5 else FAINT)], step=36, h=120, size=14)


def s_modes(c, k):
    table(c, k, "Who can mount the volume", ("access mode", "short", "who"),
          (("ReadWriteOnce", "RWO", "every pod on one node"), ("ReadOnlyMany", "ROX", "many nodes, only to read"),
           ("ReadWriteMany", "RWX", "many nodes, to read and write"), ("ReadWriteOncePod", "RWOP", "a single pod in the cluster")),
          (380, 180, 500), mono=(0, 1), h=95, gap=20)


def s_reclaim(c, k):
    c.panel(20, 90, 1160, 540, "After kubectl delete pvc data")
    for i, (n, st, a, b, d) in enumerate((("Delete", "red", "the volume is deleted", "the data is gone", "the default of a StorageClass"),
                                          ("Retain", "green", "the volume is Released", "the data is still there",
                                           "you clean it up by hand"))):
        y = 160 + i * 210
        s = at(k, i + 1, st)
        c.box(50, y, 260, 130, "claim deleted", f"policy {n}", mono=False, st=s)
        c.box(430, y, 280, 130, n, d, st=s)
        c.box(830, y, 320, 130, a, (b, {"red": RED, "green": GREEN}[st] if k > i else FAINT), mono=False, st=s)
        c.arrow([(310, y + 65), (430, y + 65)], s)
        c.arrow([(710, y + 65), (830, y + 65)], s)


def s_wait(c, k):
    c.panel(20, 90, 1160, 540, "volumeBindingMode: WaitForFirstConsumer")
    c.box(50, 170, 260, 120, "data", "the claim", ("Pending" if k < 3 else "Bound", ACCENT if k < 3 else GREEN), st=pick(k < 3, "on", "green"))
    c.box(50, 400, 260, 120, "pod", "uses the claim", st=pick(k >= 2, "on", "dim"))
    c.arrow([(180, 400), (180, 290)], pick(k >= 2))
    for i, z in enumerate(("zone a", "zone b")):
        y = 140 + i * 240
        here = i == 1
        c.rect(560, y, 590, 205, WHITE, TEAL if here and k >= 2 else LINE, 14)
        c.text(576, y + 26, z, 14, TEAL if here and k >= 2 else MUTED, bold=True)
        c.box(585, y + 50, 250, 120, f"node0{i + 1}", *(["the pod runs here"] if here and k >= 2 else []), st="teal" if here and k >= 2 else "idle")
        c.box(875, y + 50, 250, 120, "volume" if here and k >= 3 else "", *(["created in the same zone"] if here and k >= 3 else []),
              st="green" if here and k >= 3 else "dim")
    c.arrow([(310, 460), (585, 460)], pick(k >= 2, "teal", "dim"))


STO = {
    "name": "cka-revision-storage", "date": DATE, "kicker": "DOMAIN 1 · STORAGE · 10%", "legend": L2 + [("bound", GREEN)],
    "lead": "Animated revision of the Storage domain, with the pod and its claim on the left, the volume on the right, and a box "
            "with what to remember below.",
    "steps": [
        Step("A pod mounts a claim, and the claim binds to a volume that matches it.", s_bind, 3,
             ("The application asks, the cluster provides", "The pod never names the volume, only the claim.")),
        Step("A StorageClass creates the volume on demand, and one class can be the default.", s_class, 5,
             ("No PersistentVolume to write", "A claim that names no class gets the default one."),
             {2: [[(287, 210), (337, 210)]], 3: [[(575, 210), (625, 210)]], 4: [[(862, 210), (912, 210)]]}),
        Step("The access mode says how many nodes or pods can mount the volume.", s_modes, 4,
             ("Once is about the node", "Two pods on the same node can share a ReadWriteOnce volume.")),
        Step("The reclaim policy decides what happens to the volume when the claim is deleted.", s_reclaim, 2,
             ("Change it before you delete the claim", "With Retain, the data stays and the volume waits for you.")),
        Step("With WaitForFirstConsumer, the volume is created in the zone of the first pod that uses it.", s_wait, 3,
             ("Pending is the normal state here", "The claim waits for a pod, so create the pod before you look for an error.")),
    ],
}


# ---------------------------------------------------------------- troubleshooting
def t_kubelet(c, k):
    c.panel(20, 90, 1160, 540, "The node node01")
    ok = k >= 4
    c.box(50, 160, 300, 120, "kubelet", ("active (running)" if ok else "inactive (dead)" if k >= 1 else "", GREEN if ok else RED),
          "a systemd service", st=pick(ok, "green", "red"))
    c.box(480, 160, 280, 120, "kube-apiserver", "waits for the report", "of the node", st="idle")
    c.box(890, 160, 260, 120, "node01", ("Ready" if ok else "NotReady", GREEN if ok else RED), st=pick(ok, "green", "red"))
    c.arrow([(350, 220), (480, 220)], pick(ok, "green", "red"), dash=not ok)
    c.arrow([(760, 220), (890, 220)], pick(ok, "green", "red"))
    what = (("1  state", "systemctl status kubelet"), ("2  why", "journalctl -u kubelet"), ("3  configuration", "/var/lib/kubelet/config.yaml"))
    for i, (a, b) in enumerate(what):
        c.box(50 + i * 373, 370, 354, 100, a, b, mono=False, sub_mono=True, st=at(k, i + 1))
    c.code(50, 520, 1100, [("$ systemctl daemon-reload && systemctl restart kubelet", INK if ok else FAINT)], h=60)


def t_control(c, k):
    c.panel(20, 90, 1160, 540, "Node cp01, the kube-apiserver is down")
    ok = k >= 4
    c.box(50, 150, 250, 110, "kubectl", ("answers again" if ok else "connection refused", GREEN if ok else RED), st=pick(ok, "green", "red"))
    c.box(470, 150, 270, 110, "kube-apiserver", "a static pod", ("Running" if ok else "exits", GREEN if ok else RED), st=pick(ok, "green", "red"))
    c.arrow([(300, 205), (470, 205)], pick(ok, "green", "red"), dash=not ok)
    c.box(890, 150, 260, 110, "kubelet", "still works,", "it reads the files", st="on")
    c.arrow([(890, 205), (740, 205)], pick(ok, "green", "idle"))
    what = (("1  on the node", "crictl ps -a"), ("2  its logs", "/var/log/pods"), ("3  the manifest", "/etc/kubernetes/manifests"))
    for i, (a, b) in enumerate(what):
        c.box(50 + i * 373, 340, 354, 100, a, b, mono=False, sub_mono=True, st=at(k, i + 1))
    c.code(50, 490, 1100, [[("--etcd-servers=https://127.0.0.1:", INK), ("2379" if ok else "2378", GREEN if ok else RED),
                            ("     # the kubelet recreates the pod after you save" if ok else "     # a wrong flag, path, or image", MUTED)]], h=60, size=15)


def t_breaks(c, k):
    table(c, k, "What stops when each one is down", ("component", "what you see"),
          (("kube-apiserver", "kubectl doesn't connect"), ("kube-scheduler", "new pods stay Pending, with no events"),
           ("kube-controller-manager", "a Deployment doesn't scale"), ("kubelet", "the node is NotReady")), (420, 640), h=95, gap=20,
          arrows=True, x_gap=40)


def t_crictl(c, k):
    c.panel(20, 90, 1160, 540, "Two ways to the same container")
    c.box(50, 150, 220, 110, "kubectl", "from anywhere", st=pick(k == 1))
    c.box(400, 150, 250, 110, "kube-apiserver", ("down" if k >= 2 else "", RED), st=pick(k >= 2, "red", "on"))
    c.box(50, 400, 220, 110, "crictl", "on the node, as root", st=at(k, 2, "green"))
    c.rect(730, 130, 420, 400, WHITE, LINE, 14)
    c.text(746, 156, "node01", 14, MUTED, bold=True)
    c.box(770, 175, 340, 85, "kubelet", st=pick(k == 1))
    c.box(770, 300, 340, 85, "containerd", "the container runtime", st="on")
    c.box(770, 425, 340, 85, "web", "a container", st=pick(k >= 2, "green", "on"))
    c.arrow([(270, 205), (400, 205)], pick(k == 1, "on", "red"), dash=k >= 2)
    c.arrow([(650, 205), (770, 205)], pick(k == 1, "on", "dim"))
    c.arrow([(940, 260), (940, 300)], pick(k == 1))
    c.arrow([(940, 385), (940, 425)], pick(k >= 2, "green", "on"))
    c.arrow([(270, 455), (560, 455), (560, 342), (770, 342)], at(k, 2, "green"))
    if k >= 2:
        c.text(415, 443, "no API needed", 14, GREEN, "middle", True)
    if k >= 3:
        note(c, 585, "It only sees the containers of its own node, so find the node first.", RED, True)


def t_status(c, k):
    table(c, k, "The status of a pod", ("status", "what happened", "where to look"),
          (("Pending", "no node, or a missing volume", ("kubectl describe pod",)), ("ImagePullBackOff", "the image didn't download", "the image name, the Secret"),
           ("CrashLoopBackOff", "the container keeps exiting", "kubectl logs --previous")), (320, 390, 350), h=115, gap=25, mono=(0,))


def t_service(c, k):
    c.panel(20, 90, 1160, 540, "A request to web.shop")
    items = (("DNS", "the name", "nslookup web"), ("selector", "the labels", "app: web"), ("endpoints", "the pod IPs", "10.244.1.7"),
             ("targetPort", "the container", "80"))
    for i, (n, a, b) in enumerate(items):
        x = 50 + i * 286
        c.box(x, 160, 242, 130, n, a, (b, INK if k > i else FAINT), st=at(k, i + 1, "on"))
        if i:
            c.arrow([(x - 44, 225), (x, 225)], at(k, i + 1))
    bad = (("no answer", "CoreDNS is down"), ("no match", "the endpoints are empty"), ("no ready pod", "a probe fails"), ("refused", "nobody listens there"))
    for i, (a, b) in enumerate(bad):
        x = 50 + i * 286
        st = pick(k == i + 1, "red", "dim" if k < i + 1 else "idle")
        c.box(x, 410, 242, 110, a, b, mono=False, st=st, color=RED if k > i else None)
        c.arrow([(x + 121, 290), (x + 121, 410)], st, dash=True)


TRB = {
    "name": "cka-revision-troubleshooting", "date": DATE, "kicker": "DOMAIN 2 · TROUBLESHOOTING · 30%", "legend": L,
    "lead": "Animated revision of the Troubleshooting domain, with the part that broke on top, the command or the place to look "
            "below it, and a box with what to remember.",
    "steps": [
        Step("A node goes NotReady when its kubelet stops reporting.", t_kubelet, 4,
             ("Start at the kubelet", "The usual cause is a wrong path or option, or a missing certificate.")),
        Step("When the kube-apiserver is down, the only access left is the node.", t_control, 4,
             ("Save the manifest and wait a few seconds", "The kubelet recreates the static pod by itself.")),
        Step("Each component breaks something different, so the symptom tells you where to look.", t_breaks, 4,
             ("Pending with no events is the scheduler", "With events, the scheduler works and tells you the reason.")),
        Step("crictl talks to the container runtime directly, without the API.", t_crictl, 3,
             ("crictl ps, inspect, and logs", "Run it as root on the node where the pod is.")),
        Step("The status of a pod tells you which part failed.", t_status, 3,
             ("The events have the reason", "They are the last lines of kubectl describe pod.")),
        Step("When a Service doesn't answer, check the parts of the path one by one.", t_service, 4,
             ("Endpoints first", "If they are empty, compare the selector with the labels of the pods.")),
    ],
}

ANIMS = [ARCH, WORK, NET, STO, TRB]
