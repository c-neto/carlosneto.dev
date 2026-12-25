"""Draw the social preview card (og:image) of every page, posts and lists alike.

LinkedIn, WhatsApp, Telegram and X show this 1200x630 PNG when a link is
shared. Every page gets one card in the same editorial layout: an off-white
background, a header with the author's photo, name and site and a kicker on
the right, a black rule, the title, and a hairline rule above a footer line.
The only color is the site's teal, on the kicker.

Pages with a source document (posts, the home page) get the card through the
page's ``og:image`` field, so sphinxext-opengraph still writes every other tag
and skips its own card. A post's card shows its category, the title (split at
its colon into a title and a subtitle), the description, the publish date,
the reading time, and the tags.

The list pages ABlog generates (All Posts, tag and category pages, the tag and
category indexes) have no source document, and sphinxext-opengraph writes no
tags for them at all. This extension writes their tags itself. Their card
lists the newest posts with their full titles (a tag page also names the tags
those posts share most), and an index shows its tags or categories as pills,
the most used larger and filled. No title or tag is ever cut: the font
shrinks, the text wraps, or a whole list item is left out. The
tag filter's addresses (/blog/tag/?tags=a,b) share the HTML of /blog/tag/, so
they show the tag index card.
"""
import hashlib
import html
import math
import re
from datetime import date
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from sphinx.application import Sphinx
from sphinx.util import logging

logger = logging.getLogger(__name__)

WIDTH, HEIGHT = 1200, 630
PAD = 72

PAPER = (250, 249, 246)
INK = (20, 20, 20)
BODY = (64, 64, 64)
MUTED = (118, 118, 118)
RULE = (214, 210, 202)
ACCENT = (10, 125, 145)  # the theme's primary teal (#0a7d91)

AVATAR = "_static/profile-color-circle.png"
AUTHOR = "Carlos Neto"
SITE = "carlosneto.dev"
OUT_DIR = Path("_images/social_cards")
WORDS_PER_MINUTE = 200

_POST_RE = re.compile(r"^blog/\d{4}/[^/]+$")
_TAG_RE = re.compile(r"<[^>]+>")
# Bump to redraw every card when the design changes.
VERSION = "4"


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


@lru_cache(maxsize=2)
def _avatar(srcdir: str, size: int) -> Image.Image:
    scale = 4
    photo = Image.open(Path(srcdir) / AVATAR).convert("RGBA")
    photo = photo.resize((size * scale, size * scale), Image.LANCZOS)
    mask = Image.new("L", photo.size, 0)
    ImageDraw.Draw(mask).ellipse([0, 0, photo.size[0] - 1, photo.size[1] - 1], fill=255)
    photo.putalpha(mask)
    return photo.resize((size, size), Image.LANCZOS)


def _fit_list(draw, names, sizes, weight, width):
    """The largest font for a comma-separated list, dropping names from the
    end (never cutting one) when even the smallest size is too wide."""
    names = list(names)
    while names:
        text = ", ".join(names)
        for size in sizes:
            font = _font(size, weight)
            if draw.textlength(text, font=font) <= width:
                return text, font
        names.pop()
    return "", _font(sizes[-1], weight)


def _chips(draw, chips, x0, y0, width, bottom):
    """Tags as outlined pills, flowing left to right, the three most used
    larger and filled. Each row is laid out first, so its pills share one
    center line. A pill that doesn't fit is left out, never cut."""
    pills = []
    for rank, (name, count) in enumerate(chips):
        size = 30 if rank < 3 else 25
        font, font_n = _font(size, "SemiBold"), _font(round(size * 0.8))
        pad_x, gap = round(size * 0.62), round(size * 0.4)
        w = round(draw.textlength(name, font=font) + gap + draw.textlength(str(count), font=font_n)) + 2 * pad_x
        pills.append((name, str(count), font, font_n, pad_x, gap, w, round(size * 1.75), rank < 3))

    rows, row, x = [], [], 0
    for pill in pills:
        w = pill[6]
        if row and x + w > width:
            rows.append(row)
            row, x = [], 0
        if w <= width:
            row.append(pill)
            x += w + 12
    if row:
        rows.append(row)

    y = y0
    for row in rows:
        row_h = max(p[7] for p in row)
        if y + row_h > bottom:
            break
        x = x0
        mid = y + row_h / 2
        for name, number, font, font_n, pad_x, gap, w, h, top in row:
            box = [x, mid - h / 2, x + w, mid + h / 2]
            draw.rounded_rectangle(box, radius=h // 2, fill=INK if top else PAPER,
                                   outline=INK if top else (176, 171, 162), width=2)
            draw.text((x + pad_x, mid), name, font=font, fill=PAPER if top else INK, anchor="lm")
            nx = x + pad_x + draw.textlength(name, font=font) + gap
            draw.text((nx, mid), number, font=font_n, fill=(200, 200, 196) if top else MUTED, anchor="lm")
            x += w + 12
        y += row_h + 14


def draw_card(srcdir, kicker, title, description, items, footer_left, footer_right, chips=()) -> Image.Image:
    """The card. items is a list of (left, right) rows, such as dated post
    titles, and chips a list of (tag, count) pills. Titles are never cut: the
    font shrinks and the text wraps instead."""
    img = Image.new("RGB", (WIDTH, HEIGHT), PAPER)
    draw = ImageDraw.Draw(img)
    width = WIDTH - 2 * PAD

    # Header: photo, name, site, and the kicker on the right.
    avatar = _avatar(str(srcdir), 48)
    img.paste(avatar, (PAD, 58), avatar)
    draw.text((PAD + 64, 82), AUTHOR, font=_font(26, "SemiBold"), fill=INK, anchor="lm")
    name_end = PAD + 64 + draw.textlength(AUTHOR, font=_font(26, "SemiBold"))
    draw.text((name_end + 14, 82), SITE, font=_font(26), fill=MUTED, anchor="lm")
    if kicker:
        draw.text((WIDTH - PAD, 82), kicker.upper(), font=_font(22, "Bold"), fill=ACCENT, anchor="rm")
    draw.rectangle([PAD, 126, WIDTH - PAD, 129], fill=INK)

    # Footer: hairline, then one line on each side. The right side is a list
    # (tags) that loses names from its end rather than cutting one.
    footer_y = HEIGHT - 66
    draw.line([(PAD, footer_y - 34), (WIDTH - PAD, footer_y - 34)], fill=RULE, width=2)
    if footer_left:
        draw.text((PAD, footer_y), footer_left, font=_font(24, "Medium"), fill=BODY, anchor="lm")
    if footer_right:
        left_w = draw.textlength(footer_left or "", font=_font(24, "Medium"))
        text, font = _fit_list(draw, footer_right.split(", "), (24, 22, 20), "Regular", width - left_w - 40)
        draw.text((WIDTH - PAD, footer_y), text, font=font, fill=MUTED, anchor="rm")
    bottom = footer_y - 34 - 24

    # Title, split at its colon into a title and a subtitle.
    y = 162
    main, _, sub = title.partition(": ")
    font, lines = _fit(draw, main, (76, 68, 60, 54, 48, 44), "Bold", width, 2 if sub else 3)
    for line in lines:
        draw.text((PAD, y), line, font=font, fill=INK)
        y += round(font.size * 1.12)
    if sub:
        y += 6
        font, lines = _fit(draw, sub, (38, 34, 31, 28, 26), "Regular", width, 3)
        for line in lines:
            draw.text((PAD, y), line, font=font, fill=BODY)
            y += round(font.size * 1.28)

    y += 22
    if chips:
        # A one-line lead, then the tags as pills.
        if description:
            font = _font(27)
            draw.text((PAD, y), description, font=font, fill=BODY)
            y += round(font.size * 1.42) + 14
        _chips(draw, chips, PAD, y, width, bottom)
    elif items:
        # Full post titles, all in one font size: the largest that fits every
        # title on one line, or else the smallest, wrapping the long ones.
        font_r = _font(23)
        rooms = [width - (draw.textlength(r, font=font_r) if r else 0) - 32 for _, r in items]
        size = 20
        for candidate in (27, 25, 23, 21):
            font = _font(candidate, "Medium")
            if all(draw.textlength(left, font=font) <= room for (left, _), room in zip(items, rooms)):
                size = candidate
                break
        font_l = _font(size, "Medium")
        for (left, right), room in zip(items, rooms):
            lines = _wrap(draw, left, font_l, room, 3)
            step = round(font_l.size * 1.3)
            if y + step * len(lines) > bottom:
                break
            if right:
                draw.text((WIDTH - PAD, y + 3), right, font=font_r, fill=MUTED, anchor="ra")
            for line in lines:
                draw.text((PAD, y), line, font=font_l, fill=INK)
                y += step
            y += 44 - step
    elif description:
        font = _font(27)
        step = round(font.size * 1.42)
        room = max(0, (bottom - y) // step)
        for line in _wrap(draw, description, font, width, min(room, 3)) if room else []:
            draw.text((PAD, y), line, font=font, fill=BODY)
            y += step

    return img


def _plain(text) -> str:
    return re.sub(r"\s+", " ", _TAG_RE.sub("", html.unescape(str(text or "")))).strip()


def _short(title: str) -> str:
    return _plain(title).partition(": ")[0]


def _join(names) -> str:
    names = list(names)
    if len(names) < 3:
        return " and ".join(names)
    return ", ".join(names[:-1]) + ", and " + names[-1]


def _plural(n: int, word: str) -> str:
    if n == 1:
        return f"{n} {word}"
    return f"{n} {word[:-1]}ies" if word.endswith("y") else f"{n} {word}s"


def _post_card(meta, doctree):
    """Card fields of a post: kicker, description, footer left and right."""
    category = _plain(meta.get("category"))
    tags = [t.strip() for t in str(meta.get("tags") or "").split(",") if t.strip()]
    raw = str(meta.get("date") or "").strip('"')
    try:
        when = date.fromisoformat(raw).strftime("%b %d, %Y")
    except ValueError:
        when = ""
    words = len(doctree.astext().split())
    read = f"{max(1, math.ceil(words / WORDS_PER_MINUTE))} min read"
    left = "  ·  ".join(p for p in (when, read) if p)
    return category, left, ", ".join(tags)


def _collection_card(app, pagename, context):
    """(heading, description, card fields) of an ABlog list page, or None."""
    collection = context.get("collection")
    catalog = context.get("catalog")
    title = _plain(context.get("title"))
    if pagename.endswith("/drafts") or not (collection or catalog):
        return None

    if collection is not None:
        posts = [p for p in collection if getattr(p, "published", True)]
        posts.sort(key=lambda p: p.date or date.min, reverse=True)
        name = _plain(str(collection)) if pagename != app.config.blog_path else ""
        related = ""
        if "/tag/" in f"/{pagename}/" and name:
            kicker, heading = "Tag", name
            what = f"tagged {name}"
            # The tags these posts share most, after the page's own.
            counts = {}
            for post in posts:
                for tag in getattr(post, "tags", []):
                    tag = _plain(str(tag))
                    if tag != name:
                        counts[tag] = counts.get(tag, 0) + 1
            related = ", ".join(sorted(counts, key=lambda t: (-counts[t], t))[:4])
        elif "/category/" in f"/{pagename}/" and name:
            kicker, heading = "Category", name
            what = f"in {name}"
        elif re.match(r"^blog/\d{4}$", pagename) and name:
            kicker, heading = "Archive", title or name
            what = f"from {name}"
        else:
            kicker, heading, what = "Blog", title or "All Posts", ""
        items = [(_plain(p.title), p.date.strftime("%b %Y") if p.date else "") for p in posts[:4]]
        names = _join(_short(p.title) for p in posts[:3])
        description = f"{_plural(len(posts), 'post')} {what}".strip()
        description += f", including {names}." if names else "."
        footer = _plural(len(posts), "post") + (" · newest first" if posts and not related else "")
        return heading, description, (kicker, heading, "", items, footer, related)

    # Only published posts count, not the ones scheduled for later.
    groups = [(_plain(str(c)), sum(1 for p in c if getattr(p, "published", True))) for c in catalog]
    groups = sorted((g for g in groups if g[1]), key=lambda g: (-g[1], g[0]))
    is_tags = "tag" in pagename.rsplit("/", 1)[-1]
    heading = "Tags" if is_tags else title or "Categories"
    if is_tags:
        lead = "Pick two or more to filter the posts."
        description = "Combine tags to filter the posts, such as " + _join(
            name for name, _ in groups[:3]) + "."
    else:
        lead = "The posts grouped by subject."
        description = _join(name for name, _ in groups) + "."
    footer = _plural(len(groups), "tag" if is_tags else "category")
    return heading, description, ("Blog", heading, lead, [], footer, "", tuple(groups))


def _save(app, pagename, fields) -> str:
    """Draw the card once and return its absolute URL."""
    key = hashlib.sha1((repr(fields) + VERSION).encode()).hexdigest()[:8]
    relpath = OUT_DIR / f"{pagename.replace('/', '_')}_{key}.png"
    outpath = Path(app.outdir) / relpath
    if not outpath.exists():
        outpath.parent.mkdir(parents=True, exist_ok=True)
        draw_card(Path(app.srcdir), *fields).save(outpath, optimize=True)
    baseurl = (app.config.ogp_site_url or "").rstrip("/")
    return f"{baseurl}/{relpath.as_posix()}"


def _tag(prop: str, content: str, kind: str = "property") -> str:
    return f'<meta {kind}="{prop}" content="{html.escape(content, quote=True)}" />\n'


def add_social_card(app: Sphinx, pagename, templatename, context, doctree):
    if app.builder.format != "html" or "redirect" in context:
        return
    meta = context.get("meta") or {}
    if "og:image" in meta:
        return

    try:
        if doctree is not None:
            title = _plain(context.get("title") or meta.get("title"))
            if not title:
                return
            description = _plain(meta.get("description") or meta.get("og:description"))
            if _POST_RE.match(pagename):
                kicker, left, right = _post_card(meta, doctree)
            else:
                kicker, left, right = "", "", ""
                description = description or _plain(getattr(app.config, "blog_feed_subtitle", ""))
            url = _save(app, pagename, (kicker, title, description, [], left, right))
            # A copy, so the page's stored metadata stays untouched.
            context["meta"] = dict(meta)
            context["meta"]["og:image"] = url
            context["meta"]["og:image:alt"] = f"{title}. {description}".strip(". ") if description else title
            context["meta"]["og:image:width"] = str(WIDTH)
            context["meta"]["og:image:height"] = str(HEIGHT)
            context["metatags"] = context.get("metatags", "") + _tag(
                "twitter:card", "summary_large_image", "name")
            return

        card = _collection_card(app, pagename, context)
        if not card:
            return
        heading, description, fields = card
        url = _save(app, pagename, fields)
    except OSError as err:
        logger.warning("social_card: %s: %s", pagename, err)
        return

    # sphinxext-opengraph writes nothing for pages without a doctree.
    site = (app.config.ogp_site_url or "").rstrip("/")
    page_title = f"{heading} · {app.config.project}"
    context["metatags"] = context.get("metatags", "") + "".join([
        _tag("og:title", page_title),
        _tag("og:type", "website"),
        _tag("og:url", f"{site}/{app.builder.get_target_uri(pagename)}"),
        _tag("og:site_name", app.config.project),
        _tag("og:description", description),
        _tag("og:image", url),
        _tag("og:image:width", str(WIDTH)),
        _tag("og:image:height", str(HEIGHT)),
        _tag("og:image:alt", f"{heading}. {description}"),
        _tag("description", description, "name"),
        _tag("twitter:card", "summary_large_image", "name"),
    ])


def setup(app: Sphinx):
    # Before sphinxext-opengraph (500), which reads og:image from the page fields.
    app.connect("html-page-context", add_social_card, priority=450)
    return {"parallel_read_safe": True, "parallel_write_safe": True}
