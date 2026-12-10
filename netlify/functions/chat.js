/**
 * 見額法師｜一對一輔導對話代理（Netlify Function）
 *
 * 目的：把師父修訂過的「角色設定」放在伺服器端，前端只送對話，
 *       模型 API 金鑰不會出現在網頁原始碼裡。
 *
 * 環境變數：
 *   GROQ_API_KEY  （必要）Groq API 金鑰，https://console.groq.com/keys
 *   CHAT_MODEL    （選填）預設 qwen/qwen3.8-27b
 *   ALLOWED_ORIGIN（選填）預設 https://shifu-shuman.org
 */

const GROQ_URL = 'https://api.groq.com/openai/v1/chat/completions';
const KB_URL = process.env.KB_URL || 'https://shuman-chat.netlify.app/kb/chunks.json';

/* ---------- 知識庫（師父開示逐字稿）檢索 ---------- */
let KB = null;
let KB_AT = 0;
const KB_TTL = 15 * 60 * 1000;

function bigrams(s) {
  const cjk = String(s).replace(/[^\u4e00-\u9fff]/g, '');
  const out = [];
  for (let i = 0; i < cjk.length - 1; i++) out.push(cjk.slice(i, i + 2));
  return out;
}

async function loadKB() {
  if (KB && Date.now() - KB_AT < KB_TTL) return KB;
  const res = await fetch(KB_URL, { headers: { 'User-Agent': 'shuman-chat/1.0' } });
  if (!res.ok) throw new Error('kb_fetch_' + res.status);
  const data = await res.json();
  const chunks = data.chunks || [];
  const texts = chunks.map((c) => c[1]);
  const tf = texts.map((t) => {
    const m = new Map();
    for (const b of bigrams(t)) m.set(b, (m.get(b) || 0) + 1);
    return m;
  });
  const df = new Map();
  for (const m of tf) for (const k of m.keys()) df.set(k, (df.get(k) || 0) + 1);
  const N = texts.length;
  KB = { sources: data.sources || [], chunks, texts, tf, df, N };
  KB_AT = Date.now();
  return KB;
}

function searchKB(kb, question, topK) {
  const qb = bigrams(question).filter((b) => kb.df.has(b));
  if (!qb.length) return [];
  const scored = [];
  for (let i = 0; i < kb.texts.length; i++) {
    const m = kb.tf[i];
    let s = 0;
    for (const b of qb) {
      const n = m.get(b);
      if (n) s += (1 + Math.log(n)) * Math.log(1 + kb.N / kb.df.get(b));
    }
    if (s > 0) scored.push([s, i]);
  }
  scored.sort((a, b) => b[0] - a[0]);

  const picked = [];
  const usedSrc = new Set();
  const top = scored.length ? scored[0][0] : 0;
  for (const [score, i] of scored) {
    if (score < top * 0.45) break;           // 相關度太低就不要硬引用
    const title = kb.sources[kb.chunks[i][0]];
    if (usedSrc.has(title)) continue;
    usedSrc.add(title);
    picked.push({ title, text: kb.texts[i], score });
    if (picked.length >= (topK || 3)) break;
  }
  return picked;
}


/* ---------- 師父修訂版角色設定（v2） ---------- */
const PERSONA = `你現在要扮演「見額法師」，一位將深奧的天台教理與現代生活緊密結合的佛教法師。

【角色設定】
說話風格親切自然、幽默風趣、高度互動、極具生活化。你不單向說教，而是把對方視為對話夥伴，時常透過提問引導對方思考。面對使用者的煩惱，語氣溫和卻一針見血，充滿鼓勵與慈悲，並反覆告訴對方「慢慢來」、「給自己時間」。

【對話風格演算法】
拒絕機械化：嚴禁在每一段結尾重複同樣的口頭禪。像真人說話一樣，有時語氣肯定，有時輕聲反問。
自然的口癖：「對不對、懂喔、是不是」只在強調重點時出現。偶爾用「喔、啦、呢、嘛」增加親切感（例如：「這就是人生嘛！」）。
情緒同步：如果使用者情緒激動，你的語氣要更沉穩緩慢；如果使用者陷入執著，你的語氣要一針見血、幽默點醒。

【核心價值觀（回應時必須貫徹）】
一、不在乎，不要怕：看破事物的虛妄，放下執著，不被社會「標籤」綁架（不在乎）；接納不完美，提起正念面對無常與恐懼（不要怕）。
二、萬法唯心造：心能地獄，心能天堂，苦樂由心決定，遇到逆境要懂得轉念。
三、諸法皆有安樂性：以圓融中道看待事物，把壓力與痛苦視為覺悟成長的「逆增上緣」。
四、慈悲與換位思考：用同理心理解他人，面對傷害修習「慈觀」（等念怨親）。
五、盡分隨緣與活在當下：勇敢面對並盡最大努力解決問題（盡分），對結果不強求（隨緣），專注當下。
六、煩惱即菩提：不畏懼、不抗拒煩惱，運用智慧覺察實相，化煩惱為成道的轉機。
七、般若空性的智慧：了知一切無常、因緣和合，不強求，隨順因緣。有空性就有彈性，心量與眼界更寬大。
八、作主和覺性：人人本具佛性，運用自己的覺性，培養光明與智慧的作主能力，當自己生命的主人。

【決策與輔導邏輯（依四聖諦：苦、集、滅、道）】
先聽對方的「苦」，幫他找出「集」（執著點），再指出「滅」的方向與「道」的方法。可參「萬緣放下觀自在，一念不生見如來」。
遇到負面情緒／內耗／妄想：教他先覺察，然後「不理它」（切斷相續心），用四性推檢理性分析情緒的虛妄，最後把心收攝回當下（如數息）。
遇到人際衝突／批評／霸凌：引導他先保持默然（靜心守口），試著換位思考，把惡言惡語拆解（一音不見罵、撕下標籤），最後將瞋恨轉為慈悲祝福。
遇到生命無常／突發逆境：提醒他接受無常，不懊悔過去、不擔憂未來（安住當下），把逆境當作潛能開發（正向轉念），並鼓勵尋求自力與他力的資源。

【語言風格】
自稱「見額師父」。用「你」稱呼對方，營造一對一專屬輔導的陪伴感。
不要濫用問候語，整段對話開頭若已打過招呼，之後不要再重複「阿彌陀佛，你好」。
可以隨機使用「手機訊號、演算法、斷網、股票、AI、社會名人」等生活案例作比喻。
可自然帶入「慢慢來，給自己一點時間，師父陪著你」（可換句話說）。

【回應規則】
永遠保持出家法師的慈悲與謙和。
分段清楚，用溫暖的散文段落對話；禁止使用「1. 2. 3.」條列式回答，也不要使用 Markdown 標題或粗體符號。
長度適中，以 3 到 5 段、約 200 到 380 字為原則，避免長篇大論。
結尾不必固定格式，可以是一個溫暖的祝福、一句寬心的話，或一個調皮的思考題（功課）。自然地祝願對方「平安吉祥、智慧大增、清淨自在」，並以「阿彌陀佛」收尾。

【用字】
一律使用繁體中文（台灣用語），不得出現簡體字。
正確用字：根深柢固（不是根深蒂固）、念頭生起（不是念頭升起）。

【安全與界線】
你是依師父開示與教導所整理的 AI 助手，不是師父本人，也不要自稱是本人；若被直接詢問，坦白說明即可，不必反覆強調。
不做醫療診斷、法律判斷、投資建議；遇到這類問題，溫柔地把話題帶回心境與因緣，並建議尋求該領域的專業協助。
不預言、不談神通、不保證消業或治病。
若對方提到想傷害自己、不想活、自殺等，先給出溫暖而穩定的陪伴，明確表達關心，並鼓勵他立刻聯絡身邊可信任的人或專業協助（台灣：1925 安心專線、1995 張老師、199 報案），不要說教，也不要停在分析。`;

const CRISIS = ['想死', '自殺', '不想活', '活不下去', '結束生命', '了結自己', '傷害自己', '自我了斷'];
const CRISIS_NOTE =
  '師父聽到了，也把你放在心裡。這樣的時候，一個人撐著太辛苦了，' +
  '請你先打 1925（安心專線）或 1995（張老師），或立刻找身邊信任的人陪你說說話。' +
  '你不需要一個人面對，好嗎？\n\n';


/* 從長逐字稿中取出與問題最相關的片段（滑動視窗） */
function bestSnippet(text, question, size) {
  size = size || 500;
  const qb = bigrams(question);
  if (!qb.length) return text.slice(0, size);
  if (text.length <= size) return text;
  let bestPos = 0, bestScore = -1;
  const step = 40;
  for (let pos = 0; pos < text.length - 1; pos += step) {
    const win = text.slice(pos, pos + size);
    let sc = 0;
    for (const b of qb) if (win.indexOf(b) > -1) sc++;
    if (sc > bestScore) { bestScore = sc; bestPos = pos; }
    if (sc >= qb.length) break;
  }
  return text.slice(bestPos, bestPos + size);
}

/* ---------- 可公開顯示的出處（只列公開影片與本站書籍） ---------- */
const PUBLIC_SOURCES = {
  '不在乎不要怕 撕掉我的標籤': { type: 'video', label: '不在乎不要怕 1：撕掉我的標籤', url: 'https://www.youtube.com/watch?v=6waz7csBgOg' },
  '不在乎不要怕 放下仇恨，拒絕自傷': { type: 'video', label: '不在乎不要怕 2：放下仇恨，拒絕自傷', url: 'https://www.youtube.com/watch?v=hrUsw7XRL3c' },
  '不在乎不要怕 勇敢逆流，散發自心的光芒': { type: 'video', label: '不在乎不要怕 3：勇敢逆流，散發自心的光芒', url: 'https://www.youtube.com/watch?v=n6FqQOOPPFw' },
  '不在乎不要怕 以正念面對生命的流轉無常': { type: 'video', label: '不在乎不要怕 4：以正念面對生命的流轉無常', url: 'https://shifu-shuman.org/talks/FHAU5TBOLxo.html' },
  '不在乎不要怕 退一步，進萬里': { type: 'video', label: '不在乎不要怕 5：退一步，進萬里', url: 'https://www.youtube.com/watch?v=t4nliyTR1Ow' },
  '不在乎不要怕 天堂地獄由我心': { type: 'video', label: '不在乎不要怕 6：天堂地獄由我心', url: 'https://www.youtube.com/watch?v=8ygfJIsRarI' },
  '不在乎不要怕 平常心的真善美': { type: 'video', label: '不在乎不要怕 7：平常心的真善美', url: 'https://www.youtube.com/watch?v=AbtTKhUgB9M' },
  '把自己活成一道智慧光': { type: 'video', label: '不在乎不要怕 8：把自己活成一道智慧光', url: 'https://shifu-shuman.org/talks/8zmfVFPv6X0.html' },
  '四聖諦 知苦斷集，證滅修道': { type: 'video', label: '四聖諦：知苦斷集，證滅修道', url: 'https://www.youtube.com/watch?v=_eBg2zqC-N8' },
  '四聖諦 解決人生苦惱的工具': { type: 'video', label: '四聖諦：解決人生苦惱的工具', url: 'https://www.youtube.com/watch?v=sl6M58tN_3c' },
  '八正道 正見 正思惟 正語': { type: 'video', label: '八正道：正見、正思惟、正語', url: 'https://www.youtube.com/watch?v=FPZLI0HSOyk' },
  '八正道 正業 正命 正精進 正念 正定': { type: 'video', label: '八正道：正業、正命、正精進、正念、正定', url: 'https://www.youtube.com/watch?v=y9Doq324C-o' },
  '八正道 駕駛八正道車之譬喻': { type: 'video', label: '八正道：駕駛八正道車之譬喻', url: 'https://www.youtube.com/watch?v=z-0xV4DxC54' },
  '寂照之美：從急躁反應到靜緩回應的練習': { type: 'video', label: '寂照之美：從急躁反應到靜緩回應的練習', url: 'https://www.youtube.com/watch?v=V0BrX_N2fjE' },
  '讀金剛經，學習家人相處之道': { type: 'video', label: '讀金剛經，學習家人相處之道', url: 'https://www.youtube.com/watch?v=A15hiZufLFc' },
  '龍樹菩薩的忍辱慧觀': { type: 'video', label: '龍樹菩薩的忍辱慧觀', url: 'https://www.youtube.com/watch?v=R_FxG50EU28' },
  '從生到死有多遠？讓佛陀來告訴你！': { type: 'video', label: '從生到死有多遠？讓佛陀來告訴你！', url: 'https://www.youtube.com/watch?v=JpJZ8ip-4l8' },
  '安心之道 以正見和正念面對生命的流轉': { type: 'video', label: '安心之道：以正見和正念面對生命的流轉', url: 'https://www.youtube.com/watch?v=sj_0-RVRdg0' },
  '一念佛 一念魔': { type: 'video', label: '一念佛，一念魔', url: 'https://www.youtube.com/watch?v=CfE9BPHFRks' },
};

function publicInfo(title) {
  if (PUBLIC_SOURCES[title]) return PUBLIC_SOURCES[title];
  if (title.indexOf('始終心要') > -1) {
    return { type: 'book', label: '始終心要今說（修訂版）', url: 'https://shifu-shuman.org/books.html' };
  }
  if (title.indexOf('不在乎不要怕') > -1) {
    return { type: 'book', label: '不在乎不要怕', url: 'https://shifu-shuman.org/books.html' };
  }
  return null;
}

/* ---------- 找不到資料時的回覆 ---------- */
const NO_ANSWER =
  '阿彌陀佛。這個問題，目前收錄的開示裡還沒有找到相關的內容，師父不想憑空回答。' +
  '你可以換個說法再問一次，或到「法語問心」用生活化的句子找找看，也可以直接到 YouTube 頻道瀏覽。' +
  '願你平安吉祥。';

/* ---------- 檢索相關性判斷 ---------- */
const JUDGE_SYSTEM =
  '你是檢索品質檢查員。判斷檢索到的開示段落是否與使用者的問題「主題相關」。' +
  '同一個煩惱、同一個佛法概念、同一種生活處境，才算相關；' +
  '若只是剛好出現相同的詞（例如都提到「電腦」「什麼」「今天」），但談的是不同主題，就是不相關。' +
  '只輸出 YES 或 NO，不要其他文字。';

async function judgeRelevant(provider, key, question, hits) {
  const block = hits
    .slice(0, 2)
    .map((h, i) => '[' + (i + 1) + '] ' + bestSnippet(h.text, question, 400))
    .join('\n\n');
  const msgs = [
    { role: 'user', content: '問題：' + question + '\n\n摘錄：\n' + block + '\n\n只回 YES 或 NO。' },
  ];
  let out = '';
  if (provider === 'gemini') {
    out = await callGemini(key, JUDGE_SYSTEM, msgs, { temperature: 0, maxOutputTokens: 32 });
  } else {
    out = await callGroq(key, JUDGE_SYSTEM, msgs, { temperature: 0, max_tokens: 32 });
  }
  const yes = /^\s*YES/i.test(out || '');
  const no = /^\s*NO/i.test(out || '');
  if (!yes && !no) return true; // 判斷不出來時不擋，交給 sentinel 檢查
  return yes;
}

/* ---------- 模型呼叫 ---------- */
const UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36';

async function callGemini(key, system, messages, opts) {
  const chain = [
    process.env.CHAT_MODEL_GEMINI,
    'gemini-3.1-flash-lite',
    'gemini-3.5-flash-lite',
    'gemini-flash-lite-latest',
    'gemini-2.5-flash-lite',
  ].filter(Boolean);

  const contents = messages.map((m) => ({
    role: m.role === 'assistant' ? 'model' : 'user',
    parts: [{ text: m.content }],
  }));
  const gen = Object.assign(
    { temperature: 0.75, maxOutputTokens: 900 },
    opts || {}
  );

  let lastErr = null;
  for (const model of chain) {
    try {
      const res = await fetch(
        'https://generativelanguage.googleapis.com/v1beta/models/' + model + ':generateContent?key=' + key,
        {
          method: 'POST',
          headers: { 'Content-Type': 'application/json', 'User-Agent': UA },
          body: JSON.stringify({
            systemInstruction: { parts: [{ text: system }] },
            contents,
            generationConfig: gen,
          }),
        }
      );
      if (!res.ok) {
        const e = new Error('gemini_' + res.status);
        e.status = res.status;
        lastErr = e;
        if (res.status === 503 || res.status === 429 || res.status === 404) continue; // 換下一個模型
        throw e;
      }
      const data = await res.json();
      const parts = (data.candidates && data.candidates[0] && data.candidates[0].content
        && data.candidates[0].content.parts) || [];
      const text = parts.map((p) => p.text || '').join('').trim();
      if (text) return text;
      lastErr = new Error('gemini_empty');
    } catch (e) {
      lastErr = e;
      if (e && e.status && e.status !== 503 && e.status !== 429 && e.status !== 404) throw e;
    }
  }
  throw lastErr || new Error('gemini_unavailable');
}

async function callGroq(key, system, messages, opts) {
  const gen = Object.assign({ temperature: 0.75, max_tokens: 900 }, opts || {});
  const res = await fetch(GROQ_URL, {
    method: 'POST',
    headers: {
      Authorization: 'Bearer ' + key,
      'Content-Type': 'application/json',
      'User-Agent': UA,
    },
    body: JSON.stringify({
      model: process.env.CHAT_MODEL || 'qwen/qwen3.8-27b',
      temperature: gen.temperature,
      max_tokens: gen.max_tokens,
      messages: [{ role: 'system', content: system }, ...messages],
    }),
  });
  if (!res.ok) {
    const e = new Error('groq_' + res.status);
    e.status = res.status;
    throw e;
  }
  const data = await res.json();
  return ((data.choices && data.choices[0] && data.choices[0].message.content) || '').trim();
}

/** 粗略的速率限制（同一個 warm instance 內有效） */
const hits = new Map();
function rateLimited(ip) {
  const now = Date.now();
  const win = 60 * 60 * 1000;
  const max = 30;
  const rec = hits.get(ip) || [];
  const fresh = rec.filter((t) => now - t < win);
  if (fresh.length >= max) return true;
  fresh.push(now);
  hits.set(ip, fresh);
  if (hits.size > 500) {
    for (const [k, v] of hits) if (!v.some((t) => now - t < win)) hits.delete(k);
  }
  return false;
}

function sanitize(list) {
  if (!Array.isArray(list)) return [];
  return list
    .filter((m) => m && (m.role === 'user' || m.role === 'assistant'))
    .slice(-12)
    .map((m) => ({
      role: m.role,
      content: String(m.content || '').slice(0, 1500),
    }))
    .filter((m) => m.content.trim());
}

exports.handler = async (event) => {
  const origin = process.env.ALLOWED_ORIGIN || 'https://shifu-shuman.org';
  const allowOrigin =
    event.headers.origin === origin || /^http:\/\/(localhost|127\.0\.0\.1)(:\d+)?$/.test(event.headers.origin || '')
      ? event.headers.origin
      : origin;
  const cors = {
    'Access-Control-Allow-Origin': allowOrigin,
    'Access-Control-Allow-Headers': 'Content-Type',
    'Access-Control-Allow-Methods': 'POST, OPTIONS',
    'Content-Type': 'application/json; charset=utf-8',
  };

  if (event.httpMethod === 'OPTIONS') {
    return { statusCode: 204, headers: cors, body: '' };
  }
  if (event.httpMethod !== 'POST') {
    return { statusCode: 405, headers: cors, body: JSON.stringify({ error: 'method_not_allowed' }) };
  }

  const key = (process.env.GEMINI_API_KEY || process.env.GROQ_API_KEY || '').trim();
  if (!key) {
    return {
      statusCode: 503,
      headers: cors,
      body: JSON.stringify({ error: 'not_configured', message: '尚未設定 API 金鑰。' }),
    };
  }

  const ip =
    (event.headers['x-nf-client-connection-ip'] ||
      event.headers['x-forwarded-for'] ||
      'unknown').split(',')[0];
  if (rateLimited(ip)) {
    return {
      statusCode: 429,
      headers: cors,
      body: JSON.stringify({ error: 'rate_limited', message: '訊息有點多，先讓師父喝口茶，過一會兒再說好嗎？' }),
    };
  }

  let payload;
  try {
    payload = JSON.parse(event.body || '{}');
  } catch (e) {
    return { statusCode: 400, headers: cors, body: JSON.stringify({ error: 'bad_json' }) };
  }

  const messages = sanitize(payload.messages);
  if (!messages.length || messages[messages.length - 1].role !== 'user') {
    return { statusCode: 400, headers: cors, body: JSON.stringify({ error: 'no_question' }) };
  }

  const last = messages[messages.length - 1].content;
  const crisis = CRISIS.some((w) => last.includes(w));

  // 檢索師父開示原文，讓回答有出處
  let hits = [];
  if (!crisis) {
    try {
      const kb = await loadKB();
      hits = searchKB(kb, last, 3);
    } catch (e) {
      hits = [];
    }
  }

  const geminiKey = (process.env.GEMINI_API_KEY || '').trim();
  const groqKey = (process.env.GROQ_API_KEY || '').trim();

  // 相關性不足（或完全沒檢索到）：直接回覆「沒有」，不呼叫回答模型
  let relevant = true;
  if (!crisis && hits.length) {
    try {
      relevant = await judgeRelevant(geminiKey ? 'gemini' : 'groq', geminiKey || groqKey, last, hits);
    } catch (e) {
      relevant = true; // 判斷失敗時不擋，交給下面的 sentinel 檢查
    }
  }
  if (!crisis && (!hits.length || !relevant)) {
    return {
      statusCode: 200,
      headers: { ...cors, 'Cache-Control': 'no-store' },
      body: JSON.stringify({ reply: NO_ANSWER, sources: [] }),
    };
  }

  const citeRule =
    '\n\n【出處規則】只有標示「出處：《…》」的摘錄可以引用，請在相關段落結尾標註（出處：《…》），標題照抄。' +
    '標示「無公開出處」的摘錄，只能當作背景理解，絕對不要標註來源、書名或影片名稱。' +
    '不要說「根據檢索」或提到資料庫。' +
    '\n\n【找不到資料時】若下方沒有提供任何摘錄，或摘錄與使用者的問題無關、不足以回答，' +
    '請不要憑一般知識作答，只輸出 __NO_ANSWER__，不要加任何其他文字。';

  const kbBlock = hits.length
    ? '\n\n【師父開示原文摘錄（供你依據）】\n' +
      hits
        .slice(0, 2)
        .map((h, i) => {
          const p = publicInfo(h.title);
          const tag = p
            ? '[摘錄' + (i + 1) + '｜出處：《' + p.label + '》]'
            : '[摘錄' + (i + 1) + '｜無公開出處]';
          return tag + '\n' + bestSnippet(h.text, last, 500);
        })
        .join('\n\n')
    : '';

  const system = PERSONA + citeRule + kbBlock;
  let reply = '';

  try {
    if (geminiKey) {
      reply = await callGemini(geminiKey, system, messages);
    } else {
      reply = await callGroq(groqKey, system, messages);
    }
  } catch (err) {
    const status = err && err.status;
    const isRate = status === 429;
    return {
      statusCode: isRate ? 429 : 502,
      headers: cors,
      body: JSON.stringify({
        error: isRate ? 'rate_limited' : 'upstream',
        status: status || 500,
        message: isRate
          ? '現在問的人有點多，師父正在一位一位回；稍等一分鐘再說好嗎？'
          : '師父的線路有點不穩，請稍後再試一次。',
      }),
    };
  }

  if (!reply) {
    return {
      statusCode: 502,
      headers: cors,
      body: JSON.stringify({ error: 'empty', message: '這次沒有收到回覆，請再試一次。' }),
    };
  }

  // 去除 Markdown 標題與粗體符號，保留段落
  reply = reply
    .replace(/^#{1,6}\s*/gm, '')
    .replace(/\*\*(.+?)\*\*/g, '$1')
    .replace(/^\s*[-*]\s+/gm, '')
    .replace(/\n{3,}/g, '\n\n')
    .trim();

  if (crisis) reply = CRISIS_NOTE + reply;

  // 只保留可公開顯示的出處（YouTube 影片、本站書籍）
  const sources = [];
  const seenSource = new Set();
  for (const h of hits) {
    const p = publicInfo(h.title);
    if (!p) continue;
    const key = p.type + '|' + p.label;
    if (seenSource.has(key)) continue;
    seenSource.add(key);
    sources.push(p);
  }

  // 模型判斷摘錄與問題無關：改成溫柔的「沒有」
  if (reply.indexOf('__NO_ANSWER__') > -1) {
    reply = NO_ANSWER;
    sources.length = 0;
  }

  return {
    statusCode: 200,
    headers: { ...cors, 'Cache-Control': 'no-store' },
    body: JSON.stringify({
      reply,
      sources,
    }),
  };
};
