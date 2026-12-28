from common import *

DATE = "2026-12-27"


# ---------------------------------------------------------------- installation, upgrade and configuration
def mesh(c, k):
    c.panel(20, 90, 1160, 540, "One mesh, two planes")
    c.box(420, 130, 360, 84, "istiod", "the control plane", st=pick(k >= 2, "teal", "dim"), center=True)
    pod(c, 60, 330, 440, 170, "pod web")
    pod(c, 700, 330, 440, 170, "pod reviews")
    c.box(80, 365, 170, 84, "web", "application")
    c.box(310, 365, 170, 84, "istio-proxy", "Envoy", st="on")
    c.box(720, 365, 170, 84, "istio-proxy", "Envoy", st="on")
    c.box(950, 365, 170, 84, "reviews", "application")
    c.arrow([(250, 407), (310, 407)], "on")
    c.arrow([(480, 407), (720, 407)], "on")
    c.arrow([(890, 407), (950, 407)], "on")
    c.text(600, 395, "request", 14, ACCENT, "middle")
    c.text(600, 556, "the data plane, the proxies that every request goes through", 15, ACCENT, "middle", True)
    if k >= 2:
        c.arrow([(500, 214), (500, 270), (395, 270), (395, 365)], "teal", dash=True)
        c.arrow([(700, 214), (700, 270), (805, 270), (805, 365)], "teal", dash=True)
        c.text(600, 264, "configuration", 14, TEAL, "middle")


def istiod(c, k):
    c.panel(20, 90, 1160, 540, "What istiod does")
    c.box(50, 215, 290, 130, "Kubernetes API", "Services and pods", "Istio resources, such as", "Gateway and VirtualService",
          st=pick(k == 1))
    c.box(450, 215, 290, 130, "istiod", "turns them into", "Envoy configuration", st="on")
    c.arrow([(340, 280), (450, 280)], pick(k == 1))
    for i, name in enumerate(("web", "reviews", "ingress gateway")):
        y = 135 + i * 110
        c.box(890, y, 260, 70, "istio-proxy" if i < 2 else "Envoy", name, st=pick(k == 2))
    st = pick(k == 2, other="dim" if k < 2 else "idle")
    c.arrow([(740, 250), (815, 250), (815, 170), (890, 170)], st)
    c.arrow([(740, 280), (890, 280)], st)
    c.arrow([(740, 310), (815, 310), (815, 390), (890, 390)], st)
    if k >= 3:
        c.box(50, 480, 535, 100, "signs the certificates", "for the mTLS between the proxies", mono=False,
              st=pick(k == 3), center=True)
    if k >= 4:
        c.box(615, 480, 535, 100, "answers the webhooks", "one injects the sidecar, one validates the YAML",
              mono=False, st="on", center=True)


def sidecar(c, k):
    c.panel(20, 90, 1160, 540, "Inside a pod in sidecar mode")
    pod(c, 270, 130, 880, 300, "iptables rules inside the pod send its TCP traffic to the proxy")
    c.box(40, 180, 160, 76, "curl", "a client")
    c.box(40, 290, 160, 76, "reviews", "a Service")
    c.box(350, 170, 300, 205, "istio-proxy", "Envoy", ("15006 takes the inbound", ACCENT if k == 1 else MUTED),
          ("15001 takes the outbound", TEAL if k == 2 else MUTED), st="on")
    c.box(830, 170, 270, 205, "web", "the application", "doesn't change", st=pick(k == 3))
    c.arrow([(200, 218), (350, 218)], pick(k == 1))
    c.arrow([(650, 218), (830, 218)], pick(k == 1))
    c.arrow([(830, 328), (650, 328)], pick(k == 2, "teal", "dim" if k < 2 else "idle"))
    c.arrow([(350, 328), (200, 328)], pick(k == 2, "teal", "dim" if k < 2 else "idle"))
    c.text(740, 206, "inbound", 14, ACCENT if k == 1 else MUTED, "middle")
    if k >= 2:
        c.text(740, 316, "outbound", 14, TEAL if k == 2 else MUTED, "middle")
    if k >= 3:
        c.code(270, 465, 880, ["NAME                   READY   STATUS", [("web-7d9c5b8f6-x2x4q    ", INK), ("2/2", GREEN),
                               ("     Running", INK)], ("# the application and istio-proxy", MUTED)])


def inject(c, k):
    c.panel(20, 90, 1160, 540, "Namespace shop")
    c.code(50, 130, 1100, [("$ kubectl label namespace shop istio-injection=enabled", INK if k >= 2 else FAINT),
                           ("$ kubectl rollout restart deployment -n shop", INK if k >= 3 else FAINT)])
    c.box(50, 250, 300, 130, "web", "created before the label", ("READY 1/1", RED if k < 3 else MUTED), "no sidecar",
          st=pick(k < 3, "red", "dim"))
    c.box(450, 250, 300, 130, "istiod webhook", "runs only when", "a pod is created", st=pick(k == 3, other="dim" if k < 3 else "idle"))
    c.box(850, 250, 300, 130, "web", "created by the restart" if k >= 3 else "not created yet",
          ("READY 2/2" if k >= 3 else "", GREEN), st=pick(k >= 3, "green", "dim"))
    st = pick(k == 3, other="dim" if k < 3 else "idle")
    c.arrow([(350, 315), (450, 315)], st)
    c.arrow([(750, 315), (850, 315)], st)
    if k >= 4:
        c.code(50, 440, 1100, [("# keep one workload out, a label in the pod template", MUTED),
                               'sidecar.istio.io/inject: "false"'], hl=(1,))
        c.text(600, 560, "The pod stays without a sidecar when either label turns the injection off.", 15, MUTED, "middle")


def ambient(c, k):
    c.panel(20, 90, 1160, 540, "Two nodes in ambient mode")
    pod(c, 40, 130, 400, 350, "node 1")
    pod(c, 760, 130, 400, 350, "node 2")
    c.box(70, 160, 200, 80, "web", "READY 1/1")
    c.box(930, 160, 200, 80, "reviews", "READY 1/1")
    c.box(70, 340, 340, 90, "ztunnel", "one on each node, mTLS and L4", st="on")
    c.box(790, 340, 340, 90, "ztunnel", "one on each node, mTLS and L4", st="on")
    c.arrow([(170, 240), (170, 340)], "on")
    c.arrow([(1030, 340), (1030, 240)], "on")
    if k < 2:
        c.arrow([(410, 385), (790, 385)], "on")
        c.text(600, 373, "mTLS on port 15008", 14, ACCENT, "middle")
    else:
        c.box(480, 160, 240, 110, "waypoint", "an Envoy that reads HTTP", "paths, headers, retries", st="teal")
        c.arrow([(410, 385), (560, 385), (560, 270)], "teal")
        c.arrow([(640, 270), (640, 385), (790, 385)], "teal")
        c.text(600, 440, "only for L7 rules", 14, TEAL, "middle")
    if k >= 3:
        c.code(40, 505, 1120, [("# a label is enough to join, no restart", MUTED),
                               "$ kubectl label namespace shop istio.io/dataplane-mode=ambient"], step=26, h=78)


def profiles(c, k):
    c.panel(20, 90, 640, 540, "istioctl, a profile")
    c.panel(680, 90, 500, 540, "Helm, one chart for each piece")
    for j, name in enumerate(("istiod", "ingress gateway", "egress gateway")):
        c.text(265 + j * 150, 160, name, 14, MUTED, "middle", True)
    rows = (("default", 1, 1, 0), ("demo", 1, 1, 1), ("minimal", 1, 0, 0))
    for i, (name, *cells) in enumerate(rows):
        y = 185 + i * 110
        on = k == i + 1
        c.box(40, y, 140, 84, name, st=pick(on))
        for j, yes in enumerate(cells):
            c.box(200 + j * 150, y, 130, 84, "yes" if yes else "no", mono=False, center=True,
                  st="green" if yes and k >= i + 1 else "dim", color=GREEN if yes else FAINT)
    c.text(340, 560, "Your changes go on top of the profile.", 15, MUTED, "middle")
    charts = (("base", "the CRDs"), ("istiod", "the control plane"), ("gateway", "one release for each gateway"))
    for i, (name, what) in enumerate(charts):
        c.box(720, 185 + i * 110, 420, 84, name, what, st=pick(k >= 4, "teal", "dim"))
        if i:
            c.arrow([(930, 185 + i * 110 - 26), (930, 185 + i * 110)], pick(k >= 4, "teal", "dim"))
    c.text(930, 560, "Install them in this order.", 15, MUTED, "middle")


def operator(c, k):
    c.panel(20, 90, 1160, 540, "istio.yaml")
    rows = ["apiVersion: install.istio.io/v1alpha1", "kind: IstioOperator", "spec:", "  profile: default",
            "  meshConfig:", "    accessLogFile: /dev/stdout", "  components:", "    egressGateways:",
            "      - name: istio-egressgateway", "        enabled: true", "    pilot:", "      k8s:",
            "        resources:", "          requests:", "            cpu: 100m"]
    c.code(50, 130, 540, rows, step=29, h=464, hl={1: (3,), 2: (4, 5), 3: (6, 7, 8, 9), 4: (11, 12, 13, 14)}[k])
    notes = (("profile", "the set of components you start from"), ("meshConfig", "the settings of the whole mesh"),
             ("components", "turns the gateways on and off"), ("k8s", "resources and replicas of one component,",
                                                               "here istiod, called pilot in this file"))
    for i, (name, *what) in enumerate(notes):
        c.box(640, 130 + i * 118, 510, 100, name, *what, st=pick(k == i + 1, other="idle" if k > i + 1 else "dim"))


def canary(c, k):
    c.panel(20, 90, 1160, 540, "Canary upgrade to 1.32.2")
    old_gone = k >= 4
    c.box(50, 270, 300, 110, "istiod", "the old revision", "remove it, nothing uses it" if old_gone else "running",
          st=pick(old_gone, "dim", "idle"))
    c.box(850, 270, 300, 110, "istiod-1-32-2", "the new revision", "runs next to the old one",
          st=pick(k >= 2, other="dim"))
    for i, (name, moved) in enumerate((("shop", k >= 3), ("reviews", k >= 4))):
        y = 160 + i * 230
        c.box(430, y, 340, 100, f"namespace {name}", "istio.io/rev=1-32-2" if moved else "istio-injection=enabled",
              sub_mono=True, st=pick(moved))
        mid = y + 50
        end = 300 if i == 0 else 350
        if moved:
            c.arrow([(770, mid), (810, mid), (810, end), (850, end)], "on")
        else:
            c.arrow([(430, mid), (390, mid), (390, end), (350, end)], "idle")
    c.text(600, 556, {1: "Both namespaces use the old control plane.", 2: "The second control plane has its own Deployment, "
                      "Service, and webhook.", 3: "Change the label of shop and restart its pods.",
                      4: "Do the same in the next namespace."}[k], 15, MUTED, "middle")


def tag(c, k):
    c.panel(20, 90, 1160, 540, "The tag prod")
    for i, name in enumerate(("shop", "reviews")):
        c.box(50, 170 + i * 150, 300, 100, f"namespace {name}", "istio.io/rev=prod", sub_mono=True)
        y = 220 + i * 150
        c.arrow([(350, y), (410, y), (410, 285 + i * 20), (470, 285 + i * 20)], "idle")
    c.box(470, 245, 220, 100, "prod", "a revision tag", st="on")
    c.box(850, 170, 300, 100, "1-32-2", "the revision of today", st=pick(k == 1))
    c.box(850, 320, 300, 100, "next revision", "a later upgrade", st=pick(k >= 2, other="dim"))
    if k == 1:
        c.arrow([(690, 280), (770, 280), (770, 220), (850, 220)], "on")
        c.code(50, 490, 1100, ["$ istioctl tag set prod --revision 1-32-2"])
    else:
        c.arrow([(690, 310), (770, 310), (770, 370), (850, 370)], "on")
        c.code(50, 490, 1100, ["$ istioctl tag set prod --revision <new-revision> --overwrite",
                               ("# the labels don't change, restart the pods", MUTED)])


def inplace(c, k):
    c.panel(20, 90, 1160, 540, "istioctl upgrade")
    c.box(400, 140, 400, 100, "istiod", "the old version" if k == 1 else "the new version, in the same Deployment",
          st=pick(k >= 2), center=True)
    for i, name in enumerate(("shop", "reviews", "tools")):
        x = 50 + i * 380
        sub = ("old proxy", MUTED) if k == 1 else ("old proxy, until the restart", RED) if k == 2 else ("new proxy", GREEN)
        c.box(x, 370, 340, 100, f"namespace {name}", sub, st={1: "idle", 2: "red", 3: "green"}[k], center=True)
    st = pick(k >= 2)
    c.arrow([(600, 240), (600, 370)], st)
    c.arrow([(500, 240), (500, 305), (220, 305), (220, 370)], st)
    c.arrow([(700, 240), (700, 305), (980, 305), (980, 370)], st)
    if k >= 3:
        c.code(50, 510, 1100, ["$ kubectl rollout restart deployment -n <namespace>"])


REQ = [(250, 407), (310, 407), (480, 407), (720, 407), (890, 407), (950, 407)]
INSTALL = {
    "name": "ica-revision-installation", "date": DATE,
    "kicker": "DOMAIN 1 · INSTALLATION, UPGRADE AND CONFIGURATION · 20%",
    "legend": [("active", ACCENT), ("second path", TEAL)],
    "lead": "Animated revision of the Installation, Upgrade and Configuration domain, with the mesh, a profile, or an "
            "upgrade in the middle and a box with what to remember below.",
    "steps": [
        Step("Proxies carry every request in the data plane, and the control plane only configures them.", mesh, 2,
             ("Data plane and control plane", "istiod never carries a request, it only tells the proxies what to do."),
             {1: [REQ]}),
        Step("istiod turns the resources into Envoy configuration and pushes it to every proxy.", istiod, 4,
             ("istiod has three jobs", "It configures the proxies, signs the certificates for mTLS, and answers the "
              "injection and validation webhooks."),
             {2: [[(740, 280), (890, 280)]]}),
        Step("In sidecar mode, iptables rules send the pod's TCP traffic through the istio-proxy container.", sidecar, 3,
             ("READY 2/2", "One container is the application and the other is the proxy, so the code doesn't change."),
             {1: [[(200, 218), (350, 218), (650, 218), (830, 218)]],
              2: [([(830, 328), (650, 328), (350, 328), (200, 328)], TEAL)]}),
        Step("Injection happens when a pod is created, so the label only reaches new pods.", inject, 4,
             ("Label the namespace, then restart", "The pods that already run stay at 1/1 until they are created again."),
             {3: [[(350, 315), (450, 315)], [(750, 315), (850, 315)]]}),
        Step("In ambient mode, a ztunnel on each node handles mTLS and L4, and a waypoint reads HTTP.", ambient, 3,
             ("No sidecar and no restart", "A path match, a retry, or any other HTTP rule needs a waypoint."),
             {1: [[(170, 240), (170, 340)], [(410, 385), (790, 385)], [(1030, 340), (1030, 240)]],
              2: [([(410, 385), (560, 385), (560, 270)], TEAL), ([(640, 270), (640, 385), (790, 385)], TEAL)]}),
        Step("istioctl starts from a profile, and Helm installs the same pieces as separate charts.", profiles, 4,
             ("default, demo, and minimal", "default has an ingress gateway, demo adds the egress one, and minimal has "
              "only istiod.")),
        Step("An IstioOperator file has your changes to the profile, and only istioctl reads it.", operator, 4,
             ("istioctl install -f istio.yaml", "It looks like a Kubernetes resource, but it isn't for kubectl apply.")),
        Step("In a canary upgrade, a second istiod runs next to the old one, and namespaces move one by one.", canary, 4,
             ("One namespace at a time", "Change the label and restart the pods, and change it back if something breaks.")),
        Step("A revision tag is an alias, so the next upgrade moves the tag and the labels stay the same.", tag, 2,
             ("istio.io/rev=prod", "The namespaces point to the tag, and the tag points to a revision.")),
        Step("An in-place upgrade replaces the only istiod, so every namespace changes at once.", inplace, 3,
             ("Fewer steps, more risk", "The pods keep the old proxy until you restart them, as in a canary upgrade.")),
    ],
}


# ---------------------------------------------------------------- traffic management
def path(c, k):
    c.panel(20, 90, 1160, 540, "A pod in shop calls reviews")
    pod(c, 50, 150, 450, 200, "pod curl")
    c.box(70, 205, 150, 90, "curl", "the client")
    c.box(310, 205, 160, 90, "istio-proxy", "its own proxy", st="on")
    c.box(560, 125, 240, 84, "istiod", "sends the registry", st=pick(k == 2, "teal"))
    c.arrow([(560, 170), (390, 170), (390, 205)], pick(k == 2, "teal"), dash=True)
    c.arrow([(220, 250), (310, 250)], "on")
    for i in range(3):
        c.box(890, 125 + i * 90, 260, 70, "reviews", f"pod {i + 1}", st=pick(k >= 4 and i == 1, "green"))
    if k >= 4:
        c.arrow([(470, 250), (890, 250)], "on")
    steps = (("1  catch", "the request leaves the application"), ("2  find", "the host in the registry"),
             ("3  apply", "the rules for that host"), ("4  pick", "a pod of the Service"))
    for i, (a, b) in enumerate(steps):
        c.box(50 + i * 279, 440, 263, 100, a, b, mono=False, st=pick(k == i + 1, other="idle" if k > i + 1 else "dim"))
        if i:
            c.arrow([(50 + i * 279 - 16, 490), (50 + i * 279, 490)], "idle" if k > i else "dim", head=False)


def vs(c, k):
    c.panel(20, 90, 1160, 540, "VirtualService reviews")
    c.box(50, 160, 280, 90, "request", "end-user: tester", sub_mono=True, st=pick(k == 1))
    c.box(50, 370, 280, 90, "request", "without the header", st=pick(k >= 2, "teal", "dim"))
    c.box(450, 150, 320, 120, "rule 1", ("match  end-user: tester", INK), sub_mono=True, st=pick(k == 1))
    c.box(450, 370, 320, 120, "rule 2", "no match field, it takes the rest", ("weight 90 and 10", INK if k >= 2 else FAINT),
          st=pick(k >= 3, "teal", "dim" if k < 2 else "idle"))
    c.box(890, 150, 260, 150, "subset v2", "pods with version=v2", st=pick(k in (1, 3, 4), "green"))
    c.box(890, 390, 260, 90, "subset v1", "pods with version=v1", st=pick(k >= 3, "green"))
    if k == 1:
        c.arrow([(330, 185), (450, 185)], "on")
        c.arrow([(770, 185), (890, 185)], "on")
        c.text(830, 173, "100%", 14, ACCENT, "middle", True)
    if k >= 2:
        c.arrow([(330, 415), (390, 415), (390, 235), (450, 235)], "teal")
        c.arrow([(610, 270), (610, 370)], "teal", dash=True)
        c.text(624, 326, "no match, next rule", 14, TEAL)
    if k >= 3:
        c.arrow([(770, 450), (890, 450)], "teal")
        c.arrow([(770, 400), (830, 400), (830, 260), (890, 260)], "teal")
        c.text(860, 472, "90%", 14, TEAL, "middle", True)
        c.text(822, 330, "10%", 14, TEAL, "end", True)
    if k >= 4:
        c.box(50, 530, 1100, 76, "The same rule can also", "rewrite the path, set a timeout or retries, inject a fault, "
              "and mirror the traffic", mono=False, st="on", center=True)


def dr(c, k):
    c.panel(20, 90, 1160, 540, "DestinationRule reviews")
    rows = ["host: reviews", "subsets:", "  - name: v1", "    labels:", "      version: v1", "  - name: v2", "    labels:",
            "      version: v2", "trafficPolicy:", "  ..."]
    c.code(50, 130, 400, rows, step=29, h=320, hl={1: (2, 3, 4), 2: (5, 6, 7), 3: (8, 9)}[k])
    for i, name in enumerate(("v1", "v2")):
        on = k == i + 1
        y = 130 + i * 168
        group(c, 500, y, 650, 152, f"subset {name}", ACCENT if on else LINE, ACCENT if on else MUTED)
        for j in range(3 if i == 0 else 1):
            c.box(520 + j * 208, y + 46, 194, 84, "reviews", f"version={name}", sub_mono=True, st=pick(on))
    c.text(600, 486, "for the whole Service, one port, or one subset", 14, ACCENT if k == 3 else MUTED, "middle")
    for i, (a, b) in enumerate((("load balancing", "LEAST_REQUEST by default"), ("connection limits", "the circuit breaker"),
                                ("TLS mode", "for calls to this host"))):
        c.box(50 + i * 373, 505, 354, 100, a, b, mono=False, center=True, st=pick(k == 3, other="dim"))


def gateway(c, k):
    c.panel(20, 90, 1160, 540, "A request from outside the mesh")
    c.box(50, 200, 210, 100, "client", "shop.example.com", "port 80")
    c.box(360, 200, 250, 100, "ingress gateway", "Envoy pods", "istio: ingressgateway", st="on")
    c.arrow([(260, 250), (360, 250)], "on")
    c.box(360, 420, 250, 130, "Gateway", "selector, the gateway pods", "port 80 and the host", "no routes",
          st=pick(k == 1))
    c.arrow([(485, 420), (485, 300)], pick(k == 1), dash=True)
    c.box(690, 420, 250, 130, "VirtualService", "gateways, the name", "of the Gateway", "the routes, by path",
          st=pick(k >= 2, "teal", "dim"))
    st = pick(k >= 2, "teal", "dim")
    c.box(900, 140, 250, 80, "web", "Service in shop", st=pick(k >= 2, "green", "dim"))
    c.box(900, 280, 250, 80, "reviews", "Service in reviews", st=pick(k >= 2, "green", "dim"))
    if k >= 2:
        c.arrow([(610, 250), (770, 250), (770, 180), (900, 180)], st)
        c.arrow([(770, 250), (770, 320), (900, 320)], st)
        c.arrow([(720, 420), (720, 252)], st, dash=True)
        c.text(836, 170, "/", 15, TEAL, "middle", True, mono=True)
        c.text(836, 310, "/reviews", 15, TEAL, "middle", True, mono=True)
    else:
        c.text(640, 246, "404, no route yet", 15, RED, bold=True)


def scope(c, k):
    c.panel(20, 90, 1160, 540, "The gateways field of a VirtualService")
    c.text(700, 150, "calls between pods", 15, MUTED, "middle", True)
    c.text(990, 150, "requests from outside", 15, MUTED, "middle", True)
    rows = (("no gateways field", 1, 0), ('gateways: ["public"]', 0, 1), ('gateways: ["public", "mesh"]', 1, 1))
    for i, (name, a, b) in enumerate(rows):
        y = 175 + i * 118
        shown = k >= i + 1
        c.box(50, y, 480, 96, name, st=pick(k == i + 1, other="idle" if shown else "dim"))
        for x, yes in ((570, a), (860, b)):
            c.box(x, y, 260, 96, ("the rule applies" if yes else "the rule is ignored") if shown else "", mono=False,
                  center=True, size=15, st=("green" if yes else "red") if shown else "dim", color=GREEN if yes else RED)
    if k >= 3:
        c.code(50, 545, 1100, ['hosts: ["shop.example.com", "web"]    # the public host and the internal one'], h=54)


def entry(c, k):
    c.panel(20, 90, 1160, 540, "A mesh with REGISTRY_ONLY")
    ok = k >= 3
    pod(c, 50, 140, 450, 180, "pod curl")
    c.box(70, 175, 150, 90, "curl", "the client")
    c.box(310, 175, 160, 90, "istio-proxy", "asks the registry", st="on")
    c.arrow([(220, 220), (310, 220)], "on")
    c.box(880, 175, 270, 90, "www.example.com", "outside the cluster", st=pick(ok, "green"))
    c.arrow([(470, 220), (880, 220)], "green" if ok else "red", dash=not ok)
    c.text(690, 208, "allowed" if ok else "blocked", 15, GREEN if ok else RED, "middle", True)
    names = [("web.shop", INK), ("reviews.reviews", INK)] + ([("www.example.com", GREEN)] if k >= 2 else [])
    c.box(480, 390, 290, 130, "registry", *names, sub_mono=True, st=pick(k == 2, "teal"))
    c.arrow([(540, 390), (540, 355), (390, 355), (390, 265)], pick(k == 2, "teal"), dash=True)
    c.box(50, 390, 310, 130, "ServiceEntry", "hosts: www.example.com", "ports: 80, 443", "resolution: DNS",
          sub_mono=True, st=pick(k >= 2, "teal", "dim"))
    c.arrow([(360, 455), (480, 455)], pick(k >= 2, "teal", "dim"))
    c.box(880, 390, 270, 130, "ALLOW_ANY", "the default mode, where", "an unknown host passes", "without a ServiceEntry",
          st=pick(k >= 4, other="dim"))


def workload(c, k):
    c.panel(20, 90, 1160, 540, "nginx.example.com")
    c.box(50, 180, 250, 110, "curl", "calls", "nginx.example.com", st="idle")
    c.box(400, 150, 330, 170, "ServiceEntry", ("hosts:", MUTED), ("  nginx.example.com", INK), ("workloadSelector:", MUTED),
          ("  app: nginx", ACCENT), sub_mono=True, st="on")
    c.arrow([(300, 235), (400, 235)], "on")
    c.box(870, 125, 280, 80, "pod nginx", "app: nginx", sub_mono=True, st="on")
    c.box(870, 225, 280, 80, "pod nginx", "app: nginx", sub_mono=True, st="on")
    c.arrow([(730, 235), (800, 235), (800, 165), (870, 165)], "on")
    c.arrow([(800, 235), (800, 265), (870, 265)], "on")
    vm = k >= 2
    c.box(870, 360, 280, 130, "WorkloadEntry", ("address: 192.0.2.10", INK if vm else FAINT), "labels:",
          ("  app: nginx", TEAL if vm else FAINT), sub_mono=True, st=pick(vm, "teal", "dim"))
    if vm:
        c.arrow([(565, 320), (565, 425), (870, 425)], "teal")
        c.text(715, 413, "found by the same label", 14, TEAL, "middle")
        c.box(870, 530, 280, 76, "server", "a VM at 192.0.2.10", st="teal")
        c.arrow([(1010, 490), (1010, 530)], "teal", dash=True)
    if k >= 3:
        c.box(50, 480, 460, 100, "One host, two kinds of endpoint", "requests go to the pods and to the server",
              mono=False, st="green", center=True)


def egress(c, k):
    c.panel(20, 90, 1160, 540, "www.example.com through the egress gateway")
    c.box(50, 180, 260, 110, "curl", "a pod with a sidecar", "in the namespace shop", st=pick(k == 1))
    c.box(470, 180, 260, 110, "egress gateway", "Envoy pods", "istio: egressgateway", st=pick(k <= 2))
    c.box(890, 180, 260, 110, "www.example.com", "outside the cluster", st=pick(k == 2, "teal"))
    c.arrow([(310, 235), (470, 235)], pick(k in (1, 3)))
    c.arrow([(730, 235), (890, 235)], pick(k in (2, 3), "teal", "dim" if k == 1 else "idle"))
    c.text(390, 222, "hop 1", 15, ACCENT if k in (1, 3) else MUTED, "middle", True)
    c.text(810, 222, "hop 2", 15, TEAL if k in (2, 3) else MUTED, "middle", True)
    what = (("ServiceEntry", "adds the host to the registry", "resolution: DNS"),
            ("Gateway", "opens the ports", "on the egress pods"),
            ("VirtualService", ("gateways: mesh, for hop 1", ACCENT), ("gateways: example-egress, for hop 2", TEAL)))
    for i, (name, *subs) in enumerate(what):
        if k < 3:
            subs = [s[0] if isinstance(s, tuple) else s for s in subs]
        c.box(50 + i * 373, 420, 354, 120, name, *subs, st=pick(k >= 3, other="dim"))
    c.text(600, 392, "the three resources it takes", 15, ACCENT if k >= 3 else MUTED, "middle", k >= 3)


def side(c, k):
    c.panel(20, 90, 1160, 540, "What the proxy of web knows")
    c.box(50, 270, 260, 110, "istio-proxy", "of the pod web,", "in the namespace shop", st="on")
    spaces = (("shop", 1), ("payments", 1), ("istio-system", 1), ("reviews", 0), ("tools", 0))
    for i, (name, listed) in enumerate(spaces):
        y = 122 + i * 98
        cy = y + 41
        known = k == 1 or listed
        if known:
            sub, st = "in the configuration", "on"
        elif k == 2:
            sub, st = "unknown, but still passes", "dim"
        else:
            sub, st = ("blocked", RED), "red"
        c.box(850, y, 300, 82, name, sub, st=st)
        color = "on" if known else ("dim" if k == 2 else "red")
        if cy == 325 or i == 2:
            continue
        c.arrow([(780, 325 if i < 2 else 345), (780, cy), (850, cy)], color, dash=not known)
    c.arrow([(310, 325), (780, 325)], "on", head=False)
    c.arrow([(780, 325), (780, 359), (850, 359)], "on")
    if k >= 2:
        rows = ["kind: Sidecar", "egress:", '  - hosts: ["./*", "payments/*",', '             "istio-system/*"]']
        if k >= 3:
            rows += ["outboundTrafficPolicy:", "  mode: REGISTRY_ONLY"]
        c.code(340, 385, 400, rows, h=182, hl=(4, 5) if k >= 3 else (2, 3))


def retry(c, k):
    c.panel(20, 90, 1160, 540, "timeout 3s, attempts 2, perTryTimeout 1s, retryOn 5xx")

    def x(s):
        return 230 + s * 170

    for s in range(6):
        c.arrow([(x(s), 150), (x(s), 375 if s == 4 else 470)], "dim", head=False, dash=True)
        c.text(x(s), 496, f"{s} s", 14, MUTED, "middle")
    names = ("request", "retry 1", "retry 2")
    for i, name in enumerate(names):
        if k >= i + 1:
            y = 165 + i * 74
            c.text(x(0) - 24, y + 32, name, 15, INK, "end", True)
            c.rect(x(i), y, 170, 50, "#edf3fe", ACCENT, 8, 2)
            c.text(x(i) + 85, y + 31, "no answer in 1 s", 14, ACCENT, "middle", maxw=160)
    if k >= 4:
        c.box(x(3) + 14, 387, 220, 66, "504", "the client stops waiting", st="red")
        c.text(x(0) - 24, 426, "answer", 15, INK, "end", True)
    c.text(1150, 520, "the application answers here", 14, MUTED, "end")
    c.text(600, 592, "Both fields are in the VirtualService, and the client's proxy applies them.", 15, MUTED, "middle")


def breaker(c, k):
    c.panel(20, 90, 570, 540, "connectionPool")
    c.panel(610, 90, 570, 540, "outlierDetection")
    for i, (name, what, st) in enumerate((("request 1", "uses the only connection", "green"),
                                          ("request 2", "waits for it", "on"), ("request 3", "503, nothing left", "red"))):
        shown = k >= i + 1
        y = 150 + i * 104
        c.box(40, y, 240, 80, name, what if shown else "", mono=False, st=st if shown else "dim")
        if shown and i < 2:
            c.arrow([(280, y + 40), (340, y + 40), (340, 232 + i * 20), (400, 232 + i * 20)], st, dash=i == 1)
    c.box(400, 192, 160, 100, "orders", "the Service")
    c.code(40, 490, 520, ["tcp.maxConnections: 1", "http.http1MaxPendingRequests: 1"], h=80)
    c.box(640, 232, 150, 80, "proxy", "of the client", st=pick(k >= 4))
    out = k >= 5
    for i in range(3):
        y = 150 + i * 104
        bad = i == 1 and k >= 4
        c.box(900, y, 250, 80, f"orders, pod {i + 1}", ("out for 5 minutes" if out else "3 errors in a row") if bad else "",
              mono=False, st="red" if bad else pick(k >= 4, "green"))
        if not (bad and out):
            tip = {0: [(790, 252), (845, 252), (845, 190), (900, 190)], 1: [(790, 272), (845, 272), (845, 294), (900, 294)],
                   2: [(790, 292), (825, 292), (825, 398), (900, 398)]}[i]
            c.arrow(tip, "red" if bad else pick(k >= 4))
    c.code(640, 490, 510, ["consecutive5xxErrors: 3", "baseEjectionTime: 5m"], h=80)


def testing(c, k):
    c.panel(20, 90, 1160, 262, "Fault injection")
    c.box(50, 175, 200, 100, "curl", "how does it react?", st=pick(k <= 2))
    c.box(400, 175, 300, 100, "istio-proxy", "of the client", ("delay 5s or status 500", RED) if k <= 2 else
          "delay 5s or status 500", st=pick(k <= 2))
    c.box(890, 175, 260, 100, "web", "it isn't changed")
    c.arrow([(250, 210), (400, 210)], pick(k <= 2))
    c.arrow([(400, 245), (250, 245)], pick(k == 2, "red"), dash=True)
    c.text(325, 265, "500", 14, RED if k == 2 else MUTED, "middle", True)
    c.arrow([(700, 225), (890, 225)], pick(k == 1, other="dim"))
    c.text(795, 213, "after 5 s", 14, ACCENT if k == 1 else MUTED, "middle")
    c.panel(20, 368, 1160, 262, "Mirroring")
    c.box(50, 453, 200, 100, "curl", "one request", st=pick(k >= 3, "teal", "dim"))
    c.box(400, 453, 300, 100, "istio-proxy", "of the client", st=pick(k >= 3, "teal", "dim"))
    c.box(890, 402, 260, 90, "reviews v1", "answers the user", st=pick(k >= 3, "green", "dim"))
    c.box(890, 517, 260, 90, "reviews v2", "its answer is thrown away", st=pick(k >= 4, "teal", "dim"))
    st = pick(k >= 3, "teal", "dim")
    c.arrow([(250, 503), (400, 503)], st)
    c.arrow([(700, 485), (795, 485), (795, 447), (890, 447)], st)
    if k >= 4:
        c.arrow([(700, 521), (795, 521), (795, 562), (890, 562)], "teal", dash=True)
        c.text(780, 586, "a copy", 14, TEAL, "end")


TRAFFIC = {
    "name": "ica-revision-traffic", "date": DATE,
    "kicker": "DOMAIN 2 · TRAFFIC MANAGEMENT · 35%",
    "legend": [("active", ACCENT), ("second path", TEAL), ("error", RED)],
    "lead": "Animated revision of the Traffic Management domain, with the client and its proxy on the left, the Istio "
            "resources in the middle, the Services or external hosts on the right, and a box with what to remember below.",
    "steps": [
        Step("The client's proxy catches the request, finds the host, applies the rules, and picks a pod.", path, 4,
             ("The rules run on the client's side", "A client without a sidecar skips every one of them."),
             {1: [[(220, 250), (310, 250)]], 2: [([(560, 170), (390, 170), (390, 205)], TEAL)],
              4: [[(470, 250), (890, 250)]]}),
        Step("A VirtualService reads its rules from top to bottom, and the first one that matches wins.", vs, 4,
             ("The rule with match goes first", "The one without match takes everything else, so it's always the last."),
             {1: [[(330, 185), (450, 185)], [(770, 185), (890, 185)]],
              2: [([(330, 415), (390, 415), (390, 235), (450, 235)], TEAL), ([(610, 270), (610, 370)], TEAL)],
              3: [([(770, 450), (890, 450)], TEAL)]}),
        Step("A DestinationRule groups the pods into subsets and sets how the request is delivered.", dr, 3,
             ("It runs after the route is chosen", "A route to a subset that no DestinationRule declares returns 503.")),
        Step("A Gateway opens a port for a host, and the VirtualService bound to it has the routes.", gateway, 2,
             ("There are no routes in a Gateway", "Without a VirtualService that names it, the gateway answers 404."),
             {1: [[(260, 250), (360, 250)]],
              2: [([(610, 250), (770, 250), (770, 180), (900, 180)], TEAL)]}),
        Step("Without gateways, a rule only sees calls between pods. List the Gateway and mesh to cover both.", scope, 3,
             ("mesh is a reserved name", "It stands for the sidecars, so the calls between pods.")),
        Step("With REGISTRY_ONLY, a host outside the registry is blocked until a ServiceEntry adds it.", entry, 4,
             ("resolution says where the IP comes from", "DNS looks it up, and STATIC uses the addresses you write."),
             {2: [([(360, 455), (480, 455)], TEAL), ([(540, 390), (540, 355), (390, 355), (390, 265)], TEAL)],
              3: [([(470, 220), (880, 220)], GREEN)]}),
        Step("A WorkloadEntry gives a server outside Kubernetes an address and labels, like a pod.", workload, 3,
             ("workloadSelector finds both", "The pods, the WorkloadEntry, and the ServiceEntry are in the same "
              "namespace."),
             {2: [([(565, 320), (565, 425), (870, 425)], TEAL)]}),
        Step("Traffic to an egress gateway makes two hops, and the VirtualService has one rule for each.", egress, 3,
             ("The exit point of the mesh", "Outbound traffic goes through one place, where it can be logged and "
              "controlled."),
             {1: [[(310, 235), (470, 235)]], 2: [([(730, 235), (890, 235)], TEAL)]}),
        Step("A Sidecar limits the hosts a proxy knows, and REGISTRY_ONLY blocks the ones left out.", side, 3,
             ("It doesn't inject anything", "By default every proxy knows the whole mesh, so a Sidecar also saves memory.")),
        Step("A timeout stops waiting after a limit, and retries repeat the failed request.", retry, 4,
             ("attempts 2 means up to 3 requests", "The timeout counts the retries too. By default there is no timeout.")),
        Step("connectionPool refuses the extra requests with 503, and outlierDetection ejects a failing pod.", breaker, 5,
             ("The circuit breaker is in the DestinationRule", "Failover to another zone or region needs "
              "outlierDetection too.")),
        Step("Fault injection tests the client, and mirroring tests a new version with real traffic.", testing, 4,
             ("Two fields of the VirtualService", "fault breaks the answer without breaking the service, and mirror "
              "sends a copy."),
             {1: [[(250, 210), (400, 210)], [(700, 225), (890, 225)]], 2: [([(400, 245), (250, 245)], RED)],
              3: [([(250, 503), (400, 503)], TEAL), ([(700, 485), (795, 485), (795, 447), (890, 447)], TEAL)],
              4: [([(700, 521), (795, 521), (795, 562), (890, 562)], TEAL)]}),
    ],
}


# ---------------------------------------------------------------- securing workloads
def who(c, k):
    c.panel(20, 90, 1160, 540, "A call from tools to shop")
    c.box(50, 175, 230, 100, "curl", "the caller,", "in the namespace tools")
    pod(c, 420, 130, 730, 200, "pod web")
    c.box(450, 175, 280, 100, "istio-proxy", "checks every request", "before the application", st="on")
    c.box(890, 175, 230, 100, "web", "the application", st=pick(k >= 4, "green"))
    c.arrow([(280, 225), (450, 225)], "on")
    c.arrow([(730, 225), (890, 225)], "green" if k >= 4 else "dim")
    what = (("PeerAuthentication", "Which service is calling?", "the certificate"),
            ("RequestAuthentication", "Which user is it?", "the token, a JWT"),
            ("AuthorizationPolicy", "Can this caller do it?", "allows or denies"))
    for i, (name, ask, how) in enumerate(what):
        c.box(50 + i * 373, 420, 354, 120, name, (ask, ACCENT if k == i + 1 else INK) if k > i else ask, how,
              st=pick(k == i + 1, other="idle" if k > i + 1 else "dim"))
        if i:
            c.arrow([(50 + i * 373 - 19, 480), (50 + i * 373, 480)], "idle" if k > i else "dim", head=False)


def identity(c, k):
    c.panel(20, 90, 1160, 540, "The identity of a workload")
    c.box(50, 150, 280, 110, "istiod", "signs the certificate", st=pick(k == 1, "teal"))
    c.box(450, 150, 300, 110, "pod curl", "namespace tools, ServiceAccount curl", "192.0.2.7",
          st=pick(k <= 2, other="dim"), sub_size=13)
    c.arrow([(330, 205), (450, 205)], pick(k == 1, "teal", "dim" if k == 3 else "idle"))
    c.box(870, 150, 280, 110, "pod curl", "after a restart", "192.0.2.23", st=pick(k == 3, "green", "dim"))
    c.arrow([(750, 205), (870, 205)], pick(k == 3, "green", "dim"), dash=True)
    c.rect(50, 320, 1100, 80, "#f3f4f6", LINE, 8)
    parts = [("spiffe://", MUTED), ("cluster.local", TEAL if k == 2 else INK), ("/ns/", MUTED),
             ("tools", GREEN if k == 2 else INK), ("/sa/", MUTED), ("curl", ACCENT if k == 2 else INK)]
    c.text(600, 370, parts, 24, anchor="middle", mono=True, bold=True)
    for i, (name, value, st) in enumerate((("trust domain", "cluster.local", "teal"), ("namespace", "tools", "green"),
                                           ("ServiceAccount", "curl", "on"))):
        c.box(50 + i * 373, 450, 354, 90, name, value, mono=False, sub_mono=True, center=True,
              st=st if k == 2 else ("dim" if k < 2 else "idle"))
    if k >= 3:
        c.text(600, 590, "another IP, the same identity", 15, GREEN, "middle", True)


def mtls(c, k):
    c.panel(20, 90, 1160, 540, "Two pods with a proxy")
    pod(c, 50, 150, 420, 200, "pod curl")
    pod(c, 730, 150, 420, 200, "pod web")
    c.box(70, 195, 130, 90, "curl", "plain HTTP", sub_size=13)
    c.box(280, 195, 170, 90, "istio-proxy", "tools/curl", st="on")
    c.box(750, 195, 170, 90, "istio-proxy", "shop/web", st="on")
    c.box(1000, 195, 130, 90, "web", "plain HTTP", sub_size=13)
    c.arrow([(200, 240), (280, 240)], pick(k >= 3))
    c.arrow([(920, 240), (1000, 240)], pick(k >= 3))
    if k == 1:
        c.arrow([(750, 240), (450, 240)], "teal", dash=True)
        c.text(600, 228, "certificate of web", 14, TEAL, "middle")
    if k == 2:
        c.arrow([(450, 240), (750, 240)], "teal", dash=True)
        c.text(600, 228, "certificate of curl", 14, TEAL, "middle")
    if k >= 3:
        c.arrow([(450, 240), (750, 240)], "on")
        c.text(600, 228, "encrypted request", 14, ACCENT, "middle", True)
    what = (("1  the client checks", "Is this really shop/web?"), ("2  the server checks", "Is this really tools/curl?"),
            ("3  encrypted", "The request goes through"))
    for i, (a, b) in enumerate(what):
        c.box(50 + i * 373, 430, 354, 100, a, b, mono=False, center=True,
              st=pick(k == i + 1, "on" if i == 2 else "teal", "idle" if k > i + 1 else "dim"))


def modes(c, k):
    c.panel(20, 90, 1160, 540, "The mode of a PeerAuthentication")
    c.text(700, 150, "mTLS", 15, MUTED, "middle", True)
    c.text(990, 150, "plain text", 15, MUTED, "middle", True)
    rows = (("PERMISSIVE", "the default, good for a migration", 1, 1), ("STRICT", "a client without a sidecar can't get in", 1, 0),
            ("DISABLE", "no mTLS on this workload", 0, 1))
    for i, (name, what, a, b) in enumerate(rows):
        y = 175 + i * 118
        shown = k >= i + 1
        c.box(50, y, 480, 96, name, what, st=pick(k == i + 1, other="idle" if shown else "dim"))
        for x, yes in ((570, a), (860, b)):
            c.box(x, y, 260, 96, ("accepted" if yes else "refused") if shown else "", mono=False, center=True, size=15,
                  st=("green" if yes else "red") if shown else "dim", color=GREEN if yes else RED)
    if k >= 3:
        c.text(600, 570, "A client with a sidecar sends mTLS or plain text by itself, as the server asks.", 15, MUTED,
               "middle")


def policy_scope(c, k):
    c.panel(20, 90, 1160, 540, "Three PeerAuthentication policies")
    group(c, 50, 130, 640, 470, "mesh, the policy in istio-system", ACCENT if k == 1 else LINE,
          ACCENT if k == 1 else MUTED)
    c.box(75, 175, 590, 84, "curl", "in the namespace tools", *([("STRICT", ACCENT)] if k >= 1 else []), st=pick(k == 1))
    on = k == 2
    group(c, 75, 285, 590, 290, "namespace shop, the policy in shop", TEAL if on else LINE, TEAL if on else MUTED)
    c.box(100, 330, 540, 84, "orders", *([("PERMISSIVE", TEAL)] if k >= 2 else [("STRICT", ACCENT)]),
          st=pick(on, "teal"))
    c.box(100, 450, 540, 100, "web", "app: web", *([("STRICT", GREEN)] if k >= 3 else [("PERMISSIVE", TEAL)] if k == 2
          else [("STRICT", ACCENT)]), st=pick(k >= 3, "green"))
    rows = (("mesh", "namespace: istio-system", "mode: STRICT", "on"), ("namespace", "namespace: shop", "mode: PERMISSIVE", "teal"),
            ("workload", "namespace: shop, selector app: web", "mode: STRICT", "green"))
    for i, (name, where, mode, st) in enumerate(rows):
        c.box(740, 145 + i * 150, 410, 120, name, where, mode, mono=False, sub_mono=True,
              st=pick(k == i + 1, st, "idle" if k > i + 1 else "dim"))


def jwt(c, k):
    c.panel(20, 90, 1160, 540, "Three requests to web")
    rows = (("valid token", "Authorization: Bearer <token>"), ("bad token", "Authorization: Bearer bad"),
            ("no token", "no Authorization header"))
    c.box(400, 160, 250, 390, "RequestAuthentication", "checks the token", "if there is one", st=pick(k <= 3), sub_size=14)
    for i, (name, head) in enumerate(rows):
        y = 160 + i * 140
        cy = y + 55
        shown = k >= i + 1
        c.box(50, y, 280, 110, name, head, mono=False, sub_size=13,
              st=pick(k == i + 1 or (k == 4 and i == 2), other="idle" if shown else "dim"))
        if shown:
            c.arrow([(330, cy), (400, cy)], "red" if i == 1 else "green")
        if i == 1:
            c.box(710, y, 250, 110, "401" if shown else "", *(["it stops here"] if shown else []),
                  st="red" if shown else "dim", color=RED)
            if shown:
                c.arrow([(650, cy), (710, cy)], "red")
            continue
        c.box(710, y, 250, 110, "AuthorizationPolicy", "DENY without a valid token", st=pick(k >= 4, "teal", "dim"))
        blocked = i == 2 and k >= 4
        st = "red" if blocked else "green"
        c.box(1020, y, 130, 110, ("403" if blocked else "200") if shown else "", st=st if shown else "dim", center=True,
              color=RED if blocked else GREEN)
        if shown:
            c.arrow([(650, cy), (710, cy)], "green")
            c.arrow([(960, cy), (1020, cy)], st)


def rule(c, k):
    c.panel(20, 90, 1160, 540, "One rule of an AuthorizationPolicy")
    rows = ["action: ALLOW", "rules:", "  - from:", "      - source:", "          principals:",
            '            - "cluster.local/ns/tools/sa/curl"', "    to:", "      - operation:", '          methods: ["GET"]',
            '          paths: ["/get"]', "    when:", "      - key: request.auth.claims[groups]",
            '        values: ["admin"]']
    c.code(50, 130, 520, rows, step=34, h=470, hl={1: (2, 3, 4, 5), 2: (6, 7, 8, 9), 3: (10, 11, 12)}[k])
    what = (("from", "who calls, a ServiceAccount or a namespace", "there is no field for the pod's label"),
            ("to", "what it asks for", "the method, the path, or the port"),
            ("when", "extra conditions", "such as a claim of the JWT"))
    for i, (name, a, b) in enumerate(what):
        c.box(620, 140 + i * 156, 530, 126, name, a, b, st=pick(k == i + 1, other="idle" if k > i + 1 else "dim"))


def order(c, k):
    c.panel(20, 90, 1160, 540, "What happens to each request")
    c.box(50, 200, 160, 110, "request", mono=False, center=True)
    names = (("CUSTOM", "an external service", "decides"), ("DENY", "a match", "is rejected"),
             ("ALLOW", "one of them", "has to match"))
    labels = ("refused", "a match", "no match")
    for i, (name, a, b) in enumerate(names):
        x = 280 + i * 235
        shown = k >= i + 1
        c.box(x, 200, 170, 110, name, a, b, st=pick(k == i + 1, other="idle" if shown else "dim"))
        c.arrow([(x - (70 if i == 0 else 65), 255), (x, 255)], pick(k == i + 1, other="idle" if shown else "dim"))
        if shown:
            c.box(x, 420, 170, 80, "403", st="red", color=RED, center=True)
            c.arrow([(x + 85, 310), (x + 85, 420)], "red", dash=True)
            c.text(x + 97, 370, labels[i], 14, RED)
    done = k >= 4
    c.box(985, 200, 165, 110, "web", ("200", GREEN) if done else "", st=pick(done, "green", "dim"), center=True)
    c.arrow([(920, 255), (985, 255)], pick(done, "green", "dim"))
    c.text(600, 570, "With no policy of a kind, the request goes to the next one.", 15, MUTED, "middle")


def deny(c, k):
    c.panel(20, 90, 1160, 540, "tools/curl calls web in the namespace shop")
    c.text(720, 150, "/get", 16, INK, "middle", True, mono=True)
    c.text(1005, 150, "/ip", 16, INK, "middle", True, mono=True)
    rows = (("deny-all", ("spec: {}", "ALLOW, with no rules"), 0, 0),
            ("deny-all and allow-get", ('paths: ["/get", "/headers"]', "ALLOW, from tools/curl"), 1, 0),
            ("DENY for everything and allow-get", ("action: DENY, rules: [{}]", "it runs before any ALLOW"), 0, 0))
    for i, (name, subs, a, b) in enumerate(rows):
        y = 175 + i * 140
        shown = k >= i + 1
        c.box(50, y, 500, 116, name, (subs[0], INK) if shown else subs[0], subs[1], mono=False, sub_mono=False,
              st=pick(k == i + 1, other="idle" if shown else "dim"))
        for x, yes in ((590, a), (875, b)):
            c.box(x, y, 260, 116, ("200" if yes else "403") if shown else "", center=True,
                  st=("green" if yes else "red") if shown else "dim", color=GREEN if yes else RED)


def edge(c, k):
    c.panel(20, 90, 1160, 540, "shop.example.com on port 443")
    rows = (("SIMPLE", "regular HTTPS", "decrypts, reads the path"),
            ("MUTUAL", "also asks for the client's certificate", "decrypts, reads the path"),
            ("PASSTHROUGH", "the application has the certificate", "doesn't decrypt"))
    for i, (name, what, does) in enumerate(rows):
        y = 125 + i * 118
        shown = k >= i + 1
        st = pick(k == i + 1, other="idle" if shown else "dim")
        c.box(50, y, 350, 96, name, what, st=st)
        c.box(560, y, 240, 96, "gateway", does, st=st)
        c.box(960, y, 190, 96, "web", st="idle" if shown else "dim")
        c.arrow([(400, y + 48), (560, y + 48)], st)
        c.arrow([(800, y + 48), (960, y + 48)], ("teal" if i == 2 else "green") if k == i + 1 else st)
        if shown:
            c.text(480, y + 36, "HTTPS", 14, ACCENT if k == i + 1 else MUTED, "middle", True)
            if i == 2:
                c.text(880, y + 36, "still HTTPS", 14, TEAL, "middle", True)
    c.box(50, 500, 1100, 100, "Secret shop-cert", "credentialName: shop-cert, for SIMPLE and MUTUAL",
          "in istio-system, the namespace of the gateway pods", st=pick(k <= 2, "teal"), center=True)


SECURITY = {
    "name": "ica-revision-security", "date": DATE,
    "kicker": "DOMAIN 3 · SECURING WORKLOADS · 25%",
    "legend": [("active", ACCENT), ("allowed", GREEN), ("refused", RED)],
    "lead": "Animated revision of the Securing Workloads domain, with the caller on the left, the proxy that checks the "
            "request in the middle, the result on the right, and a box with what to remember below.",
    "steps": [
        Step("The server's proxy checks who is calling, and AuthorizationPolicy decides if it can.", who, 4,
             ("The opposite side of the routing rules", "The client's proxy routes the request, and the server's proxy "
              "checks it."),
             {1: [[(280, 225), (450, 225)]], 4: [([(730, 225), (890, 225)], GREEN)]}),
        Step("istiod signs a certificate for each workload, and the identity in it is the ServiceAccount.", identity, 3,
             ("The identity survives a restart", "A policy can name it, which wouldn't work with an IP."),
             {1: [([(330, 205), (450, 205)], TEAL)]}),
        Step("With mutual TLS, each side checks the other's certificate, and the traffic is encrypted.", mtls, 3,
             ("It's already on", "Two pods with a proxy use mTLS without any resource."),
             {1: [([(750, 240), (450, 240)], TEAL)], 2: [([(450, 240), (750, 240)], TEAL)],
              3: [[(200, 240), (280, 240)], [(450, 240), (750, 240)], [(920, 240), (1000, 240)]]}),
        Step("PERMISSIVE accepts mTLS and plain text, STRICT only mTLS, and DISABLE only plain text.", modes, 3,
             ("These modes cover the TLS between proxies", "An application that serves its own HTTPS keeps doing it in "
              "any of them.")),
        Step("The namespace of the policy sets its scope, and the most specific policy wins.", policy_scope, 3,
             ("Workload, then namespace, then mesh", "A policy in istio-system without a selector covers the whole mesh.")),
        Step("RequestAuthentication rejects a bad token, but a request without a token still passes.", jwt, 4,
             ("401 for a bad token, 403 for a missing one", "It takes an AuthorizationPolicy to require the token."),
             {1: [([(330, 215), (400, 215)], GREEN), ([(960, 215), (1020, 215)], GREEN)],
              2: [([(330, 355), (400, 355)], RED), ([(650, 355), (710, 355)], RED)],
              3: [([(330, 495), (400, 495)], GREEN), ([(960, 495), (1020, 495)], GREEN)],
              4: [([(650, 495), (710, 495)], GREEN), ([(960, 495), (1020, 495)], RED)]}),
        Step("In an AuthorizationPolicy, from is the caller, to is the operation, and when adds conditions.", rule, 3,
             ("The caller comes from the mTLS certificate", "A client without a sidecar never matches a ServiceAccount or "
              "a namespace.")),
        Step("The policies run in a fixed order, CUSTOM, then DENY, then ALLOW.", order, 4,
             ("Without policies, everything passes", "Once an ALLOW policy selects the workload, a request that matches "
              "none gets 403.")),
        Step("An ALLOW policy without rules denies everything, and other ALLOW policies open some paths.", deny, 3,
             ("Deny all with spec: {}", "A DENY policy for everything wins over every ALLOW, so nothing can open it "
              "later.")),
        Step("At the edge, SIMPLE and MUTUAL decrypt at the gateway, and PASSTHROUGH doesn't.", edge, 3,
             ("credentialName is the name of a Secret", "With SIMPLE and MUTUAL, the VirtualService stays the same as for "
              "HTTP.")),
    ],
}


# ---------------------------------------------------------------- troubleshooting
def kube(c, k):
    c.panel(20, 90, 1160, 540, "Before any Istio rule")
    bad = {1: ("pod", ), 2: ("selector",), 3: ("target",)}.get(k, ())
    c.box(50, 180, 200, 130, "request", "to web, port 8000", mono=False)
    c.box(400, 180, 310, 130, "Service web", ("selector  " + ("app: wbe" if k == 2 else "app: web"), RED if k == 2 else INK),
          ("targetPort  " + ("80" if k == 3 else "8080"), RED if k == 3 else INK), sub_mono=True,
          st="red" if k in (2, 3) else pick(k >= 4, "green"))
    c.box(870, 180, 280, 130, "pod web", ("label  app: web", INK), ("containerPort  8080", INK),
          ("CrashLoopBackOff" if k == 1 else "Running", RED if k == 1 else GREEN), sub_mono=True,
          st="red" if k == 1 else pick(k >= 4, "green"))
    c.arrow([(250, 245), (400, 245)], pick(k >= 4, "green"))
    c.arrow([(710, 245), (870, 245)], "green" if k >= 4 else "red", dash=k < 4)
    what = (("1  the pod runs", "k get pod -n shop"), ("2  the selector matches", "k get endpointslice -n shop"),
            ("3  the targetPort is right", "k get svc web -n shop -o yaml"))
    for i, (a, b) in enumerate(what):
        c.box(50 + i * 373, 430, 354, 100, a, b, mono=False, sub_mono=True,
              st=pick(k == i + 1, "red", "green" if k > i + 1 else "dim"))


def places(c, k):
    c.panel(20, 90, 1160, 540, "The way of a resource")
    what = (("Kubernetes API", "what you configured", "istioctl analyze", "names a Gateway, a host,", "or a subset that doesn't exist"),
            ("istiod", "what it delivers", "istioctl proxy-status", "shows if each proxy", "received the configuration"),
            ("istio-proxy", "what one proxy has", "istioctl proxy-config", "prints the listeners, routes,", "clusters, and endpoints"))
    for i, (name, sub, cmd, a, b) in enumerate(what):
        x = 50 + i * 400
        shown = k >= i + 1
        st = pick(k == i + 1, other="idle" if shown else "dim")
        c.box(x, 150, 300, 110, name, sub, st=st)
        if i:
            c.arrow([(x - 100, 205), (x, 205)], st)
        c.box(x, 330, 300, 130, cmd, a, b, st=pick(k == i + 1, "teal", "idle" if shown else "dim"), size=15.5)
        c.arrow([(x + 150, 330), (x + 150, 260)], pick(k == i + 1, "teal", "idle" if shown else "dim"), dash=True)
    out = {1: ['Error [IST0101] (VirtualService shop/shop) Referenced gateway not found: "shop/publik"'],
           2: ["SYNCED, the proxy has the last configuration        STALE, istiod sent it and got no answer"],
           3: ["istioctl proxy-config route deploy/istio-ingressgateway -n istio-system"]}[k]
    c.code(50, 520, 1100, out, h=54)


def parts(c, k):
    c.panel(20, 90, 1160, 540, "Inside the ingress gateway")
    top = (("listener", "receives it on a port", "0.0.0.0:80"), ("route", "chooses the destination", "shop.example.com /"),
           ("cluster", "a Service port and subset", "web.shop, 8000, v1"), ("endpoint", "the IP of a pod", "192.0.2.7:8080"))
    low = (("Gateway", "becomes listeners"), ("VirtualService", "becomes routes"), ("DestinationRule", "changes clusters"),
           ("Service and pods", "become endpoints"))
    for i, ((name, sub, value), (kind, does)) in enumerate(zip(top, low)):
        x = 50 + i * 286
        shown = k >= i + 1
        st = pick(k == i + 1, other="idle" if shown else "dim")
        c.box(x, 160, 242, 130, name, sub, (value, ACCENT if k == i + 1 else INK) if shown else value, st=st)
        if i:
            c.arrow([(x - 44, 225), (x, 225)], st)
        low_st = pick(k == i + 1, "teal", "idle" if shown else "dim")
        c.box(x, 420, 242, 100, kind, does, st=low_st, size=15.5)
        c.arrow([(x + 121, 420), (x + 121, 290)], low_st, dash=True)


def log(c, k):
    c.panel(20, 90, 1160, 540, "The access log of the proxy")
    c.code(50, 130, 1100, [[("\"GET / HTTP/1.1\" ", MUTED), ("404", RED), (" NR", ACCENT), (" route_not_found", TEAL),
                            (" - \"-\" 0 0 0 - ...", MUTED)]], size=18, h=58)
    for i, (name, what, st) in enumerate((("status code", "404", "red"), ("response flag", "NR", "on"),
                                          ("detail", "route_not_found", "teal"))):
        c.box(50 + i * 373, 215, 354, 84, name, what, mono=False, sub_mono=True, center=True, st=pick(k == 1, st))
    rows = (("404 NR route_not_found", "No route matched the host or the path"),
            ("503 UH no_healthy_upstream", "The cluster has no healthy pod"),
            ("500 - via_upstream", "The application answered, not Envoy"))
    for i, (code, what) in enumerate(rows):
        y = 335 + i * 92
        shown = k >= i + 2
        last = i == 2
        st = pick(k == i + 2, "teal" if last else "red", "idle" if shown else "dim")
        c.box(50, y, 480, 74, code, st=st)
        c.box(610, y, 540, 74, what if shown else "", mono=False, size=15, st=st)
        c.arrow([(530, y + 37), (610, y + 37)], st)


def protocol(c, k):
    c.panel(20, 90, 1160, 540, "The port of the Service")
    for x, s in ((230, "ports"), (640, "Istio reads it as"), (990, "an HTTP rule")):
        c.text(x, 145, s, 15, MUTED, "middle", True)
    rows = (("name: http-web", "HTTP", "applies", "green"), ("appProtocol: http", "HTTP", "applies", "green"),
            ("name: tcp-web", "TCP", "is skipped", "red"), ("name: web", "it tries to detect it", "depends on the result", "idle"))
    for i, (port, proto, result, st) in enumerate(rows):
        y = 165 + i * 112
        shown = k >= i + 1
        here = pick(k == i + 1, other="idle" if shown else "dim")
        c.box(50, y, 360, 90, port, st=here)
        c.box(500, y, 280, 90, proto if shown else "", mono=False, center=True, st=here)
        c.box(870, y, 280, 90, result if shown else "", mono=False, center=True, st=st if shown else "dim",
              color={"green": GREEN, "red": RED}.get(st))
        c.arrow([(410, y + 45), (500, y + 45)], here)
        c.arrow([(780, y + 45), (870, y + 45)], here)


def down(c, k):
    c.panel(20, 90, 1160, 540, "istiod is down")
    c.box(480, 130, 240, 100, "istiod", ("not running", RED), st="red")
    c.box(50, 130, 270, 100, "a new route", "kubectl apply", mono=False, st=pick(k == 2, other="idle" if k > 2 else "dim"))
    c.arrow([(320, 180), (480, 180)], pick(k == 2, "red", "dim" if k < 2 else "idle"), dash=True)
    c.box(880, 130, 270, 100, "a new pod", "in a namespace with injection", mono=False, st=pick(k == 3, other="dim"))
    c.arrow([(880, 180), (720, 180)], pick(k == 3, "red", "dim"), dash=True)
    if k >= 2:
        c.text(185, 262, "it never reaches the proxies", 14, RED, "middle", True)
    if k >= 3:
        c.text(1015, 262, "it isn't created, no webhook", 14, RED, "middle", True)
    pod(c, 50, 370, 470, 190, "pod web")
    pod(c, 680, 370, 470, 190, "pod reviews")
    st = pick(k == 1, "green")
    c.box(70, 410, 160, 90, "web", "application")
    c.box(320, 410, 180, 90, "istio-proxy", "last configuration", st="green")
    c.box(700, 410, 180, 90, "istio-proxy", "last configuration", st="green")
    c.box(970, 410, 160, 90, "reviews", "application")
    c.arrow([(230, 455), (320, 455)], "green")
    c.arrow([(500, 455), (700, 455)], "green")
    c.arrow([(880, 455), (970, 455)], "green")
    c.text(600, 443, "still works", 14, GREEN, "middle", True)


TROUBLE = {
    "name": "ica-revision-troubleshooting", "date": DATE,
    "kicker": "DOMAIN 4 · TROUBLESHOOTING · 20%",
    "legend": [("active", ACCENT), ("works", GREEN), ("broken", RED)],
    "lead": "Animated revision of the Troubleshooting domain, with the way of a request or a resource from left to right, "
            "the command or the resource for each part under it, and a box with what to remember below.",
    "steps": [
        Step("Rule out plain Kubernetes first, with the pod, the selector, and the targetPort.", kube, 4,
             ("Istio can't fix these", "They break the request whatever the Istio rules say."),
             {4: [([(250, 245), (400, 245)], GREEN), ([(710, 245), (870, 245)], GREEN)]}),
        Step("A resource goes through three places, and each one has its own command.", places, 3,
             ("Start with istioctl analyze", "It's the first command in every question, because it names what's broken.")),
        Step("Inside the proxy, a request goes through a listener, a route, a cluster, and an endpoint.", parts, 4,
             ("The broken part says which resource to open", "Print them in this order and stop at the first one that's "
              "wrong."),
             {2: [[(292, 225), (336, 225)]], 3: [[(578, 225), (622, 225)]], 4: [[(864, 225), (908, 225)]]}),
        Step("The access log has the status code, a response flag, and a detail for each request.", log, 4,
             ("via_upstream means that the application answered", "The log is on in the demo profile. In default, "
              "meshConfig.accessLogFile turns it on.")),
        Step("Istio takes the protocol of a port from its name or from appProtocol.", protocol, 4,
             ("A port treated as TCP skips every HTTP rule", "The VirtualService is there and does nothing.")),
        Step("When istiod is down, the current routes still work, but changes and new pods don't.", down, 3,
             ("The proxies keep the last configuration", "The webhook that would inject the sidecar doesn't answer, so the "
              "new pod isn't created."),
             {1: [([(230, 455), (320, 455)], GREEN), ([(500, 455), (700, 455)], GREEN), ([(880, 455), (970, 455)], GREEN)]}),
    ],
}


ANIMS = [INSTALL, TRAFFIC, SECURITY, TROUBLE]
