# AGENTS.md｜殊曼讀心官方網站

> 見額法師弘法網站。跨 Agent、跨電腦的專案藍圖。**每次開工先讀這份＋`handoff.md`。**

## 專案目標

把法師的弘法內容（開示、法訊、文章、著作、短片）整理成一個讓陌生人 5 分鐘內找到入口的網站，並持續被搜尋引擎與信眾找到。

## 技術架構

| 項目 | 內容 |
|---|---|
| 形式 | 純靜態 HTML/CSS/JS，**無框架、無建置流程** |
| 主機 | GitHub Pages（`victorhsu0426/shifu-shuman-site`） |
| 網域 | `https://shifu-shuman.org/`（CNAME，Porkbun DNS，HTTPS 已開） |
| 樣式 | 全部集中在 `style.css`（暖米色系 `#faf7f0` / 主色 `#8a6d3b`） |
| 追蹤 | GTM `GTM-MZXHTLMV` + GA（每頁 head） |
| 部署 | `git push` 後 1–3 分鐘自動生效 |

## 主要頁面

| 檔案 | 用途 |
|---|---|
| `index.html` | 首頁：橫幅 → 法語問心搜尋 → 今日短開示 → 最新法訊 → 英文版書 → 修訂版 → 行事曆 → Podcast/社群 |
| `about-me.html` | 見額法師（原 `jiane.html`，舊檔為轉址頁） |
| `dharma-events.html` | 法訊（原 `faxun.html`） |
| `dharma-talks.html` | 佛法覺音，19 張播放清單卡片分 6 區（入門首選／法華／經典／戒律／英文／專題） |
| `platform-sutra.html` + `platform-sutra/*.html` | 六祖壇經 7 集：摘要、章節、完整逐字稿（預設收合） |
| `shorts.html` | 短開示（36 支，格狀＋下載） |
| `ask.html` | 法語問心：關鍵字檢索 511 筆開示＋時間軸片段，推薦 3 部 |
| `chat.html` | 與師父對話（AI，接 Netlify 函式） |
| `privacy.html` | 隱私權說明 |
| `faq.html` | 菩提覺見（Q&A，原 `juejian.html`） |
| `english.html` | 英文介紹頁（一頁式） |
| `articles/` | 殊曼覺文 7 篇（原 `jiaowen/`） |
| `wallpaper.html` | 法語桌布 38 張 |
| `books.html` | 出版著作 |

舊網址轉址頁（noindex + meta refresh）：`jiane.html`、`faxun.html`、`jueyin.html`、`juejian.html`、`juelv.html`

## 資料檔

| 檔案 | 說明 | 版控 |
|---|---|---|
| `shorts.json` | 短片清單（檔名＋大小），首頁與 `shorts.html` 讀取 | ✅ |
| `shorts/*.mp4` | 短片本體，540p、+faststart、每支 1–7MB | ✅ |
| `dharma-ask.json` | 法語問心題庫（511 筆，含章節時間碼） | ✅ |
| `_kb/chunks.json` | 對話用知識庫（7659 段，10MB） | ❌ gitignore |

## 外部服務

| 服務 | 用途 | 位置 |
|---|---|---|
| Netlify 站台 `shuman-chat` | 跑 `/netlify/functions/chat.js`（AI 代理） | `https://shuman-chat.netlify.app` |
| Netlify 環境變數 | `GEMINI_API_KEY`（主）、`GROQ_API_KEY`（備） | Netlify 後台 |
| 知識庫 URL | `https://shuman-chat.netlify.app/kb/chunks.json` | 函式內 `KB_URL` 預設值 |
| Google Search Console | 已驗證網域資源、sitemap 已提交 | — |

## 工作約定

1. **大改動先另存新檔預覽**（例如 `index-new.html`），使用者確認後才取代。
2. **不可刪除使用者資料**：影片、圖片、文章一律先問；刪檔前確認沒有任何頁面引用。
3. **改網址一定同步**：`sitemap.xml`、`canonical`、`og:url`、全站導覽、舊址轉址頁。
4. **金鑰不進版控**：API key 只放 Netlify 環境變數或本機暫存。
5. **中文訊息**：commit 訊息、回報一律繁體中文。
6. 網站是給信眾看的，**文案要莊重、不要行銷腔**。

## 進度（2026-12 完成）

- [x] 全站網址英文化（about-me / faq / pilgrimage / dharma-talks / dharma-events / articles）
- [x] 首頁安頓漏斗改版（法語問心、短開示、最新法訊、兩本書）
- [x] 短開示系統（36 支、原生全螢幕、重整換片、下載）
- [x] 繁簡切換（OpenCC）、英文介紹頁
- [x] SEO：全站 meta/OG/JSON-LD、sitemap、robots、Search Console
- [x] 六祖壇經 7 集專頁（含逐字稿）
- [x] 法語問心（開示檢索）
- [x] 與師父對話（AI，含逐字稿出處）
- [x] 隱私權說明
- [x] YouTube 528 支影片說明欄網址更新為 `shifu-shuman.org`
- [ ] 短開示只上架 36 支（頻道 105 支）
- [ ] 逐字稿做成公開文章（SEO）
- [ ] 每月健檢（使用者主動觸發）
