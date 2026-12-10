# handoff.md｜交接給下一個 session／另一台電腦

## ⏯️ 目前做到哪

2026-12-04 完成五件事並已推上 GitHub（`e0c1878`）：

1. **YouTube 說明欄全部更新完畢**：528 支影片的 `sites.google.com/view/shuman-shi` 已全數換成 `https://shifu-shuman.org/`（今晚排程跑了 44 支，其餘先前完成，0 失敗）。
2. **法語問心題庫補齊**：`dharma-ask.json` 511 筆（補進 2 支新短片）。
3. **清掉三個沒被引用的超大 PNG**（共 5.7MB）。
4. **首頁與書封圖片壓縮**：banner 84KB、法訊海報 84/81/81KB、英文書 63KB、中文書 41KB（原 163–344KB）。
5. **新增「八十八佛迎春祈福法會」海報**：首頁「最新法訊」最上方＋`dharma-events.html`「正在進行的活動」最上方。圖檔 `images/poster-88buddhas.jpg`（937×1678，203KB）。

## 🚦 目前狀態

- 網站線上正常：首頁、法訊、覺音、覺文、覺見、著作、短開示、法語問心、六祖壇經、隱私、英文頁全部 200。
- 「與師父對話」正常（Gemini 為主、Groq 備援，回覆附出處）。
- 首頁與 34 個頁面的導覽一致（見額法師 ▼、佛法覺音 ▼ 各含子項）。
- 無未 commit 的變更。

## ➡️ 下一步（建議）

1. **短開示上架補齊**：網站 36 支、頻道 105 支。若要全上，需下載→壓 540p→產封面→更新 `shorts.json`（每支 3–7MB）。
2. **逐字稿做成公開文章**：`E:\誌麟\見額法師\arcrun知識庫` 有 233 份，可產出 SEO 頁面（參考 `platform-sutra` 的做法）。
3. 每月健檢：死連結、sitemap、GA/Search Console 數據（使用者主動喊才做）。

## ⚠️ 注意事項（換電腦必看）

- **知識庫不在版控**：`_kb/chunks.json` 被 gitignore。換電腦要重跑
  `python tools\build_kb.py`（需要 `E:\誌麟\見額法師\arcrun知識庫` 的 233 份 .md），
  再把產出的 `_kb\chunks.json` 複製到 Netlify 部署目錄的 `kb\` 下一起部署。
- **Netlify 部署指令**（手動 zip 部署不會編譯函式，一定用 CLI）：
  ```
  npx netlify-cli deploy --prod --site 08d6e96c-ea65-44da-a260-a1c5732efd47 ^
    --dir <含 kb/chunks.json 的目錄> --functions netlify\functions
  ```
- **YouTube API 授權**：`client_secrets.json` 在 `E:\誌麟\見額法師\2026\`；
  OAuth token 在 `C:\Users\USER\AppData\Local\Temp\opencode\ytupd\token.json`（暫存，重開機可能被清）。
  換電腦要重跑 `upload.py --auth-only`，並確認授權時選的是「殊曼讀心-見額法師」頻道（不是個人頻道）。
  每日配額 10,000 點，每次更新影片說明扣 50 點（約 200 支/天）。
- **排程已結束**：`aut_23e738434001KaS2GOm6c70ReI`（19:00 YouTube 續跑）狀態為 done，不會再跑。
- **資安**：使用過兩組 Netlify Personal Access Token，請確認都已在
  https://app.netlify.com/user/applications#personal-access-tokens 撤銷。
  `GEMINI_API_KEY` 保存在 Netlify 環境變數，**不需要**放進 repo。

## 🕐 最後更新

2026-12-04 20:10（OpenCode Agent @ LAPTOP-L6AUO02G）｜Git push：✅ 已推

## 🆕 2026-12-05 補充

- AI 搜尋優化已上線：`robots.txt` 開放 AI 爬蟲、新增 `llms.txt`、`faq.html` 加 FAQPage、覺文 7 篇加 Article。
- Bing Webmaster 已由使用者完成驗證與索引提交。
- **曾誤將 `docs/app-評估方案.md` 提交到公開 repo，已改寫歷史並強制推送移除（`9f3cbe0`）**。
  另一台電腦若已 pull 過舊版本，請執行：`git fetch origin && git reset --hard origin/main`。

## 🆕 2026-12-06 全站搜尋與字級

- 新增 `js/site.js`：全站搜尋（站內頁面＋511 筆法語問心＋37 支短開示，索引 `search-index.json` 共 585 筆）與字級四段（17／18.5／20／22px，localStorage 記憶）。
- 重建搜尋索引：`python tools\build_search_index.py`；把腳本注入新頁面：`python tools\add_site_tools.py`（新增頁面後記得跑一次）。
- 新增第二批常見煩惱 4 篇：`relationship`、`money`、`parenting`、`illness`。
- 清掉 OneDrive 同步衝突副本（`*-LAPTOP-L6AUO02G`，含 `.git` 內的殘留）。
- 注意：`search-index.json` 要與頁面同步更新，否則搜尋會缺新頁。

## 🆕 2026-12-06 法華經全景 12 集單集頁

- 新增 `talks/<youtube-id>.html` 12 頁與 `talks/index.html` 系列總覽；每頁含章節時間碼、逐字稿（收合）、上一集／下一集、VideoObject＋BreadcrumbList。
- 工具：`tools/fetch_talk_transcript.py`（抓 YouTube 上傳的 zh-Hant 字幕，快取在 `_talk_cache/`，已 gitignore）、`tools/build_talk_pages.py`（摘要與重點寫在 META，重跑即可重建）。
- 佛法覺音「法華經全景」卡片改連站內 `talks/index.html`；sitemap 增至 56 條；`llms.txt` 已加入系列連結；全站 `style.css?v=3`。
- 兩頁「不在乎不要怕」樣板（FHAU5TBOLxo、8zmfVFPv6X0）暫未上線，已列 gitignore。
- 下一批：天台宗五時八教 10 支（字幕已確認有 zh-Hant），META 補摘要即可。

## 🆕 2026-12-06 天台宗五時八教 10 集

- `talks/` 新增 10 頁（elxsPIknoR8、inhcEkU9R4M、Rv0GN6NIbnI、X6LyKOhq1c0、uF2KilLJuvc、dJpr4ct1BjA、HTstIxhZPNI、ylCrVlNRb4g、okdmsqwEFJk、dEVSI1bad5Q）。
- `talks/index.html` 改為雙系列總覽：法華 12 集、天台 10 集。
- 佛法覺音「天台教觀」卡改連 `talks/index.html#tiantai`；sitemap 66 條；搜尋索引 608 筆（法華 13、天台 10）；IndexNow 已送。
- 天台各集 H1 為「天台宗五時八教要義（第 N 集）」，瀏覽器標題另加主題。
- 下一批可選：金剛經 3 支、十善戒 3 支、華嚴（英文）3 支；或補無字幕影片的逐字稿。

## 🆕 2026-12-06 單集導讀重構＋六祖壇經

- `talks/` 改為三層：總覽 `talks/index.html` → 各系列 `fahua.html`（法華 12）、`tiantai.html`（天台 10）、`liuzu.html`（六祖壇經 7）。
- 六祖壇經七集頁保留原網址（`platform-sutra/0N-*.html`），改為站內播放器，章節與字幕時間碼可直接跳秒；麵包屑與結構化資料改指 `talks/liuzu.html`。
- 舊 `platform-sutra.html` 已下架，改成 noindex 轉址到 `talks/liuzu.html`（若要完全 404 再處理）。
- 導覽列、佛法覺音卡片、sitemap（68 條）、llms.txt、搜尋索引（610 筆）都已更新。

## 🆕 2026-12-06 404 頁與六祖壇經去英文

- 新增 `404.html`（GitHub Pages 自訂 404）：法語「不在乎，不要怕」、回首頁／單集導讀／法語問心／全站搜尋、熱門連結。
- 刪除 `platform-sutra.html`（不再轉址，舊網址直接 404）。
- 六祖壇經七集頁移除「English summary」，系列頁移除英文簡介。

## 🆕 2026-12-06 Google Tag Manager 標準安裝

- 新增 `tools/gtm.py`：把全站換成標準 GTM 片段（head + body noscript），可重複執行；`build_talk_pages.py` 產頁後會自動套用。
- 全站 76 頁已更新，GTM 容器 `GTM-MZXHTLMV`；移除原本混用 gtag 的寫法。
- 本機實測：dataLayer 收到 gtm.js／gtm.dom／gtm.load，`google_tag_manager` 正常載入。
- 待辦（使用者端）：GTM 後台建立 GA4 設定標籤並發布，才會開始收資料。

## 🆕 2026-12-06 GA4 事件追蹤

- 新增 `js/track.js`（全站 76 頁已注入）：outbound_click、video_start、chapter_jump、video_play、ask_search（只記方法與結果數，不記問題文字）、site_search_click、lang_toggle、page_404。
- 事件推入 dataLayer，需在 GTM 容器建立對應的「GA4 事件」標籤才會進 GA4。
- 注意：網站使用的 GTM-MZXHTLMV 不在目前可登入的三個 GTM 帳號內；自有容器為 GTM-TVX7VCGR（shifu-shuman，目前空白）。

## 🆕 2026-12-06 GTM 切換至自有容器

- 網站 GTM 由不可登入的 `GTM-MZXHTLMV` 改為自有 `GTM-TVX7VCGR`（帳戶 shifu-shuman）。
- 新容器已發布版本 2：Google Analytics 代碼（G-JK6HMTMMSF，Initialization - All Pages）＋ GA4 事件標籤（事件名稱 `{{Event}}`，觸發條件為自訂事件 regex）。
- 轉送事件：video_start、chapter_jump、video_play、ask_search、site_search_click、outbound_click、lang_toggle、page_404。
- 全站 76 頁與 `tools/gtm.py` 均已更新；舊 ID 無殘留。

## 🆕 2026-12-06 GTM 事件參數（版本 3）

- 容器 GTM-TVX7VCGR 發布版本 3：新增資料層變數 `DLV - video_id`、`DLV - social_network`、`DLV - link_domain`。
- GA4 事件標籤加入三個事件參數，值分別對應上述變數；之後可在 GA4 依影片、社群平台、外連網域分析。
- 其餘參數（chapter_time、method、results、result_category、video_file）尚未加入，需要時再補。

## 🆕 2026-12-09 對話出處與無資料回覆

- `netlify/functions/chat.js`：出處只保留公開 YouTube 影片（19 部）與本站書籍（《不在乎不要怕》《始終心要今說》）；其餘逐字稿只作理解，不顯示標題、不標出處。
- 新增檢索相關性判斷（Gemini 小額呼叫）：摘錄與問題主題不符就回覆「目前收錄的開示裡還沒有找到相關內容」；並把摘錄改為「最相關片段」而非開場。
- `chat.html`：出處改為「影片／書籍」標籤＋可點連結。
- 部署：`npx.cmd netlify-cli deploy --prod --site 08d6e96c-ea65-44da-a260-a1c5732efd47 --dir <含kb/chunks.json的目錄> --functions netlify/functions`（Netlify CLI 已登入 shuchilin0426@gmail.com）。

## 🆕 2026-12-10 法語問心相關性門檻

- 新增 `netlify/functions/relevance.js`：以 Gemini 對「問題 vs 前 3 部候選開示」評分 0–100。
- `ask.html`：送出問題後先顯示「正在確認相關性…」，分數 <95 改顯示「師父目前的開示中還沒有直接談到」，不列影片；服務失敗則照常顯示（不擋）。
- 輸入改為 500ms 防抖，避免每次打字都呼叫。
- chat.js／relevance.js CORS 允許 localhost 與 127.0.0.1。

## 🆕 2026-12-10 法語問心：門檻 85＋相近提示＋同義詞

- `ask.html`：相關性門檻改 85；85–94 顯示「師父沒有直接談到，以下是主題相近」提示；<85 回覆沒有直接談到。
- 同義詞新增睡眠組（睡不著／失眠／睡不好／睡眠／入睡 ↔ 觀息／數息／呼吸／放鬆），並提高同義詞命權重。
- `relevance.js` 改為一次對前 10 部候選逐項評分（0–100），前端取 ≥85 的前 3 部；服務失敗時照常顯示。
