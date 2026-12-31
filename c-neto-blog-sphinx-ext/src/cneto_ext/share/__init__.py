"""The dropdown buttons of the post header, and the "Share" one.

``menu`` renders a pill button that opens a small list, used by "Share" (here)
and by "AI TL;DR" (``tldr_ai``). "Share" lists LinkedIn, WhatsApp, Telegram and
a button that copies the post URL. _static/share.js opens the menus. The
``post_header`` extension places both buttons next to the publish date.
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


def menu(button: str, items: list) -> str:
    """A pill button that opens a list of items."""
    return (
        '<span class="aor-menu">'
        f'<button type="button" class="aor-menu__btn" aria-haspopup="menu" aria-expanded="false">{button}</button>'
        f'<span class="aor-menu__panel" role="menu" hidden>{"".join(items)}</span>'
        "</span>"
    )


def link_item(href: str, icon: str, label: str) -> str:
    return (
        f'<a class="aor-menu__item" role="menuitem" href="{html.escape(href)}" target="_blank" rel="noopener">'
        f"{icon}<span>{label}</span></a>"
    )


def add_share(app: Sphinx, pagename, templatename, context, doctree):
    """Leave the share button in ``context["aor_share"]`` for post_header."""
    if not _POST_RE.match(pagename):
        return

    baseurl = (app.config.blog_baseurl or "").rstrip("/")
    url = f"{baseurl}/{app.builder.get_target_uri(pagename)}"
    title = html.unescape(_TAG_RE.sub("", context.get("title", ""))).strip()

    items = [link_item(href, ICONS[icon], label) for icon, label, href in _networks(url, title)]
    items.append(
        f'<button type="button" class="aor-menu__item aor-menu__copy" role="menuitem" data-url="{html.escape(url)}">'
        f'{ICONS["link"]}{ICONS["check"]}<span>Copy link</span></button>'
    )
    context["aor_share"] = menu(f'{ICONS["share-nodes"]}<span>Share</span>', items)


def setup(app: Sphinx):
    # Before post_header (600), which places the button in the header.
    app.connect("html-page-context", add_share, priority=550)
    app.add_js_file("share.js", loading_method="defer")
    return {"parallel_read_safe": True, "parallel_write_safe": True}
