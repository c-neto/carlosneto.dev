"""Trim the post previews on ABlog's list pages (All Posts, tags, categories).

ABlog's excerpt is the first two paragraphs of a post (``post_auto_excerpt =
2``), and the first one is the ``*__Publication Date:__ ...*`` line, which the
list already shows next to the calendar icon. The ``post_excerpt`` Jinja filter,
used by ``_templates/ablog/collection.html``, removes that line. It also turns
ABlog's ``<p class="ablog-post-excerpt">`` wrapper into a ``<div>``, since a
paragraph can't hold other paragraphs and the browser would split it, which
leaves the CSS that styles the preview (custom.css) with nothing to hold.
"""
import re

from markupsafe import Markup
from sphinx.application import Sphinx

_PUBLISH_DATE_RE = re.compile(
    r"<p><em><strong>Publication Date:</strong>[^<]*</em></p>\s*"
)
_WRAPPER_RE = re.compile(r'^\s*<p class="ablog-post-excerpt">(.*)</p>\s*$', re.S)


def post_excerpt(html) -> Markup:
    html = _PUBLISH_DATE_RE.sub("", str(html), count=1)
    html = _WRAPPER_RE.sub(r'<div class="ablog-post-excerpt">\1</div>', html)
    return Markup(html)


def add_filter(app: Sphinx):
    templates = getattr(app.builder, "templates", None)
    if templates is not None and hasattr(templates, "environment"):
        templates.environment.filters["post_excerpt"] = post_excerpt


def setup(app: Sphinx):
    app.connect("builder-inited", add_filter)
    return {"parallel_read_safe": True, "parallel_write_safe": True}
