"""Small box-and-arrow engine for the "Draw It For Me" animations of the exam revision posts.

``build`` writes one WebP per step and a ``steps.json`` to ``_static/<year>/<date>/<name>/``, the folder that the
``animation`` directive (scripts/animation/) plays. It needs ``rsvg-convert`` and ``img2webp`` (Homebrew: librsvg and
webp), Pillow, and the macOS fonts below.

Every frame is checked for text overflowing its box, overlapping texts, and arrows crossing boxes or labels.
"""
import hashlib
import json
import re
import shutil
import subprocess
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
from html import escape
from pathlib import Path

from PIL import ImageFont

REPO = Path(__file__).resolve().parents[2]
WORK = REPO / "_build/exam_animations"  # frames and contact sheets, not in git
FRAMES = WORK / "frames"

W, H = 1200, 780
SANS = "Helvetica Neue, Helvetica, Arial, sans-serif"
MONO = "Menlo, monospace"
INK, MUTED, FAINT, CARD, BORDER, LINE, WHITE = "#111827", "#6b7280", "#9ca3af", "#f9fafb", "#e5e7eb", "#a8a8a8", "#ffffff"
ACCENT, TEAL, AMBER, RED, GREEN = "#2f5bb7", "#0f766e", "#b45309", "#dc2626", "#15803d"
STATES = {  # fill, stroke, stroke width
    "idle": (WHITE, LINE, 1.5),
    "on": ("#edf3fe", ACCENT, 2.4),
    "teal": ("#f0fdfa", TEAL, 2.4),
    "red": ("#fef2f2", RED, 2.4),
    "green": ("#f0fdf4", GREEN, 2.4),
    "dim": (WHITE, BORDER, 1.5),
}


@lru_cache(maxsize=None)
def font(mono, bold, size):
    path = "/System/Library/Fonts/Menlo.ttc" if mono else "/System/Library/Fonts/HelveticaNeue.ttc"
    return ImageFont.truetype(path, int(round(size * 10)), index=1 if bold else 0)


def width(s, size, mono=False, bold=False):
    return font(mono, bold, size).getlength(s) / 10


class Canvas:
    def __init__(self, problems, where):
        self.out, self.texts, self.boxes, self.segments = [], [], [], []
        self.problems, self.where = problems, where
        self.low = [0, 0]  # where the dim and the idle arrows go, under the active ones

    def fail(self, message):
        self.problems.setdefault(message, self.where)

    # -- primitives ---------------------------------------------------------
    def rect(self, x, y, w, h, fill=CARD, stroke=BORDER, r=10, sw=1.5):
        self.out.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{r}" '
                        f'fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')
        if r == 14:  # panels and outlines go under every arrow
            self.low = [len(self.out)] * 2

    def text(self, x, y, s, size=15, fill=INK, anchor="start", bold=False, mono=False, spacing=0.0,
             check=True, maxw=None):
        """``s`` is a string or a list of (string, color) parts."""
        parts = [(s, fill)] if isinstance(s, str) else s
        plain = "".join(t for t, _ in parts)
        if not plain:
            return
        length = width(plain, size, mono, bold) + spacing * len(plain)
        x0 = x - (length / 2 if anchor == "middle" else length if anchor == "end" else 0)
        if maxw is not None and length > maxw:
            self.fail(f"overflow {length:.0f}>{maxw:.0f}: {plain!r}")
        if x0 < 2 or x0 + length > W - 2:
            self.fail(f"off canvas: {plain!r}")
        if check:
            box = (x0, y - size * 0.78, x0 + length, y + size * 0.22, plain)
            for other in self.texts:
                if box[0] < other[2] - 1 and other[0] < box[2] - 1 and box[1] < other[3] - 1 and other[1] < box[3] - 1:
                    self.fail(f"text overlap: {plain!r} / {other[4]!r}")
            self.texts.append(box)
        inner = "".join(f'<tspan fill="{c}">{escape(t)}</tspan>' for t, c in parts)
        extra = f' letter-spacing="{spacing}"' if spacing else ""
        self.out.append(f'<text x="{x:.1f}" y="{y:.1f}" font-family="{MONO if mono else SANS}" font-size="{size}" '
                        f'font-weight="{700 if bold else 400}" text-anchor="{anchor}" xml:space="preserve"{extra}>'
                        f"{inner}</text>")

    # -- components ---------------------------------------------------------
    def panel(self, x, y, w, h, label=None):
        self.rect(x, y, w, h, CARD, BORDER, 14)
        if label:
            self.text(x + 16, y + 26, label.upper(), 12.5, MUTED, bold=True, spacing=0.3, maxw=w - 24)

    def box(self, x, y, w, h, title, *subs, st="idle", mono=True, size=16.5, color=None, sub_mono=False,
            sub_size=13.5, center=False):
        fill, stroke, sw = STATES[st]
        self.rect(x, y, w, h, fill, stroke, 10, sw)
        self.boxes.append((x, y, x + w, y + h, title))
        dim = st == "dim"
        line = sub_size + 6.5
        block = (size if title else 0) + line * len(subs)
        top = y + (h - block) / 2
        tx, anchor = (x + w / 2, "middle") if center else (x + 14, "start")
        if title:
            self.text(tx, top + size * 0.82, title, size, FAINT if dim else color or INK, anchor, True, mono,
                      maxw=w - 22)
        base = top + (size if title else -5)
        for i, sub in enumerate(subs):
            fill_c = FAINT if dim else MUTED
            if isinstance(sub, tuple):
                sub, fill_c = sub
            self.text(tx, base + line * (i + 1) - 2, sub, sub_size, fill_c, anchor, mono=sub_mono, maxw=w - 22)

    def code(self, x, y, w, rows, size=14.5, step=25, h=None, hl=()):
        """Dark-on-light code card. Each row is a string, a (string, color) tuple or None for a blank line."""
        h = h or 22 + step * len(rows)
        self.rect(x, y, w, h, "#f3f4f6", BORDER, 8)
        self.boxes.append((x, y, x + w, y + h, rows[0] if rows else "code"))
        if hl:
            self.rect(x + 5, y + 27 + hl[0] * step - size - 4, w - 10, (hl[-1] - hl[0] + 1) * step + 2,
                      STATES["on"][0], ACCENT, 6, 1.6)
        for i, row in enumerate(rows):
            if row is None:
                continue
            s, c = row if isinstance(row, tuple) else (row, INK)
            self.text(x + 14, y + 27 + i * step, s, size, c, mono=True, maxw=w - 22)

    def pill(self, x, y, s, color=ACCENT, w=None, size=13):
        w = w or width(s, size, False, True) + 24
        self.rect(x, y, w, 26, WHITE, color, 13, 1.5)
        self.boxes.append((x, y, x + w, y + 26, s))
        self.text(x + w / 2, y + 17.5, s, size, color, "middle", True, maxw=w - 8)

    def arrow(self, pts, st="idle", head=True, dash=False, both=False):
        color = {"idle": LINE, "on": ACCENT, "teal": TEAL, "red": RED, "green": GREEN, "dim": BORDER}[st]
        sw = 1.6 if st in ("idle", "dim") else 3
        path = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)
        extra = ' stroke-dasharray="7 6"' if dash else ""
        part = []
        part.append(f'<path d="{path}" fill="none" stroke="{color}" stroke-width="{sw}" '
                        f'stroke-linejoin="round" stroke-linecap="round"{extra}/>')
        for a, b in zip(pts, pts[1:]):
            self.segments.append((a, b))
        ends = ([(pts[-2], pts[-1])] if head else []) + ([(pts[1], pts[0])] if both else [])
        for (ax, ay), (bx, by) in ends:
            length = max(((bx - ax) ** 2 + (by - ay) ** 2) ** 0.5, 1)
            ux, uy = (bx - ax) / length, (by - ay) / length
            s = 9
            part.append(f'<path d="M{bx:.1f},{by:.1f} L{bx - ux * s - uy * s * .6:.1f},'
                            f'{by - uy * s + ux * s * .6:.1f} L{bx - ux * s + uy * s * .6:.1f},'
                            f'{by - uy * s - ux * s * .6:.1f} Z" fill="{color}"/>')
        layer = {"dim": 0, "idle": 1}.get(st)
        if layer is None:
            self.out += part
        else:
            self.out[self.low[layer]:self.low[layer]] = part
            self.low = [self.low[0] + (len(part) if layer == 0 else 0), self.low[1] + len(part)]

    def dot(self, pts, t, color=ACCENT):
        lengths = [((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2) ** 0.5 for a, b in zip(pts, pts[1:])]
        left = t * sum(lengths)
        for (a, b), n in zip(zip(pts, pts[1:]), lengths):
            if left <= n or (a, b) == (pts[-2], pts[-1]):
                f = min(left / n, 1) if n else 1
                x, y = a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f
                self.out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="8" fill="{color}" stroke="{WHITE}" '
                                f'stroke-width="2.5"/>')
                return
            left -= n

    # -- checks -------------------------------------------------------------
    def check_arrows(self):
        for i, a in enumerate(self.boxes):
            for b in self.boxes[i + 1:]:
                if a[0] < b[2] - 1 and b[0] < a[2] - 1 and a[1] < b[3] - 1 and b[1] < a[3] - 1:
                    self.fail(f"box overlap: {a[4]!r} / {b[4]!r}")
        for (ax, ay), (bx, by) in self.segments:
            for x0, y0, x1, y1, name in self.boxes + self.texts:
                ix0, iy0, ix1, iy1 = x0 + 1.5, y0 + 1.5, x1 - 1.5, y1 - 1.5
                for i in range(1, 80):
                    px, py = ax + (bx - ax) * i / 80, ay + (by - ay) * i / 80
                    if ix0 < px < ix1 and iy0 < py < iy1:
                        self.fail(f"arrow crosses {name!r} at {px:.0f},{py:.0f}")
                        break

    def svg(self):
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
                + "".join(self.out) + "</svg>")


class Step:
    def __init__(self, caption, draw, stages=1, remember=("", ""), flows=None):
        prose = re.sub(r"\[[^\]]*\]|level:metric:operations", "", caption)  # colons inside code are fine
        assert len(caption) <= 110 and ":" not in prose and "—" not in caption and "–" not in caption, \
            (len(caption), caption)
        self.caption, self.draw, self.stages, self.remember, self.flows = caption, draw, stages, remember, flows or {}


def frame(anim, index, k, problems, dot=None):
    kicker, legend, steps = anim["kicker"], anim["legend"], anim["steps"]
    step = steps[index]
    c = Canvas(problems, f"{anim['name']} step {index + 1} stage {k}")
    c.text(20, 30, kicker, 15, ACCENT, bold=True, spacing=0.4)
    left = 1180 - (len(steps) - 1) * 21
    for i in range(len(steps)):
        c.out.append(f'<circle cx="{left + i * 21}" cy="25" r="6.5" fill="{ACCENT if i <= index else WHITE}" '
                     f'stroke="{ACCENT}" stroke-width="1.6"/>')
    x = left - 26
    for label, color in reversed(legend):
        x -= width(label, 13)
        c.text(x, 30, label, 13, MUTED)
        c.out.append(f'<line x1="{x - 32}" y1="25" x2="{x - 8}" y2="25" stroke="{color}" stroke-width="4" '
                     f'stroke-linecap="round"/>')
        x -= 50
    c.text(20, 66, step.caption, 21, maxw=1160)
    step.draw(c, k)
    c.panel(20, 646, 1160, 122, "What to remember")
    title, line = step.remember
    c.rect(40, 682, 1120, 72, WHITE, LINE, 10)
    c.boxes.append((40, 682, 1160, 754, "remember"))
    c.text(56, 711, title, 16.5, bold=True, maxw=1090)
    c.text(56, 737, line, 14, MUTED, maxw=1090)
    c.check_arrows()
    if dot:
        c.dot(dot[0], dot[1], dot[2] if len(dot) > 2 else ACCENT)
    return c.svg()


def build(anim):
    problems, manifest = {}, []
    folder = REPO / "_static" / anim["date"][:4] / anim["date"] / anim["name"]
    folder.mkdir(parents=True, exist_ok=True)
    for index, step in enumerate(anim["steps"]):
        frames = []
        for k in range(1, step.stages + 1):
            for flow in step.flows.get(k, []):
                pts, color = flow if isinstance(flow, tuple) else (flow, ACCENT)
                frames += [(frame(anim, index, k, problems, (pts, f / 8, color)), 75) for f in range(9)]
            frames.append((frame(anim, index, k, problems), 3600 if k == step.stages else 1100))
        merged = []
        for content, ms in frames:
            if merged and merged[-1][0] == content:
                merged[-1][1] += ms
            else:
                merged.append([content, ms])
        target = folder / f"step-{index + 1}.webp"
        manifest.append({"src": target.name, "ms": sum(ms for _, ms in merged)})
        digest = hashlib.sha256(json.dumps(merged).encode()).hexdigest()
        stamp = FRAMES / anim["name"] / f"step-{index + 1}.sha"
        if target.exists() and stamp.exists() and stamp.read_text() == digest:
            continue
        work = FRAMES / anim["name"] / f"step-{index + 1}"
        shutil.rmtree(work, ignore_errors=True)
        work.mkdir(parents=True)
        args = ["img2webp", "-loop", "1", "-m", "4", "-mixed"]
        pngs = [work / f"{i:03}.png" for i in range(len(merged))]
        with ThreadPoolExecutor(6) as pool:
            list(pool.map(lambda job: subprocess.run(["rsvg-convert", "-o", str(job[1])], input=job[0][0].encode(),
                                                     check=True), zip(merged, pngs)))
        for (content, ms), png in zip(merged, pngs):
            args += ["-d", str(ms), str(png)]
        subprocess.run(args + ["-o", str(target)], check=True, capture_output=True)
        shutil.copy(png, FRAMES / anim["name"] / f"last-{index + 1:02}.png")
        stamp.write_text(digest)
    for old in folder.glob("step-*.webp"):
        if int(old.stem.split("-")[1]) > len(anim["steps"]):
            old.unlink()
    (folder / "steps.json").write_text(json.dumps({"steps": manifest}) + "\n")
    size = sum(f.stat().st_size for f in folder.iterdir()) // 1024
    print(f"{anim['name']}: {len(manifest)} steps, {sum(m['ms'] for m in manifest) / 1000:.0f} s, {size} KB, "
          f"{len(problems)} problems")
    for message, where in problems.items():
        print(f"  [{where}] {message}")
