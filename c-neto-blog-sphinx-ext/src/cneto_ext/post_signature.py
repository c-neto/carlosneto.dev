"""Close every blog post with the author's signature.

The signature (``templates/cneto_ext/signature.html``) has the author's photo,
name, titles and short bio, and an invitation to comment. It goes only on the
page: the Markdown of the posts and the Atom feed don't have it.
"""
import re

from sphinx.application import Sphinx

_POST_RE = re.compile(r"^blog/\d{4}/[^/]+$")


def add_signature(app: Sphinx, pagename, templatename, context, doctree):
    if context.get("body") is None or not _POST_RE.match(pagename) or not app.config.blog_author_bio:
        return
    context["body"] += app.builder.templates.render("cneto_ext/signature.html", context)


def setup(app: Sphinx):
    # After post_header (600), and before Giscus (900) adds the comments.
    app.connect("html-page-context", add_signature, priority=800)
    return {"parallel_read_safe": True, "parallel_write_safe": True}
