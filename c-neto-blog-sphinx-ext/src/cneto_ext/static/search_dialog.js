/*
 * The search box of Ctrl+K / ⌘K, on every page and with any theme: the three
 * posts that best match what is being typed, and the way to the other results
 * in the list of /blog/. It matches like that list does (post_filter.js), and
 * ranks the matches: first by the words found in the title, then by the typed
 * words that appear one after the other, then by the tags, summary and text,
 * and last by date. With nothing typed it shows the most recent posts.
 *
 * A theme opens it from a button with the attribute data-search-open.
 */
(function () {
  "use strict";

  var LIMIT = 3;
  var dialog, input, results, label;
  var rows = [];
  var selected = 0;
  var posts = null;
  var loading = null;
  var failed = false;

  function base() {
    return new URL(document.documentElement.dataset.content_root || "./", location.href);
  }

  function get(name) {
    return fetch(new URL(name, base())).then(function (r) {
      if (!r.ok) throw new Error(name + ": " + r.status);
      return r.json();
    });
  }

  // The words of a text between single spaces, without punctuation, so that
  // "Helm Tips: Inspect" holds the sequence "tips inspect".
  function spaced(text) {
    return " " + text.replace(/[^a-z0-9]+/g, " ").trim() + " ";
  }

  // Fetched when the box is first opened.
  function load() {
    if (loading) return;
    var plain = window.cnetoSearch.plain;
    failed = false;
    loading = Promise.all([get("blog-posts.json"), get("blog-search.json")]).then(function (data) {
      posts = data[0].map(function (post) {
        var body = data[1][post.doc] || "";
        // The excerpt leaves out what the row already shows: date line and title.
        post.body = body.replace(/^Publication Date: \S+ /, "");
        if (post.body.indexOf(post.title + " ") === 0) post.body = post.body.slice(post.title.length + 1);
        post.plain = {
          title: plain(post.title), tags: plain(post.tags.join(" ")),
          summary: plain(post.summary), body: plain(body)
        };
        post.names = {
          title: post.plain.title.split(/[^a-z0-9]+/), tags: post.plain.tags.split(/[^a-z0-9]+/)
        };
        post.spaced = {
          title: spaced(post.plain.title), summary: spaced(post.plain.summary), body: spaced(post.plain.body)
        };
        return post;
      });
      render();
    }).catch(function () {
      loading = null;
      failed = true;
      render();
    });
  }

  // Where one word is found in a post: in the title, or else the weight of the
  // best other place. A loose match ("opsr") counts when nothing has the word.
  function locate(post, term) {
    var p = post.plain;
    var found = {
      title: p.title.indexOf(term.text) !== -1,
      other: p.tags.indexOf(term.text) !== -1 ? 3 : p.summary.indexOf(term.text) !== -1 ? 2 :
        p.body.indexOf(term.text) !== -1 ? 1 : 0
    };
    if (!found.title && !found.other && !term.phrase && !term.not) {
      if (window.cnetoSearch.loose(post.names.title, term.text)) found.title = true;
      else if (window.cnetoSearch.loose(post.names.tags, term.text)) found.other = 1;
    }
    return found;
  }

  // How much of the query appears in sequence: each pair of neighbour words
  // counts, more when it is in the title, then in the summary, then in the text.
  function sequence(post, groups) {
    var total = 0;
    for (var i = 1; i < groups.length; i += 1) {
      var best = 0;
      groups[i - 1].forEach(function (first) {
        groups[i].forEach(function (second) {
          var pair = spaced(first.text).trimEnd() + " " + spaced(second.text).trim();
          var weight = post.spaced.title.indexOf(pair) !== -1 ? 13 : post.spaced.summary.indexOf(pair) !== -1 ? 12 :
            post.spaced.body.indexOf(pair) !== -1 ? 11 : 0;
          best = Math.max(best, weight);
        });
      });
      total += best;
    }
    return total;
  }

  // The rank of a post, or null when it does not match the query.
  function rank(post, groups) {
    var title = 0;
    var other = 0;
    var typed = [];
    var matches = groups.every(function (group) {
      var positive = group.filter(function (term) { return !term.not; });
      var found = positive.map(function (term) { return locate(post, term); });
      var passes = found.some(function (f) { return f.title || f.other; }) || group.some(function (term) {
        var f = term.not && locate(post, term);
        return f && !f.title && !f.other;
      });
      if (positive.length) typed.push(positive);
      if (found.some(function (f) { return f.title; })) title += 1;
      other += Math.max.apply(null, [0].concat(found.map(function (f) { return f.other; })));
      return passes;
    });
    return matches ? { post: post, title: title, sequence: sequence(post, typed), other: other } : null;
  }

  // The summary, or the text around a word that the summary does not have.
  function excerpt(post, words) {
    var inSummary = words.some(function (term) { return post.plain.summary.indexOf(term.text) !== -1; });
    if (inSummary) return post.summary;
    var shown = window.cnetoSearch.plain(post.body);
    var at = -1;
    words.forEach(function (term) {
      var i = shown.indexOf(term.text);
      if (i !== -1 && (at === -1 || i < at)) at = i;
    });
    if (at === -1) return post.summary;
    var start = Math.max(at - 60, 0);
    return (start ? "..." : "") + post.body.slice(start, start + 160).trim() +
      (start + 160 < post.body.length ? "..." : "");
  }

  function element(tag, name, text) {
    var el = document.createElement(tag);
    el.className = "quick-search__" + name;
    if (text) el.textContent = text;
    return el;
  }

  function select(i) {
    if (!rows.length) return input.removeAttribute("aria-activedescendant");
    selected = (i + rows.length) % rows.length;
    rows.forEach(function (row, n) { row.setAttribute("aria-selected", n === selected ? "true" : "false"); });
    input.setAttribute("aria-activedescendant", rows[selected].id);
    rows[selected].scrollIntoView({ block: "nearest" });
  }

  function addRow(row, href) {
    row.href = href;
    row.id = "quick-search-" + rows.length;
    row.setAttribute("role", "option");
    rows.push(row);
    results.appendChild(row);
  }

  function render() {
    results.textContent = "";
    rows = [];
    if (!posts) {
      label.textContent = failed ? "Search is not available" : "Loading...";
      return select(0);
    }

    var query = input.value.trim();
    var groups = window.cnetoSearch.parse(query);
    var words = [];
    groups.forEach(function (group) {
      group.forEach(function (term) { if (!term.not) words.push(term); });
    });
    // posts come newest first, and sort() keeps that order between equals.
    var found = posts.map(function (post) { return rank(post, groups); })
      .filter(Boolean)
      .sort(function (a, b) { return b.title - a.title || b.sequence - a.sequence || b.other - a.other; });

    label.textContent = !query ? "Recent posts" : !found.length ? "No posts found" :
      found.length + (found.length === 1 ? " post" : " posts");

    found.slice(0, LIMIT).forEach(function (match) {
      var post = match.post;
      var row = element("a", "item");
      var title = element("span", "title", post.title);
      var text = element("span", "text", excerpt(post, words));
      var meta = element("span", "meta", [post.date].concat(post.tags.slice(0, 3)).filter(Boolean).join(" · "));
      row.append(title, meta, text);
      addRow(row, new URL(post.url, base()).href);
      if (typeof _highlightText === "function") {
        words.forEach(function (term) {
          _highlightText(title, term.raw, "highlighted");
          _highlightText(text, term.raw, "highlighted");
        });
      }
    });

    if (query && found.length > LIMIT) {
      var more = element("a", "more", "See all " + found.length + " results");
      addRow(more, new URL("blog/?q=" + encodeURIComponent(query), base()).href);
    }
    select(0);
  }

  function build() {
    dialog = document.createElement("dialog");
    dialog.className = "quick-search";
    dialog.setAttribute("aria-label", "Search posts");

    input = element("input", "input");
    input.type = "text";
    input.placeholder = "Search posts...";
    input.autocomplete = "off";
    input.spellcheck = false;
    input.setAttribute("role", "combobox");
    input.setAttribute("aria-label", "Search posts");
    input.setAttribute("aria-expanded", "true");
    input.setAttribute("aria-controls", "quick-search-results");

    label = element("p", "label");
    label.setAttribute("aria-live", "polite");
    results = element("div", "results");
    results.id = "quick-search-results";
    results.setAttribute("role", "listbox");
    dialog.append(input, label, results);
    document.body.appendChild(dialog);

    input.addEventListener("input", function () { load(); render(); });
    input.addEventListener("keydown", function (e) {
      if (e.isComposing) return;
      if (e.key === "ArrowDown" || e.key === "ArrowUp") {
        e.preventDefault();
        select(selected + (e.key === "ArrowDown" ? 1 : -1));
      } else if (e.key === "Enter") {
        e.preventDefault();
        if (rows[selected]) rows[selected].click();
      }
    });
    results.addEventListener("mousemove", function (e) {
      var i = rows.indexOf(e.target.closest("a"));
      if (i !== -1 && i !== selected) select(i);
    });
    // A click outside the box closes it; so does opening a result.
    dialog.addEventListener("click", function (e) {
      var link = e.target.closest("a");
      if (e.target === dialog) return dialog.close();
      if (!link || e.metaKey || e.ctrlKey || e.shiftKey) return;
      // Sphinx marks these words in the post that is opened.
      var words = window.cnetoSearch.parse(input.value).reduce(function (all, group) {
        return all.concat(group.filter(function (t) { return !t.not; }).map(function (t) { return t.raw; }));
      }, []);
      if (words.length) localStorage.setItem("sphinx_highlight_terms", words.join(" "));
      dialog.close();
    });
  }

  function open() {
    if (!dialog) build();
    if (!dialog.open) dialog.showModal();
    input.select();
    load();
    render();
  }

  // Before the theme: its own Ctrl+K and search button give way to this box.
  window.addEventListener("keydown", function (e) {
    if (!(e.metaKey || e.ctrlKey) || e.altKey || e.shiftKey || e.key.toLowerCase() !== "k") return;
    e.preventDefault();
    e.stopImmediatePropagation();
    if (dialog && dialog.open) dialog.close(); else open();
  }, true);

  document.addEventListener("click", function (e) {
    if (!e.target.closest || !e.target.closest("[data-search-open]")) return;
    e.preventDefault();
    e.stopPropagation();
    open();
  }, true);
})();
