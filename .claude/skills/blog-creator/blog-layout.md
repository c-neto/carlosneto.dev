# Blog Layout

## Frontmatter and tags

Every post in `blog/<YEAR>/` follows the same taxonomy, made only of tags. The site has no categories, so never add a `category` key. Check the tags whenever you create or refactor a post.

### Tags

Start with one broad subject tag, exactly one of these values. It is the label on the post's social card:

| Subject tag | Scope |
| --- | --- |
| `observability` | Logs, metrics, traces, OpenSearch, Logstash, Fluent Bit, OpenTelemetry |
| `kubernetes` | Kubernetes, Helm, CNCF certifications |
| `linux` | Shell, terminal, systemd, CLI tools |
| `python` | The language and its libraries |
| `cloud` | Cloud concepts and providers |

Do not create a new subject tag without the author's approval. When a post fits two subjects, start with the one that matches its main subject. The other one can follow as a regular tag.

- Write tags in lowercase kebab-case, based on the official name of the tool (`fluent-bit`, `opentelemetry`).
- After the subject tag, use 1 to 4 tags. Put the main technology first.
- Reuse the vocabulary below. Add a new tag only when it will group at least two posts. Keep narrow concepts in the text, not in tags.
  - Tools: `opensearch`, `logstash`, `fluent-bit`, `opentelemetry`, `prometheus`, `helm`, `aws`, `gcp`, `azure`, `dynaconf`, `bash`, `zsh`, `readline`, `starship`, `fzf`, `vim`, `systemd`
  - Subjects: `logs`, `metrics`, `sharding`, `terminal`, `certification`, `exam-revision` (every exam revision post, next to `certification`), `cncf` (posts whose main subject is a CNCF project or certification, before `certification`)

Format: `tags: observability, opensearch, sharding, logs` (a comma-separated string).

### Frontmatter template

Every post starts with this frontmatter, then the publish date line and the H1. Fill in every field, and keep the field order:

```markdown
---
tags: observability, opensearch, sharding, logs
date: "YYYY-MM-DD"
author: Carlos Neto
title: "<Post title, identical to the H1>"
description: "<One or two sentences summarizing the post>"
myst:
  html_meta:
    description: "<Same text as description>"
og:title: "<Same text as title>"
og:description: "<Same text as description>"
---

*__Publication Date:__ YYYY/MM/DD*

---

# <Post title, identical to the title field>

This blog post covers <what the post covers and its final result>.

```{toc}
```
```

| Field | Rule | Used by |
| --- | --- | --- |
| `tags` | Follow the tag rules above. Comma-separated string. | ABlog tag pages and the filters on `/blog/` |
| `date` | Quoted `"YYYY-MM-DD"`, matching the filename prefix and the "Publication Date" line (`YYYY/MM/DD`). | ABlog ordering and the RSS feed |
| `author` | Always `Carlos Neto`. | ABlog author archive |
| `title` | Identical to the H1. | Page metadata |
| `description` | A specific summary of what the post covers, about 150 to 200 characters. No generic openings. | Search snippets and the post lists (`/blog/` and the home page) |
| `myst.html_meta.description` | Same text as `description`. | `<meta name="description">` |
| `og:title` | Same text as `title`. | `sphinxext-opengraph` social cards |
| `og:description` | Same text as `description`. | `sphinxext-opengraph` social cards |

Rules:

- Keep `title`, `og:title`, and the H1 identical. Keep `description`, `myst.html_meta.description`, and `og:description` identical. When you change one, change all of them, and also the matching values in the JSON-LD block below.
- Quote any value that contains `: `, such as a title with a colon. Without quotes, MyST drops the whole frontmatter and logs only a "Malformed YAML" warning. Quoting every string value is the safest default.
- Never set an `image` key. ABlog reads it as the number of images in the excerpt, and a path breaks the build.
- Do not add keys that nothing on the site uses, such as `slug` or `canonical`.
- When you rename or remove a tag that was already published, add a redirect to `rediraffe_redirects` in `conf.py`.

### End of the post

Close every post in this order. Use `blog/2026/2026-11-10-opensearch-scale-down.md` as the reference.

1. `## Key Takeaways`: short bullets with the main points. This replaces a separate conclusion section. Fold the author's opinion into the body or the last section.
2. `## References`: titled links in the form `[Page title (Project)](url)`, mostly official documentation.
3. The author footer. Posts about OpenSearch, Logstash, Fluent Bit, or log pipelines use:

   ```markdown
   
---

> *I'm Carlos Neto, and I've been running OpenSearch on EKS for over five years. More about me on [my home page](/index.md). If you have questions or a different approach, contact me on [LinkedIn](https://www.linkedin.com/in/c-neto/).*
   ```

   Every other post uses:

   ```markdown
   
---

> *I'm Carlos Neto, and this blog is where I share my experiences and open source contributions. More about me on [my home page](/index.md). If you have questions or a different approach, contact me on [LinkedIn](https://www.linkedin.com/in/c-neto/).*
   ```

4. A `---` rule, then the JSON-LD block. `headline`, `description`, and `datePublished` must match the frontmatter. The slug in `url` and `mainEntityOfPage` is the filename without `.md`. Add `"image"` only when the post has a diagram in `_static/<year>/<date>/`, using its absolute URL.

   ````markdown
   ```{raw} html
   <script type="application/ld+json">
   {
     "@context": "https://schema.org",
     "@graph": [
       {
         "@type": "BlogPosting",
         "headline": "<title>",
         "description": "<description>",
         "datePublished": "YYYY-MM-DD",
         "inLanguage": "en",
         "url": "https://carlosneto.dev/blog/<YEAR>/<filename-without-.md>/",
         "mainEntityOfPage": "https://carlosneto.dev/blog/<YEAR>/<filename-without-.md>/",
         "keywords": ["<Main technology>", "<Topic>", "<Topic>"],
         "author": {"@id": "https://carlosneto.dev/#person"}
       },
       {
         "@type": "Person",
         "@id": "https://carlosneto.dev/#person",
         "name": "Carlos Neto",
         "url": "https://carlosneto.dev/",
         "sameAs": ["https://www.linkedin.com/in/c-neto/", "https://github.com/c-neto"]
       },
       {
         "@type": "BreadcrumbList",
         "itemListElement": [
           {"@type": "ListItem", "position": 1, "name": "Home", "item": "https://carlosneto.dev/"},
           {"@type": "ListItem", "position": 2, "name": "Blog", "item": "https://carlosneto.dev/blog/"},
           {"@type": "ListItem", "position": 3, "name": "<title>"}
         ]
       }
     ]
   }
   </script>
   ```
   ````

### Code blocks

- Use ` ```opensearch ` for every OpenSearch API call (request line plus optional JSON body). Write the request line inside the block, not in a `:caption:`. The lexer lives in `scripts/opensearch_lexer/`.
- Use only lexer names that Pygments knows. For log lines and Prometheus exposition output, use ` ```text `. For PromQL, use ` ```promql `.

### Animated diagrams

Every animation in a post follows this scheme, with no exceptions: diagrams, packet flows, and any other animated image. Never embed an animation as a GIF, a full-length looping WebP, or a bare `<img>`, and never add per-post JavaScript or CSS for it.

Embed it with the `animation` directive (`scripts/animation/`). The argument is the site path of the animation's folder, and the content is the alt text, which describes the whole animation:

````markdown
```{animation} /_static/2026/2026-12-13/kubernetes-services-clusterip/
Animated diagram of a ClusterIP Service. ...
```
````

The folder lives in `_static/<YEAR>/<YYYY-MM-DD>/`, is named `<post-slug>-<animation-name>/`, and holds only these files:

- `step-1.webp`, `step-2.webp`, ...: one animated WebP per step, one step per progress dot drawn in the diagram's header. Each file plays once (`img2webp -loop 1`) and ends on the frame that closes the step. A step with a single frame is a still WebP.
- `steps.json`: `{"steps": [{"src": "step-1.webp", "ms": 4400}, ...]}`, in playing order, with `ms` as the total duration of that step's frames.

There is no separate full-length WebP. For the JSON-LD `image`, use the step file that best represents the post.

Draw the frames for a white page with a transparent background: the player always shows them on a white card, in the dark theme too. Keep the header of the existing animations: a short uppercase kicker, a caption that says what happens in the step, and the progress dots.

The player is `_static/anim-stepper.js`, loaded only on pages that use the directive, with its styles in `_static/custom.css`. Reuse it as it is. The animation starts at step 1 when it scrolls into view and plays the steps in a loop. The reader controls it like this:

- Clicking the left or right side of the image, or pressing the left or right arrow, changes the step. The chosen step plays once and holds.
- Clicking the middle of the image, or pressing space, pauses or plays. The pause freezes the exact frame where the browser supports `ImageDecoder`, and lets the current step finish elsewhere.
- Space and the arrows act on the animation most visible on screen. With no animation on screen, they scroll the page as usual.
- The card border is blue while playing and gray while paused, and the segmented bar under the image shows the progress. Each segment jumps to its step.
- Without JavaScript, in feeds, and in link previews, the first step shows.

Before finishing, build the site with `make live` and check every animation in the browser, in the light and dark themes.

### Links to the author's own posts

When a post mentions another post from this blog, write a regular inline Markdown link with the target's absolute source path and `.md` extension, for example `[Helm Tips: Inspect Your Chart Context with JSON](/blog/2026/2026-02-25-helm-tips-inspect-context.md)`. Use the target post's title as the link text. The build turns every such link into a small inline chip with the author's photo, styled like inline code, with the target's `description` as the hover text (`scripts/post_card/`). Do not add any extra markup, and apply this when creating, editing, or refactoring a post. Links to external sites and to pages that are not posts stay as plain links.

### Table of contents

Every post has a table of contents, generated by the `toc` directive (`scripts/post_toc/`). Put the empty block right after the opening sentence:

````markdown
```{toc}
```
````

At build time it becomes a bold "Table of Contents:" line and a list that links every H2 of the post, in order, with the heading text as the link text. `## References` is left out. Never write the list by hand. Adding, renaming, or removing an H2 updates it on the next build. The list is generated after ABlog takes the post excerpt, so it never appears in post cards or the blog index. The full-text Atom feed carries it, since it is part of the post.

### Post Rules

- Write every post, and all content created for the site, in English, regardless of the language the author uses in the chat or in the draft.
- The introduction is a single paragraph with a single sentence, between the H1 and the first H2. It starts with "This blog post covers" and says what the post covers and what the reader ends up with (the final result, example, or conclusion). It is the preview shown in link-sharing thumbnails, search results, and social media. Do not add a second introductory paragraph. Background and context belong in the first section. Example: "This blog post covers how Helm's `global` key passes values from a parent chart to its subcharts, ending with an umbrella chart that sets one image tag for two modules in a single place."
- Write in first person where the author's experience is involved. The post should read as someone who did this work, not as documentation.
- The last section before References is `## Key Takeaways`, with bullet points summarizing the main points, not a generic conclusion.
- Read [blog-layout.md](./blog-layout.md) for the frontmatter template, the end-of-post order, the author footer, the JSON-LD block, and the code block rules. They are required for every post.
