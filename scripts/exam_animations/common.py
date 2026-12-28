from lib import ACCENT, AMBER, FAINT, GREEN, INK, MUTED, RED, TEAL, WHITE, LINE, BORDER, Step  # noqa: F401


def pick(cond, st="on", other="idle"):
    return st if cond else other


def pod(c, x, y, w, h, label, stroke=LINE):
    """Outline of a pod or a node. Arrows may cross its border, so it isn't registered as a box."""
    c.rect(x, y, w, h, WHITE, stroke, 14, 1.5)
    c.text(x + 16, y + h - 14, label, 13, MUTED, bold=True)


def group(c, x, y, w, h, label, stroke=LINE, color=MUTED, fill=WHITE):
    c.rect(x, y, w, h, fill, stroke, 14, 1.5)
    c.text(x + 16, y + 25, label, 14, color, bold=True, maxw=w - 24)


def at(k, i, st="on", before="dim", after="idle"):
    """State of an element that is active in stage ``i``."""
    return st if k == i else after if k > i else before


def yaml(c, k, title, rows, hls, notes, w=560, step=29, st="on", size=14.5):
    """A file on the left, and one note per stage on the right. ``hls`` has the highlighted rows of each stage."""
    c.panel(20, 90, 1160, 540, title)
    h = min(464, 26 + step * len(rows))
    top = 130 + (464 - h) / 2
    c.code(50, top, w, rows, step=step, h=h, hl=hls[k - 1] if k <= len(hls) else (), size=size)
    n = len(notes)
    bh = min(120, (464 - 18 * (n - 1)) / n)
    y0 = 130 + (464 - n * bh - 18 * (n - 1)) / 2
    for i, (name, *what) in enumerate(notes):
        c.box(50 + w + 40, y0 + i * (bh + 18), 1100 - w - 40, bh, name, *what, st=at(k, i + 1, st))


def table(c, k, title, heads, rows, ws, y0=165, h=90, gap=18, x0=50, mono=(0,), arrows=False, x_gap=20):
    """Rows appear one per stage. A cell is a string or (string, state), or (string, sub, state)."""
    c.panel(20, 90, 1160, 540, title)
    xs = [x0]
    for w in ws:
        xs.append(xs[-1] + w + x_gap)
    for x, w, s in zip(xs, ws, heads):
        c.text(x + w / 2, y0 - 16, s, 15, MUTED, "middle", True)
    for i, row in enumerate(rows):
        y = y0 + i * (h + gap)
        shown = k >= i + 1
        for j, cell in enumerate(row):
            cell = (cell,) if isinstance(cell, str) else cell
            s, *sub, st = cell if len(cell) > 1 else (cell[0], None)
            state = "dim" if not shown else st or at(k, i + 1)
            hide = j and not shown
            c.box(xs[j], y, ws[j], h, "" if hide else s, *([] if hide else sub), st=state, mono=j in mono,
                  center=j > 0, size=16 if j in mono else 15.5,
                  color={"green": GREEN, "red": RED}.get(st) if shown else None)
            if arrows and j:
                c.arrow([(xs[j] - x_gap, y + h / 2), (xs[j], y + h / 2)], at(k, i + 1))


def chain(c, k, y, items, h=110, gap=60, x0=50, x1=1150, first=1, st="on", mono=True, **kw):
    """Boxes from left to right, one per stage. Returns the points of each arrow."""
    n = len(items)
    w = (x1 - x0 - gap * (n - 1)) / n
    out = []
    for i, (name, *subs) in enumerate(items):
        x = x0 + i * (w + gap)
        s = at(k, first + i, st)
        if s == "dim":
            subs = [t[0] if isinstance(t, tuple) else t for t in subs]
        c.box(x, y, w, h, name, *subs, st=s, mono=mono, **kw)
        if i:
            pts = [(x - gap, y + h / 2), (x, y + h / 2)]
            c.arrow(pts, s)
            out.append(pts)
    return out


def note(c, y, s, color=MUTED, bold=False):
    c.text(600, y, s, 15, color, "middle", bold)
