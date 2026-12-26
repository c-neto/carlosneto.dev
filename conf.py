import sys

sys.path.append("scripts")
sys.path.append(".")

import os
import re
from pathlib import Path
from social_media import add_social_media_js, SocialPost
from tldr_ai import add_tldr_ai
from giscus import add_giscus
from opensearch_lexer import OpenSearchLexer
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
    "sphinxext.rediraffe",
    "post_card",
    "post_header",
    "post_toc",
    "share",
    "social_card",
    "post_list",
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
    "icon_links": [
        {
            "name": "GitHub",
            "url": "https://github.com/c-neto",
            "icon": "fa-brands fa-github",
        },
        {
            "name": "LinkedIn",
            "url": "https://www.linkedin.com/in/c-neto/",
            "icon": "fa-brands fa-linkedin",
        },
        {
            "name": "Analytics",
            "url": "/analytics/",
            "icon": "fa-solid fa-chart-simple",
            "attributes": {"target": "_self"},
        },
        {
            "name": "Blog RSS feed",
            "url": "https://carlosneto.dev/blog/atom.xml",
            "icon": "fa-solid fa-rss",
        },
    ],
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
    "contribution-list": [
        "hello.html"
    ],
    "analytics": [],
    "blog": [
        "ablog/categories.html",
        "ablog/tagcloud.html",
        "ablog/recentposts.html",
        "ablog/archives.html"
    ],

    "blog/202*": [
        "ablog/archives.html"
    ],

    "blog/category": [
        "ablog/categories.html",
    ],
    "blog/category/**": [
        "ablog/categories.html",
    ],

    "blog/tag": [
        "ablog/tagcloud.html",
    ],
    "blog/tag/**": [
        "ablog/tagcloud.html",
    ],
}


# Redirects for the tag pages renamed by the 2026-11 taxonomy cleanup, and for
# the category pages, which became tags in 2026-12.
# Keys and values are output paths (dirhtml), without the trailing /index.html.
rediraffe_redirects = {
    "blog/category": "blog",
    "blog/category/cloud": "blog/tag/cloud",
    "blog/category/kubernetes": "blog/tag/kubernetes",
    "blog/category/linux": "blog/tag/linux",
    "blog/category/observability": "blog/tag/observability",
    "blog/category/python": "blog/tag/python",
    "blog/category/log-analytics": "blog/tag/observability",
    "blog/category/opensearch": "blog/tag/observability",
    "blog/category/code": "blog/tag/python",
    "blog/category/helm": "blog/tag/kubernetes",
    "blog/tag/fluentbit": "blog/tag/fluent-bit",
    "blog/tag/cka": "blog/tag/certification",
    "blog/tag/ckad": "blog/tag/certification",
    "blog/tag/cks": "blog/tag/certification",
    "blog/tag/linux-foundation": "blog/tag/certification",
    "blog/tag/zle": "blog/tag/zsh",
}


# OpenGraph config
ogp_site_url = "https://carlosneto.dev"
ogp_social_cards = {
    "line_color": "#4078c0",
    "image": "_static/profile-color-circle.png",
}


# -- ABlog ---------------------------------------------------

blog_baseurl = "https://carlosneto.dev"
blog_title = "Carlos Neto"
blog_path = "blog"
blog_post_pattern = "blog/*/*"
blog_feed_fulltext = True
blog_feed_subtitle = "Kubernetes, CNCF, Cloud Native, DevOps, and Software Engineering"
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


def setup(app):
    app.connect("html-page-context", drop_docutils_viewport)
    app.add_directive("socialpost", SocialPost)
    app.add_directive("animation", Animation)
    app.connect("html-page-context", add_animation_js)
    app.add_lexer("opensearch", OpenSearchLexer)
    app.connect("html-page-context", add_social_media_js)
    app.connect("html-page-context", add_tldr_ai)
    # Giscus runs late so it lands at the very bottom of the post body.
    app.connect("html-page-context", add_giscus, priority=900)
    app.add_css_file("custom.css")
    app.add_css_file("tldr_ai.css")
    # Multi-tag filter on the tag index, /blog/tag/?tags=a,b, fed by the sidebar tag cloud.
    app.add_js_file("tag_filter.js", loading_method="defer")
