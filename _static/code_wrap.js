/*
 * Word wrap button of the code blocks, beside the copy button of
 * sphinx-copybutton. It wraps the long lines of its block, or lets them
 * scroll again. While wrapped, the rest of a broken line hangs indented after a
 * hooked arrow, so it can't be mistaken for a new line. Only the view changes, the
 * copied text stays the same.
 */
(function () {
  "use strict";

  var ICON = '<svg viewBox="0 0 24 24" aria-hidden="true">' +
    '<path d="M3 6h18M3 12h15a3 3 0 0 1 0 6h-4m2-2-2 2 2 2M3 18h7"/></svg>';

  // Put each line of the code in its own <span>, keeping the highlighting, so
  // that CSS can indent what wraps. The text, newlines included, is unchanged.
  function splitLines(pre) {
    var lines = [document.createElement("span")];
    var open = []; // highlighting spans around the text being read

    function target() {
      var node = lines[lines.length - 1];
      open.forEach(function (wrapper) {
        var last = node.lastChild;
        if (!last || last.wrapOf !== wrapper) {
          last = node.appendChild(wrapper.cloneNode(false));
          last.wrapOf = wrapper;
        }
        node = last;
      });
      return node;
    }

    function walk(node) {
      if (node.nodeType !== Node.TEXT_NODE) {
        open.push(node);
        Array.prototype.forEach.call(node.childNodes, walk);
        open.pop();
        return;
      }
      node.textContent.split(/(?<=\n)/).forEach(function (part) {
        target().appendChild(document.createTextNode(part));
        if (part.slice(-1) === "\n") lines.push(document.createElement("span"));
      });
    }

    Array.prototype.forEach.call(pre.childNodes, walk);
    if (!lines[lines.length - 1].textContent) lines.pop();
    pre.textContent = "";
    lines.forEach(function (line) {
      line.className = "wrap-line";
      line.style.setProperty("--indent", Math.min(line.textContent.match(/^ */)[0].length, 16));
      pre.appendChild(line);
    });
  }

  function add(block) {
    var button = document.createElement("button");
    button.type = "button";
    button.className = "wrapbtn";
    button.title = "Toggle word wrap";
    button.setAttribute("aria-label", "Toggle word wrap");
    button.setAttribute("aria-pressed", "false");
    button.innerHTML = ICON;
    button.addEventListener("click", function () {
      var pre = block.querySelector("pre");
      if (!pre.querySelector(".wrap-line")) splitLines(pre);
      var on = block.classList.toggle("is-wrapped");
      button.setAttribute("aria-pressed", on ? "true" : "false");
    });
    block.appendChild(button);
  }

  function init() {
    document.querySelectorAll("div.highlight").forEach(add);
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
  else init();
})();
