"""Check every stage of every step, and draw contact sheets to _build/exam_animations/.

    venv/bin/python scripts/exam_animations/check.py cks       # last frame of each step
    venv/bin/python scripts/exam_animations/check.py cks -s    # the stages before it

It reports text that overflows, texts and boxes that overlap, and arrows that cross a box or a label.
"""
import importlib, io, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
from lib import WORK, frame

WORK.mkdir(parents=True, exist_ok=True)
args = [a for a in sys.argv[1:] if a != "-s"]
mod, *names = args
def render(j):
    p = subprocess.run(["rsvg-convert", "-w", "816"], input=frame(*j, {}).encode(), capture_output=True, check=True).stdout
    im = Image.open(io.BytesIO(p)).convert("RGBA"); bg = Image.new("RGBA", im.size, "white"); bg.alpha_composite(im)
    return bg.convert("RGB")
for a in importlib.import_module(mod).ANIMS:
    if names and not any(n in a["name"] for n in names): continue
    problems = {}
    for i, s in enumerate(a["steps"]):
        for k in range(1, s.stages + 1): frame(a, i, k, problems)
        for k, flows in s.flows.items():
            assert 1 <= k <= s.stages, (a["name"], i + 1, k)
    print(a["name"], len(a["steps"]), "steps", len(problems), "problems")
    for m, w in problems.items(): print("  ", w.replace(a["name"] + " ", ""), "|", m)
    jobs = [(a, i, k) for i, s in enumerate(a["steps"]) for k in (range(1, s.stages) if "-s" in sys.argv else [s.stages])]
    with ThreadPoolExecutor(6) as pool: ims = list(pool.map(render, jobs))
    per = 12 if "-s" in sys.argv else 6
    cols = 3 if "-s" in sys.argv else 2
    for p in range(0, len(ims), per):
        part = ims[p:p + per]
        w, h = (544, 354) if "-s" in sys.argv else ims[0].size
        s = Image.new("RGB", (cols * (w + 6), ((len(part) + cols - 1) // cols) * (h + 6)), "#888")
        for i, im in enumerate(part): s.paste(im.resize((w, h)), ((i % cols) * (w + 6) + 3, (i // cols) * (h + 6) + 3))
        s.save(WORK / f"{'st' if '-s' in sys.argv else 'sh'}-{a['name']}-{p // per + 1}.png")
