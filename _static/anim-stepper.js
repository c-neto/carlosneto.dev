/*
 * Step-by-step player for the animated diagrams of the ``animation``
 * directive (scripts/animation/).
 *
 * Markup the directive writes:
 *   <figure class="anim-stepper" data-steps="/_static/<path>/">
 *     <img src="/_static/<path>/step-1.webp" alt="..." loading="lazy">
 *   </figure>
 *
 * The folder in data-steps holds steps.json ({"steps": [{"src", "ms"}]}) and
 * one WebP per step. Without JavaScript the first step shows.
 *
 * Interaction: click the left or right side of the image to go back or
 * forward, the middle to pause or play. The click zones show no icons. Space plays or pauses the animation
 * most visible on screen, and the left and right arrows change its step. The diagram sits on a white card in both themes,
 * with a gray border while playing and a blue one while paused. The segmented
 * bar under the image fills while each step plays, and each segment jumps to
 * its step.
 *
 * Where the browser has ImageDecoder (WebCodecs), the player decodes the
 * frames itself and draws them on a canvas, so pause freezes the exact frame.
 * Elsewhere it shows each step's WebP in the <img>, which the browser cannot
 * freeze, so pause lets the current step finish and holds on its last frame.
 * If decoding fails or the first frame comes out blank on the canvas (seen on
 * Chrome for Android), the player switches to the <img> for good.
 */
(function () {
  "use strict";

  function zone(cls, label) {
    var b = document.createElement("button");
    b.type = "button";
    b.className = "anim-stepper__zone " + cls;
    b.setAttribute("aria-label", label);
    return b;
  }

  function now() {
    return performance.now();
  }

  function build(fig, img, base, steps, canFreeze) {
    var n = steps.length;
    var idx = 0;
    var auto = false; // advance to the next step when this one ends
    var running = false; // the current step is animating
    var held = false; // the current step ended and holds its last frame
    var token = 0; // invalidates async work from a previous step
    var timer = null;
    var pending = null;
    var dueAt = 0;
    var remaining = 0;
    var elapsedBase = 0;
    var runSince = 0;
    var objectUrl = null;
    var blobs = {};
    var decoders = {};

    function load(i) {
      if (!blobs[i]) {
        blobs[i] = fetch(base + steps[i].src).then(function (r) {
          if (!r.ok) throw new Error(r.status);
          return r.blob();
        });
      }
      return blobs[i];
    }

    function decoder(i) {
      if (!decoders[i]) {
        decoders[i] = load(i)
          .then(function (blob) { return blob.arrayBuffer(); })
          .then(function (buf) {
            var d = new ImageDecoder({ data: buf, type: "image/webp" });
            return d.tracks.ready
              .then(function () { return d.completed; })
              .then(function () { return d; });
          });
      }
      return decoders[i];
    }

    // Stage: the image with three click zones on top of it.
    var stage = document.createElement("div");
    stage.className = "anim-stepper__stage";
    img.parentNode.insertBefore(stage, img);
    stage.appendChild(img);
    var canvas = null;
    var ctx = null;
    if (canFreeze) {
      canvas = document.createElement("canvas");
      canvas.className = "anim-stepper__canvas";
      canvas.setAttribute("role", "img");
      canvas.setAttribute("aria-label", img.alt);
      canvas.hidden = true;
      stage.insertBefore(canvas, img);
      ctx = canvas.getContext("2d");
    }
    // The card border shows whether the animation plays or is paused.
    var prev = zone("anim-stepper__zone--prev", "Previous step");
    var toggle = zone("anim-stepper__zone--toggle", "Pause");
    var next = zone("anim-stepper__zone--next", "Next step");
    stage.append(prev, toggle, next);

    // Track: one segment per step, filled while the step plays.
    var track = document.createElement("div");
    track.className = "anim-stepper__track";
    var fills = steps.map(function (_, i) {
      var seg = document.createElement("button");
      seg.type = "button";
      seg.className = "anim-stepper__seg";
      seg.setAttribute("aria-label", "Go to step " + (i + 1) + " of " + n);
      var fill = document.createElement("span");
      fill.className = "anim-stepper__fill";
      seg.appendChild(fill);
      seg.addEventListener("click", function () { manual(i); });
      track.appendChild(seg);
      return fill;
    });
    var status = document.createElement("span");
    status.className = "anim-stepper__sr";
    status.setAttribute("aria-live", "polite");
    track.appendChild(status);
    fig.appendChild(track);

    // --- timing -------------------------------------------------------------

    function elapsed() {
      return elapsedBase + (running ? now() - runSince : 0);
    }

    // Runs fn after ms of playing time. While paused, the wait is stored and
    // resumes with the player.
    function after(ms, fn) {
      clearTimeout(timer);
      pending = fn;
      remaining = Math.max(0, ms);
      if (running) {
        dueAt = now() + remaining;
        timer = setTimeout(function () {
          var f = pending;
          pending = null;
          if (f) f();
        }, remaining);
      }
    }

    // --- progress bar -------------------------------------------------------

    function setFill(el, pct, ms) {
      el.style.transition = "none";
      el.style.width = pct + "%";
      if (ms) {
        void el.offsetWidth; // restart the transition from the width above
        el.style.transition = "width " + ms + "ms linear";
        el.style.width = "100%";
      }
    }

    function syncBar() {
      fills.forEach(function (f, k) { if (k !== idx) setFill(f, k < idx ? 100 : 0); });
      var total = steps[idx].ms;
      var pct = held ? 100 : Math.min(100, (elapsed() / total) * 100);
      if (running) setFill(fills[idx], pct, Math.max(0, total - elapsed()));
      else setFill(fills[idx], pct);
    }

    // --- UI state -----------------------------------------------------------

    function showsPause() {
      return canFreeze ? running : running && auto;
    }

    function render() {
      var pause = showsPause();
      toggle.setAttribute("aria-label", pause ? "Pause" : "Play");
      fig.classList.toggle("is-playing", pause);
      fig.classList.toggle("is-paused", !pause);
      status.textContent = "Step " + (idx + 1) + " of " + n;
      fills.forEach(function (f, k) { f.parentNode.classList.toggle("is-current", k === idx); });
    }

    // --- playback -----------------------------------------------------------

    function stepEnd() {
      if (auto) {
        playStep((idx + 1) % n, true);
        return;
      }
      elapsedBase = steps[idx].ms;
      running = false;
      held = true;
      syncBar();
      render();
    }

    function begin(my) {
      // Called when the first frame of the step is on screen.
      if (my !== token) return;
      elapsedBase = 0;
      runSince = now();
      syncBar();
    }

    // A 16x16 copy of the canvas with no visible pixel means the browser
    // drew the frame blank.
    function canvasIsBlank() {
      try {
        var probe = document.createElement("canvas");
        probe.width = probe.height = 16;
        var p = probe.getContext("2d");
        p.drawImage(canvas, 0, 0, 16, 16);
        var px = p.getImageData(0, 0, 16, 16).data;
        for (var a = 3; a < px.length; a += 4) if (px[a] !== 0) return false;
        return true;
      } catch (e) {
        return false;
      }
    }

    // Leave the canvas for the <img> and replay the current step there.
    function useImg() {
      if (!canFreeze) return;
      canFreeze = false;
      canvas.hidden = true;
      img.hidden = false;
      playStep(idx, running || auto);
    }

    function drawFrame(d, k, count, my) {
      d.decode({ frameIndex: k }).then(function (r) {
        var frame = r.image;
        if (my !== token) {
          frame.close();
          return;
        }
        if (canvas.width !== frame.displayWidth) {
          canvas.width = frame.displayWidth;
          canvas.height = frame.displayHeight;
        }
        // Frames have a transparent background, so clear before drawing.
        ctx.clearRect(0, 0, canvas.width, canvas.height);
        ctx.drawImage(frame, 0, 0);
        var dur = (frame.duration || 0) / 1000;
        frame.close();
        if (canvas.hidden) {
          if (canvasIsBlank()) {
            useImg();
            return;
          }
          canvas.hidden = false;
          img.hidden = true;
        }
        if (k === 0) begin(my);
        if (k + 1 < count) {
          after(dur, function () { drawFrame(d, k + 1, count, my); });
        } else {
          after(Math.max(dur, steps[idx].ms - elapsed()), stepEnd);
        }
      }).catch(function () {
        if (my === token) useImg();
      });
    }

    // Plays step i from its first frame.
    function playStep(i, run) {
      token += 1;
      var my = token;
      clearTimeout(timer);
      pending = null;
      idx = i;
      held = false;
      running = run;
      elapsedBase = 0;
      runSince = now();
      syncBar();
      render();
      if (canFreeze) {
        decoder(i).then(function (d) {
          if (my !== token) return;
          drawFrame(d, 0, d.tracks.selectedTrack.frameCount, my);
        }).catch(function () {
          if (my === token) useImg();
        });
        decoder((i + 1) % n).catch(function () {});
      } else {
        load(i).then(function (blob) {
          if (my !== token) return;
          // A fresh object URL makes the browser restart the animation.
          var old = objectUrl;
          objectUrl = URL.createObjectURL(blob);
          img.src = objectUrl;
          if (old) setTimeout(function () { URL.revokeObjectURL(old); }, 1000);
          begin(my);
          after(steps[i].ms, stepEnd);
        }).catch(function () {});
        load((i + 1) % n);
      }
    }

    function pause() {
      elapsedBase = elapsed();
      running = false;
      clearTimeout(timer);
      remaining = Math.max(0, dueAt - now());
      syncBar();
    }

    function resume() {
      running = true;
      runSince = now();
      if (pending) after(remaining, pending);
      syncBar();
    }

    function manual(i) {
      auto = false;
      playStep((i + n) % n, true);
    }

    function togglePlay() {
      if (held) {
        auto = true;
        playStep((idx + 1) % n, true);
      } else if (!canFreeze) {
        // The image can't be frozen: pause stops at the end of this step.
        auto = !auto;
      } else if (running) {
        pause();
      } else {
        auto = true;
        resume();
      }
      render();
    }

    prev.addEventListener("click", function () { manual(idx - 1); });
    next.addEventListener("click", function () { manual(idx + 1); });
    toggle.addEventListener("click", togglePlay);
    fig.tabIndex = 0;
    fig.setAttribute("aria-label", "Animated diagram. Left and right arrows change the step, space plays or pauses.");
    fig.addEventListener("keydown", function (e) {
      if (e.key === "k") { togglePlay(); e.preventDefault(); }
    });
    players.push({
      fig: fig,
      toggle: togglePlay,
      prev: function () { manual(idx - 1); },
      next: function () { manual(idx + 1); },
    });

    fig.classList.add("is-ready");
    render();

    // Start from step 1 when the figure first scrolls into view.
    var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    function start() {
      auto = !reduce;
      playStep(0, !reduce || !canFreeze);
    }
    if ("IntersectionObserver" in window) {
      var io = new IntersectionObserver(function (entries) {
        if (entries.some(function (e) { return e.isIntersecting; })) {
          io.disconnect();
          start();
        }
      }, { threshold: 0.4 });
      io.observe(fig);
    } else {
      start();
    }
  }

  function decoderSupport() {
    if (!("ImageDecoder" in window) || !ImageDecoder.isTypeSupported) return Promise.resolve(false);
    return ImageDecoder.isTypeSupported("image/webp").catch(function () { return false; });
  }

  function init(fig) {
    var img = fig.querySelector("img");
    var base = fig.getAttribute("data-steps");
    if (!img || !base || !window.fetch) return;
    if (base.slice(-1) !== "/") base += "/";
    Promise.all([
      fetch(base + "steps.json").then(function (r) {
        if (!r.ok) throw new Error(r.status);
        return r.json();
      }),
      decoderSupport(),
    ])
      .then(function (res) {
        var m = res[0];
        if (m && m.steps && m.steps.length) build(fig, img, base, m.steps, res[1]);
      })
      .catch(function () {});
  }

  // Space plays or pauses the animation most visible on screen, and the left
  // and right arrows change its step, instead of scrolling the page. With no
  // animation on screen, the keys keep their usual behavior.
  var players = [];

  function visibleArea(el) {
    var r = el.getBoundingClientRect();
    var w = Math.min(r.right, window.innerWidth) - Math.max(r.left, 0);
    var h = Math.min(r.bottom, window.innerHeight) - Math.max(r.top, 0);
    return w > 0 && h > 0 ? w * h : 0;
  }

  var KEYS = { " ": "toggle", ArrowLeft: "prev", ArrowRight: "next" };

  function keyTarget(e) {
    if (!KEYS[e.key] || e.shiftKey || e.ctrlKey || e.metaKey || e.altKey || e.isComposing) return null;
    var t = e.target;
    var inPlayer = t.closest && t.closest("figure.anim-stepper");
    // Leave space alone in fields and on other controls of the page.
    if (!inPlayer && t.closest && t.closest("input, textarea, select, button, a, summary, [contenteditable], [role=button]")) {
      return null;
    }
    var best = null;
    var bestArea = 0;
    players.forEach(function (p) {
      var a = p.fig === inPlayer ? Infinity : visibleArea(p.fig);
      if (a > bestArea) { best = p; bestArea = a; }
    });
    return best;
  }

  function onKey(e) {
    var p = keyTarget(e);
    if (!p) return;
    // keyup too: a focused button inside the player would otherwise click.
    e.preventDefault();
    if (e.type !== "keydown") return;
    var action = KEYS[e.key];
    // Holding space would flicker between play and pause; holding an arrow
    // keeps stepping.
    if (action === "toggle" && e.repeat) return;
    p[action]();
  }

  function boot() {
    document.querySelectorAll("figure.anim-stepper[data-steps]").forEach(init);
    document.addEventListener("keydown", onKey);
    document.addEventListener("keyup", onKey);
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", boot);
  else boot();
})();
