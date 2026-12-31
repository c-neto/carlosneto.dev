/*
 * The References of a post as one row of chips, one per source, so that a long
 * list takes a line or two of screen. The source is the "(Project)" at the end
 * of each link title. A chip opens the links of its source below the row,
 * even when the source has a single link. In a short list, every source gets a
 * chip of its own.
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

  // In a long list the biggest sources get a chip of their own, and the single
  // links share "Other".
  const named = [...sources].filter(([name]) => name).sort((a, b) => b[1].length - a[1].length);
  const groups = short ? named : named.filter(([, links]) => links.length > 1).slice(0, MAX_GROUPS);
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

  for (const [name, links] of groups) chip(name, links, true);
  // A lone leftover keeps the name of its source.
  if (rest.length === 1) {
    const [name] = [...sources].find(([, links]) => links.includes(rest[0]));
    chip(name || "Other", rest, Boolean(name));
  } else if (rest.length) {
    chip(groups.length ? "Other" : "All", rest, false);
  }
  if (groups.length && bar.children.length > 1) chip("All", items, false);
  list.before(bar);
})();
