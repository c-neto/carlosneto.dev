"""Um blog em Sphinx que funciona com qualquer tema.

``extensions = ["cneto_ext"]`` liga o ABlog, o MyST e todos os recursos abaixo. Nada aqui
herda de template de tema: home, listas e posts são escritos no ``body`` da página, que
todo tema mostra. A aparência geral é do tema; ``cneto_ext.css`` só desenha os componentes.
"""
import html
import json
import os
import re
import shutil
from datetime import datetime, timedelta, timezone
from pathlib import Path

import ablog.blog
from docutils import nodes
from jinja2.utils import markupsafe
from sphinx.jinja2glue import SphinxFileSystemLoader

from . import post_list, social_card
from .animation import Animation, add_animation_js
from .opensearch_lexer import OpenSearchLexer
from .prometheus_lexer import PrometheusLexer, PromQLModifierLexer

HERE = Path(__file__).parent
REQUIRES = ["myst_parser", "ablog", "sphinx_copybutton", "sphinxext.opengraph"]
MODULES = ["dropdown", "post_card", "post_header", "post_toc", "share", "social_card", "shortcodes",
           "post_list", "post_signature", "read_next", "tldr_ai", "giscus"]
LINK_ICONS = {"certifications": "award"}
OPTIONS = {
    "blog_author_roles": [], "blog_author_bio": "", "blog_author_photo": "",
    "blog_author_avatar": "", "blog_author_icon": "", "blog_author_links": [],
    "blog_repository": "", "blog_giscus": {}, "blog_featured": [], "blog_utc_offset": 0,
}


def _default(config, name, value):
    if name not in config._raw_config and name not in config.overrides:
        setattr(config, name, value)


def _configure(app, config):
    """Padrões do blog; o que estiver no conf.py vale."""
    for name, value in {
        "blog_path": "blog", "blog_title": config.project, "blog_feed_fulltext": True,
        "post_redirect_refresh": 1, "post_auto_image": 0, "post_auto_excerpt": 2,
        "ogp_social_cards": {"enable": False}, "smartquotes": False,
        "myst_enable_extensions": ["colon_fence", "deflist", "html_image"],
    }.items():
        _default(config, name, value)
    _default(config, "blog_post_pattern", f"{config.blog_path}/*/*")
    _default(config, "ogp_site_url", config.blog_baseurl)
    config.html_static_path.insert(0, str(HERE / "static"))

    config.exclude_patterns += ["_build", "venv", ".venv", ".nox", ".claude", ".agents",
                                "CLAUDE.md", "AGENTS.md", "README.md", "Thumbs.db", ".DS_Store"]
    # Rascunhos não vão para o site. Para ver: SPHINX_DRAFTS=1
    if not os.environ.get("SPHINX_DRAFTS"):
        config.exclude_patterns.append("draft/**")

    # O ABlog só esconde das listas um post com data futura; aqui ele também não é gerado.
    # "Hoje" é calculado em blog_utc_offset, não no relógio da máquina que faz o deploy.
    if os.environ.get("SPHINX_FUTURE_POSTS"):
        ablog.blog.TOMORROW = ablog.blog.FUTURE
        return
    today = datetime.now(timezone(timedelta(hours=config.blog_utc_offset))).date()
    ablog.blog.TOMORROW = datetime.combine(today + timedelta(days=1), datetime.min.time())
    for post in sorted(Path(app.srcdir, config.blog_path).glob("*/*.md")):
        date = re.search(r'^date:\s*"?(\d{4}-\d{2}-\d{2})', post.read_text(encoding="utf-8"), re.M)
        if date and date.group(1) > today.isoformat():
            config.exclude_patterns.append(post.relative_to(app.srcdir).as_posix())


def _builder(app):
    config = app.config
    social_card.AVATAR = config.blog_author_avatar
    env = getattr(app.builder, "templates", None)
    if env is None or not hasattr(env, "environment"):
        return

    # O page.html do ABlog se põe na frente do tema e herda de layout.html, o que o Furo
    # recusa. Os templates do ABlog passam a ser só reserva, atrás dos do tema.
    ablog_templates = Path(ablog.blog.__file__).parent / "templates"
    for loader in list(env.loaders):
        if any(Path(p) == ablog_templates for p in getattr(loader, "searchpath", [])):
            env.loaders.remove(loader)
            env.loaders.append(loader)
    env.loaders.append(SphinxFileSystemLoader(HERE / "templates"))

    links = []
    for label, url in config.blog_author_links:
        slug = re.split(r"[^a-z]+", label.lower())[0]
        icon = LINK_ICONS.get(slug, slug)
        links.append({"label": label, "url": url, "slug": slug,
                      "icon": icon if icon in ("linkedin", "github", "resume", "award") else ""})

    def inline_file(path: str):
        return markupsafe.Markup(Path(app.srcdir, path).read_text(encoding="utf-8").strip())

    env.environment.globals.update(
        blog_author={"name": config.author, "roles": config.blog_author_roles, "bio": config.blog_author_bio,
                     "photo": config.blog_author_photo, "links": links},
        blog_title=config.blog_title,
        blog_feed_url=f"{config.blog_baseurl.rstrip('/')}/{config.blog_path}/atom.xml" if config.blog_baseurl else "",
        blog_featured=config.blog_featured,
        inline_file=inline_file,
    )

    # Acrescenta às sidebars do próprio tema, sem substituí-las.
    theme = tuple(getattr(app.builder.theme, "sidebar_templates", ()) or ())
    cut = next((i for i, name in enumerate(theme) if "scroll-end" in name), len(theme))
    path = config.blog_path
    for pattern, extra in {config.root_doc: "cneto_ext/author.html", "opensource": "cneto_ext/author.html",
                           path: "cneto_ext/filters.html", f"{path}/**": "cneto_ext/filters.html"}.items():
        config.html_sidebars.setdefault(pattern, [*theme[:cut], extra, *theme[cut:]])


def _page(app, pagename, templatename, context, doctree):
    """Por último: escreve home, listas e a navegação entre posts no corpo da página."""
    def render(template, **extra):
        return app.builder.templates.render(template, {**context, **extra})

    if app.builder.format != "html":
        return None
    feed = context.get("feed_path")
    if feed and app.config.blog_baseurl:
        context["metatags"] = context.get("metatags", "") + (
            f'<link rel="alternate" type="application/atom+xml" href="{context["pathto"](feed, 1)}/atom.xml" '
            f'title="{html.escape(str(context.get("feed_title", "")))}" />\n')

    if templatename in ("ablog/collection.html", "ablog/catalog.html"):
        context["body"] = render("cneto_ext/" + templatename.split("/")[1])
        return "page.html"
    if pagename == app.config.root_doc:
        context["body"] = render("cneto_ext/home.html")
    elif context.get("ablog") is not None and pagename in context["ablog"]:
        context["body"] += f'<div class="section ablog__blog_comments">{render("cneto_ext/postnavy.html")}</div>'
    return None


def _viewport(app, pagename, templatename, context, doctree):
    """O Sphinx já põe a meta viewport; o docutils acrescenta outra."""
    if context.get("metatags"):
        context["metatags"] = re.sub(r'<meta name="viewport"[^>]*>\n?', "", context["metatags"])


def _search_is_the_blog(app, pagename, templatename, context, doctree):
    """A lista do blog é a página de busca: o que aponta para ``search`` vai para lá."""
    pathto, blog = context["pathto"], app.config.blog_path
    context["pathto"] = lambda uri, *args, **kw: pathto(blog if uri == "search" else uri, *args, **kw)


def _finish(app, exception):
    if exception is not None or app.builder.format != "html":
        return
    # O Sphinx só gera o índice de busca com a página de busca; a página é apagada depois.
    shutil.rmtree(Path(app.outdir) / "search", ignore_errors=True)
    (Path(app.outdir) / "search.html").unlink(missing_ok=True)
    # O texto de cada post, que a busca da lista lê (post_filter.js).
    texts = {}
    for docname in sorted(app.env.found_docs):
        if not docname.startswith(f"{app.config.blog_path}/"):
            continue
        doctree = app.env.get_doctree(docname)
        for node in list(doctree.findall(lambda n: isinstance(n, (nodes.raw, nodes.comment)))):
            node.parent.remove(node)
        texts[docname] = " ".join(doctree.astext().split())
    (Path(app.outdir) / "blog-search.json").write_text(json.dumps(texts, ensure_ascii=False), encoding="utf-8")
    # O que a caixa do Ctrl+K mostra de cada post, do mais novo ao mais antigo (search_dialog.js).
    posts = [{"doc": post.docname, "url": app.builder.get_target_uri(post.docname), "title": post.title,
              "date": post.date.strftime("%b %d, %Y") if post.date else "",
              "tags": [str(tag) for tag in post.tags if len(tag)],
              "summary": post_list.description(app, post)} for post in ablog.blog.Blog(app).posts]
    (Path(app.outdir) / "blog-posts.json").write_text(json.dumps(posts, ensure_ascii=False), encoding="utf-8")


def setup(app):
    for name, value in OPTIONS.items():
        app.add_config_value(name, value, "html")
    app.connect("config-inited", _configure, priority=100)
    for name in REQUIRES:
        app.setup_extension(name)
    for name in MODULES:
        app.setup_extension(f"cneto_ext.{name}")
    app.connect("builder-inited", _builder, priority=900)
    app.connect("html-page-context", _search_is_the_blog, priority=200)
    app.connect("html-page-context", _viewport)
    app.connect("html-page-context", add_animation_js)
    app.connect("html-page-context", _page, priority=950)
    app.connect("build-finished", _finish)
    app.add_directive("animation", Animation)
    app.add_lexer("opensearch", OpenSearchLexer)
    app.add_lexer("prometheus", PrometheusLexer)
    app.add_lexer("promql", PromQLModifierLexer)
    app.add_css_file("cneto_ext.css")
    for script in ("post_filter.js", "search_dialog.js", "code_wrap.js", "references.js", "links.js"):
        app.add_js_file(script, loading_method="defer")
    return {"version": "0.0.1", "parallel_read_safe": True, "parallel_write_safe": True}
