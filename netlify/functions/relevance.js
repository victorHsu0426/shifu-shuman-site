/**
 * 法語問心：問題與多部開示的相關性評分（每部 0–100）
 *
 * POST { question: string, items: [{ title, desc, ch: [{l}] }] }  （最多 10 部）
 * 回傳 { scores: number[] }，順序與 items 相同；失敗時 scores 為 null。
 */
const UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36';

const MODELS = [
  process.env.CHAT_MODEL_GEMINI,
  'gemini-3.1-flash-lite',
  'gemini-3.5-flash-lite',
  'gemini-flash-lite-latest',
  'gemini-2.5-flash-lite',
].filter(Boolean);

const SYSTEM =
  '你是嚴格的法語問心檢索員。使用者有一個問題，你會看到幾部見額法師的開示。' +
  '請為「每一部」評分 0–100，判斷它是否直接談到使用者問的煩惱或主題。\n' +
  '評分標準：\n' +
  '95–100：明確、直接談到同一個問題或同一個煩惱，內容可以回答他。\n' +
  '85–94：主題相近、可以作為輔助，但沒有直接回答。\n' +
  '60–84：只有部分概念重疊。\n' +
  '0–59：無關或只是詞語巧合。\n' +
  '只輸出與開示數量相同的一串整數，以逗號分隔，依序對應，例如：95, 80, 30。不要輸出其他文字。';

async function scoreWithGemini(key, question, items) {
  const lines = items
    .map((it, i) => {
      const ch = (it.ch || []).slice(0, 6).map((c) => c.l).join('；');
      return (
        (i + 1) + '. 標題：' + String(it.title || '').slice(0, 120) +
        '\n描述：' + String(it.desc || '').slice(0, 180) +
        (ch ? '\n章節：' + ch.slice(0, 220) : '')
      );
    })
    .join('\n\n');

  const user =
    '使用者的問題：' + String(question).slice(0, 300) +
    '\n\n候選開示（共 ' + items.length + ' 部）：\n' + lines +
    '\n\n請輸出 ' + items.length + ' 個 0–100 的整數，以逗號分隔。';

  let lastErr = null;
  for (const model of MODELS) {
    try {
      const res = await fetch(
        'https://generativelanguage.googleapis.com/v1beta/models/' + model + ':generateContent?key=' + key,
        {
          method: 'POST',
          headers: { 'Content-Type': 'application/json', 'User-Agent': UA },
          body: JSON.stringify({
            systemInstruction: { parts: [{ text: SYSTEM }] },
            contents: [{ role: 'user', parts: [{ text: user }] }],
            generationConfig: { temperature: 0, maxOutputTokens: 64 },
          }),
        }
      );
      if (!res.ok) {
        const e = new Error('gemini_' + res.status);
        e.status = res.status;
        lastErr = e;
        if (res.status === 429 || res.status === 503 || res.status === 404) continue;
        throw e;
      }
      const data = await res.json();
      const parts =
        (data.candidates && data.candidates[0] && data.candidates[0].content &&
          data.candidates[0].content.parts) || [];
      const text = parts.map((p) => p.text || '').join(' ').trim();
      const nums = (text.match(/\d{1,3}/g) || []).slice(0, items.length).map((n) =>
        Math.max(0, Math.min(100, parseInt(n, 10)))
      );
      if (nums.length < items.length) {
        lastErr = new Error('short_scores');
        continue;
      }
      return nums;
    } catch (e) {
      lastErr = e;
    }
  }
  throw lastErr || new Error('unavailable');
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

  if (event.httpMethod === 'OPTIONS') return { statusCode: 204, headers: cors, body: '' };
  if (event.httpMethod !== 'POST') {
    return { statusCode: 405, headers: cors, body: JSON.stringify({ error: 'method_not_allowed' }) };
  }

  let body;
  try {
    body = JSON.parse(event.body || '{}');
  } catch (e) {
    return { statusCode: 400, headers: cors, body: JSON.stringify({ error: 'bad_json' }) };
  }

  const question = String(body.question || '').trim();
  const items = Array.isArray(body.items) ? body.items.slice(0, 10) : [];
  if (!question || !items.length) {
    return { statusCode: 200, headers: { ...cors, 'Cache-Control': 'no-store' }, body: JSON.stringify({ scores: null }) };
  }

  const key = (process.env.GEMINI_API_KEY || '').trim();
  if (!key) {
    return { statusCode: 200, headers: { ...cors, 'Cache-Control': 'no-store' }, body: JSON.stringify({ scores: null }) };
  }

  try {
    const scores = await scoreWithGemini(key, question, items);
    return {
      statusCode: 200,
      headers: { ...cors, 'Cache-Control': 'no-store' },
      body: JSON.stringify({ scores }),
    };
  } catch (e) {
    return {
      statusCode: 200,
      headers: { ...cors, 'Cache-Control': 'no-store' },
      body: JSON.stringify({ scores: null }),
    };
  }
};
