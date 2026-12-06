/* 全站工具：字級調整＋全站搜尋
   載入方式：<script src="js/site.js"></script>（子目錄用 ../js/site.js）
   字級在 head 執行，立即套用，避免閃動。 */
(function () {
  "use strict";

  /* ---------- 站台根目錄 ---------- */
  var ROOT = "/";
  var me = document.currentScript;
  if (me && me.src) {
    var i = me.src.indexOf("/js/site.js");
    if (i > -1) ROOT = me.src.slice(0, i + 1);
  }

  /* ---------- 字級 ---------- */
  var SIZES = [
    { px: 17, label: "字級：標準" },
    { px: 18.5, label: "字級：大" },
    { px: 20, label: "字級：特大" },
    { px: 22, label: "字級：最大" }
  ];
  var FKEY = "shuman-font";

  function readLevel() {
    var v = 0;
    try { v = parseInt(localStorage.getItem(FKEY) || "0", 10) || 0; } catch (e) {}
    return Math.min(Math.max(v, 0), SIZES.length - 1);
  }

  function applyLevel(v) {
    document.documentElement.style.fontSize = SIZES[v].px + "px";
    try { localStorage.setItem(FKEY, String(v)); } catch (e) {}
  }

  applyLevel(readLevel());

  /* ---------- 小提示 ---------- */
  var toastTimer = null;
  function toast(msg) {
    var t = document.getElementById("sh-toast");
    if (!t) {
      t = document.createElement("div");
      t.id = "sh-toast";
      t.className = "sh-toast";
      document.body.appendChild(t);
    }
    t.textContent = msg;
    t.className = "sh-toast show";
    clearTimeout(toastTimer);
    toastTimer = setTimeout(function () { t.className = "sh-toast"; }, 1700);
  }

  /* ---------- 搜尋索引 ---------- */
  var INDEX = [], loading = null;

  function loadIndex() {
    if (loading) return loading;
    loading = fetch(ROOT + "search-index.json", { cache: "no-cache" })
      .then(function (r) { return r.ok ? r.json() : []; })
      .then(function (d) { INDEX = Array.isArray(d) ? d : []; return INDEX; })
      .catch(function () { INDEX = []; return INDEX; });
    return loading;
  }

  function norm(s) {
    return (s || "").toLowerCase().replace(/\s+/g, " ").trim();
  }

  function search(q) {
    q = norm(q).replace(/\s+/g, "");
    if (!q) return [];
    var out = [];
    for (var i = 0; i < INDEX.length; i++) {
      var it = INDEX[i];
      var t = it._t || (it._t = norm(it.t));
      var d = it._d || (it._d = norm(it.d));
      var k = it._k || (it._k = norm(it.k));
      if (t.indexOf(q) < 0 && k.indexOf(q) < 0 && d.indexOf(q) < 0) continue;
      var sc = 0;
      if (t.indexOf(q) > -1) sc += 24;
      if (k.indexOf(q) > -1) sc += 8;
      if (d.indexOf(q) > -1) sc += 4;
      if (t === q) sc += 30;
      if (t.indexOf(q) === 0) sc += 12;
      sc -= Math.min(t.length, 80) * 0.04;
      out.push({ s: sc, it: it });
    }
    out.sort(function (a, b) { return b.s - a.s; });

    /* 結果太少時，用二字詞放寬（例如「睡不著」也能找到「睡不好」的內容） */
    if (out.length < 4 && q.length >= 3) {
      var seen = {};
      out.forEach(function (x) { seen[x.it.u + "|" + x.it.t] = 1; });
      var grams = [];
      for (var g = 0; g < q.length - 1; g++) grams.push(q.substr(g, 2));
      for (var j = 0; j < INDEX.length; j++) {
        var it2 = INDEX[j];
        var key = it2.u + "|" + it2.t;
        if (seen[key]) continue;
        var t2 = it2._t || (it2._t = norm(it2.t));
        var d2 = it2._d || (it2._d = norm(it2.d));
        var k2 = it2._k || (it2._k = norm(it2.k));
        var sc2 = 0;
        for (var h = 0; h < grams.length; h++) {
          if (t2.indexOf(grams[h]) > -1) sc2 += 4;
          if (k2.indexOf(grams[h]) > -1) sc2 += 2;
          if (d2.indexOf(grams[h]) > -1) sc2 += 1;
        }
        if (sc2 >= 6) out.push({ s: sc2, it: it2 });
      }
      out.sort(function (a, b) { return b.s - a.s; });
    }
    return out.slice(0, 12).map(function (x) { return x.it; });
  }

  /* ---------- 介面 ---------- */
  var wrap, input, body, items = [], active = 0, timer = null;
  var HOT = ["睡不著", "心很慌", "被批評", "親人過世", "放不下", "打坐", "金錢", "生病"];

  function el(tag, cls, txt) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (txt != null) e.textContent = txt;
    return e;
  }

  function renderEmpty() {
    body.innerHTML = "";
    body.appendChild(el("div", "sh-empty", "輸入關鍵字，例如「睡不著」「被批評」「親人過世」。"));
    var chips = el("div", "sh-chips");
    HOT.forEach(function (w) {
      var b = el("button", null, w);
      b.type = "button";
      b.addEventListener("click", function () {
        input.value = w;
        run(true);
      });
      chips.appendChild(b);
    });
    body.appendChild(chips);
  }

  function renderResults(list, q) {
    body.innerHTML = "";
    items = [];
    active = 0;
    if (!list.length) {
      body.appendChild(el("div", "sh-empty", "找不到「" + q + "」的結果。換個說法試試，或到「法語問心」用生活化的句子問。"));
      var more = el("div", "sh-chips");
      var a = el("a", null, "去法語問心問問");
      a.href = ROOT + "ask.html";
      a.className = "btn";
      more.appendChild(a);
      body.appendChild(more);
      return;
    }
    list.forEach(function (it) {
      var a = el("a", "sh-item");
      a.href = ROOT + it.u;
      var b = el("b");
      if (it.c && it.c !== it.t) b.appendChild(el("span", "sh-cat", it.c));
      b.appendChild(document.createTextNode(it.t));
      a.appendChild(b);
      if (it.d) a.appendChild(el("span", null, it.d));
      a.addEventListener("mouseenter", function () {
        items.forEach(function (x) { x.classList.remove("active"); });
        a.classList.add("active");
      });
      body.appendChild(a);
      items.push(a);
    });
  }

  function run(force) {
    var q = input.value.trim();
    if (!q) { renderEmpty(); return; }
    if (!INDEX.length && loading) {
      loadIndex().then(function () { run(true); });
    }
    if (!INDEX.length && !loading) {
      body.innerHTML = "";
      body.appendChild(el("div", "sh-empty", "搜尋資料載入中……"));
      loadIndex().then(function () { run(true); });
      return;
    }
    if (!force && !INDEX.length) return;
    renderResults(search(q), q);
  }

  function onInput() {
    clearTimeout(timer);
    timer = setTimeout(function () { run(); }, 130);
  }

  function open() {
    wrap.classList.add("open");
    document.body.style.overflow = "hidden";
    loadIndex();
    input.value = "";
    renderEmpty();
    setTimeout(function () { input.focus(); }, 30);
  }

  function close() {
    wrap.classList.remove("open");
    document.body.style.overflow = "";
  }

  function build() {
    var header = document.querySelector("header .nav");
    if (header) {
      var tools = el("div", "nav-tools");
      tools.innerHTML =
        '<button id="sh-open" class="tool-btn" type="button" aria-label="全站搜尋">' +
        '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="7" fill="none" stroke="currentColor" stroke-width="2"/>' +
        '<path d="M16.4 16.4 21 21" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>' +
        '<span class="tool-txt">搜尋</span></button>' +
        '<button id="sh-fontbtn" class="tool-btn" type="button" aria-label="調整字級" title="調整字級">' +
        '<span class="sh-aa">Aa</span><span class="tool-txt">字級</span></button>';
      header.appendChild(tools);
    }

    wrap = el("div", "sh-wrap");
    wrap.setAttribute("role", "dialog");
    wrap.setAttribute("aria-modal", "true");
    wrap.setAttribute("aria-label", "全站搜尋");
    wrap.innerHTML =
      '<div class="sh-panel">' +
      '<div class="sh-head">' +
      '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="7" fill="none" stroke="currentColor" stroke-width="2"/>' +
      '<path d="M16.4 16.4 21 21" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>' +
      '<input id="sh-input" type="search" placeholder="搜尋文章、問答、開示……" autocomplete="off" aria-label="搜尋關鍵字">' +
      '<button class="sh-close" type="button" aria-label="關閉搜尋">✕</button>' +
      '</div><div class="sh-body"></div>' +
      '<div class="sh-foot">' +
      (window.matchMedia && window.matchMedia("(max-width:859px)").matches
        ? "點選結果開啟" : "Enter 開啟第一筆・Esc 關閉") +
      '</div>' +
      '</div>';
    document.body.appendChild(wrap);

    input = document.getElementById("sh-input");
    body = wrap.querySelector(".sh-body");

    input.addEventListener("input", onInput);
    input.addEventListener("keydown", function (e) {
      if (e.key === "Enter") {
        e.preventDefault();
        if (items[active]) items[active].click();
      } else if (e.key === "ArrowDown") {
        e.preventDefault();
        move(1);
      } else if (e.key === "ArrowUp") {
        e.preventDefault();
        move(-1);
      }
    });

    wrap.addEventListener("click", function (e) {
      if (e.target === wrap) close();
    });
    wrap.querySelector(".sh-close").addEventListener("click", close);

    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && wrap.classList.contains("open")) close();
    });

    var openBtn = document.getElementById("sh-open");
    if (openBtn) {
      openBtn.addEventListener("click", open);
      openBtn.addEventListener("mouseenter", loadIndex);
      openBtn.addEventListener("focus", loadIndex);
    }

    var fontBtn = document.getElementById("sh-fontbtn");
    if (fontBtn) {
      fontBtn.addEventListener("click", function () {
        var next = (readLevel() + 1) % SIZES.length;
        applyLevel(next);
        toast(SIZES[next].label);
      });
    }
  }

  function move(d) {
    if (!items.length) return;
    items[active].classList.remove("active");
    active = (active + d + items.length) % items.length;
    items[active].classList.add("active");
    if (items[active].scrollIntoView) items[active].scrollIntoView({ block: "nearest" });
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", build);
  } else {
    build();
  }
})();
