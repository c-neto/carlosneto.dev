/*
 * Dropdown buttons of the post header ("AI TL;DR" and "Share", scripts/share).
 *
 * Each button toggles its menu. Escape or a click outside closes it. "Copy
 * link" puts the post URL on the clipboard and reads "Copied" for a moment.
 */
(function () {
  "use strict";

  // The Clipboard API needs HTTPS (or localhost) and a focused page. When it
  // is missing or refuses, fall back to selecting the text and execCommand.
  function copyText(text) {
    var api = navigator.clipboard && window.isSecureContext
      ? navigator.clipboard.writeText(text)
      : Promise.reject();
    return api.catch(function () {
      var area = document.createElement("textarea");
      area.value = text;
      area.setAttribute("readonly", "");
      area.style.position = "fixed";
      area.style.opacity = "0";
      document.body.appendChild(area);
      area.select();
      var ok = false;
      try { ok = document.execCommand("copy"); } catch (e) { ok = false; }
      area.remove();
      if (!ok) throw new Error("copy failed");
    });
  }

  function init(box) {
    var btn = box.querySelector(".aor-menu__btn");
    var menu = box.querySelector(".aor-menu__panel");
    var copy = box.querySelector(".aor-menu__copy");

    function setOpen(open) {
      menu.hidden = !open;
      btn.setAttribute("aria-expanded", open ? "true" : "false");
    }

    btn.addEventListener("click", function () {
      setOpen(menu.hidden);
    });

    menu.addEventListener("click", function (e) {
      if (e.target.closest("a")) setOpen(false);
    });

    if (copy) copy.addEventListener("click", function () {
      var url = copy.dataset.url || location.href;
      copyText(url).then(function () {
        copy.classList.add("is-copied");
        copy.lastChild.textContent = "Copied";
        setTimeout(function () {
          copy.classList.remove("is-copied");
          copy.lastChild.textContent = "Copy link";
          setOpen(false);
        }, 1000);
      }, function () {
        // Both methods refused: let the reader copy the URL by hand.
        window.prompt("Copy this link:", url);
      });
    });

    document.addEventListener("click", function (e) {
      if (!box.contains(e.target)) setOpen(false);
    });

    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && !menu.hidden) {
        setOpen(false);
        btn.focus();
      }
    });
  }

  function start() {
    document.querySelectorAll(".aor-menu").forEach(init);
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", start);
  } else {
    start();
  }
})();
