/*
 * The References of a post as one row of chips, one per source, so that a long
 * list takes a line or two of screen. The source is the "(Project)" at the end
 * of each link title. A chip opens the links of its source below the row,
 * and a source left alone is a direct link. In a short list, every source left
 * alone gets its own link.
 * Without JavaScript, and in the Atom feed, the plain list stays.
 */
(() => {
  const list = document.querySelector("section#references > ul");
  const items = list ? [...list.children] : [];
  if (!items.length) return;
  list.classList.add("refs");
  const short = items.length <= 6;

  const MAX_GROUPS = 5;
  const SOURCE = /\s*\(([^()]*(?:\([^()]*\)[^()]*)?)\)$/;
  const sources = new Map();

  for (const item of items) {
    const link = item.querySelector("a.reference");
    const match = link?.textContent.match(SOURCE);
    const name = match ? match[1] : "";
    if (match && link.childNodes.length === 1) {
      // The suffix is hidden while the list shows a single source.
      const suffix = document.createElement("span");
      suffix.className = "refs__source";
      suffix.textContent = match[0];
      link.textContent = link.textContent.slice(0, match.index);
      link.append(suffix);
    }
    if (!sources.has(name)) sources.set(name, []);
    sources.get(name).push(item);
  }

  // The biggest sources get a chip of their own, the rest share "Other".
  const named = [...sources].filter(([name]) => name).sort((a, b) => b[1].length - a[1].length);
  const groups = named.filter(([, links]) => links.length > 1).slice(0, MAX_GROUPS);
  const rest = items.filter((item) => !groups.some(([, links]) => links.includes(item)));

  const bar = document.createElement("div");
  bar.className = "refs__bar";
  list.id = "refs-list";
  list.hidden = true;
  let open = null;

  const chip = (label, links, single) => {
    const button = document.createElement("button");
    button.type = "button";
    button.className = "chip";
    button.setAttribute("aria-controls", list.id);
    button.setAttribute("aria-expanded", "false");
    const count = document.createElement("span");
    count.className = "chip__count";
    count.textContent = links.length;
    button.append(label, count);
    button.addEventListener("click", () => {
      if (open) {
        open.classList.remove("is-on");
        open.setAttribute("aria-expanded", "false");
      }
      open = open === button ? null : button;
      list.hidden = !open;
      if (!open) return;
      button.classList.add("is-on");
      button.setAttribute("aria-expanded", "true");
      list.classList.toggle("refs--single", single);
      for (const item of items) item.hidden = !links.includes(item);
      list.scrollTop = 0;
    });
    bar.append(button);
  };

  // A lone leftover needs no panel: its chip is the link itself.
  const direct = (item) => {
    const link = item.querySelector("a.reference");
    const anchor = document.createElement("a");
    anchor.className = "chip";
    anchor.href = link.href;
    anchor.title = link.textContent;
    anchor.textContent = `${link.querySelector(".refs__source")?.textContent.replace(SOURCE, "$1") || link.textContent} ↗`;
    bar.append(anchor);
  };

  for (const [name, links] of groups) chip(name, links, true);
  const linked = rest.every((item) => item.querySelector("a.reference"));
  if (linked && (short || rest.length === 1)) rest.forEach(direct);
  else if (rest.length) chip(groups.length ? "Other" : "All", rest, false);
  // "All" shows the titles, which the direct links leave out.
  if (groups.length || (short && linked && items.length > 1)) chip("All", items, false);
  list.before(bar);
})();
