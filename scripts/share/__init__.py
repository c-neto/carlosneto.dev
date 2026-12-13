"""Add a "Share" row to the header of every blog post.

The row follows the structure of the AI TL;DR row (``tldr_ai``): a bold label,
a short line, and a pill button. The single "Share" pill opens a small menu
with LinkedIn, WhatsApp, Telegram, and a button that copies the post URL.
_static/share.js opens the menu; the links work without it. The
``post_header`` extension places the row under the AI TL;DR buttons.
"""
import html
import re
from urllib.parse import quote, urlencode

from sphinx.application import Sphinx

from .icons import ICONS

_POST_RE = re.compile(r"^blog/\d{4}/[^/]+$")
_TAG_RE = re.compile(r"<[^>]+>")


def _networks(url: str, title: str) -> list:
    """Return (icon, label, share URL) for each network in the menu."""
    return [
        ("linkedin", "LinkedIn", "https://www.linkedin.com/sharing/share-offsite/?" + urlencode({"url": url})),
        ("whatsapp", "WhatsApp", "https://wa.me/?" + urlencode({"text": f"{title} {url}"}, quote_via=quote)),
        ("telegram", "Telegram", "https://t.me/share/url?" + urlencode({"url": url, "text": title}, quote_via=quote)),
    ]


def add_share(app: Sphinx, pagename, templatename, context, doctree):
    """Leave the share row in ``context["aor_share"]`` for post_header."""
    if not _POST_RE.match(pagename):
        return

    baseurl = (app.config.blog_baseurl or "").rstrip("/")
    url = f"{baseurl}/{app.builder.get_target_uri(pagename)}"
    title = html.unescape(_TAG_RE.sub("", context.get("title", ""))).strip()

    items = [
        f'<a class="aor-share__item" role="menuitem" href="{html.escape(href)}" target="_blank" rel="noopener">'
        f"{ICONS[icon]}<span>{label}</span></a>"
        for icon, label, href in _networks(url, title)
    ]
    items.append(
        '<button type="button" class="aor-share__item aor-share__copy" role="menuitem">'
        f'{ICONS["link"]}{ICONS["check"]}<span>Copy link</span></button>'
    )

    context["aor_share"] = (
        f'<div class="aor-tldr aor-share" data-url="{html.escape(url)}">'
        '<span class="aor-tldr__copy"><strong>Share</strong>'
        "<span>Found it useful? Send this post to someone:</span></span>"
        '<span class="aor-share__anchor">'
        '<button type="button" class="aor-tldr__btn aor-share__btn" aria-haspopup="menu" aria-expanded="false">'
        f'{ICONS["share-nodes"]}<span>Share</span></button>'
        f'<span class="aor-share__menu" role="menu" hidden>{"".join(items)}</span>'
        "</span>"
        "</div>"
    )


def setup(app: Sphinx):
    # Before post_header (600), which places the row in the header.
    app.connect("html-page-context", add_share, priority=550)
    app.add_js_file("share.js", loading_method="defer")
    return {"parallel_read_safe": True, "parallel_write_safe": True}
