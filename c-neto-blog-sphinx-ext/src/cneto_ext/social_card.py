"""Draw the social preview card (og:image) of every page, posts and lists alike.

LinkedIn, WhatsApp, Telegram and X show this 1200x630 PNG when a link is
shared. Every card is white, with the author's photo, name and site at the
bottom.

The home card introduces the author with a large photo.

A post or a page shows its title and its teaser, the `card` line of its front
matter (a post without one shows its first paragraph). A post's title is split
at its colon into a title and a subtitle, and its date and reading time go in
the footer.

A list of posts looks like the site: "Blog" (or "Blog posts filtered by tags"), the number of posts, the selected
tags or year as chips, and the newest matching posts. An index (tags, years,
authors) shows every entry as a chip with its number of posts. Everything comes
from the posts themselves, so there is nothing to maintain by hand.

The list pages have no source document, so this extension writes their tags
itself. A link that filters by two or more tags needs its own address to have
its own card, because the sites that preview links run no JavaScript. For every
combination of tags that some post has, the build writes a tiny page at
/blog/tags/<a>+<b>/ with the card, which sends the reader on to the filtered
list. _static/post_filter.js shows that address while the filter is on.
"""
import hashlib
import html
import math
import re
from datetime import date
from functools import lru_cache
from itertools import combinations
from pathlib import Path

from ablog.blog import Blog
from docutils import nodes
from PIL import Image, ImageDraw, ImageFont
from sphinx.application import Sphinx
from sphinx.util import logging

logger = logging.getLogger(__name__)

WIDTH, HEIGHT = 1200, 630
PAD = 48
PHOTO = 120  # the author's photo in the footer

# (title, subtitle, text) font sizes, from the largest.
POST_SIZES = ((76, 42, 40), (72, 40, 37), (68, 38, 35), (64, 36, 33), (60, 34, 31),
              (56, 33, 29), (52, 31, 27), (48, 30, 26), (44, 28, 25))
# A card with a teaser line, which stands out.
TEASER_SIZES = ((76, 38, 60), (72, 36, 56), (64, 34, 52), (58, 32, 48), (52, 30, 44),
                (48, 28, 40), (44, 28, 36))

PAPER = (255, 255, 255)
INK = (17, 17, 17)
BODY = (64, 64, 64)
MUTED = (115, 115, 115)
LINE = (224, 224, 224)
PRIMARY = (10, 125, 145)  # the site's selected chip

AVATAR = ""  # blog_author_avatar, preenchido pelo __init__
OUT_DIR = Path("_images/social_cards")
WORDS_PER_MINUTE = 200

_POST_RE = re.compile(r"^blog/\d{4}/[^/]+$")
_TAG_RE = re.compile(r"<[^>]+>")
# Bump to redraw every card when the design changes.
VERSION = "15"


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


@lru_cache(maxsize=2)
def _avatar(srcdir: str, size: int) -> Image.Image:
    scale = 4
    photo = Image.open(Path(srcdir) / AVATAR).convert("RGBA")
    photo = photo.resize((size * scale, size * scale), Image.LANCZOS)
    mask = Image.new("L", photo.size, 0)
    ImageDraw.Draw(mask).ellipse([0, 0, photo.size[0] - 1, photo.size[1] - 1], fill=255)
    photo.putalpha(mask)
    return photo.resize((size, size), Image.LANCZOS)


def _layout(draw, title, subtitle, text, width, sizes, color):
    """The card's text as (lines, font, color, line height, gap above) blocks,
    and the height they take."""
    title_size, sub_size, text_size = sizes
    blocks = []
    for value, size, weight, color, leading, gap in (
        (title, title_size, "SemiBold", INK, 1.12, 0),
        (subtitle, sub_size, "Regular", MUTED, 1.3, 12),
        (text, text_size, "Regular", color, 1.34, 34),
    ):
        if value:
            font = _font(size, weight)
            lines = _wrap(draw, value, font, width, 99)
            # A slightly smaller subtitle beats a lone word on a second line.
            if color == MUTED and len(lines) > 1:
                for smaller in range(size - 1, 29, -1):
                    if draw.textlength(value, font=_font(smaller, weight)) <= width:
                        font, lines, size = _font(smaller, weight), [value], smaller
                        break
            blocks.append([lines, font, color, round(size * leading), gap])
    return blocks, sum(len(b[0]) * b[3] + b[4] for b in blocks)


def _footer(img, draw, srcdir, author, site, note=""):
    top = HEIGHT - PAD - PHOTO
    mid = top + PHOTO // 2
    avatar = _avatar(str(srcdir), PHOTO)
    img.paste(avatar, (PAD, top), avatar)
    x = PAD + PHOTO + 28
    draw.text((x, mid - 19), author, font=_font(36, "SemiBold"), fill=INK, anchor="lm")
    draw.text((x, mid + 23), site, font=_font(28), fill=MUTED, anchor="lm")
    if note:
        draw.text((WIDTH - PAD, mid + 23), note, font=_font(28), fill=MUTED, anchor="rm")


def draw_card(srcdir, author, site, title, subtitle="", note="", text="", teaser=False) -> Image.Image:
    """The card of a post or a page. The fonts are the largest of a scale that
    fit the room above the footer. A text that doesn't fit even at the smallest
    size ends in an ellipsis."""
    img = Image.new("RGB", (WIDTH, HEIGHT), PAPER)
    draw = ImageDraw.Draw(img)
    width = WIDTH - 2 * PAD
    room = HEIGHT - PAD - PHOTO - 24 - PAD

    for sizes in (TEASER_SIZES if teaser else POST_SIZES):
        blocks, height = _layout(draw, title, subtitle, text, width, sizes, INK if teaser else BODY)
        if height <= room and len(blocks[0][0]) <= 3:
            break
    else:
        if text:
            body = blocks[-1]
            keep = max(1, (room - (height - len(body[0]) * body[3])) // body[3])
            body[0] = _wrap(draw, text, body[1], width, keep)

    y = PAD
    for lines, font, color, step, gap in blocks:
        y += gap
        for line in lines:
            draw.text((PAD, y), line, font=font, fill=color)
            y += step

    _footer(img, draw, srcdir, author, site, note)
    return img


def draw_home_card(srcdir, author, site, teaser, topics) -> Image.Image:
    """The home card introduces the author: a large photo beside the name, the
    home page's teaser, the blog's topics and the site."""
    img = Image.new("RGB", (WIDTH, HEIGHT), PAPER)
    draw = ImageDraw.Draw(img)
    size = 400
    avatar = _avatar(str(srcdir), size)
    img.paste(avatar, (PAD + 16, (HEIGHT - size) // 2), avatar)
    x = PAD + 16 + size + 64
    width = WIDTH - PAD - x

    blocks = []
    for value, font_size, weight, color, gap in (
        (author, 88, "SemiBold", INK, 0),
        (teaser, 48, "Regular", INK, 20),
        (topics, 28, "Regular", MUTED, 28),
        (site, 28, "Medium", PRIMARY, 40),
    ):
        if value:
            font = _font(font_size, weight)
            while draw.textlength(value, font=font) > width and font_size > 64:
                font_size -= 2  # only the large name shrinks to stay on one line
                font = _font(font_size, weight)
            blocks.append((_wrap(draw, value, font, width, 3), font, color, round(font_size * 1.35), gap))

    y = (HEIGHT - sum(len(lines) * step + gap for lines, _, _, step, gap in blocks)) // 2
    for lines, font, color, step, gap in blocks:
        y += gap
        for line in lines:
            draw.text((x, y), line, font=font, fill=color)
            y += step
    return img


def _chip(draw, x, y, name, count, size, paint=True):
    """A chip as on the site: filled with a cross when selected (count is None),
    outlined with its number of posts otherwise. Returns its width."""
    font, small = _font(size, "Medium"), _font(round(size * 0.8))
    height, pad = round(size * 1.9), round(size * 0.7)
    selected = count is None
    extra = round(size * 0.5) if selected else draw.textlength(str(count), font=small)
    width = round(draw.textlength(name, font=font) + extra + pad * 2 + size * 0.4)
    if not paint:
        return width
    mid = y + height / 2
    draw.rounded_rectangle([x, y, x + width, y + height], radius=height // 2,
                           fill=PRIMARY if selected else PAPER,
                           outline=PRIMARY if selected else LINE, width=2)
    draw.text((x + pad, mid), name, font=font, fill=PAPER if selected else INK, anchor="lm")
    right = x + width - pad
    if selected:
        r = size * 0.22
        for dy in (-r, r):
            draw.line([(right - 2 * r, mid + dy), (right, mid - dy)], fill=PAPER, width=3)
    else:
        draw.text((right, mid), str(count), font=small, fill=MUTED, anchor="rm")
    return width


def _chips(draw, chips, y, size, bottom):
    """Flow the (name, count) chips left to right from y. A chip that would pass
    bottom is left out, never cut. Returns the y under the last row."""
    x, height = PAD, round(size * 1.9)
    for name, count in chips:
        width = _chip(draw, 0, 0, name, count, size, paint=False)
        if x > PAD and x + width > WIDTH - PAD:
            x, y = PAD, y + height + 12
        if y + height > bottom:
            return y
        _chip(draw, x, y, name, count, size)
        x += width + 12
    return y + height


def draw_list_card(srcdir, author, site, heading, status, chips=(), rows=()) -> Image.Image:
    """The card of a list: the heading and its count, the chips, and as many
    (date, title) rows of posts as fit."""
    img = Image.new("RGB", (WIDTH, HEIGHT), PAPER)
    draw = ImageDraw.Draw(img)
    bottom = HEIGHT - PAD - PHOTO - 16

    font = _font(52, "SemiBold")
    draw.text((PAD, PAD + 52), heading, font=font, fill=INK, anchor="ls")
    draw.text((PAD + draw.textlength(heading, font=font) + 24, PAD + 52), status,
              font=_font(30), fill=MUTED, anchor="ls")
    y = PAD + 84

    if chips:
        y = _chips(draw, chips, y, 32 if chips[0][1] is None else 26, bottom) + 22

    title_font, date_font = _font(31, "Medium"), _font(26)
    left = PAD + 170
    for when, title in rows:
        if y + 40 > bottom:
            break
        draw.text((PAD, y + 30), when, font=date_font, fill=MUTED, anchor="ls")
        line = _wrap(draw, title, title_font, WIDTH - PAD - left, 1)[0]
        draw.text((left, y + 30), line, font=title_font, fill=INK, anchor="ls")
        y += 52

    _footer(img, draw, srcdir, author, site)
    return img


def _plain(text) -> str:
    return re.sub(r"\s+", " ", _TAG_RE.sub("", html.unescape(str(text or "")))).strip()


def _join(names) -> str:
    names = list(names)
    if len(names) < 3:
        return " and ".join(names)
    return ", ".join(names[:-1]) + ", and " + names[-1]


def _plural(n: int, word: str) -> str:
    return f"{n} {word}" if n == 1 else f"{n} {word}s"


def _post_date(meta) -> str:
    raw = str(meta.get("date") or "").strip('"')
    try:
        return date.fromisoformat(raw).strftime("%b %d, %Y")
    except ValueError:
        return ""


def _first_paragraph(doctree) -> str:
    """The first paragraph of the text itself, not one inside a note, list or quote."""
    for node in doctree.findall(nodes.paragraph):
        if isinstance(node.parent, nodes.section):
            text = _plain(html.escape(node.astext()))
            if text:
                return html.unescape(text)
    return ""


def _published(collection) -> list:
    """The posts of an ABlog collection, newest first, without scheduled ones."""
    posts = [p for p in collection if getattr(p, "published", True)]
    return sorted(posts, key=lambda p: p.date or date.min, reverse=True)


def _list_fields(posts, chips=(), label="Blog"):
    """(description, list card fields) of the posts, with the selected chips."""
    rows = tuple((p.date.strftime("%b %Y") if p.date else "", _plain(p.title)) for p in posts[:6])
    description = _plural(len(posts), "post")
    if chips:
        description += " with " + _join(chips)
    description += ", including " + _join(title.partition(": ")[0] for _, title in rows[:3]) + "."
    return description, (label, _plural(len(posts), "post"), tuple((c, None) for c in chips), rows)


def _collection_card(app, pagename, context):
    """(heading, description, card fields) of an ABlog list page, or None."""
    collection = context.get("collection")
    catalog = context.get("catalog")
    title = _plain(context.get("title"))
    if pagename.endswith("/drafts") or not (collection or catalog):
        return None

    if collection is not None:
        posts = _published(collection)
        if not posts:
            return None
        name = _plain(str(collection))
        filtered = re.search(r"/(tag|archive)/|^blog/\d{4}$", pagename)
        label = "Blog posts filtered by tags" if "/tag/" in f"/{pagename}/" else "Blog"
        description, fields = _list_fields(posts, (name,) if filtered else (), label)
        heading = name if filtered else title or "All Posts"
        return heading, description, fields

    groups = [(_plain(str(c)), len(_published(c))) for c in catalog]
    groups = sorted((g for g in groups if g[1]), key=lambda g: (-g[1], g[0]))
    if not groups:
        return None
    kind = "tag" if "tag" in pagename else "author" if "author" in pagename else "year"
    if kind == "year":
        groups.sort(reverse=True)
    heading = kind.title() + "s"
    description = _join(name for name, _ in groups) + "."
    return heading, description, (heading, _plural(len(groups), kind), tuple(groups), ())


def _save(app, pagename, fields, draw=draw_card) -> str:
    """Draw the card once and return its absolute URL."""
    site = (app.config.ogp_site_url or "").rstrip("/")
    args = (app.config.author, site.partition("://")[2], *fields)
    key = hashlib.sha1((repr(args) + VERSION).encode()).hexdigest()[:8]
    relpath = OUT_DIR / f"{pagename.replace('/', '_')}_{key}.png"
    outpath = Path(app.outdir) / relpath
    if not outpath.exists():
        outpath.parent.mkdir(parents=True, exist_ok=True)
        draw(Path(app.srcdir), *args).save(outpath, optimize=True)
    return f"{site}/{relpath.as_posix()}"


def _tag(prop: str, content: str, kind: str = "property") -> str:
    return f'<meta {kind}="{prop}" content="{html.escape(content, quote=True)}" />\n'


def _list_tags(app, pagename, heading, description, url) -> str:
    """The meta tags of a list page."""
    site = (app.config.ogp_site_url or "").rstrip("/")
    return "".join([
        _tag("og:title", f"{heading} · {app.config.project}"),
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


def add_tag_combinations(app: Sphinx, exception):
    """Write /blog/tags/<a>+<b>/ for every set of tags that some post has."""
    if exception or app.builder.name != "dirhtml":
        return
    combos = {}
    for post in _published(Blog(app).posts):
        tags = sorted({str(t) for t in post.tags})
        for size in range(2, len(tags) + 1):
            for combo in combinations(tags, size):
                combos.setdefault(combo, []).append(post)

    blog = app.config.blog_path
    for combo, posts in combos.items():
        pagename = f"{blog}/tags/{'+'.join(combo)}"
        heading = " + ".join(combo)
        description, fields = _list_fields(posts, combo, "Blog posts filtered by tags")
        # A página existe sempre; o card e as meta tags, só com blog_author_avatar.
        url = _save(app, pagename, fields, draw_list_card) if AVATAR else ""
        target = f"/{blog}/?tags={','.join(combo)}"
        page = (
            '<!DOCTYPE html>\n<html lang="en">\n<head>\n<meta charset="utf-8" />\n'
            f"<title>{html.escape(heading)} · {html.escape(app.config.project)}</title>\n"
            '<meta name="robots" content="noindex" />\n'
            + (_list_tags(app, pagename, heading, description, url) if url else "")
            # location.search carries the year filter along.
            + f'<script>location.replace("{target}" + location.search.replace("?", "&"));</script>\n'
            f'</head>\n<body><a href="{target}">{html.escape(heading)}</a></body>\n</html>\n'
        )
        outfile = Path(app.outdir) / pagename / "index.html"
        outfile.parent.mkdir(parents=True, exist_ok=True)
        outfile.write_text(page, encoding="utf-8")


def add_social_card(app: Sphinx, pagename, templatename, context, doctree):
    if app.builder.format != "html" or "redirect" in context or not AVATAR:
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
            alt = f"{title}. {description}".strip(". ") if description else title
            draw = draw_card
            if _POST_RE.match(pagename):
                main, _, sub = title.partition(": ")
                minutes = max(1, math.ceil(len(doctree.astext().split()) / WORDS_PER_MINUTE))
                note = "  ·  ".join(p for p in (_post_date(meta), f"{minutes} min read") if p)
                fields = (main, sub, note,
                          _plain(meta.get("card")) or _first_paragraph(doctree), bool(meta.get("card")))
            elif pagename == app.config.root_doc:
                # The home page's title is a greeting; its card names the author.
                topics = _plain(app.config.blog_feed_subtitle)
                draw, fields = draw_home_card, (_plain(meta.get("card")), topics)
                alt = f"{app.config.author}. {topics}"
            else:
                fields = (title, "", "", _plain(meta.get("card")) or description, True)
            url = _save(app, pagename, fields, draw)
            # A copy, so the page's stored metadata stays untouched.
            context["meta"] = dict(meta)
            context["meta"]["og:image"] = url
            context["meta"]["og:image:alt"] = alt
            context["meta"]["og:image:width"] = str(WIDTH)
            context["meta"]["og:image:height"] = str(HEIGHT)
            context["metatags"] = context.get("metatags", "") + _tag(
                "twitter:card", "summary_large_image", "name")
            return

        card = _collection_card(app, pagename, context)
        if not card:
            return
        heading, description, fields = card
        url = _save(app, pagename, fields, draw_list_card)
    except OSError as err:
        logger.warning("social_card: %s: %s", pagename, err)
        return

    # sphinxext-opengraph writes nothing for pages without a doctree.
    context["metatags"] = context.get("metatags", "") + _list_tags(app, pagename, heading, description, url)


def setup(app: Sphinx):
    # Before sphinxext-opengraph (500), which reads og:image from the page fields.
    app.connect("html-page-context", add_social_card, priority=450)
    app.connect("build-finished", add_tag_combinations)
    return {"parallel_read_safe": True, "parallel_write_safe": True}
