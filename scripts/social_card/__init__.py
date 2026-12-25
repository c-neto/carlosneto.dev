"""Draw the social preview card (og:image) of every page.

LinkedIn, WhatsApp, Telegram and X show this 1200x630 PNG when a link is
shared. sphinxext-opengraph draws a generic card from the page text, which
puts the "Publication Date" line in the description and the Sphinx logo in the
corner. This extension draws its own card from the frontmatter instead.

The card has a dark background with soft blue and violet glows and a faint dot
grid. The left column holds the category, the title (split at its colon into a
title and a subtitle), and the description. The right column holds the
author's photo in a gradient ring, with the name and the site under it. The
bottom row shows the tags as pills, and the publish date with the reading time.

It runs before sphinxext-opengraph on ``html-page-context`` and hands it the
image through the page's ``og:image`` field, so that extension still writes
every other tag and skips its own card.
"""
import hashlib
import math
import re
from datetime import date
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont
from sphinx.application import Sphinx
from sphinx.util import logging

logger = logging.getLogger(__name__)

WIDTH, HEIGHT = 1200, 630
PAD = 72
COLUMN = 720  # width of the text column

BG = (9, 13, 26)
BLUE = (64, 120, 192)  # the site's primary color (#4078c0)
CYAN = (88, 196, 255)
VIOLET = (139, 92, 246)
TITLE = (255, 255, 255)
SUBTITLE = (150, 205, 255)
TEXT = (168, 182, 204)
MUTED = (122, 138, 164)

AVATAR = "_static/profile-color-circle.png"
AUTHOR = "Carlos Neto"
SITE = "carlosneto.dev"
OUT_DIR = Path("_images/social_cards")
WORDS_PER_MINUTE = 200

_POST_RE = re.compile(r"^blog/\d{4}/[^/]+$")
_TAG_RE = re.compile(r"<[^>]+>")
# Bump to redraw every card when the design changes.
VERSION = "2"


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
    lines, line = [], ""
    for word in text.split():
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


def _glow(img, center, radius, color, alpha):
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    x, y = center
    ImageDraw.Draw(layer).ellipse([x - radius, y - radius, x + radius, y + radius], fill=color + (alpha,))
    img.alpha_composite(layer.filter(ImageFilter.GaussianBlur(radius * 0.45)))


@lru_cache(maxsize=1)
def _background() -> Image.Image:
    img = Image.new("RGBA", (WIDTH, HEIGHT), BG + (255,))
    _glow(img, (1010, 120), 330, BLUE, 150)
    _glow(img, (1150, 560), 240, VIOLET, 90)
    _glow(img, (40, 640), 260, BLUE, 60)

    # Dot grid, fading out toward the left so the text stays clean.
    dots = Image.new("RGBA", img.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(dots)
    for x in range(24, WIDTH, 28):
        alpha = round(10 + 34 * (x / WIDTH) ** 1.5)
        for y in range(24, HEIGHT, 28):
            draw.ellipse([x - 1.3, y - 1.3, x + 1.3, y + 1.3], fill=(200, 220, 255, alpha))
    img.alpha_composite(dots)

    # Gradient line along the top edge.
    line = Image.new("RGBA", (WIDTH, 6), (0, 0, 0, 0))
    ldraw = ImageDraw.Draw(line)
    for x in range(WIDTH):
        t = x / (WIDTH - 1)
        color = tuple(round(a + (b - a) * t) for a, b in zip(CYAN, VIOLET))
        ldraw.line([(x, 0), (x, 5)], fill=color + (255,))
    img.alpha_composite(line, (0, 0))
    return img


@lru_cache(maxsize=2)
def _avatar(srcdir: str, size: int) -> Image.Image:
    """The author's photo in a circle with a cyan-to-violet ring and a glow."""
    ring = 7
    gap = 6
    full = size + 2 * (ring + gap)
    scale = 4
    big = full * scale

    # Gradient ring, drawn large and scaled down for smooth edges.
    grad = Image.new("RGBA", (big, big))
    for i in range(big):
        t = i / (big - 1)
        color = tuple(round(a + (b - a) * t) for a, b in zip(CYAN, VIOLET))
        ImageDraw.Draw(grad).line([(0, i), (big, i)], fill=color + (255,))
    grad = grad.rotate(35, resample=Image.BICUBIC, expand=False)
    mask = Image.new("L", (big, big), 0)
    mdraw = ImageDraw.Draw(mask)
    mdraw.ellipse([0, 0, big - 1, big - 1], fill=255)
    inner = ring * scale
    mdraw.ellipse([inner, inner, big - 1 - inner, big - 1 - inner], fill=0)
    out = Image.new("RGBA", (big, big), (0, 0, 0, 0))
    out.paste(grad, (0, 0), mask)

    photo = Image.open(Path(srcdir) / AVATAR).convert("RGBA")
    inner_size = size * scale
    photo = photo.resize((inner_size, inner_size), Image.LANCZOS)
    pmask = Image.new("L", (inner_size, inner_size), 0)
    ImageDraw.Draw(pmask).ellipse([0, 0, inner_size - 1, inner_size - 1], fill=255)
    offset = (ring + gap) * scale
    out.paste(photo, (offset, offset), pmask)
    return out.resize((full, full), Image.LANCZOS)


def _pill(img, x, y, text, font):
    """A translucent pill, drawn on its own layer so its alpha blends."""
    pad_x, height = 16, 40
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    width = round(draw.textlength(text, font=font)) + 2 * pad_x
    draw.rounded_rectangle([x, y, x + width, y + height], radius=height // 2,
                           fill=(120, 170, 255, 28), outline=(120, 180, 255, 120), width=2)
    draw.text((x + pad_x, y + height / 2), text, font=font, fill=(196, 222, 255, 255), anchor="lm")
    img.alpha_composite(layer)
    return width


def draw_card(srcdir, title, description, category, tags, date_text, read_text) -> Image.Image:
    img = _background().copy()
    draw = ImageDraw.Draw(img)

    # Right column: photo, name, site.
    avatar = _avatar(str(srcdir), 220)
    ax = 1200 - PAD - avatar.width + 10
    ay = 96
    _glow(img, (ax + avatar.width // 2, ay + avatar.height // 2), avatar.width // 2 + 20, CYAN, 70)
    draw = ImageDraw.Draw(img)
    img.alpha_composite(avatar, (ax, ay))
    cx = ax + avatar.width // 2
    draw.text((cx, ay + avatar.height + 26), AUTHOR, font=_font(30, "Bold"), fill=TITLE, anchor="mt")
    draw.text((cx, ay + avatar.height + 66), SITE, font=_font(23, "Medium"), fill=MUTED, anchor="mt")

    # Bottom row: tags on the left, date and reading time on the right.
    row_y = HEIGHT - PAD - 40
    x = PAD
    pill_font = _font(21, "SemiBold")
    for tag in tags:
        text = "#" + tag
        if x + draw.textlength(text, font=pill_font) + 32 > PAD + COLUMN:
            break
        x += _pill(img, x, row_y, text, pill_font) + 10
    meta = "  ·  ".join(p for p in (date_text, read_text) if p)
    if meta:
        draw.text((WIDTH - PAD, row_y + 20), meta, font=_font(23, "Medium"), fill=TEXT, anchor="rm")
    bottom = row_y - 30

    # Left column: category, title, subtitle, description.
    y = 64
    if category:
        font = _font(22, "Bold")
        draw.rounded_rectangle([PAD, y + 4, PAD + 6, y + 26], radius=3, fill=CYAN)
        draw.text((PAD + 18, y), category.upper(), font=font, fill=CYAN)
        y += 52
    else:
        y += 20

    main, _, sub = title.partition(": ")
    font, lines = _fit(draw, main, (84, 76, 68, 60, 54), "ExtraBold", COLUMN, 2 if sub else 3)
    for line in lines:
        draw.text((PAD, y), line, font=font, fill=TITLE)
        y += round(font.size * 1.12)

    if sub:
        y += 8
        font, lines = _fit(draw, sub, (38, 34, 31, 28), "SemiBold", COLUMN, 2)
        for line in lines:
            draw.text((PAD, y), line, font=font, fill=SUBTITLE)
            y += round(font.size * 1.25)

    if description:
        y += 16
        font = _font(24)
        step = round(font.size * 1.42)
        room = max(0, (bottom - y) // step)
        for line in _wrap(draw, description, font, COLUMN, min(room, 3)) if room else []:
            draw.text((PAD, y), line, font=font, fill=TEXT)
            y += step

    return img.convert("RGB")


def _plain(text) -> str:
    return re.sub(r"\s+", " ", _TAG_RE.sub("", str(text or ""))).strip()


def _card_fields(app: Sphinx, pagename: str, context: dict, doctree):
    meta = context.get("meta") or {}
    title = _plain(context.get("title") or meta.get("title"))
    if not title:
        return None
    description = _plain(meta.get("description") or meta.get("og:description"))

    category, tags, date_text, read_text = "", (), "", ""
    if _POST_RE.match(pagename):
        category = _plain(meta.get("category"))
        tags = tuple(
            t.strip() for t in str(meta.get("tags") or "").split(",")
            if t.strip() and t.strip().lower() != category.lower()
        )
        raw = str(meta.get("date") or "").strip('"')
        try:
            date_text = date.fromisoformat(raw).strftime("%b %d, %Y")
        except ValueError:
            date_text = ""
        words = len(doctree.astext().split())
        read_text = f"{max(1, math.ceil(words / WORDS_PER_MINUTE))} min read"
    elif not description:
        # Pages without a description, such as the home page, get the site's tagline.
        description = _plain(getattr(app.config, "blog_feed_subtitle", ""))
    return title, description, category, tags, date_text, read_text


def add_social_card(app: Sphinx, pagename, templatename, context, doctree):
    if app.builder.format != "html" or doctree is None:
        return
    meta = context.get("meta") or {}
    if "og:image" in meta:
        return
    fields = _card_fields(app, pagename, context, doctree)
    if not fields:
        return

    key = hashlib.sha1((repr(fields) + VERSION).encode()).hexdigest()[:8]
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
