"""Draw the social preview card (og:image) of every page.

LinkedIn, WhatsApp, Telegram and X show this 1200x630 PNG when a link is
shared. sphinxext-opengraph draws a generic card from the page text, which
puts the "Publication Date" line in the description and the Sphinx logo in the
corner. This extension draws its own card from the frontmatter instead:
category and tags as a kicker, the title (split at its colon into a title and
a subtitle), the description, and a footer with the author's photo, the site,
and the publish date.

It runs before sphinxext-opengraph on ``html-page-context`` and hands it the
image through the page's ``og:image`` field, so that extension still writes
every other tag and skips its own card.
"""
import hashlib
import re
from datetime import date
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from sphinx.application import Sphinx
from sphinx.util import logging

logger = logging.getLogger(__name__)

WIDTH, HEIGHT = 1200, 630
PAD_X = 84

BG_TOP = (13, 20, 36)
BG_BOTTOM = (22, 36, 64)
ACCENT = (88, 166, 255)
TITLE = (255, 255, 255)
SUBTITLE = (199, 215, 240)
TEXT = (160, 174, 196)
MUTED = (120, 136, 160)

AVATAR = "_static/profile-color-circle.png"
AUTHOR = "Carlos Neto"
SITE = "carlosneto.dev"
OUT_DIR = Path("_images/social_cards")

_POST_RE = re.compile(r"^blog/\d{4}/[^/]+$")
_TAG_RE = re.compile(r"<[^>]+>")
# Bump to redraw every card when the design changes.
VERSION = "1"


def _font_path() -> Path:
    # Roboto Flex ships with sphinxext-opengraph, so the build needs no extra font.
    import sphinxext.opengraph

    return Path(sphinxext.opengraph.__file__).parent / "_static" / "Roboto-Flex.ttf"


@lru_cache(maxsize=None)
def _font(size: int, weight: str = "Regular") -> ImageFont.FreeTypeFont:
    font = ImageFont.truetype(str(_font_path()), size)
    font.set_variation_by_name(weight)
    return font


def _wrap(draw, text, font, width, max_lines):
    """Split text into lines that fit width, with an ellipsis past max_lines."""
    words = text.split()
    lines, line = [], ""
    for i, word in enumerate(words):
        test = f"{line} {word}".strip()
        if draw.textlength(test, font=font) <= width:
            line = test
            continue
        if line:
            lines.append(line)
        line = word
        if len(lines) == max_lines:
            break
    else:
        if line:
            lines.append(line)
        return lines
    last = lines[max_lines - 1]
    while last and draw.textlength(last + "…", font=font) > width:
        last = last.rsplit(" ", 1)[0] if " " in last else last[:-1]
    lines[max_lines - 1] = last.rstrip(",.;:") + "…"
    return lines[:max_lines]


def _fit(draw, text, sizes, weight, width, max_lines):
    """The largest size in sizes whose wrap fits in max_lines without cutting."""
    for size in sizes:
        font = _font(size, weight)
        lines = _wrap(draw, text, font, width, max_lines + 1)
        if len(lines) <= max_lines:
            return font, lines
    font = _font(sizes[-1], weight)
    return font, _wrap(draw, text, font, width, max_lines)


def _background() -> Image.Image:
    img = Image.new("RGB", (WIDTH, HEIGHT), BG_TOP)
    draw = ImageDraw.Draw(img)
    for y in range(HEIGHT):
        t = y / (HEIGHT - 1)
        color = tuple(round(a + (b - a) * t) for a, b in zip(BG_TOP, BG_BOTTOM))
        draw.line([(0, y), (WIDTH, y)], fill=color)
    # Accent bar on the left edge.
    draw.rectangle([0, 0, 10, HEIGHT], fill=ACCENT)
    return img


def _avatar(srcdir: Path, size: int) -> Image.Image:
    photo = Image.open(srcdir / AVATAR).convert("RGBA")
    photo = photo.resize((size * 4, size * 4), Image.LANCZOS)
    mask = Image.new("L", photo.size, 0)
    ImageDraw.Draw(mask).ellipse([0, 0, photo.size[0] - 1, photo.size[1] - 1], fill=255)
    photo.putalpha(mask)
    return photo.resize((size, size), Image.LANCZOS)


def draw_card(srcdir: Path, title: str, description: str, kicker: str, date_text: str) -> Image.Image:
    img = _background()
    draw = ImageDraw.Draw(img)
    width = WIDTH - 2 * PAD_X

    # Footer first, so the text above knows where to stop.
    avatar_size = 76
    footer_y = HEIGHT - 64 - avatar_size
    img.paste(_avatar(srcdir, avatar_size), (PAD_X, footer_y), _avatar(srcdir, avatar_size))
    name_x = PAD_X + avatar_size + 22
    draw.text((name_x, footer_y + 8), AUTHOR, font=_font(30, "Bold"), fill=TITLE)
    meta = SITE + (f"  ·  {date_text}" if date_text else "")
    draw.text((name_x, footer_y + 46), meta, font=_font(24), fill=TEXT)
    draw.line([(PAD_X, footer_y - 34), (WIDTH - PAD_X, footer_y - 34)], fill=(48, 64, 92), width=2)
    bottom = footer_y - 34 - 28

    y = 66
    if kicker:
        draw.text((PAD_X, y), kicker.upper(), font=_font(24, "Bold"), fill=ACCENT)
        y += 54

    main, _, sub = title.partition(": ")
    font, lines = _fit(draw, main, (76, 68, 60, 54), "Bold", width, 2)
    for line in lines:
        draw.text((PAD_X, y), line, font=font, fill=TITLE)
        y += round(font.size * 1.15)

    if sub:
        y += 6
        font, lines = _fit(draw, sub, (40, 36, 32), "SemiBold", width, 2)
        for line in lines:
            draw.text((PAD_X, y), line, font=font, fill=SUBTITLE)
            y += round(font.size * 1.25)

    if description:
        y += 18
        font = _font(26)
        step = round(font.size * 1.4)
        room = max(0, (bottom - y) // step)
        if room:
            for line in _wrap(draw, description, font, width, min(room, 3)):
                draw.text((PAD_X, y), line, font=font, fill=TEXT)
                y += step

    return img


def _plain(text) -> str:
    return re.sub(r"\s+", " ", _TAG_RE.sub("", str(text or ""))).strip()


def _card_fields(app: Sphinx, pagename: str, context: dict):
    meta = context.get("meta") or {}
    title = _plain(context.get("title") or meta.get("title"))
    if not title:
        return None
    description = _plain(meta.get("description") or meta.get("og:description"))

    kicker, date_text = "", ""
    if _POST_RE.match(pagename):
        parts = []
        category = _plain(meta.get("category"))
        if category:
            parts.append(category)
        for tag in str(meta.get("tags") or "").split(","):
            tag = tag.strip().replace("-", " ")
            if tag and tag.lower() not in (p.lower() for p in parts):
                parts.append(tag)
        kicker = "  ·  ".join(parts[:4])
        raw = str(meta.get("date") or "").strip('"')
        try:
            date_text = date.fromisoformat(raw).strftime("%b %d, %Y")
        except ValueError:
            date_text = ""
    elif not description:
        # Pages without a description, such as the home page, get the site's tagline.
        description = _plain(getattr(app.config, "blog_feed_subtitle", ""))
    return title, description, kicker, date_text


def add_social_card(app: Sphinx, pagename, templatename, context, doctree):
    if app.builder.format != "html" or doctree is None:
        return
    meta = context.get("meta") or {}
    if "og:image" in meta:
        return
    fields = _card_fields(app, pagename, context)
    if not fields:
        return

    key = hashlib.sha1(("|".join(fields) + VERSION).encode()).hexdigest()[:8]
    relpath = OUT_DIR / f"{pagename.replace('/', '_')}_{key}.png"
    outpath = Path(app.outdir) / relpath
    if not outpath.exists():
        outpath.parent.mkdir(parents=True, exist_ok=True)
        try:
            draw_card(Path(app.srcdir), *fields).save(outpath, optimize=True)
        except OSError as err:
            logger.warning("social_card: %s: %s", pagename, err)
            return

    baseurl = (app.config.ogp_site_url or "").rstrip("/")
    title, description = fields[0], fields[1]
    # A copy, so the page's stored metadata stays untouched.
    context["meta"] = dict(meta)
    context["meta"]["og:image"] = f"{baseurl}/{relpath.as_posix()}"
    context["meta"]["og:image:alt"] = f"{title}. {description}".strip(". ") if description else title
    context["meta"]["og:image:width"] = str(WIDTH)
    context["meta"]["og:image:height"] = str(HEIGHT)
    context["metatags"] = context.get("metatags", "") + (
        '<meta name="twitter:card" content="summary_large_image" />\n'
    )


def setup(app: Sphinx):
    # Before sphinxext-opengraph (500), which reads og:image from the page fields.
    app.connect("html-page-context", add_social_card, priority=450)
    return {"parallel_read_safe": True, "parallel_write_safe": True}
