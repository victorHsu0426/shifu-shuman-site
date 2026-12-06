/* 事件追蹤：把行為推入 dataLayer，由 GTM 轉送 GA4。
   隱私原則：不記錄訪客輸入的問題內容、不記錄完整外部網址參數。 */
(function () {
  "use strict";

  function dl(obj) {
    window.dataLayer = window.dataLayer || [];
    window.dataLayer.push(obj);
  }

  function pagePath() {
    return location.pathname;
  }

  /* 1. 外部連結／社群 */
  document.addEventListener("click", function (e) {
    var a = e.target && e.target.closest ? e.target.closest("a[href]") : null;
    if (!a) return;
    var href = a.getAttribute("href") || "";
    if (/^(mailto:|tel:|#)/.test(href)) return;
    var url;
    try { url = new URL(a.href, location.href); } catch (err) { return; }
    if (url.hostname === location.hostname) return;
    var host = url.hostname.replace(/^www\./, "");
    var net = "";
    if (/facebook/.test(host)) net = "facebook";
    else if (/instagram/.test(host)) net = "instagram";
    else if (/youtube|youtu\.be/.test(host)) net = "youtube";
    else if (/line\.me/.test(host)) net = "line";
    else if (/spotify|podcasts\.apple/.test(host)) net = "podcast";
    dl({ event: "outbound_click", link_domain: host, social_network: net, page_path: pagePath() });
  }, true);

  /* 2. 單集頁：開始播放、章節跳轉 */
  document.addEventListener("click", function (e) {
    if (!e.target || !e.target.closest) return;
    var play = e.target.closest(".talk-play");
    if (play) {
      var box = play.closest(".talk-player") || document.getElementById("player");
      dl({
        event: "video_start",
        video_id: (box && box.dataset.id) || "",
        video_title: (box && box.dataset.title) || "",
        page_path: pagePath()
      });
    }
    var ch = e.target.closest(".talk-chapters button[data-t], .tt[data-t]");
    if (ch) {
      var p = ch.closest("#player") || document.getElementById("player");
      dl({
        event: "chapter_jump",
        video_id: (p && p.dataset.id) || "",
        chapter_time: parseInt(ch.getAttribute("data-t"), 10) || 0,
        page_path: pagePath()
      });
    }
  }, true);

  /* 3. HTML5 影片播放（短開示等） */
  document.addEventListener("play", function (e) {
    var v = e.target;
    if (!v || v.tagName !== "VIDEO") return;
    var src = v.currentSrc || v.src || "";
    var name = src.split("/").pop().split("?")[0];
    dl({ event: "video_play", video_file: name, page_path: pagePath() });
  }, true);

  /* 4. 法語問心：只記方法與結果數，不記問題文字 */
  function resultCount() {
    var g = document.getElementById("res-grid");
    return g ? g.querySelectorAll("a").length : 0;
  }
  document.addEventListener("submit", function (e) {
    if (e.target && e.target.id === "ask-form") {
      dl({ event: "ask_search", method: "form", results: resultCount(), page_path: pagePath() });
    }
  }, true);
  document.addEventListener("click", function (e) {
    if (e.target && e.target.closest && e.target.closest(".chip")) {
      setTimeout(function () {
        dl({ event: "ask_search", method: "chip", results: resultCount(), page_path: pagePath() });
      }, 60);
    }
  }, true);

  /* 5. 全站搜尋：點了哪一類結果 */
  document.addEventListener("click", function (e) {
    var it = e.target && e.target.closest ? e.target.closest(".sh-item") : null;
    if (!it) return;
    var cat = it.querySelector(".sh-cat");
    dl({ event: "site_search_click", result_category: cat ? cat.textContent : "", page_path: pagePath() });
  }, true);

  /* 6. 繁簡切換 */
  document.addEventListener("click", function (e) {
    if (e.target && e.target.id === "lang-toggle") {
      dl({ event: "lang_toggle", page_path: pagePath() });
    }
  }, true);

  /* 7. 404（僅 404 頁會執行） */
  if (document.documentElement.getAttribute("data-404") === "1") {
    dl({ event: "page_404", page_path: pagePath() });
  }
})();
