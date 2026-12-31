"""Jinja filters for the post lists (/blog/, tag pages, year pages, home).

``post_description`` is the text under a post's title: the ``description`` of
its frontmatter, or the first paragraph of its excerpt when it has none.
``post_teaser`` is the short ``card`` line, used by the most relevant posts of the home.
``by_count`` sorts the collections of an ABlog catalog, such as the tags, by
number of posts and then by name. ``by_year`` groups posts as (year, posts),
newest first, with posts without a date (drafts) under ``None``. They are used
by ``templates/cneto_ext``
.
"""
from itertools import groupby

from sphinx.application import Sphinx


def description(app: Sphinx, post) -> str:
    meta = app.env.metadata.get(post.docname, {})
    if meta.get("description"):
        return str(meta["description"])
    texts = (node.astext() for node in post.excerpt)
    return next((t for t in texts if not t.startswith("Publication Date:")), "")


def add_filters(app: Sphinx):
    templates = getattr(app.builder, "templates", None)
    if templates is None or not hasattr(templates, "environment"):
        return

    def post_description(post) -> str:
        return description(app, post)

    def post_teaser(post) -> str:
        meta = app.env.metadata.get(post.docname, {})
        return str(meta.get("card") or "") or post_description(post)

    def by_count(catalog) -> list:
        return sorted((c for c in catalog if len(c)), key=lambda c: (-len(c), str(c).lower()))

    def by_year(posts) -> list:
        return [(year, list(group)) for year, group in
                groupby(posts, key=lambda p: p.date.year if p.date else None)]

    templates.environment.filters["by_year"] = by_year
    templates.environment.filters["post_description"] = post_description
    templates.environment.filters["post_teaser"] = post_teaser
    templates.environment.filters["by_count"] = by_count


def setup(app: Sphinx):
    app.connect("builder-inited", add_filters)
    return {"parallel_read_safe": True, "parallel_write_safe": True}
