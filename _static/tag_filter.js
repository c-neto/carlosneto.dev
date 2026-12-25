/*
 * Multi-tag filter on the tag index, /blog/tag/?tags=a,b.
 *
 * ABlog's tag index lists every tag with its posts. This script replaces that
 * catalog with one list of post previews, newest first, the same as a tag page
 * (the previews are taken from All Posts). With no tag selected the list has
 * every post, and with ?tags= in the URL only the posts that have every
 * listed tag.
 * Clicking a tag in the left sidebar's tag cloud adds it to the filter, and
 * clicking it again removes it, without leaving the page. A tag that no
 * matching post has is dimmed and keeps its normal link to its own page.
 *
 * On a tag page, /blog/tag/<tag>/, clicking another tag in the sidebar opens
 * /blog/tag/?tags=<tag>,<other>, so every combination lives at one address.
 * The old form /blog/tag/<tag>/?tags=<other> redirects there too.
 *
 * A row above the list shows the selected tags, a "Clear" button, and the
 * number of posts. On narrow screens, where the sidebar is folded away, the
 * row also lists every tag as a pill. Without JavaScript the pages and links
 * work as plain ABlog pages.
 */
(function () {
  "use strict";

  var each = function (list, fn) { Array.prototype.forEach.call(list, fn); };

  function cloudLinks() {
    var links = {};
    each(document.querySelectorAll(".ablog__tagcloud ul.ablog-cloud a"), function (a) {
      links[a.textContent.trim()] = a;
    });
    return links;
  }

  function query(tags) {
    return tags.length ? "?tags=" + tags.map(encodeURIComponent).join(",") : "";
  }

  function urlTags() {
    var raw = new URLSearchParams(location.search).get("tags") || "";
    return raw.split(",").map(function (t) { return t.trim(); }).filter(Boolean);
  }

  function plainClick(e) {
    return !(e.metaKey || e.ctrlKey || e.shiftKey || e.altKey || e.button !== 0);
  }

  // Dim the cloud tags that no post in `posts` has, and mark the selected ones.
  function paintCloud(cloud, counts, selected) {
    Object.keys(cloud).forEach(function (tag) {
      var a = cloud[tag];
      var on = selected.indexOf(tag) !== -1;
      var count = counts[tag] || 0;
      a.classList.toggle("tag-filter--selected", on);
      a.classList.toggle("tag-filter--unavailable", !on && count === 0);
      a.setAttribute("aria-pressed", on ? "true" : "false");
      if (on) a.title = "Remove from the filter";
      else if (count) a.title = "Add to the filter (" + count + (count === 1 ? " post)" : " posts)");
      else a.title = "No post has this tag together with the selected ones. Opens its page";
    });
  }

  // /blog/tag/<tag>/: the next tag clicked opens the index with both.
  function initTagPage(root) {
    var cloud = cloudLinks();
    var own = document.querySelector('.ablog__tagcloud ul.ablog-cloud a[href="#"]');
    if (!own) return;
    var pageTag = own.textContent.trim();

    var extra = urlTags().filter(function (t) { return t !== pageTag; });
    if (extra.length) {
      location.replace(root + query([pageTag].concat(extra)));
      return;
    }

    var counts = {};
    each(document.querySelectorAll(".ablog__collection .ablog-post"), function (post) {
      each(post.querySelectorAll('[id~="ablog__tags"] a'), function (a) {
        var tag = a.textContent.trim();
        counts[tag] = (counts[tag] || 0) + 1;
      });
    });
    paintCloud(cloud, counts, [pageTag]);
    own.title = "Show every tag";

    Object.keys(cloud).forEach(function (tag) {
      cloud[tag].addEventListener("click", function (e) {
        if (!plainClick(e)) return;
        var a = cloud[tag];
        if (tag === pageTag) {
          e.preventDefault();
          location.href = root;
        } else if (!a.classList.contains("tag-filter--unavailable")) {
          e.preventDefault();
          location.href = root + query([pageTag, tag]);
        }
      });
    });
  }

  // /blog/tag/: the catalog of every tag, filtered by ?tags=.
  function initIndex(root) {
    var article = document.querySelector(".bd-article");
    var sections = Array.prototype.slice.call(document.querySelectorAll(".ablog__catalog_header"));
    if (!article || !sections.length) return;

    // Each post shows up once under each of its tags.
    var posts = {};
    sections.forEach(function (section) {
      var link = section.querySelector("h2 a");
      if (!link) return;
      var tag = link.textContent.trim();
      each(section.querySelectorAll(".ablog__catalog_post"), function (entry) {
        var a = entry.querySelector("a[href]");
        if (!a) return;
        var post = posts[a.href];
        if (!post) {
          var when = entry.querySelector("span");
          post = posts[a.href] = {
            url: a.href,
            tags: [],
            entry: entry,
            time: Date.parse(when ? when.textContent.trim() : "") || 0,
          };
        }
        if (post.tags.indexOf(tag) === -1) post.tags.push(tag);
      });
    });
    var list = Object.keys(posts).map(function (url) { return posts[url]; });
    var total = {};
    list.forEach(function (post) {
      post.tags.forEach(function (tag) { total[tag] = (total[tag] || 0) + 1; });
    });
    var tags = Object.keys(total).sort(function (a, b) {
      return total[b] - total[a] || a.localeCompare(b);
    });

    var selected = [];
    urlTags().forEach(function (tag) {
      if (total[tag] && selected.indexOf(tag) === -1) selected.push(tag);
    });

    function toggle(tag) {
      var i = selected.indexOf(tag);
      if (i === -1) selected.push(tag); else selected.splice(i, 1);
      render();
    }

    // The row above the list.
    var bar = document.createElement("div");
    bar.className = "tag-filter";
    bar.setAttribute("role", "group");
    bar.setAttribute("aria-label", "Filter posts by tag");

    var label = document.createElement("span");
    label.className = "tag-filter__label";
    label.textContent = "Filter by tags";
    bar.appendChild(label);

    var hint = document.createElement("span");
    hint.className = "tag-filter__hint";
    hint.textContent = "Click the tags on the left to combine them";
    bar.appendChild(hint);

    var pills = {};
    tags.forEach(function (tag) {
      var pill = document.createElement("button");
      pill.type = "button";
      pill.className = "tag-filter__pill";
      pill.addEventListener("click", function () { toggle(tag); });
      pills[tag] = pill;
      bar.appendChild(pill);
    });

    var clear = document.createElement("button");
    clear.type = "button";
    clear.className = "tag-filter__clear";
    clear.textContent = "Clear";
    clear.addEventListener("click", function () {
      selected = [];
      render();
    });
    bar.appendChild(clear);

    var status = document.createElement("span");
    status.className = "tag-filter__status";
    status.setAttribute("aria-live", "polite");
    bar.appendChild(status);

    // The filtered list, in the same markup as a tag page: the row, then the
    // post previews. The selected tags show in the row, so there is no title.
    var results = document.createElement("div");
    results.className = "section ablog__collection tag-filter__results";
    results.appendChild(bar);
    var entries = document.createElement("div");
    results.appendChild(entries);

    // The previews (date, author, tags, excerpt) come from All Posts, which
    // lists every post. Until it loads, or if it fails, the list shows the
    // catalog's date and title lines.
    var previews = null;
    var loading = false;
    function loadPreviews() {
      if (previews || loading || !window.fetch || !window.DOMParser) return;
      loading = true;
      var source = new URL(root.replace(/tag\/$/, ""), location.href).href;
      fetch(source)
        .then(function (response) {
          if (!response.ok) throw new Error(response.status);
          return response.text();
        })
        .then(function (text) {
          var doc = new DOMParser().parseFromString(text, "text/html");
          var map = {};
          each(doc.querySelectorAll(".ablog__collection .ablog-post"), function (post) {
            // Links and images in the fetched page are relative to All Posts.
            each(post.querySelectorAll("[href], [src]"), function (el) {
              ["href", "src"].forEach(function (attr) {
                var value = el.getAttribute(attr);
                if (value && value.charAt(0) !== "#") el.setAttribute(attr, new URL(value, source).href);
              });
            });
            var link = post.querySelector(".ablog-post-title a");
            if (link) map[link.getAttribute("href")] = document.importNode(post, true);
          });
          previews = map;
          render();
        })
        .catch(function () { loading = false; });
    }

    var cloud = cloudLinks();
    if (Object.keys(cloud).length) bar.classList.add("tag-filter--with-cloud");
    else hint.remove();
    Object.keys(cloud).forEach(function (tag) {
      cloud[tag].addEventListener("click", function (e) {
        if (!plainClick(e) || !total[tag]) return;
        if (cloud[tag].classList.contains("tag-filter--unavailable")) return;
        e.preventDefault();
        toggle(tag);
      });
    });

    function render() {
      var matches = list.filter(function (post) {
        return selected.every(function (tag) { return post.tags.indexOf(tag) !== -1; });
      }).sort(function (a, b) { return b.time - a.time; });

      var counts = {};
      matches.forEach(function (post) {
        post.tags.forEach(function (tag) { counts[tag] = (counts[tag] || 0) + 1; });
      });
      paintCloud(cloud, counts, selected);

      tags.forEach(function (tag) {
        var on = selected.indexOf(tag) !== -1;
        var pill = pills[tag];
        var count = counts[tag] || 0;
        pill.textContent = on ? tag + " \u00d7" : tag + " (" + count + ")";
        pill.setAttribute("aria-pressed", on ? "true" : "false");
        pill.classList.toggle("tag-filter__pill--option", !on);
        pill.hidden = !on && count === 0;
      });

      // With no tag selected, every post is listed, in the same view.
      var filtering = selected.length > 0;
      hint.hidden = filtering;
      clear.hidden = !filtering;
      status.textContent = matches.length + (matches.length === 1 ? " post" : " posts");

      entries.textContent = "";
      matches.forEach(function (post) {
        var preview = previews && previews[post.url];
        entries.appendChild((preview || post.entry).cloneNode(true));
      });
      loadPreviews();

      history.replaceState(null, "", location.pathname + query(selected) + location.hash);
    }

    // The catalog stays in the page for readers without JavaScript.
    sections.forEach(function (section) { section.hidden = true; });
    article.insertBefore(results, sections[0]);
    render();
  }

  function init() {
    var path = location.pathname;
    var tagPage = path.match(/^(.*\/blog\/tag\/)[^/]+\/?(?:index\.html)?$/);
    var index = path.match(/^(.*\/blog\/tag\/)(?:index\.html)?$/);
    if (index) initIndex(index[1]);
    else if (tagPage) initTagPage(tagPage[1]);
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
  else init();
})();
