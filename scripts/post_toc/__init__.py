"""The ``toc`` directive: a table of contents built from the post's H2 headings.

Usage in a post, right after the opening sentence::

    ```{toc}
    ```

At build time the block becomes a bold "Table of Contents:" line followed by a
list that links every H2 of the post, in order, with the heading text as the
link text. ``References`` is left out. Adding, renaming, or removing an H2
updates the list on the next build, with nothing to edit by hand.

The list is generated in ``doctree-resolved``, after ablog has taken the post
excerpt in ``doctree-read``, so the table of contents never shows up in post
cards or the blog index. The full-text Atom feed carries it with the post.
"""
from docutils import nodes
from docutils.parsers.rst import Directive
from sphinx.application import Sphinx

TITLE = "Table of Contents:"
SKIP = {"References"}


class toc_placeholder(nodes.General, nodes.Element):
    """Marks where the table of contents goes until the doctree is resolved."""


class TableOfContents(Directive):
    has_content = False

    def run(self):
        return [toc_placeholder()]


def _h2_sections(doctree: nodes.document) -> list[nodes.section]:
    """The H2 sections: direct children of the first top-level section (the H1)."""
    top = next(iter(doctree.findall(nodes.section)), None)
    if top is None:
        return []
    return [child for child in top.children if isinstance(child, nodes.section)]


def _build(doctree: nodes.document) -> nodes.container:
    items = nodes.bullet_list()
    for section in _h2_sections(doctree):
        title = section.next_node(nodes.title)
        text = title.astext() if title else ""
        if not text or text in SKIP or not section["ids"]:
            continue
        ref = nodes.reference("", text, internal=True, refid=section["ids"][0])
        items += nodes.list_item("", nodes.paragraph("", "", ref))

    heading = nodes.paragraph("", "", nodes.strong("", TITLE))
    return nodes.container("", heading, items, classes=["post-toc"])


def fill_toc(app: Sphinx, doctree: nodes.document, docname: str):
    for placeholder in list(doctree.findall(toc_placeholder)):
        placeholder.replace_self(_build(doctree))


def setup(app: Sphinx):
    app.add_node(toc_placeholder)
    app.add_directive("toc", TableOfContents)
    app.connect("doctree-resolved", fill_toc)
    return {"parallel_read_safe": True, "parallel_write_safe": True}
