"""The ``animation`` directive: an animated diagram played step by step.

Usage in a post::

    ```{animation} /_static/2026/2026-12-13/kubernetes-services-clusterip/
    Alt text that describes the whole animation.
    ```

The argument is the site path of a folder with ``steps.json`` and one WebP
per step::

    {"steps": [{"src": "step-1.webp", "ms": 4400}, ...]}

``_static/anim-stepper.js`` plays the steps in order, with click zones on the
image and a segmented progress bar. Without JavaScript, and in feeds and link
previews, the reader sees the first step's WebP.
"""
import html
import json
from pathlib import Path

from docutils import nodes
from docutils.parsers.rst import Directive

STEPPER_JS = "anim-stepper.js"


class Animation(Directive):
    required_arguments = 1
    final_argument_whitespace = False
    has_content = True

    def run(self):
        folder = self.arguments[0].rstrip("/") + "/"
        alt = " ".join(line.strip() for line in self.content).strip()
        if not alt:
            raise self.error("animation: the content must hold the alt text.")

        env = self.state.document.settings.env
        manifest = Path(env.srcdir) / folder.lstrip("/") / "steps.json"
        if not manifest.is_file():
            raise self.error(f"animation: {manifest} does not exist.")
        env.note_dependency(str(manifest))
        try:
            steps = json.loads(manifest.read_text())["steps"]
            first = steps[0]["src"]
        except (ValueError, KeyError, IndexError, TypeError) as exc:
            raise self.error(f"animation: invalid {manifest}: {exc}")

        out = (
            f'<figure class="anim-stepper" data-steps="{html.escape(folder)}">'
            f'<img src="{html.escape(folder + first)}" alt="{html.escape(alt)}" loading="lazy">'
            "</figure>"
        )
        return [nodes.raw("", out, format="html", **{"classes": ["animation"]})]


def add_animation_js(app, pagename, templatename, context, doctree):
    """Load the step player only on pages that use the directive."""
    if not doctree:
        return
    for rawnode in doctree.traverse(nodes.raw):
        if "animation" in rawnode.get("classes", []):
            app.add_js_file(STEPPER_JS, defer="defer")
            break
