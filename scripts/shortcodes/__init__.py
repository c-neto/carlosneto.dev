"""Slack-style emojis in any text. ``:name:`` becomes the image
``_static/emoji/name.png`` when there is one, and otherwise the standard emoji
of that name (:rocket:). Other names, names glued to a word, and anything
inside code stay as written."""
import re
from pathlib import Path

import emoji
from docutils import nodes
from sphinx.application import Sphinx
from sphinx.transforms import SphinxTransform

# Not glued to a word, so "a:key:b" is left alone.
_EMOJI = re.compile(r"(?<![\w:]):([a-z0-9_+-]+):(?![\w:])")


class Emojis(SphinxTransform):
    default_priority = 500

    def apply(self):
        folder = Path(self.app.srcdir) / "_static" / "emoji"
        for text in list(self.document.findall(nodes.Text)):
            if isinstance(text.parent, (nodes.literal, nodes.FixedTextElement)):
                continue
            # The odd items of the split are the names.
            parts = _EMOJI.split(str(text))
            new, plain = [], parts[0]
            for name, after in zip(parts[1::2], parts[2::2]):
                if (folder / f"{name}.png").is_file():
                    new += [nodes.Text(plain), nodes.image(
                        uri=f"/_static/emoji/{name}.png", alt=f":{name}:", classes=["emoji"])]
                    plain = after
                else:
                    code = f":{name}:"
                    plain += emoji.emojize(code, language="alias") + after
            if new or plain != str(text):
                text.parent.replace(text, new + [nodes.Text(plain)])


def setup(app: Sphinx):
    app.add_transform(Emojis)
    return {"parallel_read_safe": True, "parallel_write_safe": True}
