/*
 * Word wrap button of the code blocks, beside the copy button of
 * sphinx-copybutton. It wraps the long lines of its block, or lets them
 * scroll again. Only the view changes, the copied text stays the same.
 */
(function () {
  "use strict";

  var ICON = '<svg viewBox="0 0 24 24" aria-hidden="true">' +
    '<path d="M3 6h18M3 12h15a3 3 0 0 1 0 6h-4m2-2-2 2 2 2M3 18h7"/></svg>';

  function add(block) {
    var button = document.createElement("button");
    button.type = "button";
    button.className = "wrapbtn";
    button.title = "Toggle word wrap";
    button.setAttribute("aria-label", "Toggle word wrap");
    button.setAttribute("aria-pressed", "false");
    button.innerHTML = ICON;
    button.addEventListener("click", function () {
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
