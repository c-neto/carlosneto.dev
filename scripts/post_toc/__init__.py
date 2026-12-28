"""A table of contents on every post, built from its H2 headings.

Nothing is written in the post. At build time a bold "Table of Contents:" line
and a list that links every H2, with the heading text as the link text, go after
the opening paragraph, or after the quote that follows it. ``References`` is left
out. Adding, renaming, or removing an H2 updates the list on the next build.

The place is marked in ``doctree-read``, before ablog copies the post for the
full-text Atom feed, and the list is filled in ``doctree-resolved``. The mark is
not a paragraph, so it stays out of the excerpt shown in post cards and the blog
index.
"""
import re

from docutils import nodes
from sphinx.application import Sphinx

TITLE = "Table of Contents:"
SKIP = {"References"}
# Published posts, and drafts when SPHINX_DRAFTS builds them.
POST_RE = re.compile(r"^(blog/\d{4}|draft)/[^/]+$")


class toc_placeholder(nodes.General, nodes.Element):
    """Marks where the table of contents goes until the doctree is resolved."""


def _build(top: nodes.section):
    """The table of contents of the H1 section, or None without H2s to list."""
    items = nodes.bullet_list()
    for section in [c for c in top.children if isinstance(c, nodes.section)]:
        title = section.next_node(nodes.title)
        text = title.astext() if title else ""
        if not text or text in SKIP or not section["ids"]:
            continue
        ref = nodes.reference("", text, internal=True, refid=section["ids"][0])
        items += nodes.list_item("", nodes.paragraph("", "", ref))

    if not items.children:
        return None
    heading = nodes.paragraph("", "", nodes.strong("", TITLE))
    return nodes.container("", heading, items, classes=["post-toc"])


def mark_toc(app: Sphinx, doctree: nodes.document):
    if not POST_RE.match(app.env.docname):
        return
    # The first section is the H1. The publish date sits above it.
    top = next(iter(doctree.findall(nodes.section)), None)
    if top is None:
        return
    intro = next((c for c in top.children if isinstance(c, nodes.paragraph)), None)
    if intro is None:
        return
    index = top.index(intro) + 1
    if index < len(top) and isinstance(top[index], nodes.block_quote):
        index += 1
    top.insert(index, toc_placeholder())


def fill_toc(app: Sphinx, doctree: nodes.document, docname: str):
    for placeholder in list(doctree.findall(toc_placeholder)):
        toc = _build(placeholder.parent)
        if toc is None:
            placeholder.parent.remove(placeholder)
        else:
            placeholder.replace_self(toc)


def setup(app: Sphinx):
    app.add_node(toc_placeholder)
    # Before ablog (default priority 500) copies the post for the feed.
    app.connect("doctree-read", mark_toc, priority=400)
    app.connect("doctree-resolved", fill_toc)
    return {"parallel_read_safe": True, "parallel_write_safe": True}
