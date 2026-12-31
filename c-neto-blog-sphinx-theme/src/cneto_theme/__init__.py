"""Tema Sphinx enxuto para blogs com ABlog. Herda do "basic"."""
from pathlib import Path

from docutils import nodes
from sphinx import addnodes


def _defaults(app, config):
    if "html_permalinks_icon" not in config._raw_config:
        config.html_permalinks_icon = "#"


def _table_class(app, doctree, docname):
    for table in doctree.findall(nodes.table):
        table["classes"].append("table")


def _nav(app, pagename, templatename, context, doctree):
    """O menu do topo são as páginas do toctree da página inicial."""
    root = app.config.root_doc
    entries = [e for node in app.env.tocs.get(root, nodes.bullet_list()).findall(addnodes.toctree)
               for e in node["entries"]]
    context["cneto_nav"] = [(title or app.env.titles[doc].astext(), doc)
                            for title, doc in entries if doc in app.env.titles]


def _icons(app):
    if str(app.builder.theme_options.get("show_icons", "")).lower() not in ("true", "1"):
        app.add_css_file("no-icons.css", priority=900)


def setup(app):
    app.add_html_theme("cneto", str(Path(__file__).parent))
    app.connect("config-inited", _defaults)
    app.connect("builder-inited", _icons)
    app.connect("doctree-resolved", _table_class)
    app.connect("html-page-context", _nav)
    app.add_js_file("theme.js", loading_method="defer")
    return {"parallel_read_safe": True, "parallel_write_safe": True}
