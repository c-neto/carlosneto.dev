"""Build the animations of one exam. A name filter builds only the ones that match.

    venv/bin/python scripts/exam_animations/run.py cks
    venv/bin/python scripts/exam_animations/run.py cks supply-chain

Each exam is a module (ckad.py, cka.py, cks.py, ica.py) with its animations in ``ANIMS``. Run check.py first.
"""
import importlib, sys
from lib import build
mod, *names = sys.argv[1:]
for a in importlib.import_module(mod).ANIMS:
    if not names or any(n in a["name"] for n in names):
        build(a)
