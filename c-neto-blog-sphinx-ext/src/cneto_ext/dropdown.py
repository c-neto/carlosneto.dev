"""A diretiva ``dropdown``: um bloco recolhido, com o ``<details>`` do próprio HTML.

::

    :::{dropdown} Exam Cue
    Texto escondido até o leitor abrir.
    :::
"""
from docutils import nodes
from docutils.parsers.rst import Directive, directives
from sphinx.application import Sphinx


class dropdown(nodes.General, nodes.Element):
    pass


class dropdown_title(nodes.General, nodes.TextElement):
    pass


class dropdown_content(nodes.General, nodes.Element):
    pass


class Dropdown(Directive):
    optional_arguments = 1
    final_argument_whitespace = True
    has_content = True
    option_spec = {"open": directives.flag}

    def run(self):
        text = self.arguments[0] if self.arguments else ""
        inline, messages = self.state.inline_text(text, self.lineno)
        content = dropdown_content()
        self.state.nested_parse(self.content, self.content_offset, content)
        node = dropdown("", dropdown_title(text, "", *inline), content, opened="open" in self.options)
        return [node, *messages]


def _open(tag, cls):
    def visit(self, node):
        extra = " open" if node.get("opened") else ""
        self.body.append(f'<{tag} class="{cls}"{extra}>')
        if cls == "cn-dropdown__title":
            self.body.append("<span>")
    return visit


def _close(tag):
    def depart(self, node):
        self.body.append(("</span>" if tag == "summary" else "") + f"</{tag}>\n")
    return depart


def _skip(self, node):
    pass


def setup(app: Sphinx):
    for node, tag, cls in [(dropdown, "details", "cn-dropdown"), (dropdown_title, "summary", "cn-dropdown__title"),
                           (dropdown_content, "div", "cn-dropdown__content")]:
        app.add_node(node, html=(_open(tag, cls), _close(tag)), latex=(_skip, _skip), text=(_skip, _skip))
    app.add_directive("dropdown", Dropdown)
    return {"parallel_read_safe": True, "parallel_write_safe": True}
