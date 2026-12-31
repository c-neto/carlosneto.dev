"""Os emojis do blog, escritos como ``:nome:`` em qualquer texto.

O nome vale para um desenho de ``static/emoji`` (SVG ou PNG) ou para um caractere de
``UNICODE``. Um arquivo em ``_static/emoji`` do site acrescenta um emoji ou troca o
daqui. SVG vai dentro da página, para acompanhar a cor do texto. Outros nomes, nomes
grudados numa palavra e o que está em código ficam como foram escritos.
"""
import re
from pathlib import Path

from docutils import nodes
from sphinx.application import Sphinx
from sphinx.transforms import SphinxTransform
from sphinx.util.osutil import relative_uri

FOLDER = Path(__file__).parent / "static" / "emoji"
UNICODE = {"rocket": "\N{ROCKET}"}

# Não grudado numa palavra ("a:key:b" fica), mas pode ser seguido de dois-pontos (":pr:: ...").
_EMOJI = re.compile(r"(?<![\w:]):([a-z0-9_+-]+):(?!\w|:[\w:])")


class blog_emoji(nodes.Inline, nodes.Element):
    pass


def _find(srcdir, name):
    for folder in (Path(srcdir) / "_static" / "emoji", FOLDER):
        for suffix in (".svg", ".png"):
            if (folder / (name + suffix)).is_file():
                return folder / (name + suffix)
    return None


class Emojis(SphinxTransform):
    default_priority = 500

    def apply(self):
        for text in list(self.document.findall(nodes.Text)):
            if isinstance(text.parent, (nodes.literal, nodes.FixedTextElement)):
                continue
            # Os itens ímpares do split são os nomes.
            parts = _EMOJI.split(str(text))
            new, plain = [], parts[0]
            for name, after in zip(parts[1::2], parts[2::2]):
                if _find(self.app.srcdir, name):
                    new += [nodes.Text(plain), blog_emoji(name=name)]
                    plain = after
                else:
                    plain += UNICODE.get(name, f":{name}:") + after
            if new or plain != str(text):
                text.parent.replace(text, new + [nodes.Text(plain)])


def visit_html(self, node):
    name = node["name"]
    path = _find(self.builder.srcdir, name)
    if path.suffix == ".svg":
        svg = path.read_text(encoding="utf-8").strip()
        self.body.append(f'<span class="emoji emoji--icon" role="img" aria-label="{name}">{svg}</span>')
    else:
        page = self.builder.get_target_uri(self.builder.current_docname)
        src = relative_uri(page, f"_static/emoji/{path.name}")
        self.body.append(f'<img class="emoji" src="{src}" alt=":{name}:">')
    raise nodes.SkipNode


def skip(self, node):
    raise nodes.SkipNode


def setup(app: Sphinx):
    app.add_node(blog_emoji, html=(visit_html, None), latex=(skip, None), text=(skip, None))
    app.add_transform(Emojis)
    return {"parallel_read_safe": True, "parallel_write_safe": True}
