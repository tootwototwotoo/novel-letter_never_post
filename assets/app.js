/* 《未寄出的信》阅读页交互：
 * - 字号调节（A− / A / A+）
 * - 阅读进度：滚动位置保存到 localStorage，章节页顶部进度条
 * - 首页“继续阅读”横幅
 * - 左右方向键翻章
 */
(function () {
  "use strict";

  var STORE_KEY = "wxjcdx:read-state"; // 统一存一块，避免散乱
  var state = load();

  function load() {
    try {
      return JSON.parse(localStorage.getItem(STORE_KEY)) || {};
    } catch (e) {
      return {};
    }
  }
  function save() {
    try {
      localStorage.setItem(STORE_KEY, JSON.stringify(state));
    } catch (e) { /* 隐私模式等场景静默失败 */ }
  }

  // ---------- 字号调节 ----------
  var SIZE_KEY = "wxjcdx:font-size";
  function currentSize() {
    var v = 0;
    try { v = parseInt(localStorage.getItem(SIZE_KEY), 10) || 0; } catch (e) {}
    if (v < -1) v = -1;
    if (v > 1) v = 1;
    return v;
  }
  document.body.setAttribute("data-size", String(currentSize()));

  var ctl = document.querySelector(".fontctl");
  if (ctl) {
    ctl.addEventListener("click", function (e) {
      var btn = e.target.closest("button[data-size]");
      if (!btn) return;
      var v = Math.max(-1, Math.min(1, currentSize() + parseInt(btn.dataset.size, 10)));
      try { localStorage.setItem(SIZE_KEY, String(v)); } catch (e) {}
      document.body.setAttribute("data-size", String(v));
    });
  }

  // ---------- 章节页：进度条 + 保存滚动位置 ----------
  var isChapter = !!document.querySelector(".progressbar");
  if (isChapter) {
    var bar = document.getElementById("progressbar");
    var chapterPath = location.pathname.split("/").pop();

    function updateProgress() {
      var doc = document.documentElement;
      var max = doc.scrollHeight - window.innerHeight;
      var pct = max > 0 ? (window.scrollY / max) * 100 : 0;
      bar.style.width = pct + "%";
      state["last:" + chapterPath] = {
        y: window.scrollY,
        at: Date.now(),
      };
      state["lastChapter"] = chapterPath;
      save();
    }
    window.addEventListener("scroll", updateProgress, { passive: true });
    updateProgress();

    // 恢复上次阅读位置
    var prev = state["last:" + chapterPath];
    if (prev && typeof prev.y === "number") {
      requestAnimationFrame(function () {
        window.scrollTo(0, Math.min(prev.y, document.documentElement.scrollHeight));
      });
    }

    // 左右方向键翻章
    document.addEventListener("keydown", function (e) {
      if (e.defaultPrevented) return;
      var tag = (e.target && e.target.tagName) || "";
      if (/INPUT|TEXTAREA|SELECT/.test(tag)) return;
      if (e.key === "ArrowLeft") {
        var p = document.querySelector('.footnav a.btn[href*="chapters/"]:first-of-type');
        if (p) window.location.href = p.getAttribute("href");
      } else if (e.key === "ArrowRight") {
        var n = document.querySelector('.footnav a.btn[href*="chapters/"]:last-of-type');
        if (n) window.location.href = n.getAttribute("href");
      }
    });
  }

  // ---------- 首页：继续阅读横幅 ----------
  var resume = document.getElementById("resume");
  if (resume) {
    var last = state["lastChapter"];
    if (last) {
      var link = document.querySelector('.toc-list a[href*="' + last.replace(/"/g, "") + '"]');
      if (link) {
        var num = link.querySelector(".toc-num");
        var label = (num ? num.textContent + " " : "") + link.textContent.trim();
        resume.innerHTML =
          '<span>继续阅读：</span><a href="chapters/' + encodeURI(last) + '">' + label + "</a>" +
          '<button class="clear" type="button">清除记录</button>';
        resume.hidden = false;
        resume.querySelector(".clear").addEventListener("click", function () {
          delete state["lastChapter"];
          save();
          resume.hidden = true;
        });
      }
    }
  }
})();
