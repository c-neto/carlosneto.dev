"""Add "Read next" to the end of every blog post, with cards of other posts.

The cards show the posts that share the most with the one being read, by tags.
A rare tag, such as ``cilium``, counts more than one that many posts have, such
as ``kubernetes``. Ties go to the newest post, and so do the cards left over
when few posts share a tag. The markup is ``templates/cneto_ext/read_next.html``.
"""
import math

from sphinx.application import Sphinx

CARDS = 3


def _related(blog, post) -> list:
    others = [p for p in blog.posts if p.docname != post.docname]
    total = len(others) + 1
    weights = {str(tag): math.log(total / len(tag)) for tag in post.tags if len(tag)}

    def score(other) -> float:
        return sum(weights.get(str(tag), 0) for tag in other.tags)

    return sorted(others, key=lambda p: (score(p), p.date), reverse=True)[:CARDS]


def add_read_next(app: Sphinx, pagename, templatename, context, doctree):
    blog = context.get("ablog")
    if context.get("body") is None or blog is None or pagename not in blog:
        return
    posts = _related(blog, blog[pagename])
    if posts:
        context["body"] += app.builder.templates.render(
            "cneto_ext/read_next.html", {**context, "read_next": posts})


def setup(app: Sphinx):
    # After post_signature (800), and before Giscus (900) adds the comments.
    app.connect("html-page-context", add_read_next, priority=810)
    return {"parallel_read_safe": True, "parallel_write_safe": True}
