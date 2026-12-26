/*
 * Tag and year filters of the blog, /blog/?tags=a,b&years=2026.
 *
 * Every filter is a chip, <a class="chip" data-filter="tag|year" data-value>,
 * and they all work the same way: one click turns it on, another turns it off.
 * It makes no difference whether the chip is in the sidebar, under a post
 * title, or in the row of active filters.
 *
 * While a tag filter is on, /blog/ shows an address that has its own social
 * card: /blog/tag/<a>/ for one tag, /blog/tags/<a>+<b>/ for several (those
 * pages are written by scripts/social_card and lead back here).
 *
 * On /blog/ the list is filtered in place. On any other page (a tag page, a
 * year page, a post, the home page) the click opens /blog/ with the filter
 * applied, plus the tag or year of that page. A post must have all the chosen
 * tags and be from one of the chosen years. No chip ever goes away: its number
 * changes, and it fades when it would leave no posts.
 *
 * Without JavaScript the chips are plain links to the tag and year pages.
 */
(function () {
  "use strict";

  var KINDS = ["tag", "year"];
  var each = function (list, fn) { Array.prototype.forEach.call(list, fn); };

  function urlState() {
    var params = new URLSearchParams(location.search);
    var read = function (name) {
      return (params.get(name) || "").split(",")
        .map(function (v) { return v.trim(); })
        .filter(function (v, i, all) { return v && all.indexOf(v) === i; });
    };
    return { tag: read("tags"), year: read("years") };
  }

  function query(state) {
    var parts = [];
    KINDS.forEach(function (kind) {
      if (state[kind].length) parts.push(kind + "s=" + state[kind].map(encodeURIComponent).join(","));
    });
    return parts.length ? "?" + parts.join("&") : "";
  }

  function toggle(state, kind, value) {
    var i = state[kind].indexOf(value);
    if (i === -1) state[kind].push(value); else state[kind].splice(i, 1);
  }

  function init() {
    var panel = document.querySelector(".post-filter, .home");
    if (!panel) return;

    var root = new URL("blog/", new URL(document.documentElement.dataset.content_root || "./", location.href)).pathname;
    var list = document.querySelector(".post-list");
    var listKind = list ? list.dataset.list : "";
    var inPlace = listKind === "all";
    var state = inPlace ? urlState() : { tag: [], year: [] };

    // A tag or year page is /blog/ with that one filter on.
    if (listKind === "tag" || listKind === "year") {
      var own = list.querySelector(".post-list__active .chip");
      if (own) state[listKind].push(own.dataset.value);
      // The filter address used until 2026-12, /blog/tag/<tag>/?tags=<other>.
      var extra = urlState();
      if (extra.tag.length) {
        extra.tag.forEach(function (t) { if (state.tag.indexOf(t) === -1) state.tag.push(t); });
        location.replace(root + query(state));
        return;
      }
    }

    var posts = [];
    if (list) {
      each(list.querySelectorAll(".post-row"), function (el) {
        var tags = [];
        each(el.querySelectorAll('.chip[data-filter="tag"]'), function (a) { tags.push(a.dataset.value); });
        posts.push({ el: el, tag: tags, year: el.dataset.year });
      });
    }

    // Drop values from the address that no post has.
    if (inPlace) {
      state.tag = state.tag.filter(function (t) { return posts.some(function (p) { return p.tag.indexOf(t) !== -1; }); });
      state.year = state.year.filter(function (y) { return posts.some(function (p) { return p.year === y; }); });
    }

    // The address of the current filter.
    function address() {
      var tags = state.tag.slice().sort();
      if (!tags.length || !posts.some(hasTags)) return root + query(state);
      var path = tags.length === 1 ? "tag/" + tags[0] + "/" : "tags/" + tags.join("+") + "/";
      return root + path + query({ tag: [], year: state.year });
    }

    // What an address of this page says, in either of its forms.
    function fromAddress() {
      var next = urlState();
      var path = location.pathname.indexOf(root) === 0 ? location.pathname.slice(root.length) : "";
      var match = path.match(/^tags?\/([^/]+)\//);
      if (match) next.tag = decodeURIComponent(match[1]).split("+");
      return next;
    }

    var hasTags = function (p) { return state.tag.every(function (t) { return p.tag.indexOf(t) !== -1; }); };
    var inYears = function (p) { return !state.year.length || state.year.indexOf(p.year) !== -1; };

    function paintChips() {
      var counts = { tag: {}, year: {} };
      posts.forEach(function (p) {
        if (!hasTags(p)) return;
        counts.year[p.year] = (counts.year[p.year] || 0) + 1;
        if (inYears(p)) p.tag.forEach(function (t) { counts.tag[t] = (counts.tag[t] || 0) + 1; });
      });
      each(document.querySelectorAll(".chip[data-filter]"), function (a) {
        var kind = a.dataset.filter;
        var on = state[kind].indexOf(a.dataset.value) !== -1;
        a.classList.toggle("is-on", on);
        a.setAttribute("role", "button");
        a.setAttribute("aria-pressed", on ? "true" : "false");
        var number = a.querySelector(".chip__count");
        // A year page only holds its own posts, so the other years keep their totals.
        if (!number || !list || listKind === "other" || (listKind === "year" && kind === "year")) return;
        var count = counts[kind][a.dataset.value] || 0;
        number.textContent = count;
        a.classList.toggle("is-empty", !on && count === 0);
      });
    }

    var status = list && list.querySelector(".post-list__status");
    var active = list && list.querySelector(".post-list__active");
    var clear = list && list.querySelector(".post-list__clear");
    var empty = list && list.querySelector(".post-list__empty");

    function render() {
      var shown = 0;
      posts.forEach(function (p) {
        var match = hasTags(p) && inYears(p);
        p.el.hidden = !match;
        if (match) shown += 1;
      });
      each(list.querySelectorAll(".post-year"), function (section) {
        section.hidden = !section.querySelector(".post-row:not([hidden])");
      });
      status.textContent = shown + (shown === 1 ? " post" : " posts");
      empty.hidden = shown > 0;
      clear.hidden = !(state.tag.length || state.year.length);

      active.textContent = "";
      KINDS.forEach(function (kind) {
        state[kind].forEach(function (value) {
          var a = document.createElement("a");
          a.className = "chip";
          a.href = root;
          a.dataset.filter = kind;
          a.dataset.value = value;
          a.title = "Remove this filter";
          a.textContent = value;
          a.insertAdjacentHTML("beforeend",
            '<svg class="icon" viewBox="0 0 24 24" aria-hidden="true"><path d="M18 6 6 18M6 6l12 12"/></svg>');
          active.appendChild(a);
        });
      });
      paintChips();
    }

    function apply() {
      history.pushState(null, "", address());
      render();
      // A shorter list may leave the reader below its end.
      if (list.getBoundingClientRect().top < 0) list.scrollIntoView({ block: "start" });
    }

    document.addEventListener("click", function (e) {
      if (e.metaKey || e.ctrlKey || e.shiftKey || e.altKey || e.button !== 0) return;
      var a = e.target.closest && e.target.closest(".chip[data-filter], .post-list__clear");
      if (!a) return;
      if (a === clear) {
        if (!inPlace) return;
        e.preventDefault();
        state = { tag: [], year: [] };
        apply();
        return;
      }
      e.preventDefault();
      toggle(state, a.dataset.filter, a.dataset.value);
      if (inPlace) apply(); else location.href = root + query(state);
    });

    // The chips act as buttons, so the space bar works on them too.
    document.addEventListener("keydown", function (e) {
      var a = e.key === " " && e.target.closest && e.target.closest(".chip[data-filter]");
      if (!a) return;
      e.preventDefault();
      a.click();
    });

    if (inPlace) {
      // The address changes depth, so relative links would break: pin them first.
      each(document.querySelectorAll('a[href]:not([href^="#"]), img[src]'), function (el) {
        var name = el.hasAttribute("href") ? "href" : "src";
        el.setAttribute(name, el[name]);
      });
      var data = document.documentElement.dataset;
      data.content_root = new URL(data.content_root || "./", location.href).pathname;
      window.addEventListener("popstate", function () {
        state = fromAddress();
        render();
      });
      render();
      history.replaceState(null, "", address() + location.hash);
    } else {
      paintChips();
    }
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
  else init();
})();
