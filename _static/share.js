/*
 * Share row of the post header (scripts/share).
 *
 * The "Share" pill toggles a small menu with LinkedIn, WhatsApp, Telegram and
 * "Copy link". Escape or a click outside closes it. "Copy link" puts the post
 * URL on the clipboard and reads "Copied" for a moment.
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

  function init(row) {
    var url = row.dataset.url || location.href;
    var anchor = row.querySelector(".aor-share__anchor");
    var btn = row.querySelector(".aor-share__btn");
    var menu = row.querySelector(".aor-share__menu");
    var copy = row.querySelector(".aor-share__copy");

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

    copy.addEventListener("click", function () {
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
      if (!anchor.contains(e.target)) setOpen(false);
    });

    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && !menu.hidden) {
        setOpen(false);
        btn.focus();
      }
    });
  }

  function start() {
    document.querySelectorAll(".aor-share").forEach(init);
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", start);
  } else {
    start();
  }
})();
