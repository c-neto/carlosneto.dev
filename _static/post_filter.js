/*
 * Tag and year filters of the blog, /blog/?tags=a,b&years=2026&q=text.
 *
 * Every filter is a chip, <a class="chip" data-filter="tag|year" data-value>,
 * and they all work the same way: one click turns it on, another turns it off.
 * It makes no difference whether the chip is in the sidebar, under a post
 * title, or in the row of active filters.
 *
 * While a tag filter is on, /blog/ shows an address that has its own social
 * card: /blog/tag/<a>/ for one tag, /blog/tags/<a>+<b>/ for several (those
 * pages are written by social_card.py and lead back here).
 *
 * On /blog/ the list is filtered in place. On any other page (a tag page, a
 * year page, a post, the home page) the click opens /blog/ with the filter
 * applied, plus the tag or year of that page. A post must have all the chosen
 * tags and be from one of the chosen years. No chip ever goes away: its number
 * changes, and it fades when it would leave no posts.
 *
 * /blog/ is also the search page of the site: the Ctrl+K box links to
 * /blog/?q=text for all the results. There is no /search/ page (see conf.py). The query follows
 * fzf's extended search: words must all match, "a | b" matches either one,
 * !word leaves posts out and "a phrase" matches as written. Words are looked
 * up in the title, summary, tags and text of a post, ignoring case and accents,
 * and also loosely in the words of its title and tags ("opsr" finds
 * opensearch). A match shows the text around the word, with the words marked,
 * and Sphinx marks them again in the post that is opened.
 *
 * Without JavaScript the chips are plain links to the tag and year pages.
 */
(function () {
  "use strict";

  var KINDS = ["tag", "year"];
  var each = function (list, fn) { Array.prototype.forEach.call(list, fn); };

  // Lower case and without accents, so "migracao" finds "Migração".
  function plain(text) {
    return text.normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase();
  }

  function urlState() {
    var params = new URLSearchParams(location.search);
    var read = function (name) {
      return (params.get(name) || "").split(",")
        .map(function (v) { return v.trim(); })
        .filter(function (v, i, all) { return v && all.indexOf(v) === i; });
    };
    return { tag: read("tags"), year: read("years"), q: params.get("q") || "" };
  }

  function query(state) {
    var parts = [];
    KINDS.forEach(function (kind) {
      if (state[kind].length) parts.push(kind + "s=" + state[kind].map(encodeURIComponent).join(","));
    });
    if (state.q) parts.push("q=" + encodeURIComponent(state.q));
    return parts.length ? "?" + parts.join("&") : "";
  }

  function toggle(state, kind, value) {
    var i = state[kind].indexOf(value);
    if (i === -1) state[kind].push(value); else state[kind].splice(i, 1);
  }

  // The query as groups that must all match, each a list of alternatives.
  function parse(q) {
    var groups = [];
    var either = false;
    (q.match(/!?"[^"]*"?|\||[^\s|]+/g) || []).forEach(function (token) {
      if (token === "|") { either = groups.length > 0; return; }
      var not = token.charAt(0) === "!";
      if (not) token = token.slice(1);
      var phrase = token.charAt(0) === '"';
      var raw = token.replace(/^['"]|"$/g, "").toLowerCase();
      if (!raw) return;
      var term = { raw: raw, text: plain(raw), not: not, phrase: phrase };
      if (either) groups[groups.length - 1].push(term); else groups.push([term]);
      either = false;
    });
    return groups;
  }

  // The letters of the text, in order, inside one word that starts like it.
  function loose(words, text) {
    return text.length > 2 && words.some(function (word) {
      if (word.charAt(0) !== text.charAt(0)) return false;
      for (var i = 0, at = 0; i < text.length; i += 1, at += 1) {
        at = word.indexOf(text.charAt(i), at);
        if (at === -1) return false;
      }
      return true;
    });
  }

  // The search box of Ctrl+K (search_dialog.js) matches in the same way.
  window.cnetoSearch = { plain: plain, parse: parse, loose: loose };

  function init() {
    var panel = document.querySelector(".post-filter, .home");
    if (!panel) return;

    var root = new URL("blog/", new URL(document.documentElement.dataset.content_root || "./", location.href)).pathname;
    var list = document.querySelector(".post-list");
    var listKind = list ? list.dataset.list : "";
    var inPlace = listKind === "all";
    var state = inPlace ? urlState() : { tag: [], year: [], q: "" };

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
        var text = [".post-row__title", ".post-row__text"].map(function (s) {
          return el.querySelector(s).textContent;
        }).concat(tags).join(" ");
        var path = new URL(el.querySelector(".post-row__title a").href).pathname;
        var doc = decodeURIComponent(path.slice(root.length - "blog/".length)).replace(/(\/|\.html)$/, "");
        var title = el.querySelector(".post-row__title a");
        var summary = el.querySelector(".post-row__text");
        posts.push({
          el: el, doc: doc, tag: tags, year: el.dataset.year, text: plain(text),
          names: plain(el.querySelector(".post-row__title").textContent + " " + tags.join(" ")).split(/[^a-z0-9]+/),
          title: title, titleText: title.textContent,
          summary: summary, summaryText: summary.textContent, snippet: null
        });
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
      return root + path + query({ tag: [], year: state.year, q: state.q });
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

    // The text of every post (see conf.py), fetched on the first search only.
    var bodies = null;
    var asked = false;
    var typed = { q: "", groups: [], words: [] };

    function parsed() {
      if (typed.q !== state.q) {
        typed = { q: state.q, groups: parse(state.q), words: [] };
        typed.groups.forEach(function (group) {
          group.forEach(function (term) { if (!term.not) typed.words.push(term); });
        });
      }
      if (state.q && !asked) {
        asked = true;
        fetch(root.slice(0, -"blog/".length) + "blog-search.json")
          .then(function (r) { return r.ok ? r.json() : {}; })
          .then(function (texts) {
            bodies = {};
            posts.forEach(function (p) {
              var body = texts[p.doc] || "";
              bodies[p.doc] = { text: body, plain: plain(body) };
            });
            render();
          });
      }
      return typed;
    }

    var hasText = function (p) {
      var body = bodies ? bodies[p.doc].plain : "";
      return parsed().groups.every(function (group) {
        return group.some(function (term) {
          var found = p.text.indexOf(term.text) !== -1 || body.indexOf(term.text) !== -1;
          if (term.not) return !found;
          return found || (!term.phrase && loose(p.names, term.text));
        });
      });
    };

    function mark(el) {
      parsed().words.forEach(function (term) { _highlightText(el, term.raw, "highlighted"); });
    }

    // The text of the post around the first word found in it.
    function around(body) {
      var at = -1;
      parsed().words.forEach(function (term) {
        var i = body.plain.indexOf(term.text);
        if (i !== -1 && (at === -1 || i < at)) at = i;
      });
      if (at === -1) return "";
      var start = Math.max(at - 120, 0);
      return (start ? "..." : "") + body.text.slice(start, start + 240).trim() +
        (start + 240 < body.text.length ? "..." : "");
    }

    // A match shows the text around the word in place of the summary.
    function showMatch(p) {
      p.title.textContent = p.titleText;
      p.summary.textContent = p.summaryText;
      if (p.snippet) p.snippet.remove();
      p.snippet = null;
      p.summary.hidden = false;
      if (!state.q || p.el.hidden) return;
      mark(p.title);
      mark(p.summary);
      var text = bodies ? around(bodies[p.doc]) : "";
      if (!text) return;
      p.snippet = document.createElement("p");
      p.snippet.className = "context";
      p.snippet.textContent = text;
      p.summary.hidden = true;
      p.summary.after(p.snippet);
      mark(p.snippet);
    }

    function paintChips() {
      var counts = { tag: {}, year: {} };
      posts.forEach(function (p) {
        if (!hasTags(p) || !hasText(p)) return;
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
    var search = list && list.querySelector(".post-list__search input");

    function render() {
      var shown = 0;
      posts.forEach(function (p) {
        var match = hasTags(p) && inYears(p) && hasText(p);
        p.el.hidden = !match;
        if (match) shown += 1;
        showMatch(p);
      });
      each(list.querySelectorAll(".post-year"), function (section) {
        section.hidden = !section.querySelector(".post-row:not([hidden])");
      });
      status.textContent = shown + (shown === 1 ? " post" : " posts");
      empty.hidden = shown > 0;
      clear.hidden = !(state.tag.length || state.year.length);
      if (search.value !== state.q) search.value = state.q;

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
        // The text in the search box stays.
        state = { tag: [], year: [], q: state.q };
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
      each(document.querySelectorAll('a[href]:not([href^="#"]), img[src], form[action], link[rel~="icon"]'), function (el) {
        var name = el.hasAttribute("href") ? "href" : el.hasAttribute("src") ? "src" : "action";
        el.setAttribute(name, el[name]);
      });
      var data = document.documentElement.dataset;
      data.content_root = new URL(data.content_root || "./", location.href).pathname;
      window.addEventListener("popstate", function () {
        state = fromAddress();
        render();
      });
      search.parentElement.hidden = false;
      // Sphinx marks these words in the post opened from a result.
      list.addEventListener("click", function (e) {
        if (!state.q || !e.target.closest(".post-row__title a")) return;
        var words = parsed().words.map(function (term) { return term.raw; });
        if (words.length) localStorage.setItem("sphinx_highlight_terms", words.join(" "));
      });
      // Typing replaces the address, so Back does not step through each letter.
      search.addEventListener("input", function () {
        state.q = search.value;
        render();
        history.replaceState(null, "", address());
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
