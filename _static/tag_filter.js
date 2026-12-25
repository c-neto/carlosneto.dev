/*
 * Multi-tag filter for the ABlog post lists (All Posts, tag and category pages).
 *
 * Clicking a tag in the left sidebar's tag cloud adds it to the filter, and
 * clicking it again removes it, without leaving the page. Only the posts that
 * have every selected tag stay listed. On a tag page its own tag counts as
 * selected, and clicking it opens All Posts with the other tags still applied.
 * A tag that no listed post has is dimmed and keeps its normal link.
 *
 * A row under the page title shows the selected tags, a "Clear" button, and
 * how many posts are left. On narrow screens, where the sidebar is folded
 * away, the row also lists every tag as a pill. The selection lives in the
 * URL (?tags=a,b), so a filtered list can be shared. Without JavaScript the
 * page lists every post and the tags are plain links, as before.
 */
(function () {
  "use strict";

  function init() {
    var list = document.querySelector(".ablog__collection");
    if (!list || list.querySelector(".tag-filter")) return;
    var posts = Array.prototype.slice.call(list.querySelectorAll(".ablog-post"));
    if (!posts.length) return;

    // ABlog puts a post's tag links in <li id="ablog-sidebar-item tags ablog__tags">.
    var tagsOf = posts.map(function (post) {
      var links = post.querySelectorAll('[id~="ablog__tags"] a');
      return Array.prototype.map.call(links, function (a) { return a.textContent.trim(); });
    });

    var total = {};
    tagsOf.forEach(function (tags) {
      tags.forEach(function (tag) { total[tag] = (total[tag] || 0) + 1; });
    });

    // On a tag page ABlog links the page's own tag to "#" in every post.
    var own = posts[0].querySelector('[id~="ablog__tags"] a[href="#"]');
    var pageTag = /\/tag\/[^/]+\/?$/.test(location.pathname) && own ? own.textContent.trim() : null;

    // Tags that can narrow this list, the most used first.
    var tags = Object.keys(total)
      .filter(function (tag) { return tag !== pageTag; })
      .sort(function (a, b) { return total[b] - total[a] || a.localeCompare(b); });

    var fromUrl = (new URLSearchParams(location.search).get("tags") || "").split(",");
    var selected = fromUrl.filter(function (tag, i) {
      return tags.indexOf(tag) !== -1 && fromUrl.indexOf(tag) === i;
    });

    function toggle(tag) {
      var i = selected.indexOf(tag);
      if (i === -1) selected.push(tag); else selected.splice(i, 1);
      render();
    }

    function allPostsUrl() {
      var base = location.pathname.replace(/tag\/[^/]+\/?$/, "");
      return base + (selected.length ? "?tags=" + selected.map(encodeURIComponent).join(",") : "");
    }

    // The row under the title.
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

    // The sidebar tag cloud. Without it, as on category pages, the pills in the
    // row are the only way to filter, so they show on every screen size.
    var cloud = {};
    Array.prototype.forEach.call(document.querySelectorAll(".ablog__tagcloud ul.ablog-cloud a"), function (a) {
      var tag = a.textContent.trim();
      cloud[tag] = a;
      a.addEventListener("click", function (e) {
        if (e.metaKey || e.ctrlKey || e.shiftKey || e.altKey || e.button !== 0) return;
        if (tag === pageTag) {
          e.preventDefault();
          location.href = allPostsUrl();
        } else if (!a.classList.contains("tag-filter--unavailable")) {
          e.preventDefault();
          toggle(tag);
        }
      });
    });
    if (Object.keys(cloud).length) bar.classList.add("tag-filter--with-cloud");
    else hint.remove();
    if (pageTag && cloud[pageTag]) {
      cloud[pageTag].classList.add("tag-filter--selected");
      cloud[pageTag].title = "Remove this tag (opens All Posts)";
    }

    function render() {
      var visible = 0;
      var left = {};
      posts.forEach(function (post, i) {
        var show = selected.every(function (tag) { return tagsOf[i].indexOf(tag) !== -1; });
        post.hidden = !show;
        if (!show) return;
        visible += 1;
        tagsOf[i].forEach(function (tag) { left[tag] = (left[tag] || 0) + 1; });
      });

      Object.keys(cloud).forEach(function (tag) {
        if (tag === pageTag) return;
        var on = selected.indexOf(tag) !== -1;
        var count = left[tag] || 0;
        var a = cloud[tag];
        a.classList.toggle("tag-filter--selected", on);
        a.classList.toggle("tag-filter--unavailable", !on && count === 0);
        if (on) a.title = "Remove from the filter";
        else if (count) a.title = "Add to the filter (" + count + (count === 1 ? " post)" : " posts)");
        else a.title = "No listed post has this tag. Opens its page";
        a.setAttribute("aria-pressed", on ? "true" : "false");
      });

      tags.forEach(function (tag) {
        var on = selected.indexOf(tag) !== -1;
        var count = left[tag] || 0;
        var pill = pills[tag];
        pill.textContent = on ? tag + " \u00d7" : tag + " (" + count + ")";
        pill.setAttribute("aria-pressed", on ? "true" : "false");
        pill.classList.toggle("tag-filter__pill--option", !on);
        // A tag no visible post has would empty the list, so it is hidden.
        pill.hidden = !on && count === 0;
      });

      hint.hidden = selected.length > 0;
      clear.hidden = !selected.length;
      status.textContent = selected.length
        ? "Showing " + visible + " of " + posts.length + " posts"
        : "";

      // Built by hand so the commas stay readable instead of %2C.
      var params = new URLSearchParams(location.search);
      params.delete("tags");
      var query = params.toString();
      if (selected.length) {
        query += (query ? "&" : "") + "tags=" + selected.map(encodeURIComponent).join(",");
      }
      history.replaceState(null, "", location.pathname + (query ? "?" + query : "") + location.hash);
    }

    var title = list.querySelector("h1");
    if (title) title.insertAdjacentElement("afterend", bar);
    else list.insertBefore(bar, list.firstChild);
    render();
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
  else init();
})();
