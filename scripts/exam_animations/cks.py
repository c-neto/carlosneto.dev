from common import *

DATE = "2026-12-24"
L = [("active", ACCENT), ("allowed", GREEN), ("blocked", RED)]


# ---------------------------------------------------------------- cluster setup
def s_deny(c, k):
    c.panel(20, 90, 1160, 540, "Namespace shop")
    pol = {1: ("no policy", "every pod reaches every pod"), 2: ("default-deny", "podSelector {}, no rules"),
           3: ("web to db", "one more policy, only this path")}[k]
    c.box(380, 130, 440, 90, *pol, mono=False, center=True, st={1: "idle", 2: "red", 3: "green"}[k])
    c.box(50, 330, 260, 120, "web", st="on")
    c.box(470, 330, 260, 120, "db", st="on")
    c.box(890, 330, 260, 120, "batch", st="on")
    a = {1: "green", 2: "red", 3: "green"}[k]
    b = {1: "green", 2: "red", 3: "red"}[k]
    c.arrow([(310, 390), (470, 390)], a, dash=k == 2)
    c.arrow([(890, 390), (730, 390)], b, dash=k > 1)
    c.text(390, 378, "allowed" if a == "green" else "denied", 14, GREEN if a == "green" else RED, "middle", True)
    c.text(810, 378, "allowed" if b == "green" else "denied", 14, GREEN if b == "green" else RED, "middle", True)
    if k == 3:
        note(c, 540, "Policies only add permissions, so the default deny stays in place.")


def s_label(c, k):
    c.panel(20, 90, 1160, 540, "A client and a protected API")
    ok = k >= 2
    c.rect(50, 140, 420, 300, WHITE, LINE, 14)
    c.text(66, 166, "namespace gateway", 14, MUTED, bold=True)
    c.rect(730, 140, 420, 300, WHITE, LINE, 14)
    c.text(746, 166, "namespace api, no changes allowed", 14, MUTED, bold=True)
    c.box(80, 210, 360, 130, "gateway", "app: gateway", ("api-access: allowed" if ok else "no other label", GREEN if ok else RED),
          sub_mono=True, st=pick(ok, "green", "red"))
    c.box(760, 210, 360, 130, "api", "port 3000", ("from pods with api-access: allowed", ACCENT), st="on")
    c.arrow([(440, 275), (760, 275)], pick(ok, "green", "red"), dash=not ok)
    c.text(600, 263, "allowed" if ok else "denied", 14, GREEN if ok else RED, "middle", True)
    c.code(50, 480, 1100, ["$ kubectl -n gateway edit deploy gateway",
                           ("# add the label under spec.template.metadata.labels, so new pods keep it", MUTED)], step=32, h=92)


def s_metadata(c, k):
    c.panel(20, 90, 1160, 540, "A pod on a cloud node")
    bad = k == 1
    c.box(50, 180, 260, 120, "web", "any pod", "of the namespace shop", st="on")
    c.box(480, 180, 300, 120, "169.254.169.254", "the metadata endpoint", st="red" if bad else "idle")
    c.box(890, 180, 260, 120, "credentials", "of the node", ("exposed" if bad else "safe", RED if bad else GREEN), st="red" if bad else "green")
    c.arrow([(310, 240), (480, 240)], "red", dash=not bad)
    c.arrow([(780, 240), (890, 240)], "red" if bad else "dim")
    c.text(395, 228, "reaches it" if bad else "blocked", 14, RED, "middle", True)
    on = INK if k >= 2 else FAINT
    c.code(50, 390, 700, [("egress:", on), ("  - to:", on), ("      - ipBlock:", on), ("          cidr: 0.0.0.0/0", on),
                          ('          except: ["169.254.169.254/32"]', RED if k >= 2 else FAINT)], step=31, h=178, hl=(4,) if k >= 2 else ())
    c.box(810, 420, 340, 118, "ipBlock with except", "everything outside is allowed,", "minus this address", mono=False, st=at(k, 2))


def s_cilium(c, k):
    c.panel(20, 90, 1160, 540, "The policy web-rules")
    c.box(50, 270, 260, 130, "web", "endpointSelector", "role: web", st="on")
    rows = (("icmps, type 8", "egressDeny", "db", "ping is blocked", "red"),
            ("TCP", "allowed by another policy", "db", "still connects", "green"),
            ("authentication", "mode: required", "cache", "only with mutual authentication", "on"))
    for i, (n, w, d, r, st) in enumerate(rows):
        y = 135 + i * 155
        s = at(k, i + 1, st, after=st)
        c.box(440, y, 290, 115, n, w, st=s, size=16)
        c.box(860, y, 290, 115, d, r, st=s)
        pts = [(310, 305 + i * 30), (375, 305 + i * 30), (375, y + 57), (440, y + 57)] if i != 1 else [(310, 347), (440, 347)]
        c.arrow(pts, s, dash=st == "red")
        c.arrow([(730, y + 57), (860, y + 57)], s, dash=st == "red")


def s_items(c, k):
    yaml(c, k, "The CiliumNetworkPolicy default", ["egress:", '  - toCIDR: ["0.0.0.0/0"]', "  - toEndpoints:", "      - {}", "  - toEndpoints:",
                                                  "      - matchLabels:", "          k8s:io.kubernetes.pod.namespace: kube-system", "egressDeny:",
                                                  '  - toCIDR: ["169.254.169.254/32"]', "    toPorts:", "      - ports:",
                                                  '          - port: "80"'],
         [(1,), (2, 3), (4, 5, 6), (8, 9, 10, 11)],
         (("0.0.0.0/0", "addresses outside the cluster,", "not the pods"), ("{}", "the pods of its own namespace"),
          ("a separate item", "OR, here the DNS in kube-system"), ("inside one item", "AND, this address on port 80,", "and a deny always wins")),
         step=36)


def s_bench(c, k):
    c.panel(20, 90, 1160, 540, "The CIS Kubernetes Benchmark")
    chain(c, k, 150, (("benchmark", "a list of secure", "settings"), ("kube-bench", "runs every check", "on the node"),
                      ("fix", "the remediation", "of the failed check"), ("same check", "again, until", "it passes")), h=120, gap=50)
    ok = k >= 4
    rows = ["$ kube-bench run --targets=master --check=1.3.2",
            [("[PASS]" if ok else "[FAIL]", GREEN if ok else RED), (" 1.3.2 Ensure that the --profiling argument is set to false", INK)],
            ("# /etc/kubernetes/manifests/kube-controller-manager.yaml", MUTED if k >= 3 else FAINT),
            ("    - --profiling=false", ACCENT if k >= 3 else FAINT)]
    if k == 1:
        rows = [("$ kube-bench run --targets=master --check=1.3.2", FAINT), None, None, None]
    c.code(50, 360, 1100, rows, step=34, h=162, size=15, hl=(3,) if k >= 3 else ())


def s_tls(c, k):
    c.panel(20, 90, 1160, 540, "HTTPS for shop.example.com")
    c.box(50, 160, 260, 120, "client", "https://", ("sees your certificate" if k >= 2 else "sees another one", GREEN if k >= 2 else RED), mono=False)
    c.box(450, 160, 300, 120, "Ingress web", "tls:" if k >= 2 else "no tls block", "secretName: web-tls" if k >= 2 else "", sub_mono=True, st="on")
    c.box(890, 160, 260, 120, "Service web", "port 80")
    c.arrow([(310, 220), (450, 220)], pick(k >= 2, "green", "on"))
    c.arrow([(750, 220), (890, 220)], "idle")
    c.box(450, 370, 300, 120, "web-tls", "a kubernetes.io/tls Secret,", "in the same namespace", st=at(k, 2, "green"))
    c.arrow([(600, 370), (600, 280)], at(k, 2, "green"))
    c.box(50, 370, 260, 120, "tls.crt, tls.key", "the given files", st=at(k, 2))
    c.arrow([(310, 430), (450, 430)], at(k, 2))
    c.box(890, 370, 260, 120, "Dashboard", "off, or behind", "authentication", st=at(k, 3, "red"))
    if k >= 3:
        note(c, 560, "Never expose a GUI with a privileged ServiceAccount.", RED, True)


def s_binary(c, k):
    c.panel(20, 90, 1160, 540, "Is this the official kubelet?")
    c.box(50, 160, 300, 120, "kubelet", "the file on the node", st=pick(k <= 2))
    c.box(50, 390, 300, 120, "published hash", "dl.k8s.io, or the question", mono=False, st=pick(k <= 2))
    c.box(500, 275, 270, 120, "sha512sum", "--check, 128 characters", st=at(k, 2))
    c.arrow([(350, 220), (425, 220), (425, 315), (500, 315)], at(k, 2))
    c.arrow([(350, 450), (425, 450), (425, 355), (500, 355)], at(k, 2))
    c.box(880, 160, 270, 120, "OK", "keep it", st=at(k, 3, "green"), color=GREEN if k >= 3 else None)
    c.box(880, 390, 270, 120, "FAILED", "delete it", st=at(k, 4, "red"), color=RED if k >= 4 else None)
    c.arrow([(770, 315), (825, 315), (825, 220), (880, 220)], at(k, 3, "green"))
    c.arrow([(770, 355), (825, 355), (825, 450), (880, 450)], at(k, 4, "red"))
    note(c, 575, "A modified kubelet or kube-apiserver owns the node.", RED)


SETUP = {
    "name": "cks-revision-cluster-setup", "date": DATE, "kicker": "DOMAIN 1 · CLUSTER SETUP · 15%", "legend": L,
    "lead": "Animated revision of the Cluster Setup domain, with the pod, the file, or the policy that is checked in the middle and "
            "a box with what to remember below.",
    "steps": [
        Step("A default deny blocks all the traffic of a namespace, and specific policies open what is needed.", s_deny, 3,
             ("Start closed, then open", "An empty podSelector covers every pod of the namespace.")),
        Step("A policy on the server names its clients by label, so a client without the label is blocked.", s_label, 2,
             ("Read the server's policy, change the client", "Labels added to running pods are lost on the next rollout."),
             {2: [([(440, 275), (760, 275)], GREEN)]}),
        Step("The metadata endpoint gives node credentials to any pod that reaches it.", s_metadata, 2,
             ("169.254.169.254", "Block it even when the rest of the outside traffic is allowed.")),
        Step("A CiliumNetworkPolicy can deny, block ICMP, and require mutual authentication.", s_cilium, 3,
             ("Deny wins over allow", "A NetworkPolicy has none of these three.")),
        Step("In Cilium, separate items mean OR, and the selectors inside one item mean AND.", s_items, 4,
             ("Any egress rule turns on default deny", "Write the allowed traffic too, or the rest of it stops.")),
        Step("The CIS Benchmark lists the secure settings, and kube-bench checks them.", s_bench, 4,
             ("Search by setting, fix by check number", "The report has the fix for each failed check.")),
        Step("The certificate of an Ingress comes from a TLS Secret in the same namespace.", s_tls, 3,
             ("kubectl create secret tls", "Then add the tls block to the Ingress with kubectl edit.")),
        Step("A binary is checked against the published hash before it runs.", s_binary, 4,
             ("Let the tool compare", "One changed character in 128 is easy to miss by eye.")),
    ],
}


# ---------------------------------------------------------------- cluster hardening
def h_rbac(c, k):
    table(c, k, "Permissions that count as admin", ("permission", "what it gives"),
          (("create pods", "a pod with any ServiceAccount of the namespace"), ("list secrets", "every value, not only the names"),
           ("escalate, bind", "more permissions than you have"), ("impersonate", "the permissions of another user")), (360, 700), h=95, gap=20,
          arrows=True, x_gap=40)


def h_bind(c, k):
    c.panel(20, 90, 1160, 540, "User dev and the ClusterRole pod-deployer")
    c.box(50, 270, 320, 130, "pod-deployer", "a ClusterRole,", "create pods and deployments", st="on")
    for i, n in enumerate(("shop", "billing", "internal", "default")):
        y = 130 + i * 118
        last = i == 3
        st = at(k, 2, "red") if last else pick(k >= 1, "green")
        c.box(520, y, 260, 95, "no binding" if last else "RoleBinding", f"in {n}", mono=not last, st="dim" if last else "on" if k == 1 else "idle")
        c.box(890, y, 260, 95, n, ("no" if last else "yes") if not last or k >= 2 else "", st=st if last else "green")
        if not last:
            c.arrow([(370, 335), (445, 335), (445, y + 47), (520, y + 47)], "on" if k == 1 else "idle")
            c.arrow([(780, y + 47), (890, y + 47)], "green")


def h_secret(c, k):
    c.panel(20, 90, 1160, 540, "Three ways to a Secret without get")
    c.box(50, 270, 230, 120, "limited user", "can't get Secrets", mono=False, st="on")
    c.box(380, 270, 230, 120, "pod", "kubectl exec", st="on")
    c.arrow([(280, 330), (380, 330)], "on")
    rows = (("a mounted file", "cat /etc/secret-volume/password"), ("a variable", "env | grep PASS"),
            ("the token of the pod", "curl with the ServiceAccount token"))
    for i, (a, b) in enumerate(rows):
        y = 135 + i * 140
        st = at(k, i + 1, "red")
        c.box(740, y, 410, 110, a, b, mono=False, sub_mono=i < 2, st=st)
        c.arrow([(610, 330), (675, 330), (675, y + 55), (740, y + 55)] if i != 1 else [(610, 330), (740, 330)], st)
    c.code(50, 555, 1100, [("$ kubectl get secrets -o yaml        # list is enough to read the values", RED if k >= 4 else FAINT)], h=56)


def h_token(c, k):
    c.panel(20, 90, 565, 540, "The default")
    c.panel(615, 90, 565, 540, "A projected token")
    c.box(50, 150, 505, 110, "/var/run/secrets/kubernetes.io/...", "in every pod, even when it never calls the API", st=at(k, 1, "red"), size=15.5)
    c.code(50, 300, 505, [("automountServiceAccountToken: false", INK if k >= 2 else FAINT)], h=60, hl=(0,) if k == 2 else ())
    c.box(50, 400, 505, 100, "no token", "in the ServiceAccount or in the pod", mono=False, st=at(k, 2, "green"))
    on = INK if k >= 3 else FAINT
    c.code(640, 150, 515, [("volumes:", on), ("  - name: token", on), ("    projected:", on), ("      sources:", on),
                           ("        - serviceAccountToken:", on), ("            path: token", ACCENT if k >= 3 else FAINT),
                           ("            expirationSeconds: 1800", ACCENT if k >= 3 else FAINT)], step=31, h=240, hl=(5, 6) if k >= 3 else ())
    c.box(640, 420, 515, 110, "/var/run/secrets/api/token", "your path, and it expires after 30 minutes", st=at(k, 3, "green"), size=15.5)


def h_csr(c, k):
    c.panel(20, 90, 1160, 540, "From a .csr file to a certificate")
    chain(c, k, 150, (("new.csr", "the request", "of the user"), ("CSR object", "spec.request has", "the file in base64"),
                      ("approve", "or deny, with", "kubectl certificate"), ("certificate", "in status.certificate,", "in base64")), h=120, gap=50)
    st = pick(k >= 5, "teal", "dim")
    c.text(600, 350, "what the approver needs", 15, TEAL if k >= 5 else FAINT, "middle", True)
    c.box(50, 375, 535, 120, "update", "certificatesigningrequests/approval", st=st, center=True, sub_mono=True)
    c.box(615, 375, 535, 120, "approve", "signers, with the signer name", st=st, center=True, sub_mono=True)


def h_api(c, k):
    c.panel(20, 90, 1160, 540, "A stolen kubelet credential on node01")
    c.box(50, 250, 260, 130, "kubelet", "system:node:node01", sub_mono=True, st="on")
    c.box(430, 250, 300, 130, "kube-apiserver", ("Node,RBAC", ACCENT if k == 1 else MUTED), ("NodeRestriction", ACCENT if k >= 2 else FAINT),
          sub_mono=True, st="on")
    c.arrow([(310, 315), (430, 315)], "on")
    c.box(880, 160, 270, 120, "node01", "its own node", "and its own pods", st="green")
    c.box(880, 360, 270, 120, "node02", "another node", ("blocked" if k >= 2 else "could change it", RED), st="red")
    c.arrow([(730, 295), (805, 295), (805, 220), (880, 220)], "green")
    c.arrow([(730, 335), (805, 335), (805, 420), (880, 420)], "red", dash=k >= 2)
    c.code(50, 530, 1100, [[("--authorization-mode=", INK), ("Node,RBAC", ACCENT), ("   --enable-admission-plugins=", INK if k >= 2 else FAINT),
                            ("NodeRestriction", ACCENT if k >= 2 else FAINT)]], h=60)


def h_kubelet(c, k):
    c.panel(20, 90, 1160, 540, "One source, one copy on each node")
    c.box(50, 240, 300, 130, "kubelet-config", "the ConfigMap", "in kube-system", st=pick(k == 1))
    for i, n in enumerate(("cp01", "node01")):
        y = 150 + i * 200
        c.box(560, y, 590, 130, n, "/var/lib/kubelet/config.yaml", ("restart the kubelet" if k >= 3 else "", GREEN), sub_mono=True,
              st=at(k, 2) if k < 3 else "green")
        c.arrow([(350, 305), (455, 305), (455, y + 65), (560, y + 65)], at(k, 2) if k < 3 else "green")
    c.code(50, 510, 1100, [[("$ kubeadm upgrade node phase kubelet-config", INK if k >= 2 else FAINT),
                            ("      # on each node", MUTED if k >= 2 else FAINT)]], h=60)


def h_fields(c, k):
    yaml(c, k, "A hardened kubelet", ["authentication:", "  anonymous:", "    enabled: false", "  webhook:", "    enabled: true", "authorization:",
                                     "  mode: Webhook"], [(1, 2), (5, 6)],
         (("anonymous", "a request without a credential", "is refused"), ("Webhook", "the kubelet asks the API server", "if the caller can do it")),
         step=40)


HARD = {
    "name": "cks-revision-cluster-hardening", "date": DATE, "kicker": "DOMAIN 2 · CLUSTER HARDENING · 15%", "legend": L,
    "lead": "Animated revision of the Cluster Hardening domain, with the identity on the left, what it can reach on the right, and a "
            "box with what to remember below.",
    "steps": [
        Step("Some permissions count as admin, since each one leads to more access.", h_rbac, 4,
             ("The smallest set of verbs and resources", "Look for these first when you review a role.")),
        Step("One ClusterRole with a RoleBinding in each namespace applies only where it's bound.", h_bind, 2,
             ("Defined once, bound per namespace", "A new namespace only needs one more RoleBinding.")),
        Step("An identity that can't read Secrets may still reach them through a pod.", h_secret, 4,
             ("Check list, and check exec", "auth can-i get secrets says no, and list still returns the values.")),
        Step("Every pod gets a token by default, and a projected volume mounts one that you control.", h_token, 3,
             ("Most pods don't need a token", "expirationSeconds is at least 600, and the kubelet renews the file.")),
        Step("Approving a CertificateSigningRequest creates a credential, so it has its own permissions.", h_csr, 5,
             ("Two rules for one approval", "The subresource and the signer are both needed.")),
        Step("NodeRestriction stops a kubelet from changing other nodes.", h_api, 2,
             ("Flags of the kube-apiserver", "They are in its static pod manifest, so the pod restarts after an edit.")),
        Step("The kubelet-config ConfigMap is the source, and each node keeps its own copy.", h_kubelet, 3,
             ("ConfigMap, pull, restart", "Editing the file on one node leaves the others as they were.")),
        Step("A hardened kubelet refuses anonymous requests and asks the API server about the others.", h_fields, 2,
             ("Two fields to check on every node", "They are in /var/lib/kubelet/config.yaml.")),
    ],
}


# ---------------------------------------------------------------- system hardening
def y_node(c, k):
    c.panel(20, 90, 1160, 540, "What a node doesn't need")
    rows = (("packages", "apt-get purge", "less code to exploit"), ("services", "systemctl disable --now", "nothing runs without a reason"),
            ("ports", "ss -plnt", "nobody listens on a port you don't know"), ("IAM roles", "only what the node uses", "a stolen credential does less"))
    for i, (a, b, d) in enumerate(rows):
        x, y = 50 + (i % 2) * 565, 150 + (i // 2) * 220
        c.box(x, y, 535, 180, a, b, d, mono=False, sub_mono=False, st=at(k, i + 1, "green"), center=True, size=19, sub_size=15)


def y_apparmor(c, k):
    c.panel(20, 90, 1160, 540, "The profile k8s-deny-write")
    c.code(50, 140, 400, [("# ./profile", MUTED), [("profile ", INK), ("k8s-deny-write", ACCENT), (" {", INK)], "  file,", "  deny /** w,"], step=33, h=152,
           hl=(1,) if k == 1 else (3,) if k == 3 else ())
    c.box(50, 350, 400, 110, "localhostProfile", ("k8s-deny-write", ACCENT), sub_mono=True, st=pick(k == 1))
    c.arrow([(250, 350), (250, 292)], pick(k == 1))
    for i, (n, loaded) in enumerate((("node01", 1), ("node02", 0))):
        y = 140 + i * 235
        c.rect(560, y, 590, 205, WHITE, LINE if k >= 2 else BORDER, 14)
        c.text(576, y + 26, n + (", the profile is loaded" if loaded else ", no profile"), 14, MUTED if k >= 2 else FAINT, bold=True)
        st = pick(k >= 2, "green" if loaded else "red", "dim")
        c.box(585, y + 50, 250, 120, "web", ("starts" if loaded else "doesn't start", GREEN if loaded else RED) if k >= 2 else "", st=st)
        if loaded:
            c.box(875, y + 50, 250, 120, "any write", ("Permission denied" if k >= 3 else "", RED), "the app may crash" if k >= 3 else "", st=at(k, 3, "red"))
            c.arrow([(835, y + 110), (875, y + 110)], at(k, 3, "red"))
    c.text(250, 510, "The name inside the file, not the file name.", 15, ACCENT if k == 1 else MUTED, "middle")


def y_seccomp(c, k):
    c.panel(20, 90, 1160, 540, "Between the container and the kernel")
    c.box(50, 150, 260, 220, "nginx", "the container", "asks the kernel", st="on")
    c.box(480, 150, 260, 220, "seccomp", "a filter with", "a list of system calls", st="on")
    c.box(890, 150, 260, 220, "kernel", "of the node", st="idle")
    c.arrow([(310, 210), (480, 210)], "green")
    c.arrow([(740, 210), (890, 210)], "green")
    c.text(395, 198, "openat", 14, GREEN, "middle", mono=True)
    st = pick(k >= 2, "red", "dim")
    c.arrow([(310, 310), (480, 310)], st)
    c.text(395, 298, "mount", 14, RED if k >= 2 else FAINT, "middle", mono=True)
    if k >= 2:
        c.text(815, 316, "it stops here", 14, RED, "middle", True)
    c.box(50, 430, 535, 120, "RuntimeDefault", "the profile of the container runtime", st=at(k, 3))
    c.box(615, 430, 535, 120, "Localhost", "your file, under /var/lib/kubelet/seccomp of the node", st=at(k, 4, "green"))


def y_docker(c, k):
    c.panel(20, 90, 1160, 540, "Two runtimes on the same node")
    c.box(50, 150, 240, 110, "kubelet", "Kubernetes")
    c.box(400, 150, 260, 110, "containerd", "runs the pods", st=pick(k == 1, "green"))
    c.box(770, 150, 380, 110, "pods", ("don't notice a Docker restart", GREEN if k >= 1 else MUTED), st=pick(k == 1, "green"))
    c.arrow([(290, 205), (400, 205)], pick(k == 1, "green"))
    c.arrow([(660, 205), (770, 205)], pick(k == 1, "green"))
    c.box(50, 360, 240, 110, "daemon.json", ('"icc": false' if k >= 3 else "{ }", ACCENT), sub_mono=True, st=at(k, 3))
    c.box(400, 360, 260, 110, "dockerd", "a separate daemon", st=pick(k >= 2, "on", "idle"))
    c.arrow([(290, 415), (400, 415)], at(k, 3))
    c.box(770, 360, 150, 110, "app1", "the bridge", st=pick(k >= 2, "on", "dim"))
    c.box(1000, 360, 150, 110, "app2", "the bridge", st=pick(k >= 2, "on", "dim"))
    c.arrow([(920, 415), (1000, 415)], "dim" if k < 2 else "red" if k >= 3 else "green", dash=k >= 3)
    c.arrow([(660, 440), (715, 440), (715, 500), (1075, 500), (1075, 470)], pick(k >= 2, "idle", "dim"))
    c.arrow([(845, 500), (845, 470)], pick(k >= 2, "idle", "dim"))
    if k >= 3:
        note(c, 565, "Containers on the default bridge no longer reach each other.", RED, True)


SYS = {
    "name": "cks-revision-system-hardening", "date": DATE, "kicker": "DOMAIN 3 · SYSTEM HARDENING · 10%", "legend": L,
    "lead": "Animated revision of the System Hardening domain, with the container or the node on the left, what limits it in the "
            "middle, and a box with what to remember below.",
    "steps": [
        Step("A hardened node has only the packages, services, ports, and permissions that it uses.", y_node, 4,
             ("Remove it, stop it, or close it", "Start from the open port to find the process, its service, and its package.")),
        Step("AppArmor limits files and capabilities with a profile that is loaded on each node.", y_apparmor, 3,
             ("Load it on the node, then keep the pod there", "Label the node and use a nodeSelector.")),
        Step("seccomp decides which system calls a container can make.", y_seccomp, 4,
             ("The path in the pod is relative", "profiles/audit.json means /var/lib/kubelet/seccomp/profiles/audit.json.")),
        Step("The Docker daemon on a node is often separate from the runtime of Kubernetes.", y_docker, 3,
             ("Edit daemon.json, then restart Docker", "The pods run on containerd, so the cluster keeps working.")),
    ],
}


# ---------------------------------------------------------------- microservice vulnerabilities
def m_psa(c, k):
    c.panel(20, 90, 1160, 540, "Namespace shop, a pod that breaks the standard")
    c.box(50, 270, 220, 130, "bad-pod", "privileged: true", sub_mono=True, st="on")
    rows = (("enforce", "rejects the pod", "it isn't created", "red"), ("warn", "prints a warning", "it is created", "on"),
            ("audit", "adds it to the audit log", "it is created", "teal"))
    for i, (n, w, r, st) in enumerate(rows):
        y = 135 + i * 155
        s = at(k, i + 1, st)
        c.box(400, y, 330, 115, n, w, st=s)
        c.box(860, y, 290, 115, r if k > i else "", mono=False, st=s, center=True)
        c.arrow([(270, 335), (335, 335), (335, y + 57), (400, y + 57)], s)
        c.arrow([(730, y + 57), (860, y + 57)], s)


def m_when(c, k):
    c.panel(20, 90, 1160, 540, "The label arrives after the pod")
    c.code(50, 135, 1100, [("$ kubectl label ns shop pod-security.kubernetes.io/enforce=baseline", INK)], h=60)
    gone = k >= 2
    c.box(50, 270, 300, 130, "hostpath-app", "mounts a hostPath", ("deleted" if gone else "Running", RED if gone else GREEN), st=pick(gone, "dim", "green"))
    c.box(450, 270, 300, 130, "ReplicaSet", "tries to create it again", st=at(k, 2))
    c.box(850, 270, 300, 130, "new pod", ("forbidden" if gone else "", RED), "violates PodSecurity" if gone else "", st=pick(gone, "red", "dim"))
    c.arrow([(350, 335), (450, 335)], at(k, 2))
    c.arrow([(750, 335), (850, 335)], pick(gone, "red", "dim"), dash=True)
    c.code(50, 470, 1100, [("$ kubectl -n shop describe rs -l app=hostpath-app | grep -i forbidden", INK if k >= 3 else FAINT)], h=60,
           hl=(0,) if k >= 3 else ())
    if k >= 3:
        note(c, 580, "The reason is in the events of the ReplicaSet.", ACCENT, True)


def m_gatekeeper(c, k):
    c.panel(20, 90, 1160, 540, "Only images from one registry")
    c.box(50, 150, 330, 120, "ConstraintTemplate", "the rule, in Rego", "k8sallowedrepos", st=at(k, 1))
    c.box(50, 370, 330, 120, "Constraint", "allowed-repos, where it applies", "registry.example.com/", st=at(k, 2, "teal"))
    c.arrow([(215, 370), (215, 270)], at(k, 2, "teal"))
    c.box(490, 260, 240, 120, "Gatekeeper", "a webhook in", "the admission", st="on")
    c.arrow([(380, 210), (435, 210), (435, 300), (490, 300)], at(k, 1))
    c.arrow([(380, 430), (435, 430), (435, 340), (490, 340)], at(k, 2, "teal"))
    for i, (img, ok) in enumerate((("registry.example.com/app:1.0", 1), ("docker.io/nginx:1.27", 0))):
        y = 150 + i * 220
        c.box(840, y, 310, 120, "allowed" if ok else "denied", img, mono=False, sub_mono=True, sub_size=13,
              st=pick(k >= 3, "green" if ok else "red", "dim"), color=(GREEN if ok else RED) if k >= 3 else None)
        c.arrow([(730, 300 + i * 40), (785, 300 + i * 40), (785, y + 60), (840, y + 60)], pick(k >= 3, "green" if ok else "red", "dim"))


def m_immutable(c, k):
    c.panel(20, 90, 1160, 540, "Container web, readOnlyRootFilesystem: true")
    c.box(50, 270, 250, 130, "process", "the application,", "or an attacker", mono=False, st="on")
    rows = (("/usr/bin", "drop a binary", "red"), ("/etc/nginx", "rewrite a config", "red"), ("/tmp", "an emptyDir, it can write here", "green"))
    for i, (p, w, st) in enumerate(rows):
        y = 135 + i * 155
        s = at(k, i + 1, st, after=st)
        c.box(560, y, 590, 115, p, w, *([("Read-only file system", RED)] if st == "red" and k > i else []), st=s)
        c.arrow([(300, 305 + i * 30), (430, 305 + i * 30), (430, y + 57), (560, y + 57)] if i != 1 else [(300, 347), (560, 347)], s, dash=st == "red")


def m_runtime(c, k):
    c.panel(20, 90, 565, 540, "A normal pod")
    c.panel(615, 90, 565, 540, "runtimeClassName: gvisor")
    c.box(50, 150, 505, 100, "container", "a kernel exploit", st=pick(k == 1))
    c.box(50, 470, 505, 110, "kernel of node01", "shared by every pod", st="red" if k == 1 else "idle", mono=False)
    c.arrow([(302, 250), (302, 470)], pick(k == 1, "red"))
    c.box(640, 150, 515, 100, "container", "the same exploit", st=at(k, 2))
    c.box(640, 310, 515, 100, "gVisor", "runsc, its own kernel in user space", st=at(k, 2, "green", after="green"))
    c.box(640, 470, 515, 110, "kernel of node01", "the exploit doesn't reach it", st="idle" if k >= 2 else "dim", mono=False)
    c.arrow([(897, 250), (897, 310)], at(k, 2, "red"))
    c.arrow([(897, 410), (897, 470)], "idle" if k >= 2 else "dim", dash=True)
    c.text(912, 446, "few system calls", 14, MUTED if k >= 2 else FAINT)


def m_secret(c, k):
    c.panel(20, 90, 1160, 540, "Secret db, immutable: true")
    c.box(50, 160, 300, 120, "kubectl edit", ("refused", RED), st=at(k, 1, "red"))
    c.box(50, 370, 300, 120, "kubectl replace", "--force, deletes", "and creates it", st=at(k, 2, "green"))
    c.box(470, 265, 270, 120, "db", ("new value" if k >= 2 else "old value", GREEN if k >= 2 else INK), st="on")
    c.arrow([(350, 220), (410, 220), (410, 305), (470, 305)], at(k, 1, "red"), dash=True)
    c.arrow([(350, 430), (410, 430), (410, 345), (470, 345)], at(k, 2, "green"))
    ok = k >= 4
    c.box(870, 265, 280, 120, "pods of api", ("new value" if ok else "old value", GREEN if ok else RED if k >= 3 else INK),
          "created again" if ok else "still running", st="green" if ok else "red" if k == 3 else "idle")
    c.arrow([(740, 325), (870, 325)], "green" if ok else "red" if k == 3 else "idle", dash=k == 3)
    c.code(50, 540, 1100, [("$ kubectl -n shop scale deploy api --replicas 0     # then back to 2", INK if ok else FAINT)], h=58)


def m_etcd(c, k):
    c.panel(20, 90, 1160, 540, "The Secret db of the namespace shop")
    enc = k >= 2
    c.box(50, 150, 260, 120, "kube-apiserver", "saves the Secret", st="on")
    c.box(450, 150, 260, 120, "providers", ("aescbc" if enc else "none", ACCENT), ("identity" if enc else "", MUTED), sub_mono=True, st=at(k, 2, after="on"))
    c.box(850, 150, 300, 120, "etcd", "/registry/secrets/shop/db", ("k8s:enc:aescbc:v1:..." if k >= 3 else "password s3cr3t", GREEN if k >= 3 else RED),
          sub_mono=True, sub_size=13, st="green" if k >= 3 else "red")
    c.arrow([(310, 210), (450, 210)], "on")
    c.arrow([(710, 210), (850, 210)], "green" if k >= 3 else "red" if k == 1 else "on")
    what = (("the first one writes", "every new Secret goes through aescbc", 2), ("the others only read", "identity reads the old, plain Secrets", 2),
            ("write them again", "kubectl get secrets -o json | kubectl replace -f -", 3))
    for i, (a, b, w) in enumerate(what):
        c.box(50 + i * 373, 370, 354, 120, a, b, mono=False, st=at(k, w, "green" if w == 3 else "on"), sub_size=13)
    note(c, 560, "Turning it on doesn't encrypt the Secrets that already exist.", RED if k == 2 else MUTED)


def m_istio(c, k):
    c.panel(20, 90, 1160, 540, "Namespace shop, istio-injection=enabled")
    on = k >= 2
    c.box(50, 160, 300, 120, "pod web", "created before the label", ("READY 1/1", RED if k == 1 else MUTED), st=pick(k == 1, "red", "dim"))
    c.box(450, 160, 300, 120, "webhook", "watches the label,", "adds the proxy", st=at(k, 2))
    c.box(850, 160, 300, 120, "pod web", "created by the restart" if on else "", ("READY 2/2" if on else "", GREEN), st=pick(on, "green", "dim"))
    c.arrow([(350, 220), (450, 220)], at(k, 2))
    c.arrow([(750, 220), (850, 220)], at(k, 2, "green"))
    st = pick(k >= 3, "green", "dim")
    c.box(50, 400, 300, 120, "web", "and its istio-proxy", st=st)
    c.box(850, 400, 300, 120, "api", "and its istio-proxy", st=st)
    c.arrow([(350, 460), (850, 460)], st)
    c.text(600, 448, "mTLS, encrypted", 15, GREEN if k >= 3 else FAINT, "middle", True)
    note(c, 575, "Both sides need the proxy.", MUTED if k >= 3 else FAINT)


MICRO = {
    "name": "cks-revision-microservice-vulnerabilities", "date": DATE,
    "kicker": "DOMAIN 4 · MINIMIZE MICROSERVICE VULNERABILITIES · 20%", "legend": L,
    "lead": "Animated revision of the Minimize Microservice Vulnerabilities domain, with the pod or the process on the left, what "
            "stops it in the middle or on the right, and a box with what to remember below.",
    "steps": [
        Step("Pod Security Admission has three modes, and only enforce rejects the pod.", m_psa, 3,
             ("One label on the namespace per mode", "The standards are Privileged, Baseline, and Restricted.")),
        Step("The check happens at creation, so the running pods stay until they are recreated.", m_when, 3,
             ("Delete the pod to see the effect", "The Deployment doesn't show the error, the ReplicaSet does.")),
        Step("In Gatekeeper, a template has the rule, and a constraint says where it applies.", m_gatekeeper, 3,
             ("Template first, then the constraint", "It covers rules that Pod Security doesn't have, such as the registry.")),
        Step("An immutable container can't change its own files at runtime.", m_immutable, 3,
             ("Read-only root, one writable path", "Mount an emptyDir where the application has to write.")),
        Step("A RuntimeClass runs the pod in a sandbox, so a kernel exploit doesn't reach the host.", m_runtime, 2,
             ("Configure the handler on the node first", "Kata Containers does the same with a small virtual machine.")),
        Step("An immutable Secret is deleted and created again, and so are the pods that use it.", m_secret, 4,
             ("Two things to replace", "A new Secret doesn't change the pods that are already running.")),
        Step("Without encryption at rest, etcd stores the value of a Secret as plain bytes.", m_etcd, 3,
             ("The order of the providers matters", "Keep identity last. If it's the first one, new Secrets stay plain.")),
        Step("Istio adds its proxy when a pod is created, and mTLS needs it on both sides.", m_istio, 3,
             ("Label the namespace, then restart", "READY 2/2 is the application and the istio-proxy."),
             {3: [([(350, 460), (850, 460)], GREEN)]}),
    ],
}


# ---------------------------------------------------------------- supply chain
def u_layers(c, k):
    c.panel(20, 90, 1160, 540, "Each instruction adds a layer")
    rows = (("FROM alpine:3.22", "the base image", "idle"), ("COPY token /token", "the token is saved here", "red"),
            ("RUN ./build.sh", "uses the token", "idle"), ("RUN rm /token", "only hides it", "on"))
    for i, (a, b, st) in enumerate(rows):
        y = 140 + i * 105
        shown = k >= i + 1 or k >= 4
        c.box(50, y, 560, 85, a, b, st="dim" if not shown else "red" if i == 1 and k >= 2 else "on" if k == i + 1 else "idle")
    c.box(760, 200, 390, 130, "docker save", "anyone who has the image", "opens every layer", st=pick(k >= 5, "red", "dim"))
    c.arrow([(610, 287), (760, 287)], pick(k >= 5, "red", "dim"))
    c.box(760, 400, 390, 110, "the token", ("still there", RED) if k >= 5 else "", mono=False, st=pick(k >= 5, "red", "dim"))
    c.arrow([(955, 330), (955, 400)], pick(k >= 5, "red", "dim"))
    note(c, 590, "A smaller base image has fewer packages and fewer CVEs.")


def u_manifest(c, k):
    c.panel(20, 90, 1160, 540, "The same password in three manifests")
    rows = (("env:", '  value: "s3cr3t"', "who reads the Deployment sees it", "red"),
            ("command:", '  echo "$DB_PASSWORD"', "who reads the logs sees it", "red"),
            ("env:", "  valueFrom: secretKeyRef", "the value stays in the Secret", "green"))
    for i, (a, b, w, st) in enumerate(rows):
        y = 140 + i * 150
        s = at(k, i + 1, st)
        shown = k > i
        c.code(50, y, 520, [(a, INK if shown else FAINT), (b, (RED if st == "red" else GREEN) if shown else FAINT)], step=36, h=110, size=16)
        c.box(690, y, 460, 110, w if shown else "", mono=False, st=s, center=True, size=16)
        c.arrow([(570, y + 55), (690, y + 55)], s)


def u_sbom(c, k):
    c.panel(20, 90, 1160, 540, "From the image to the CVEs")
    c.box(50, 180, 260, 120, "image", "nginx:1.27", sub_mono=True, st=pick(k == 1))
    c.box(470, 180, 260, 120, "SBOM", "every package,", "SPDX or CycloneDX", st=at(k, 1))
    c.box(890, 180, 260, 120, "CVEs", "in those packages", st=pick(k >= 2, "red", "dim"))
    c.arrow([(310, 240), (470, 240)], at(k, 1))
    c.arrow([(730, 240), (890, 240)], at(k, 2, "red"))
    c.text(390, 228, "bom, trivy", 14, ACCENT if k == 1 else MUTED, "middle", mono=True)
    c.text(810, 228, "trivy sbom", 14, at(k, 2, RED, FAINT, MUTED), "middle", mono=True)
    c.box(470, 420, 260, 110, "databases", "of known CVEs", mono=False, st=at(k, 2))
    c.arrow([(730, 475), (1020, 475), (1020, 300)], at(k, 2))
    st = at(k, 3, "teal")
    c.arrow([(180, 300), (180, 345), (960, 345), (960, 300)], st)
    c.text(390, 368, "trivy image, both steps at once", 14, at(k, 3, TEAL, FAINT, MUTED), "middle", True)


def u_webhook(c, k):
    c.panel(20, 90, 1160, 540, "The ImagePolicyWebhook plugin")
    down = k >= 2
    c.box(50, 160, 220, 120, "new pod", "with an image", mono=False)
    c.box(400, 160, 280, 120, "kube-apiserver", "asks before", "it creates the pod", st="on")
    c.arrow([(270, 220), (400, 220)], "on")
    c.box(850, 160, 300, 120, "webhook", ("down" if down else "allowed, or denied", RED if down else GREEN), st="red" if down else "green")
    c.arrow([(680, 220), (850, 220)], "red" if down else "green", dash=down, both=not down)
    c.box(50, 390, 535, 130, "defaultAllow: false", ("every new pod is blocked,", RED if k >= 2 else FAINT), ("the control plane pods too", RED if k >= 2 else FAINT),
          st=at(k, 2, "red"), center=True)
    c.box(615, 390, 535, 130, "defaultAllow: true", ("every image goes through,", AMBER if k >= 3 else FAINT), ("and nobody notices", AMBER if k >= 3 else FAINT),
          st=at(k, 3), center=True)
    c.text(600, 355, "when the webhook doesn't answer", 15, MUTED if down else FAINT, "middle", True)


def u_digest(c, k):
    c.panel(20, 90, 1160, 540, "Three checks for one image")
    rows = (("digest", "nginx@sha256:<digest>", "the exact content, a tag can move", "on"),
            ("signature", "cosign verify --key cosign.pub", "where it comes from", "green"),
            ("pull Secret", "imagePullSecrets: regcred", "access to a private registry", "teal"))
    for i, (a, b, w, st) in enumerate(rows):
        y = 140 + i * 150
        s = at(k, i + 1, st)
        c.box(50, y, 260, 115, a, mono=False, st=s, center=True)
        c.box(390, y, 390, 115, b, st=s, center=True, size=15.5)
        c.box(860, y, 290, 115, w if k > i else "", mono=False, st=s, center=True, size=14.5)
        c.arrow([(310, y + 57), (390, y + 57)], s)
        c.arrow([(780, y + 57), (860, y + 57)], s)


SUPPLY = {
    "name": "cks-revision-supply-chain", "date": DATE, "kicker": "DOMAIN 5 · SUPPLY CHAIN SECURITY · 20%", "legend": L,
    "lead": "Animated revision of the Supply Chain Security domain, with the image or the manifest on the left, the check on the "
            "right, and a box with what to remember below.",
    "steps": [
        Step("Every COPY and RUN adds a layer, so a deleted file is still in the image.", u_layers, 5,
             ("rm in a later step doesn't remove a secret", "Keep it out of the build, or it goes with the image.")),
        Step("A manifest can expose a credential to anyone who reads it or its logs.", u_manifest, 3,
             ("Look for value and for echo", "A Secret helps only when nothing prints it.")),
        Step("An SBOM lists the packages of an image, and Trivy looks for them in the CVE databases.", u_sbom, 3,
             ("SPDX and CycloneDX", "bom writes the first one, and Trivy writes both.")),
        Step("ImagePolicyWebhook asks an external service whether each image is allowed.", u_webhook, 3,
             ("defaultAllow decides what a failure means", "false is the safe choice, and it can stop the cluster."),
             {1: [[(270, 220), (400, 220)], ([(680, 220), (850, 220)], GREEN)]}),
        Step("A digest fixes the content of an image, and a signature proves where it comes from.", u_digest, 3,
             ("What it is, where it comes from, and who can pull it", "A tag answers none of the three.")),
    ],
}


# ---------------------------------------------------------------- runtime security
def r_falco(c, k):
    c.panel(20, 90, 1160, 540, "Falco on the node")
    chain(c, k, 150, (("container", "opens a file under", "/etc/kubernetes"), ("system call", "openat, in the kernel"), ("Falco", "compares it", "with the rules"),
                      ("alert", "with the fields", "of the output")), h=120, gap=50)
    c.box(50, 370, 535, 120, "falco_rules.yaml", "the default rules, and the rules.d directory", st=pick(k == 3), sub_size=14)
    c.box(615, 370, 535, 120, "falco_rules.local.yaml", "your changes, such as the output below", st=pick(k == 3, "green"), sub_size=14)
    c.code(50, 530, 1100, [("k8s_files file=/etc/kubernetes/admin.conf container=3f4a9c21b7de", RED if k >= 4 else FAINT)], h=58)


def r_strace(c, k):
    c.panel(20, 90, 1160, 540, "The node sees the processes of the containers")
    c.rect(50, 140, 520, 290, WHITE, LINE, 14)
    c.text(66, 166, "node01", 14, MUTED, bold=True)
    c.box(80, 190, 460, 95, "collector1", "a container", st=pick(k == 1))
    c.box(80, 310, 460, 95, "PID 48213", "the same process, seen from the node", st=at(k, 1, "teal", after="on"))
    c.arrow([(310, 285), (310, 310)], "teal" if k == 1 else "idle", both=True)
    c.box(760, 190, 390, 95, "crictl inspect", "gives the PID of the container", st=at(k, 2))
    c.box(760, 310, 390, 95, "strace -p 48213", "shows each system call", st=at(k, 3, "red"))
    c.arrow([(760, 237), (650, 237), (650, 340), (540, 340)], at(k, 2))
    c.arrow([(760, 375), (540, 375)], at(k, 3, "red"))
    c.code(50, 490, 1100, [("$ strace -f -p 48213 -e trace=kill", INK if k >= 3 else FAINT), ("kill(666, SIGTERM)", RED if k >= 3 else FAINT)], step=32, h=92)


def r_policy(c, k):
    yaml(c, k, "The audit policy", ["rules:", "  - level: Metadata", "    resources:", '      - group: ""', '        resources: ["secrets"]',
                                    "  - level: RequestResponse", '    userGroups: ["system:nodes"]', "  - level: None"],
         [(1, 2, 3, 4), (5, 6), (7,)],
         (("Metadata", "who, what, and when,", "never the value of a Secret"), ("RequestResponse", "the full bodies, a Secret here",
                                                                               "would write its value in the log"),
          ("None", "everything else isn't logged")), step=42)


def r_flags(c, k):
    c.panel(20, 90, 1160, 540, "The kube-apiserver is a static pod")
    pod(c, 420, 130, 360, 320, "pod kube-apiserver")
    c.box(450, 160, 300, 110, "--audit-policy-file", "read once, at startup", st=pick(k <= 2), size=15.5)
    c.box(450, 300, 300, 110, "--audit-log-path", "one JSON line per event", st=pick(k <= 2), size=15.5)
    ok = k >= 2
    c.box(50, 160, 260, 110, "policy.yaml", "on the node", st=at(k, 2, "green"))
    c.box(50, 300, 260, 110, "audit.log", "on the node", st=at(k, 2, "green"))
    c.arrow([(310, 215), (450, 215)], at(k, 2, "green") if ok else "red", dash=not ok)
    c.arrow([(450, 355), (310, 355)], at(k, 2, "green") if ok else "red", dash=not ok)
    c.box(870, 160, 280, 250, "rotation", "--audit-log-maxage", "--audit-log-maxbackup", "--audit-log-maxsize", mono=False, sub_mono=True, st=at(k, 3, "teal"))
    c.code(50, 500, 1100, [("# two hostPath volumes and two volumeMounts, or the pod doesn't find the files" if ok else
                            "# without the volumes, the pod doesn't find the files, and the kube-apiserver doesn't start", INK if ok else RED)], h=60)


def r_immutable(c, k):
    table(c, k, "Why a container isn't immutable", ("setting", "what it can change"),
          (("privileged: true", ("the host", "red")), ("runAsUser: 0", ("the system files of its image", "red")),
           ("no readOnlyRootFilesystem", ("its own files", "red"))), (480, 580), h=115, gap=25, arrows=True, x_gap=40)


RUN = {
    "name": "cks-revision-runtime-security", "date": DATE, "kicker": "DOMAIN 6 · MONITORING, LOGGING AND RUNTIME SECURITY · 20%", "legend": L,
    "lead": "Animated revision of the Monitoring, Logging and Runtime Security domain, with the container or the API on the left, "
            "what watches it on the right, and a box with what to remember below.",
    "steps": [
        Step("Falco watches the system calls and raises an alert when one matches a rule.", r_falco, 4,
             ("From the alert to the pod", "The alert has the container ID, and crictl gives the name of the pod.")),
        Step("A container is a regular process of the node, so strace attaches to it by PID.", r_strace, 3,
             ("Work on the node where the pod runs", "-e trace=kill shows only that system call.")),
        Step("The audit policy sets how much of each request is logged, and the first matching rule wins.", r_policy, 3,
             ("Specific rules first", "Log Secrets at Metadata, since RequestResponse stores their values.")),
        Step("The kube-apiserver needs two flags for the audit log, and a volume for each path.", r_flags, 3,
             ("Restart it after a policy change", "Move the manifest out of the directory and back.")),
        Step("A container that is privileged, runs as root, or has a writable root isn't immutable.", r_immutable, 3,
             ("Look at the security context of every container", "jq lists the ones that have these settings.")),
    ],
}

ANIMS = [SETUP, HARD, SYS, MICRO, SUPPLY, RUN]
