/* Menu do celular, janela de busca e botões das barras laterais. */
(function () {
  "use strict";
  var dialog = document.querySelector(".search-dialog");
  var modifier = document.querySelector(".topbar-search__mod");
  if (modifier && /Mac|iPhone|iPad/.test(navigator.platform)) modifier.textContent = "⌘";

  // Painel do índice da página, à direita. No celular ele cobre a página.
  var tocSwitch = document.querySelector(".toc-switch");
  var narrow = window.matchMedia("(max-width: 959.98px)");
  function tocIsOpen() { return !!tocSwitch && tocSwitch.getAttribute("aria-expanded") === "true"; }
  function setToc(open) {
    tocSwitch.setAttribute("aria-expanded", open);
    tocSwitch.title = (open ? "Hide" : "Show") + " table of contents";
    tocSwitch.setAttribute("aria-label", tocSwitch.title);
  }

  // Abaixo de 1200px as duas barras juntas espremem o texto: abrir uma fecha a outra.
  var tight = window.matchMedia("(max-width: 1199.98px)");
  function closeOther(selector) {
    var other = document.querySelector(selector + '[aria-expanded="true"]');
    if (tight.matches && other) other.click();
  }

  document.addEventListener("click", function (e) {
    var target = e.target;
    if (target.closest(".toc-switch")) {
      if (!tocIsOpen()) closeOther(".sidebar-switch");
      setToc(!tocIsOpen());
    }
    else if (tocIsOpen() && narrow.matches) {
      // Toque fora só fecha; num item do índice, fecha e segue o link.
      if (!target.closest(".site-toc")) e.preventDefault();
      if (!target.closest(".site-toc") || target.closest("a")) setToc(false);
    }
    if (target.closest(".menu-toggle")) document.body.classList.toggle("menu-open");
    else if (!target.closest(".site-sidebar")) document.body.classList.remove("menu-open");

    if (target.closest(".topbar-search")) dialog.showModal();
    else if (target === dialog) dialog.close();

    var sidebar = target.closest(".sidebar-switch");
    if (sidebar) {
      var open = sidebar.getAttribute("aria-expanded") !== "true";
      if (open) closeOther(".toc-switch");
      sidebar.setAttribute("aria-expanded", open);
      sidebar.title = (open ? "Hide" : "Show") + " tags and recent posts";
      sidebar.setAttribute("aria-label", sidebar.title);
    }
  });

  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape" && tocIsOpen() && narrow.matches) setToc(false);
    if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "k") {
      e.preventDefault();
      dialog.showModal();
    }
  });
})();
