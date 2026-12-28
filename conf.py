import sys

sys.path.append("scripts")
sys.path.append(".")

import os
import json
import re
import shutil
from pathlib import Path
from docutils import nodes
from social_media import add_social_media_js, SocialPost
from tldr_ai import add_tldr_ai
from giscus import add_giscus
from opensearch_lexer import OpenSearchLexer
from prometheus_lexer import PrometheusLexer, PromQLModifierLexer
from animation import Animation, add_animation_js


project = "Carlos Neto"
copyright = "2023, Carlos Neto"
author = "Carlos Neto"

extensions = [
    "myst_parser",
    "ablog",
    "sphinx_design",
    "sphinx_copybutton",
    "sphinxext.opengraph",
    "post_card",
    "post_header",
    "post_toc",
    "share",
    "social_card",
    "shortcodes",
    "post_list",
    "post_signature",
    "read_next",
]

templates_path = ["_templates"]
exclude_patterns = [
    "_build",
    "Thumbs.db",
    ".DS_Store",
    "*import_posts*",
    "**/pandoc_ipynb/inputs/*",
    ".nox/*",
    "venv/*",
    ".claude/**",
    ".agents/**",
    "CLAUDE.md",
    "AGENTS.md",
    "README.md",
    "**/.ipynb_checkpoints/*",
]

# Drafts are never built, so they never reach the site, its search index or _sources.
# Preview them locally with: SPHINX_DRAFTS=1 make live
if not os.environ.get("SPHINX_DRAFTS"):
    exclude_patterns.append("draft/**")

# ABlog treats posts dated after today as drafts (it compares each date with
# ablog.blog.TOMORROW), but it takes "today" from the machine clock. The deploy
# runner uses UTC, so a post dated the next day went live at 21:00 in Brasília.
# "Today" is therefore computed in UTC-3 (Brazil has no daylight saving time),
# without relying on tzdata being installed in the builder image.
# ABlog only hides drafts from listings and still builds their pages, so posts
# dated after today are also excluded from the build.
# `make live` sets SPHINX_FUTURE_POSTS=1, so scheduled posts render locally.
import ablog.blog
from datetime import datetime, timedelta, timezone

if os.environ.get("SPHINX_FUTURE_POSTS"):
    ablog.blog.TOMORROW = ablog.blog.FUTURE
else:
    _today = datetime.now(timezone(timedelta(hours=-3))).date()
    ablog.blog.TOMORROW = datetime.combine(_today + timedelta(days=1), datetime.min.time())
    _confdir = Path(__file__).resolve().parent
    for _post in sorted((_confdir / "blog").glob("*/*.md")):
        _date = re.search(r'^date:\s*"?(\d{4}-\d{2}-\d{2})', _post.read_text(encoding="utf-8"), re.M)
        if _date and _date.group(1) > _today.isoformat():
            exclude_patterns.append(_post.relative_to(_confdir).as_posix())

# -- HTML output -------------------------------------------------

html_theme = "pydata_sphinx_theme"

html_theme_options = {
    "search_bar_text": "Search this site...",
    # The top bar is made of the topbar-*.html templates.
    "navbar_start": ["topbar-brand.html"],
    "navbar_center": ["topbar-nav.html"],
    "navbar_persistent": ["topbar-search.html"],
    "navbar_end": ["topbar-actions.html"],
    "secondary_sidebar_items": [],
    "article_header_start": [],
    "footer_start": ["copyright"],
    "footer_end": [],
}

html_favicon = "_static/profile-color-circle-small.png"
html_title = "Carlos Neto's Blog"
html_static_path = ["_static"]
html_extra_path = ["feed.xml"]
html_sidebars = {
    "index": [
        "hello.html"
    ],
    "opensource": [
        "hello.html"
    ],
    "analytics": [],
    # The same filters on every blog page, so they never change under the reader.
    "blog": [
        "site/filters.html"
    ],
    "blog/**": [
        "site/filters.html"
    ],
}


# OpenGraph config
ogp_site_url = "https://carlosneto.dev"
# The cards are drawn by scripts/social_card, not by sphinxext-opengraph.
ogp_social_cards = {"enable": False}


# -- ABlog ---------------------------------------------------

blog_baseurl = "https://carlosneto.dev"
blog_title = "Carlos Neto"
blog_path = "blog"
blog_post_pattern = "blog/*/*"
blog_feed_fulltext = True
blog_feed_subtitle = "DevOps, Kubernetes, AWS, OpenSearch, and Python"
fontawesome_included = True
post_redirect_refresh = 1
post_auto_image = 0
post_auto_excerpt = 2

# -- MyST ---------------------------------------------------

# MyST
myst_enable_extensions = [
    "colon_fence",
    "deflist",
    "html_image",
]

# Keep straight quotes (' and ") as written instead of curly ones
smartquotes = False


html_context = {
   "default_mode": "light"
}



def drop_docutils_viewport(app, pagename, templatename, context, doctree):
    """The Sphinx base layout already emits a viewport tag, and docutils'
    HTML5 writer adds a second one to ``metatags``. Drop the docutils copy."""
    metatags = context.get("metatags")
    if metatags:
        context["metatags"] = re.sub(r'<meta name="viewport"[^>]*>\n?', "", metatags)


def search_in_blog(app, pagename, templatename, context, doctree):
    """/blog/ is the search page: whatever links to Sphinx's ``search`` page,
    the Ctrl+K form included, goes there."""
    pathto = context["pathto"]
    context["pathto"] = lambda uri, *args: pathto("blog" if uri == "search" else uri, *args)


def remove_search_page(app, exception):
    """Sphinx can't build the search index without its search page, so the page
    is deleted after the build."""
    if exception is None:
        shutil.rmtree(Path(app.outdir) / "search", ignore_errors=True)
        (Path(app.outdir) / "search.html").unlink(missing_ok=True)


def write_search_text(app, exception):
    """The text of every post, which the search of /blog/ reads
    (_static/post_filter.js)."""
    if exception is not None:
        return
    texts = {}
    for docname in sorted(app.env.found_docs):
        if not docname.startswith("blog/"):
            continue
        doctree = app.env.get_doctree(docname)
        # Embedded HTML and comments are not text the reader sees.
        for node in list(doctree.findall(lambda n: isinstance(n, (nodes.raw, nodes.comment)))):
            node.parent.remove(node)
        texts[docname] = " ".join(doctree.astext().split())
    (Path(app.outdir) / "blog-search.json").write_text(json.dumps(texts, ensure_ascii=False), encoding="utf-8")


def setup(app):
    app.connect("build-finished", write_search_text)
    app.connect("html-page-context", search_in_blog)
    app.connect("build-finished", remove_search_page)
    app.connect("html-page-context", drop_docutils_viewport)
    app.add_directive("socialpost", SocialPost)
    app.add_directive("animation", Animation)
    app.connect("html-page-context", add_animation_js)
    app.add_lexer("opensearch", OpenSearchLexer)
    app.add_lexer("prometheus", PrometheusLexer)
    app.add_lexer("promql", PromQLModifierLexer)
    app.connect("html-page-context", add_social_media_js)
    app.connect("html-page-context", add_tldr_ai)
    # Giscus runs late so it lands at the very bottom of the post body.
    app.connect("html-page-context", add_giscus, priority=900)
    app.add_css_file("custom.css")
    # Tag and year filters of the post list, /blog/?tags=a,b&years=2026.
    app.add_js_file("post_filter.js", loading_method="defer")
    # Word wrap button of the code blocks.
    app.add_js_file("code_wrap.js", loading_method="defer")
    # Source chips of the References section.
    app.add_js_file("references.js", loading_method="defer")
