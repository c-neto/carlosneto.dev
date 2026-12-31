# My Blog!

This is my website, built with Sphinx!

URL: https://carlosneto.dev/

## Sphinx Turns Markdown into a Static Site with Two Local Packages

[Sphinx](https://www.sphinx-doc.org/) reads the Markdown files and `conf.py` and writes a folder of static HTML. Two packages in this repository plug into it. The extension adds what makes it a blog, and the theme decides how it looks.

```mermaid
flowchart LR
    content["Content<br>Markdown, _static/, conf.py"] --> sphinx["Sphinx"]
    ext["c-neto-blog-sphinx-ext<br>blog features"] -- "extensions = ['cneto_ext']" --> sphinx
    theme["c-neto-blog-sphinx-theme<br>look"] -- "html_theme = 'cneto'" --> sphinx
    sphinx --> html["_build/dirhtml<br>static files"]
```

| Part | What it does | Where it lives |
|---|---|---|
| Content | Posts, pages, images, and the author's name, bio, and links | `blog/`, `*.md`, `_static/`, `conf.py` |
| Sphinx | Renders the HTML, reading Markdown through MyST | `requirements.txt` |
| Extension | Home page, post lists, tags and Atom feed (through ABlog), search, post header, table of contents inside the post, Share and AI TL;DR menus, signature, "Read next", comments, social cards, animations, dropdowns, and emojis | `c-neto-blog-sphinx-ext/` |
| Theme | Top bar, sidebars, colors, typography, and the table of contents panel on the right | `c-neto-blog-sphinx-theme/` |

The extension doesn't depend on the theme. Pointing `html_theme` to another installed theme, such as `furo`, keeps the blog features and changes the look.

## Pages Are Static, and the Browser Handles Search and Filters

A new post is a Markdown file at `blog/<YEAR>/<YYYY-MM-DD>-<slug>.md`. The next build adds it to the home page, the lists, the tags, and the feed, at the address `/blog/<YEAR>/<YYYY-MM-DD>-<slug>/`. The "Updated" date of a post comes from its git history.

Files in `draft/` stay out of the site unless the build runs with `SPHINX_DRAFTS=1`. A post dated in the future is also left out, with "today" counted in UTC-3 (`blog_utc_offset`).

No application runs on the server. The tag and year filters on `/blog/` and the ⌘K search box run in the browser, over two files written by the build (`blog-search.json` and `blog-posts.json`). Comments come from [Giscus](https://giscus.app/), which stores them in GitHub Discussions.

## GitHub Actions Builds the Site, and GitHub Pages Serves It

```mermaid
flowchart LR
    push["Push to main"] --> deploy["deploy.yml<br>make dirhtml"] --> branch["gh-pages branch"] --> pages["GitHub Pages"] --> cf["Cloudflare<br>carlosneto.dev"]
    deps["Dockerfile or<br>requirements.txt"] --> image["docker-image.yml"] --> ghcr["builder image<br>on ghcr.io"] --> deploy
```

A push to `main` that changes `blog/`, `index.md`, `blog.md`, `opensource.md`, `_static/`, `feed.xml`, `conf.py`, `requirements.txt`, or one of the two packages starts [`deploy.yml`](.github/workflows/deploy.yml). It can also be started by hand in the Actions tab. The job runs in a container image that already has the third-party dependencies. It checks out the full git history, installs the two local packages, runs `make dirhtml`, and pushes `_build/dirhtml` to the `gh-pages` branch, which GitHub Pages serves. Cloudflare sits in front of it at carlosneto.dev and redirects HTTP to HTTPS.

[`docker-image.yml`](.github/workflows/docker-image.yml) rebuilds that image when `Dockerfile` or `requirements.txt` changes. Both workflows start at the same time, so after adding a dependency, run the deploy again once the image is ready.

There is no scheduled deploy. A post dated in the future goes live on the first deploy that runs on or after its date.

## Developer Notes

To install, create a virtual environment and install the dependencies with:

```bash
make setup
```

Start a local web server with hot reload, at http://127.0.0.1:8000, with:

```bash
make live
```

The local server also shows posts dated in the future.
