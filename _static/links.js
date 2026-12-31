/* Links externos, feeds e links para outros posts no meio do texto abrem em nova aba. */
(function () {
  "use strict";
  document.addEventListener("click", function (e) {
    var a = e.target.closest && e.target.closest("a[href]");
    if (!a) return;
    var url = new URL(a.href, location.href);
    if (!/^https?:$/.test(url.protocol)) return;
    var inPostText = a.closest(".blog-post") && !a.closest(".ablog__prev-next, .read-next")
      && url.pathname !== location.pathname;
    if (url.origin === location.origin && !inPostText && !/\.xml$/i.test(url.pathname)) {
      a.removeAttribute("target");
      return;
    }
    a.target = "_blank";
    a.relList.add("noopener");
  }, true);
})();
