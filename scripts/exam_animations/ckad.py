from common import *

DATE = "2026-12-22"
L = [("active", ACCENT), ("works", GREEN), ("broken", RED)]
L2 = [("active", ACCENT), ("second path", TEAL)]


# ---------------------------------------------------------------- design and build
def b_pod(c, k):
    c.panel(20, 90, 1160, 540, "node01")
    pod(c, 200, 130, 800, 450, "pod web")
    c.box(240, 165, 320, 100, "nginx", "the application", st=pick(k == 1))
    c.box(640, 165, 320, 100, "log-tail", "a second container", st=pick(k == 1))
    c.box(240, 310, 720, 90, "one network", "the same IP, and they reach each other on localhost", mono=False,
          center=True, st=at(k, 2, "teal"))
    c.box(240, 430, 720, 90, "the same volumes", "each container mounts them on its own path", mono=False,
          center=True, st=at(k, 3, "teal"))


def b_cmd(c, k):
    table(c, k, "An image with ENTRYPOINT python and CMD app.py", ("in the pod", "what runs"),
          (("no command, no args", "python app.py"), ('args: ["test.py"]', "python test.py"),
           ('command: ["sleep"], args: ["3600"]', "sleep 3600")), (640, 420), y0=175, h=105, gap=25, mono=(0, 1),
          arrows=True, x_gap=40)


def b_image(c, k):
    c.panel(20, 90, 1160, 540, "From the Dockerfile to the registry")
    chain(c, k, 150, (("Dockerfile", "the steps of the build"), ("image", "on the machine", "that built it"),
                      ("registry", "where the cluster", "pulls it from")), h=120, gap=130)
    c.text(395, 198, "build", 14, at(k, 2, ACCENT, FAINT, MUTED), "middle")
    c.text(805, 198, "push", 14, at(k, 3, ACCENT, FAINT, MUTED), "middle")
    c.rect(50, 350, 1100, 76, "#f3f4f6", LINE, 8)
    on = k >= 3
    c.text(600, 397, [("registry.example.com:5000", ACCENT if on else INK), ("/", MUTED), ("app", TEAL if on else INK),
                      (":", MUTED), ("v1-docker", GREEN if on else INK)], 23, anchor="middle", mono=True, bold=True)
    for i, (a, b, st) in enumerate((("where it goes", "the registry", "on"), ("what it is", "the repository", "teal"),
                                    ("which version", "the tag", "green"))):
        c.box(50 + i * 373, 480, 354, 90, a, b, mono=False, center=True, st=pick(on, st, "dim"))


def b_job(c, k):
    c.panel(20, 90, 1160, 540, "Job report, completions 3 and parallelism 2")
    now = {1: ("Running", "Running", ""), 2: ("Completed", "Completed", "Running")}.get(k, ("Completed",) * 3)
    for i, s in enumerate(now):
        c.box(50 + i * 373, 145, 354, 110, f"pod {i + 1}", (s or "waits, 2 already run", GREEN if s == "Completed" else
              ACCENT if s else MUTED), st={"Running": "on", "Completed": "green", "": "dim"}[s])
    c.code(50, 290, 1100, ["NAME     STATUS     COMPLETIONS",
                           [("report   ", INK), ("Running    " if k < 3 else "Complete   ", ACCENT if k < 3 else GREEN),
                            ({1: "0/3", 2: "2/3"}.get(k, "3/3"), ACCENT if k < 3 else GREEN)]], size=15.5)
    st = at(k, 4, "teal")
    c.box(50, 440, 400, 120, "CronJob hello", ('schedule: "*/5 * * * *"', TEAL if k >= 4 else FAINT), sub_mono=True, st=st)
    c.box(750, 440, 400, 120, "a new Job", "every 5 minutes", st=st)
    c.arrow([(450, 500), (750, 500)], st)
    if k >= 4:
        c.text(600, 488, "creates", 14, TEAL, "middle")


def b_kinds(c, k):
    c.panel(20, 90, 565, 540, "DaemonSet agent")
    c.panel(615, 90, 565, 540, "StatefulSet web")
    for i in range(3):
        y = 135 + i * 158
        shown = i < 2 or k >= 2
        new = i == 2 and k == 2
        c.rect(50, y, 505, 135, WHITE, LINE if shown else BORDER, 14)
        c.text(66, y + 26, f"node0{i + 1}" + (", just joined" if new else ""), 14, MUTED if shown else FAINT, bold=True)
        c.box(75, y + 44, 455, 74, "agent" if shown else "", *(["one pod"] if shown else []),
              st="green" if new else "on" if shown and k == 1 else "idle" if shown else "dim")
    for i in range(2):
        y = 160 + i * 200
        st = pick(k == 3, "teal", "dim" if k < 3 else "idle")
        if i == 1 and k == 4:
            st = "green"
        c.box(640, y, 215, 110, f"web-{i}", "deleted and back," if i and k == 4 else "a stable name",
              *(["same name"] if i and k == 4 else []), st=st)
        c.box(940, y, 215, 110, f"volume {i}", "only of this replica", st=st)
        c.arrow([(855, y + 55), (940, y + 55)], st)
    if k >= 4:
        c.text(897, 580, "web-1 gets its own volume again.", 15, GREEN, "middle", True)


def b_init(c, k):
    c.panel(20, 90, 1160, 540, "Pod web")
    c.box(50, 180, 320, 150, "init-html", "an init container", ("Running" if k == 1 else "Completed", ACCENT if k == 1
          else GREEN), st=pick(k == 1, "on", "green"))
    c.box(830, 180, 320, 150, "nginx", "the application", ("waits" if k == 1 else "Running", MUTED if k == 1 else GREEN),
          st=pick(k >= 2, "green", "dim"))
    c.box(440, 400, 320, 120, "html", "an emptyDir volume", ("index.html", INK), st="teal")
    c.arrow([(210, 330), (210, 460), (440, 460)], pick(k == 1))
    c.arrow([(760, 460), (990, 460), (990, 330)], pick(k >= 2, "green", "dim"))
    c.text(325, 448, "writes /html", 14, ACCENT if k == 1 else MUTED, "middle")
    if k >= 2:
        c.text(875, 448, "reads the page", 14, GREEN, "middle")
    c.arrow([(370, 255), (830, 255)], pick(k >= 2, "green", "dim"), dash=True)
    c.text(600, 243, "starts only after it finishes", 14, GREEN if k >= 2 else FAINT, "middle")
    if k >= 3:
        note(c, 575, "The emptyDir is deleted with the pod.", TEAL, True)


def b_sidecar(c, k):
    c.panel(20, 90, 1160, 540, "Pod web, READY 2/2")
    c.box(50, 150, 280, 120, "nginx", "writes access.log", "to a file", st=pick(k == 1))
    c.box(460, 150, 280, 120, "logs", "an emptyDir volume", "that both mount", st="teal")
    c.box(870, 150, 280, 120, "log-tail", "tail -F access.log", "prints it", st=pick(k == 2, other="dim" if k < 2 else "idle"))
    c.arrow([(330, 210), (460, 210)], pick(k == 1))
    c.arrow([(740, 210), (870, 210)], pick(k == 2, other="dim" if k < 2 else "idle"))
    c.code(50, 330, 520, ["initContainers:", "  - name: log-tail", "    restartPolicy: Always"], hl=(2,) if k >= 3 else (),
           step=28, h=112)
    c.box(630, 330, 520, 112, "a native sidecar", "starts before the application,", "and keeps running with it",
          mono=False, st=at(k, 3))
    if k >= 4:
        c.code(50, 490, 1100, ["$ kubectl logs deploy/web -c log-tail", ('192.0.2.7 - - "GET / HTTP/1.1" 200', GREEN)], step=27,
               h=80)


def b_pvc(c, k):
    c.panel(20, 90, 1160, 540, "Namespace shop")
    ok = k >= 4
    c.box(50, 150, 260, 110, "files", "a Deployment", "mounts the claim", st=pick(ok, "green", "idle"))
    c.box(440, 150, 310, 110, "data-pvc", "the claim,", ("Bound" if ok else "what the application asks for", GREEN if ok else MUTED),
          st=pick(ok, "green", "on"))
    c.box(880, 150, 270, 110, "data-pv", "the volume,", ("Bound" if ok else "/mnt/data", GREEN if ok else MUTED),
          st=pick(ok, "green", "on"))
    c.arrow([(310, 205), (440, 205)], pick(ok, "green"))
    c.arrow([(750, 205), (880, 205)], pick(ok, "green"), dash=not ok)
    rows = (("size", "2Gi", "2Gi"), ("access mode", "ReadWriteOnce", "ReadWriteOnce"), ("class", '""', '""'))
    for i, (n, a, b) in enumerate(rows):
        y = 310 + i * 76
        shown = k >= i + 1
        st = "green" if shown else "dim"
        c.box(50, y, 260, 60, n, mono=False, st=at(k, i + 1))
        c.box(440, y, 310, 60, a, st=st, center=True, size=15.5)
        c.box(880, y, 270, 60, b, st=st, center=True, size=15.5)
        c.arrow([(750, y + 30), (880, y + 30)], st, both=True)
    if k >= 5:
        note(c, 578, "Leave storageClassName out and the default class takes the claim, so it never binds to this volume.",
             RED, True)


def b_class(c, k):
    c.panel(20, 90, 1160, 540, "A claim that names a StorageClass")
    chain(c, k, 150, (("big-claim", "asks for 3Gi", "from retain-sc"), ("retain-sc", "the StorageClass, it names", "the provisioner"),
                      ("provisioner", "example.com/retainer", "creates the volume"), ("volume", "3Gi,", ("Bound", GREEN))),
          h=120, gap=50)
    c.rect(50, 350, 1100, 240, WHITE, LINE if k >= 5 else BORDER, 14)
    st = pick(k >= 5, "red", "dim")
    c.box(80, 390, 300, 120, "big-claim", ("Pending", RED if k >= 5 else FAINT), "waits, no error", st=st)
    c.box(450, 390, 300, 120, "retain-sc", "it already exists", st=pick(k >= 5, other="dim"))
    c.box(820, 390, 300, 120, "provisioner", "nobody installed it", st=st)
    c.arrow([(380, 450), (450, 450)], pick(k >= 5, "idle", "dim"))
    c.arrow([(750, 450), (820, 450)], st, dash=True)
    c.text(600, 560, "Without the provisioner, the claim waits for it.", 15, RED if k >= 5 else FAINT, "middle", True)


BUILD = {
    "name": "ckad-revision-build", "date": DATE, "kicker": "DOMAIN 1 · APPLICATION DESIGN AND BUILD · 20%", "legend": L2,
    "lead": "Animated revision of the Application Design and Build domain, with the pod, the image, or the volume in the "
            "middle and a box with what to remember below.",
    "steps": [
        Step("A pod is one or more containers on the same node, with the same network and volumes.", b_pod, 3,
             ("Everything runs in a pod", "The other kinds in this domain only decide how many pods run and for how long.")),
        Step("In a container, command replaces the entrypoint of the image, and args replaces its arguments.", b_cmd, 3,
             ("command is ENTRYPOINT, args is CMD", "Setting only command also drops the CMD of the image.")),
        Step("The registry at the start of the image name is where a push sends it.", b_image, 3,
             ("Build and push the same name", "Podman takes the same arguments as Docker."),
             {2: [[(330, 210), (460, 210)]], 3: [[(740, 210), (870, 210)]]}),
        Step("completions is how many pods must succeed, and parallelism is how many run at a time.", b_job, 4,
             ("backoffLimit is how many retries it accepts", "A CronJob creates a Job like this one on a schedule."),
             {4: [([(450, 500), (750, 500)], TEAL)]}),
        Step("A DaemonSet runs one pod per node, and a StatefulSet gives each replica a name and a volume.", b_kinds, 4,
             ("Per node or per replica", "An agent on every node is a DaemonSet. A database is usually a StatefulSet.")),
        Step("An init container runs to completion before the application starts.", b_init, 3,
             ("They share a volume", "The init container writes a file, and the application finds it ready."),
             {1: [[(210, 330), (210, 460), (440, 460)]], 2: [([(760, 460), (990, 460), (990, 330)], GREEN)]}),
        Step("A sidecar runs next to the application, and this one puts a log file in kubectl logs.", b_sidecar, 4,
             ("restartPolicy: Always under initContainers", "That line turns an init container into a native sidecar."),
             {1: [[(330, 210), (460, 210)]], 2: [[(740, 210), (870, 210)]]}),
        Step("A claim binds to a volume with a matching size, access mode, and class.", b_pvc, 5,
             ("No class is written as an empty string", 'Set storageClassName: "" on both the claim and the volume.')),
        Step("A StorageClass names the provisioner that creates the volume when a claim asks for it.", b_class, 5,
             ("Pending isn't always a mistake", "A claim waits when the provisioner of its class doesn't exist yet."),
             {2: [[(287, 210), (337, 210)]], 3: [[(575, 210), (625, 210)]], 4: [[(862, 210), (912, 210)]]}),
    ],
}


# ---------------------------------------------------------------- deployment
def d_rs(c, k):
    c.panel(20, 90, 1160, 540, "Deployment web, 3 replicas")
    c.box(50, 285, 250, 130, "Deployment web", ("nginx:1.28" if k == 2 else "nginx:1.27", ACCENT), st="on", sub_mono=True)
    one = k != 2
    for i, (rev, image, live) in enumerate((("ReplicaSet 1", "nginx:1.27", one), ("ReplicaSet 2", "nginx:1.28", k == 2))):
        y = 150 + i * 250
        there = i == 0 or k >= 2
        st = pick(live, "green", "idle" if there else "dim")
        c.box(410, y, 280, 130, rev, image, "3 pods" if live else "0 pods, kept" if there else "", sub_mono=True, st=st)
        c.arrow([(300, 350), (355, 350), (355, y + 65), (410, y + 65)], pick(live, "on", "idle" if there else "dim"))
        for j in range(3):
            c.box(770 + j * 130, y + 25, 115, 80, "pod" if live else "", center=True, st=pick(live, "green", "dim"))
        c.arrow([(690, y + 65), (770, y + 65)], pick(live, "green", "dim"))
    if k >= 3:
        note(c, 600, "kubectl rollout undo brings the old ReplicaSet back.", GREEN, True)


def d_template(c, k):
    yaml(c, k, "The Deployment api", ["spec:", "  replicas: 3", "  selector:", "    matchLabels:", "      id: api", "  template:",
                                      "    metadata:", "      labels:", "        id: api", "    spec:", "      containers:",
                                      "        - name: api", "          image: nginx:1.27"],
         [(5, 6, 7, 8, 9, 10, 11, 12), (6, 7, 8), (4,)],
         (("template", "a pod without its name,", "the metadata and the spec"), ("labels", "every replica gets them"),
          ("selector", "has to match these labels,", "or the API refuses the Deployment")), step=32)


def d_strategy(c, k):
    c.panel(20, 90, 670, 540, "RollingUpdate, the default")
    c.panel(710, 90, 470, 540, "Recreate")
    roll = ("oooo ", "ooo##", "onn##", "nnnn ")
    rec = ("oooo", "    ", "####", "nnnn")
    left = ("4 running", "3 running", "3 running", "4 running")
    right = ("4", "0", "0", "4")
    names = {"o": ("v1", "idle"), "n": ("v2", "green"), "#": ("v2", "on"), " ": ("", "dim")}
    for i in range(4):
        y = 135 + i * 108
        shown = k >= i + 1
        for j, s in enumerate(roll[i]):
            t, st = names[s] if shown else ("", "dim")
            c.box(40 + j * 100, y, 88, 78, t, st=st, center=True)
        c.text(605, y + 45, left[i] if shown else "", 14, INK, "middle", True)
        for j, s in enumerate(rec[i]):
            t, st = names[s] if shown else ("", "dim")
            c.box(730 + j * 88, y, 76, 78, t, st=st, center=True)
        zero = right[i] == "0"
        c.text(1130, y + 45, (right[i] + " running") if shown else "", 14, RED if zero else INK, "middle", True)
    c.text(355, 590, "at most 5 pods, at least 3 running", 15, MUTED, "middle")
    c.text(945, 590, "downtime in the middle", 15, RED if k >= 2 else FAINT, "middle")


def d_bluegreen(c, k):
    c.panel(20, 90, 1160, 540, "Two Deployments, one Service")
    green = k >= 2
    c.box(50, 290, 240, 110, "clients", "never notice", "the change", mono=False)
    c.box(420, 290, 300, 110, "Service web", ("app: web-green" if green else "app: web", GREEN if green else ACCENT),
          sub_mono=True, st=pick(green, "green", "on"))
    c.arrow([(290, 345), (420, 345)], pick(green, "green", "on"))
    c.box(860, 160, 290, 120, "web", "blue, nginx:1.27", "keeps running" if green else "gets all the traffic",
          st=pick(not green))
    c.box(860, 410, 290, 120, "web-green", "green, nginx:1.28", "gets all the traffic" if green else "ready, no traffic",
          st=pick(green, "green"))
    c.arrow([(720, 325), (790, 325), (790, 220), (860, 220)], pick(not green, "on", "dim"))
    c.arrow([(720, 365), (790, 365), (790, 470), (860, 470)], pick(green, "green", "dim"))
    if k >= 3:
        note(c, 585, "To go back, change the selector again.", GREEN, True)


def d_canary(c, k):
    c.panel(20, 90, 1160, 540, "Service web selects app: web")
    c.box(50, 270, 260, 130, "Service web", "selects by label", ("app: web", ACCENT), st="on")
    for i in range(4):
        c.box(480 + i * 170, 165, 155, 100, "web", "app: web", sub_mono=True, st=pick(k >= 1))
    st = pick(k >= 2, "teal", "dim")
    c.box(480, 400, 325, 120, "web-canary", ("app: web" if k >= 2 else "", TEAL), ("track: canary" if k >= 2 else "", MUTED),
          sub_mono=True, st=st)
    c.arrow([(310, 315), (400, 315), (400, 215), (480, 215)], "on")
    c.arrow([(310, 355), (400, 355), (400, 460), (480, 460)], st)
    if k >= 2:
        c.text(1000, 300, "4 pods, about 80%", 15, ACCENT, "middle", True)
        c.text(990, 455, "1 pod, about 20%", 15, TEAL, "middle", True)
        c.text(990, 482, "track tells the two versions apart", 14, MUTED, "middle")


def d_helm(c, k):
    c.panel(20, 90, 1160, 540, "Namespace web")
    c.box(50, 150, 300, 110, "repo/nginx", "the chart,", "templates of the resources", st=pick(k == 1))
    c.box(50, 310, 300, 110, "values", "replicaCount=2,", "what you change", st=pick(k == 1, "teal"))
    c.box(470, 225, 270, 120, "release api", "what you upgrade or remove", st=pick(k >= 2, other="dim"))
    st = pick(k >= 2, other="dim")
    c.arrow([(350, 205), (410, 205), (410, 265), (470, 265)], st)
    c.arrow([(350, 365), (410, 365), (410, 305), (470, 305)], pick(k >= 2, "teal", "dim"))
    for i, (rev, cmd) in enumerate((("revision 1", "helm install"), ("revision 2", "helm upgrade"),
                                    ("revision 3", "helm rollback api 1"))):
        c.box(860, 130 + i * 120, 290, 95, rev, cmd, sub_mono=True, st=at(k, i + 2, "green" if i == 2 else "on"))
    c.arrow([(740, 285), (800, 285), (800, 177), (860, 177)], at(k, 2))
    c.arrow([(740, 295), (860, 295)], at(k, 3))
    c.arrow([(740, 305), (800, 305), (800, 417), (860, 417)], at(k, 4, "green"))
    c.code(50, 510, 1100, ["$ helm upgrade api repo/nginx -n web --set replicaCount=2"], h=62)


def d_kustomize(c, k):
    c.panel(20, 90, 1160, 540, "Kustomize patches plain YAML")
    c.text(225, 150, "base", 15, MUTED, "middle", True)
    c.code(50, 165, 350, ["# deployment.yaml", "kind: Deployment", "metadata:", "  name: web", "...", "image: nginx:1.27"],
           step=29, h=200, hl=(5,) if k == 1 else ())
    c.text(225, 408, "overlays/prod", 15, MUTED, "middle", True)
    c.code(50, 423, 350, [("namespace: shop", TEAL if k >= 2 else FAINT), ("images:", INK if k >= 2 else FAINT),
                          ("  - name: nginx", INK if k >= 2 else FAINT), ('    newTag: "1.28"', ACCENT if k >= 2 else FAINT)],
           step=29, h=142)
    st = pick(k >= 3, other="dim")
    c.box(500, 300, 210, 130, "kubectl", "apply -k", "overlays/prod", sub_mono=True, st=st)
    c.arrow([(400, 265), (450, 265), (450, 345), (500, 345)], st)
    c.arrow([(400, 490), (450, 490), (450, 385), (500, 385)], st)
    c.arrow([(710, 365), (800, 365)], pick(k >= 3, "green", "dim"))
    show = k >= 3
    c.code(800, 265, 350, ["kind: Deployment", "metadata:", "  name: web", ("  namespace: shop", TEAL), "...",
                           ("image: nginx:1.28", ACCENT)] if show else ["", ""], step=29, h=200)


DEPLOY = {
    "name": "ckad-revision-deployment", "date": DATE, "kicker": "DOMAIN 2 · APPLICATION DEPLOYMENT · 20%", "legend": L,
    "lead": "Animated revision of the Application Deployment domain, with the Deployment or the Service on the left, the pods "
            "or the result on the right, and a box with what to remember below.",
    "steps": [
        Step("Each change in the pod template creates a new ReplicaSet, and the old one stays as a revision.", d_rs, 3,
             ("A rollback is one command", "The revision you go back to becomes the newest one in the history.")),
        Step("The pod template is the metadata and spec of a pod, and the selector must match its labels.", d_template, 3,
             ("Turning a pod into a Deployment", "Paste the labels and the spec of the pod under template.")),
        Step("RollingUpdate replaces the pods gradually, and Recreate stops all of them first.", d_strategy, 4,
             ("maxSurge and maxUnavailable are 25% each by default", "With 4 replicas, that is one extra pod and one "
              "missing pod at a time.")),
        Step("Blue/green runs two Deployments and switches the selector of the Service at once.", d_bluegreen, 3,
             ("One change moves all the traffic", "The old version keeps running until you delete it."),
             {1: [[(290, 345), (420, 345)], [(720, 325), (790, 325), (790, 220), (860, 220)]],
              2: [([(290, 345), (420, 345)], GREEN), ([(720, 365), (790, 365), (790, 470), (860, 470)], GREEN)]}),
        Step("A canary shares the label that the Service selects, so traffic splits by replica count.", d_canary, 2,
             ("Choose the replicas from the percentage", "1 canary in 5 pods gets about 20% of the requests."),
             {2: [([(310, 355), (400, 355), (400, 460), (480, 460)], TEAL)]}),
        Step("Helm installs a chart as a release, and each change is a new revision.", d_helm, 4,
             ("The values change what the chart creates", "helm show values has the names, and --set changes one of them.")),
        Step("Kustomize has no templates. An overlay patches the YAML of the base.", d_kustomize, 3,
             ("kubectl apply -k", "It's built into kubectl, and kubectl kustomize shows the result first.")),
    ],
}


# ---------------------------------------------------------------- environment
def e_two(c, k):
    c.panel(20, 90, 1160, 540, "Configuration outside the image")
    c.box(50, 160, 290, 120, "ConfigMap", "plain configuration", ("MODE=prod", INK), st=pick(k == 1))
    c.box(50, 390, 290, 120, "Secret", "credentials, in base64", ("password: czNjcjN0", INK), st=pick(k == 1, "teal"))
    pod(c, 740, 130, 410, 440, "pod api")
    c.box(780, 170, 330, 120, "variables", "envFrom, or env", "with a reference to one key", mono=False, st=at(k, 2))
    c.box(780, 380, 330, 120, "files", "a volume, one file", "for each key", mono=False, st=at(k, 3))
    c.arrow([(340, 205), (780, 205)], at(k, 2))
    c.arrow([(340, 430), (560, 430), (560, 250), (780, 250)], at(k, 2, "teal"))
    c.arrow([(340, 240), (450, 240), (450, 470), (780, 470)], at(k, 3))
    c.arrow([(340, 490), (780, 490)], at(k, 3, "teal"))


def e_env(c, k):
    yaml(c, k, "The variables of the pod api", ["envFrom:", "  - configMapRef:", "      name: api-config", "env:",
                                               "  - name: DB_USER", "    valueFrom:", "      secretKeyRef:", "        name: db",
                                               "        key: user"], [(0, 1, 2), (3, 4, 5, 6, 7, 8), (4,)],
         (("envFrom", "every key becomes a variable", "with the same name"), ("secretKeyRef", "takes one key",
                                                                           "(configMapKeyRef for a ConfigMap)"),
          ("DB_USER", "another name for the key user")), step=36)


def e_files(c, k):
    c.panel(20, 90, 1160, 540, "The ConfigMap site-html in the pod site")
    new = k >= 2
    c.box(50, 270, 300, 130, "site-html", "key index.html", ("new content" if new else "old content", ACCENT if new else INK),
          st=pick(k <= 2))
    c.box(560, 160, 590, 130, "/usr/share/nginx/html/index.html", "as a file, the key is the file name",
          ("new content, after a short delay" if k >= 3 else "old content", GREEN if k >= 3 else INK),
          st=pick(k >= 3, "green", "on" if k == 1 else "idle"))
    c.box(560, 380, 590, 130, "variable", "read once, when the container starts",
          ("old content, until a restart" if k >= 3 else "old content", RED if k >= 3 else INK),
          st=pick(k >= 3, "red", "on" if k == 1 else "idle"))
    c.arrow([(350, 315), (450, 315), (450, 225), (560, 225)], pick(k >= 3, "green", "on" if k == 1 else "idle"))
    c.arrow([(350, 355), (450, 355), (450, 445), (560, 445)], pick(k >= 3, "red", "on" if k == 1 else "idle"), dash=k >= 3)
    if k >= 4:
        c.code(50, 545, 1100, ["$ kubectl rollout restart deploy site -n shop"], h=54)


def e_sa(c, k):
    c.panel(20, 90, 1160, 540, "The identity of a pod")
    c.box(50, 170, 280, 120, "pod api", "serviceAccountName: api", sub_mono=True, st=pick(k == 1), sub_size=13)
    c.box(460, 170, 280, 120, "api", "the ServiceAccount", st=pick(k <= 2))
    c.box(870, 170, 280, 120, "Kubernetes API", "knows the pod", "by this name", st=pick(k == 1))
    c.arrow([(330, 230), (460, 230)], pick(k == 1))
    c.arrow([(740, 230), (870, 230)], pick(k == 1))
    st = pick(k == 2, "teal", "dim" if k < 2 else "idle")
    c.code(50, 380, 760, [("kind: Secret", INK if k >= 2 else FAINT), ("type: kubernetes.io/service-account-token", INK if k >= 2 else FAINT),
                          ("metadata:", INK if k >= 2 else FAINT), ("  name: api-token", INK if k >= 2 else FAINT),
                          ("  annotations:", INK if k >= 2 else FAINT),
                          ("    kubernetes.io/service-account.name: api", TEAL if k >= 2 else FAINT)], step=31, h=208,
           hl=(5,) if k >= 2 else ())
    c.box(870, 420, 280, 120, "token", "Kubernetes fills it in", "the data of the Secret", st=pick(k >= 3, "green", "dim"))
    c.arrow([(810, 480), (870, 480)], pick(k >= 3, "green", "dim"))
    c.arrow([(600, 380), (600, 290)], st, dash=True)


def e_rbac(c, k):
    c.panel(20, 90, 1160, 540, "Permissions in the namespace shop")
    c.box(50, 160, 290, 120, "api", "the ServiceAccount,", "who", st=at(k, 1))
    c.box(455, 160, 290, 120, "api-read", "the RoleBinding,", "joins the two", st=at(k, 3))
    c.box(860, 160, 290, 120, "pod-reader", "the Role, what", "get, list, watch pods", st=at(k, 2, "teal"))
    c.arrow([(455, 220), (340, 220)], at(k, 3))
    c.arrow([(745, 220), (860, 220)], at(k, 3))
    if k >= 4:
        c.code(50, 340, 1100, ["$ kubectl auth can-i list pods --as=system:serviceaccount:shop:api -n shop", ("yes", GREEN)])
    c.box(50, 460, 535, 110, "Role and RoleBinding", "permissions in one namespace", mono=False, center=True, st=at(k, 4))
    c.box(615, 460, 535, 110, "ClusterRole and ClusterRoleBinding", "permissions in the whole cluster", mono=False, center=True,
          st=at(k, 4, "teal"))


def e_request(c, k):
    c.panel(20, 90, 1160, 540, "A request inside the kube-apiserver")
    c.box(50, 210, 140, 120, "request", mono=False, center=True)
    items = (("authentication", "Who is it?", "a certificate", "or a token"), ("authorization", "Can it do this?", "RBAC"),
             ("admission", "Is the object fine?", "it can still change it"))
    for i, (n, *s) in enumerate(items):
        c.box(250 + i * 250, 210, 200, 120, n, *s, mono=False, st=at(k, i + 1))
        c.arrow([(190 if i == 0 else 200 + i * 250, 270), (250 + i * 250, 270)], at(k, i + 1))
    c.box(1000, 210, 150, 120, "etcd", "saved", st=pick(k >= 4, "green", "dim"), center=True)
    c.arrow([(950, 270), (1000, 270)], pick(k >= 4, "green", "dim"))
    for i, (code, why) in enumerate((("401", "a bad credential"), ("403", "no Role allows it"), ("refused", "a quota or a policy"))):
        st = pick(k == i + 1, "red", "dim" if k < i + 1 else "idle")
        c.box(250 + i * 250, 430, 200, 90, code, why, st=st, center=True, color=RED if k >= i + 1 else None)
        c.arrow([(350 + i * 250, 330), (350 + i * 250, 430)], st, dash=True)


def e_resources(c, k):
    c.panel(20, 90, 1160, 540, "The memory of the container httpd")
    c.text(50, 150, "node01, 100Mi free", 15, MUTED, bold=True)
    c.rect(50, 170, 1100, 110, WHITE, LINE, 10)
    c.rect(54, 174, 220, 102, STATES_ON, ACCENT, 8, 2)
    c.text(164, 231, "20Mi", 17, ACCENT, "middle", True, True)
    c.text(164, 305, "the request, reserved", 14, ACCENT, "middle")
    if k >= 2:
        c.rect(278, 174, 326, 102, "#f0fdfa", TEAL, 8, 2)
        c.text(441, 231, "up to 50Mi", 17, TEAL, "middle", True, True)
        c.text(441, 305, "until the limit, if the node has it", 14, TEAL, "middle")
    c.box(50, 370, 350, 130, "request", "the scheduler looks for a node", "with this much free", st=at(k, 1))
    c.box(425, 370, 350, 130, "limit", "the most the container", "can use", st=at(k, 2, "teal"))
    c.box(800, 370, 350, 130, "over the limit", "memory, the container is killed", "CPU, it only gets slower", mono=False,
          st=at(k, 3, "red"))
    if k >= 3:
        c.rect(608, 174, 200, 102, "#fef2f2", RED, 8, 2)
        c.text(708, 231, "OOMKilled", 17, RED, "middle", True, True)


STATES_ON = "#edf3fe"


def e_quota(c, k):
    c.panel(20, 90, 1160, 540, "Namespace shop, with a quota on memory")
    c.box(50, 160, 280, 120, "pod web", "no requests, no limits", st=pick(k <= 2))
    c.box(460, 160, 280, 120, "LimitRange", "defaults and bounds", "for each container", st=at(k, 3, "teal"))
    c.box(870, 160, 280, 120, "shop-quota", "the ResourceQuota, a cap", "for the whole namespace", st=pick(k <= 2))
    if k <= 2:
        c.arrow([(330, 260), (380, 260), (380, 330), (1010, 330), (1010, 280)], pick(k == 2, "red"))
        if k == 2:
            c.text(695, 318, "must specify requests.memory", 14, RED, "middle", True)
    else:
        c.arrow([(330, 220), (460, 220)], "teal")
        c.arrow([(740, 220), (870, 220)], "green")
        c.text(805, 208, "has them now", 13, GREEN, "middle", True)
    c.box(50, 400, 535, 130, "without a LimitRange", ("the pod is rejected", RED if k >= 2 else FAINT), mono=False, center=True,
          st=at(k, 2, "red"))
    c.box(615, 400, 535, 130, "with a LimitRange", ("it fills the defaults, and the pod is created", GREEN if k >= 3 else FAINT),
          mono=False, center=True, st=at(k, 3, "green"))


def e_security(c, k):
    c.panel(20, 90, 1160, 540, "Security context of the pod api")
    c.rect(50, 130, 1100, 460, WHITE, ACCENT if k == 1 else LINE, 14, 1.8)
    c.text(76, 165, "pod level", 15, ACCENT if k == 1 else MUTED, bold=True)
    c.code(76, 185, 1048, [("runAsUser: 1000", ACCENT if k == 1 else INK)], h=52, size=15.5)
    c.box(76, 280, 500, 270, "container api", "sets nothing", ("runs as 1000", GREEN), st=pick(k == 1, "green"))
    c.box(624, 280, 500, 270, "", st=at(k, 2, "teal", after="teal"))
    c.text(644, 316, "container proxy", 16.5, INK if k >= 2 else FAINT, bold=True, mono=True)
    if k >= 2:
        c.text(644, 352, "runAsUser: 2000", 15, TEAL, mono=True)
        c.text(644, 380, "its own value wins, runs as 2000", 14, GREEN)
    if k >= 3:
        c.text(644, 430, "capabilities:", 15, ACCENT, mono=True)
        c.text(644, 456, '  drop: ["ALL"]', 15, ACCENT, mono=True)
        c.text(644, 484, "the field exists only in the container", 14, ACCENT)


def e_crd(c, k):
    c.panel(20, 90, 1160, 540, "A new kind in the API")
    pts = chain(c, k, 170, (("CRD", "adds the kind CronTab", "to the API"), ("CronTab", "an object of that kind,", "like any other YAML"),
                            ("operator", "a controller that", "watches the objects"), ("resources", "what the operator", "creates for them")),
                h=130, gap=50)
    on = INK if k >= 2 else FAINT
    c.code(50, 370, 1100, ["$ kubectl get crd                       # the kinds that were added",
                           ("$ kubectl explain crontab.spec          # the fields to fill in", on),
                           ("$ kubectl get crontabs -A               # the objects", on)], step=32, h=122)
    if k >= 3:
        note(c, 560, "Without the operator, the object is saved and nothing happens.", MUTED)


ENV = {
    "name": "ckad-revision-environment", "date": DATE,
    "kicker": "DOMAIN 4 · APPLICATION ENVIRONMENT, CONFIGURATION AND SECURITY · 25%", "legend": L2[:1] + [("works", GREEN), ("refused", RED)],
    "lead": "Animated revision of the Application Environment, Configuration and Security domain, with the object on the left, "
            "the pod or the API that uses it on the right, and a box with what to remember below.",
    "steps": [
        Step("A ConfigMap or a Secret reaches the container as variables or as files.", e_two, 3,
             ("base64 isn't encryption", "Anyone who can read the Secret can decode it.")),
        Step("envFrom keeps the names of the keys, and env gives one key another name.", e_env, 3,
             ("envFrom for all, valueFrom for one", "Write one env entry for each key that changes its name.")),
        Step("In a volume the key is the file name. Files follow a change, and variables wait for a restart.", e_files, 4,
             ("Restart after changing a ConfigMap or a Secret", "The file is updated by itself, the variable isn't.")),
        Step("The ServiceAccount is the identity of a pod, and its token Secret is created by hand.", e_sa, 3,
             ("Look for the annotation", "Kubernetes no longer creates a token Secret for each ServiceAccount.")),
        Step("A Role has the permissions, and a RoleBinding gives them to the ServiceAccount.", e_rbac, 4,
             ("Who, what, and the binding", "Create the three, then test with kubectl auth can-i.")),
        Step("Every request goes through authentication, then authorization, then admission.", e_request, 4,
             ("401 or 403", "401 is a credential that isn't valid, and 403 is an identity that RBAC doesn't allow."),
             {4: [([(950, 270), (1000, 270)], GREEN)]}),
        Step("The request is what the scheduler reserves, and the limit is the most the container can use.", e_resources, 3,
             ("Requests place, limits cap", "The unused part of a request still counts as taken on the node.")),
        Step("With a quota on memory, a pod without requests is rejected, unless a LimitRange fills them.", e_quota, 3,
             ("Per container or per namespace", "LimitRange is for each container, and ResourceQuota for the total.")),
        Step("A setting of the container overrides the one of the pod.", e_security, 3,
             ("Capabilities go in the container", "They don't exist at the pod level.")),
        Step("A CRD adds a kind to the API, and an operator acts on its objects.", e_crd, 4,
             ("Find it and use it", "The CKAD doesn't ask you to write a CRD.")),
    ],
}


# ---------------------------------------------------------------- networking
def n_service(c, k):
    c.panel(20, 90, 1160, 540, "Service api-svc in the namespace shop")
    c.box(50, 180, 250, 120, "curl", "in the namespace shop", ("api-svc:3333", ACCENT), st=pick(k == 1))
    c.box(50, 400, 250, 120, "curl", "in another namespace", ("api-svc.shop:3333", TEAL if k >= 3 else FAINT), st=at(k, 3, "teal"))
    c.box(440, 270, 300, 150, "api-svc", "one name and one IP", ("port: 3333", ACCENT if k == 2 else INK),
          ("targetPort: 80", ACCENT if k == 2 else INK), st="on")
    c.box(880, 270, 270, 150, "pod api", "project: api", ("listens on 80", ACCENT if k == 2 else INK), st=pick(k == 2))
    c.arrow([(300, 240), (370, 240), (370, 320), (440, 320)], pick(k <= 2))
    c.arrow([(300, 460), (370, 460), (370, 370), (440, 370)], at(k, 3, "teal"))
    c.arrow([(740, 345), (880, 345)], "on")
    c.text(810, 333, "to port 80", 14, ACCENT, "middle")


def n_selector(c, k):
    c.panel(20, 90, 1160, 540, "How the Service finds the pods")
    bad = k == 2
    c.box(50, 180, 320, 130, "Service api-svc", ("selector  project: apii" if bad else "selector  project: api", RED if bad else GREEN),
          sub_mono=True, st=pick(bad, "red", "green"))
    c.box(50, 400, 320, 110, "Deployment api", "the Service never", "looks at it", st="dim" if k < 3 else "idle")
    for i in range(2):
        y = 150 + i * 120
        c.box(860, y, 290, 95, "pod api", ("label  project: api", GREEN), sub_mono=True, st=pick(not bad, "green"))
        c.arrow([(370, 245), (600, 245), (600, y + 47), (860, y + 47)], pick(bad, "dim", "green"))
    c.code(430, 420, 720, ["$ kubectl get endpointslice -n shop", ("<unset>    no endpoints" if bad else "80         192.0.2.7,192.0.2.8", RED if bad else GREEN)],
           step=30, h=90, size=15)


def n_types(c, k):
    c.panel(20, 90, 1160, 540, "Service web, type NodePort")
    c.box(50, 150, 230, 100, "a pod", "inside the cluster", mono=False, st=pick(k == 1))
    c.box(50, 400, 230, 100, "a client", "outside the cluster", mono=False, st=at(k, 2, "teal"))
    for i in range(2):
        y = 340 + i * 130
        c.box(400, y, 250, 95, f"node0{i + 1}", "port 30100", sub_mono=True, st=at(k, 2, "teal", after="teal"))
        c.arrow([(280, 450), (340, 450), (340, y + 47), (400, y + 47)], at(k, 2, "teal", after="teal"))
        c.arrow([(650, y + 47), (800, y + 47), (800, 250)], at(k, 2, "teal", after="teal"), head=i == 0)
    c.box(690, 150, 220, 100, "ClusterIP", "port 8080", sub_mono=True, st="on")
    c.arrow([(280, 200), (690, 200)], "on")
    c.box(980, 150, 170, 100, "pod web", "on node02", st="green")
    c.arrow([(910, 200), (980, 200)], "green")
    if k >= 3:
        c.text(1000, 420, "Any node answers,", 15, TEAL, "middle", True)
        c.text(1000, 444, "even without the pod.", 15, TEAL, "middle", True)


def n_policy(c, k):
    c.panel(20, 90, 1160, 540, "The policy frontend-egress")
    c.box(50, 280, 280, 130, "frontend", "selected by the policy,", "direction Egress", st="on")
    rows = (("api", "a rule allows it", "green", 2), ("DNS, port 53", "needs its own rule", "green", 3), ("www.example.com", "no rule, denied", "red", 1))
    for i, (n, s, st, when) in enumerate(rows):
        y = 135 + i * 155
        shown = k >= when
        ok = shown and st == "green"
        c.box(780, y, 370, 110, n, s if ok or st == "red" else "no rule yet, denied", st=st if ok or st == "red" else "red")
        start = 315 + i * 30
        c.arrow([(330, start), (520, start), (520, y + 55), (780, y + 55)] if i != 1 else [(330, 345), (780, 345)],
                "green" if ok else "red", dash=not ok)


def n_andor(c, k):
    c.panel(20, 90, 565, 540, "One item, AND")
    c.panel(615, 90, 565, 540, "Two items, OR")
    c.code(45, 135, 515, ["- from:", "    - namespaceSelector:", "        matchLabels:", "          kubernetes.io/metadata.name: shop",
                          "      podSelector:", "        matchLabels:", "          app: web"], step=28, h=222, hl=(1, 2, 3, 4, 5, 6) if k == 1 else (), size=14)
    c.code(640, 135, 515, ["- from:", "    - namespaceSelector:", "        matchLabels:", "          kubernetes.io/metadata.name: shop",
                           [("    - ", TEAL if k >= 2 else INK), ("podSelector:", INK)], "        matchLabels:", "          app: web"], step=28, h=222,
           hl=(4, 5, 6) if k == 2 else (), size=14)
    rows = (("web in shop", 1, 1), ("other pod in shop", 0, 1), ("web in the policy's namespace", 0, 1))
    for i, (n, a, b) in enumerate(rows):
        y = 385 + i * 76
        for x, ok, when in ((45, a, 1), (640, b, 2)):
            shown = k >= when
            c.box(x, y, 340, 62, n, mono=False, size=15, st="idle" if shown else "dim")
            c.box(x + 360, y, 155, 62, ("allowed" if ok else "denied") if shown else "", mono=False, size=15, center=True,
                  st=("green" if ok else "red") if shown else "dim", color=GREEN if ok else RED)


def n_ingress(c, k):
    c.panel(20, 90, 1160, 540, "Host shop.example.com")
    c.box(50, 270, 200, 120, "client", "HTTP", mono=False)
    c.box(370, 270, 270, 120, "Ingress", "ingressClassName: nginx", "picks the controller", st="on", sub_size=13)
    c.arrow([(250, 330), (370, 330)], "on")
    rows = (("/api", "Prefix", "api:8080"), ("/health", "Exact", "web:80"))
    for i, (p, t, s) in enumerate(rows):
        y = 160 + i * 230
        st = at(k, i + 1, "on" if i == 0 else "teal")
        c.box(740, y, 180, 110, p, t, st=st)
        c.box(990, y, 160, 110, s, "the Service", st=st)
        c.arrow([(640, 330), (690, 330), (690, y + 55), (740, y + 55)], st)
        c.arrow([(920, y + 55), (990, y + 55)], st)
    c.text(830, 300, {1: "/api and /api/v1 match", 2: "", 3: "/api and /api/v1 match"}[k], 14, ACCENT, "middle")
    if k >= 2:
        c.text(830, 530, "only /health matches, not /health/db", 14, TEAL, "middle")


NET = {
    "name": "ckad-revision-networking", "date": DATE, "kicker": "DOMAIN 5 · SERVICES AND NETWORKING · 20%",
    "legend": L,
    "lead": "Animated revision of the Services and Networking domain, with the client on the left, the Service or the policy in "
            "the middle, the pods on the right, and a box with what to remember below.",
    "steps": [
        Step("A Service gives a set of pods one stable name and IP.", n_service, 3,
             ("port is the Service, targetPort is the container", "From another namespace, add the namespace to the name."),
             {1: [[(300, 240), (370, 240), (370, 320), (440, 320)], [(740, 345), (880, 345)]],
              3: [([(300, 460), (370, 460), (370, 370), (440, 370)], TEAL), ([(740, 345), (880, 345)], TEAL)]}),
        Step("A Service selects pods by label, and its EndpointSlices have the IPs that it found.", n_selector, 3,
             ("Empty endpoints mean that the selector matches nothing", "Compare it with the labels under the pod template.")),
        Step("ClusterIP works only inside the cluster, and NodePort opens a port on every node.", n_types, 3,
             ("NodePort sits on top of the ClusterIP", "The port goes from 30000 to 32767, and the cluster IP keeps working."),
             {1: [[(280, 200), (690, 200)], ([(910, 200), (980, 200)], GREEN)],
              2: [([(280, 450), (340, 450), (340, 387), (400, 387)], TEAL), ([(650, 387), (800, 387), (800, 250)], TEAL)]}),
        Step("Once a policy selects a pod, everything it doesn't list in that direction is denied.", n_policy, 3,
             ("Don't forget DNS", "An egress policy without port 53 breaks every call that uses a name.")),
        Step("Selectors in the same item mean AND, and in separate items they mean OR.", n_andor, 2,
             ("One dash changes the policy", "Every namespace has the label kubernetes.io/metadata.name.")),
        Step("An Ingress routes HTTP by host and path to Services.", n_ingress, 3,
             ("Prefix or Exact", "In kubectl create ingress, a path that ends in * becomes Prefix."),
             {1: [[(250, 330), (370, 330)], [(640, 330), (690, 330), (690, 215), (740, 215)], [(920, 215), (990, 215)]]}),
    ],
}


# ---------------------------------------------------------------- observability
def o_probes(c, k):
    c.panel(20, 90, 1160, 540, "Three checks of the kubelet")
    rows = (("startup", "has the application started?", "holds the other two", "teal"),
            ("liveness", "is it still working?", "restarts the container", "red"),
            ("readiness", "can it take requests?", "stops the traffic to the pod", "on"))
    c.text(210, 150, "probe", 15, MUTED, "middle", True)
    c.text(590, 150, "what it asks", 15, MUTED, "middle", True)
    c.text(980, 150, "while it fails", 15, MUTED, "middle", True)
    for i, (n, q, r, st) in enumerate(rows):
        y = 175 + i * 135
        s = at(k, i + 1, st)
        c.box(50, y, 320, 105, n, st=s, center=True)
        c.box(420, y, 340, 105, q if k > i else "", mono=False, size=15.5, st=s, center=True)
        c.box(810, y, 340, 105, r if k > i else "", mono=False, size=15.5, st=s, center=True)
        c.arrow([(370, y + 52), (420, y + 52)], s)
        c.arrow([(760, y + 52), (810, y + 52)], s)


def o_ready(c, k):
    c.panel(20, 90, 1160, 540, "Deployment web after a rollout")
    ok = k >= 3
    c.box(50, 190, 260, 120, "Service web", "sends only to", "ready pods", st=pick(ok, "green", "on"))
    c.arrow([(310, 250), (520, 250)], pick(ok, "green", "red"), dash=not ok)
    c.text(415, 238, "answers" if ok else "times out" if k >= 2 else "no ready pod", 14, GREEN if ok else RED, "middle", True)
    c.box(520, 170, 280, 160, "pod web", "listens on 80", ("Running", GREEN), ("READY 1/1" if ok else "READY 0/1", GREEN if ok else RED),
          st=pick(ok, "green", "red"))
    c.box(940, 190, 210, 120, "kubelet", "runs the probe", st=pick(k <= 2))
    c.arrow([(940, 250), (800, 250)], pick(ok, "green", "red"), dash=not ok)
    c.code(50, 400, 1100, ["readinessProbe:", "  httpGet:", "    path: /",
                           [("    port: ", INK), ("80" if ok else "82", GREEN if ok else RED),
                            ("" if ok else "    # nobody listens here", MUTED)]], step=32, h=154, hl=(3,) if k >= 2 else ())


def o_logs(c, k):
    c.panel(20, 90, 1160, 540, "Pod web")
    c.box(50, 160, 330, 120, "container app", ("crashed", RED), "the previous one", st=at(k, 2, "red", before="dim"))
    c.box(50, 340, 330, 120, "container app", ("Running", GREEN), "after the restart", st=pick(k == 1))
    c.arrow([(215, 280), (215, 340)], "idle" if k >= 2 else "dim")
    c.box(560, 340, 590, 120, "kubectl logs web", "what it writes to its output", st=at(k, 1))
    c.box(560, 160, 590, 120, "kubectl logs web --previous", "the last lines before the crash", st=at(k, 2, "red"))
    c.arrow([(380, 400), (560, 400)], at(k, 1))
    c.arrow([(380, 220), (560, 220)], at(k, 2, "red"))
    c.box(50, 505, 330, 90, "metrics-server", "collects CPU and memory", st=at(k, 3, "teal"))
    c.box(560, 505, 590, 90, "kubectl top pod", "doesn't work without it", st=at(k, 3, "teal"))
    c.arrow([(380, 550), (560, 550)], at(k, 3, "teal"))


def o_debug(c, k):
    c.panel(20, 90, 1160, 540, "An image without a shell")
    pod(c, 450, 130, 700, 260, "pod web")
    c.box(50, 180, 270, 120, "you", "need a shell", "in the pod", mono=False)
    c.box(490, 170, 270, 140, "app", "no sh, no ls,", "only the application", st="idle")
    c.box(840, 170, 270, 140, "debugger", "busybox,", "a temporary container", st=pick(k >= 2, "green", "dim"))
    if k == 1:
        c.arrow([(320, 240), (490, 240)], "red", dash=True)
        c.text(385, 228, "exec fails", 14, RED, "middle", True)
    else:
        c.arrow([(320, 270), (400, 270), (400, 410), (975, 410), (975, 310)], "green")
        c.arrow([(840, 240), (760, 240)], pick(k >= 3, "teal", "dim"), dash=True)
    c.code(50, 445, 1100, [("$ kubectl exec -it web -- sh", RED if k == 1 else MUTED),
                           ("$ kubectl debug -it web --image=busybox --target=app", INK if k >= 2 else FAINT)], step=32, h=94)
    if k >= 3:
        note(c, 590, "With --target, it sees the processes of the application.", TEAL, True)


def o_api(c, k):
    c.panel(20, 90, 1160, 540, "The same Ingress in two clusters")
    c.box(50, 170, 420, 110, "extensions/v1beta1", "the old manifest", st=pick(k <= 2, "on", "dim"))
    c.box(50, 400, 420, 110, "networking.k8s.io/v1", "the current version", st=pick(k >= 3, "green", "dim"))
    c.box(740, 170, 410, 110, "Kubernetes 1.21", "still serves the old version", mono=False, st=pick(k == 1, "green"))
    c.box(740, 400, 410, 110, "Kubernetes 1.22 and later", ("no matches for kind Ingress" if k == 2 else "created" if k >= 3 else "",
          RED if k == 2 else GREEN), mono=False, st=at(k, 2, "red", after="green"))
    if k == 1:
        c.arrow([(470, 225), (740, 225)], "green")
    if k == 2:
        c.arrow([(470, 225), (600, 225), (600, 455), (740, 455)], "red", dash=True)
    if k >= 3:
        c.arrow([(470, 455), (740, 455)], "green")
        c.arrow([(260, 280), (260, 400)], "idle")
        c.text(276, 345, "change apiVersion and the fields", 14, MUTED)


OBS = {
    "name": "ckad-revision-observability", "date": DATE, "kicker": "DOMAIN 3 · APPLICATION OBSERVABILITY AND MAINTENANCE · 15%",
    "legend": L,
    "lead": "Animated revision of the Application Observability and Maintenance domain, with the pod and what checks it in the "
            "middle, the command or the field below, and a box with what to remember.",
    "steps": [
        Step("Startup waits for the application, liveness restarts it, and readiness controls its traffic.", o_probes, 3,
             ("Only liveness and startup restart the container", "A readiness failure takes the pod out of the traffic and leaves it "
              "running.")),
        Step("A pod that is Running but 0/1 usually fails its readiness probe, and gets no traffic.", o_ready, 3,
             ("Check the port and the path of the probe", "It's the usual cause when a Service stops right after a rollout.")),
        Step("kubectl logs shows the output of a container, and --previous the one that crashed.", o_logs, 3,
             ("Logs for what happened, top for resources", "Add -c to choose one container of the pod.")),
        Step("An ephemeral container gives you a shell in a pod whose image has none.", o_debug, 3,
             ("kubectl debug", "The container is temporary, and the pod doesn't restart."),
             {2: [([(320, 270), (400, 270), (400, 410), (975, 410), (975, 310)], GREEN)]}),
        Step("Old API versions are removed in later releases, so an old manifest stops applying.", o_api, 3,
             ("kubectl api-resources shows the current version", "Some fields also change with it, so read the error after the "
              "edit.")),
    ],
}

ANIMS = [BUILD, DEPLOY, ENV, NET, OBS]
