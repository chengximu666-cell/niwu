// 豆包大模型代理：前端不暴露 API Key
const ARK_URL = 'https://ark.cn-beijing.volces.com/api/v3/responses';
const DEFAULT_MODEL = process.env.ARK_MODEL || 'doubao-seed-2-0-lite-260428';

function toInput(system, messages) {
  const input = [];
  if (system) input.push({ role: 'system', content: [{ type: 'input_text', text: String(system) }] });
  (messages || []).forEach((m) => {
    if (!m || typeof m.content !== 'string' || !m.content) return;
    input.push({
      role: m.role === 'assistant' ? 'assistant' : 'user',
      content: [{ type: 'input_text', text: m.content }]
    });
  });
  return input;
}

function pickText(data) {
  if (!data) return '';
  if (typeof data.output_text === 'string' && data.output_text) return data.output_text;
  let text = '';
  (data.output || []).forEach((item) => {
    (item.content || []).forEach((c) => {
      if (c && (c.type === 'output_text' || c.type === 'text') && c.text) text += c.text;
    });
  });
  return text;
}

module.exports = async function handler(req, res) {
  res.setHeader('Access-Control-Allow-Origin', '*');
  res.setHeader('Access-Control-Allow-Headers', 'Content-Type');
  res.setHeader('Access-Control-Allow-Methods', 'POST, OPTIONS');
  if (req.method === 'OPTIONS') return res.status(204).end();
  if (req.method !== 'POST') return res.status(405).json({ error: 'method_not_allowed' });

  let body = req.body;
  if (typeof body === 'string') {
    try { body = JSON.parse(body); } catch (e) { body = {}; }
  }
  body = body || {};

  const key = process.env.ARK_API_KEY;
  if (!key) return res.status(500).json({ error: 'missing_ARK_API_KEY' });

  const messages = Array.isArray(body.messages) ? body.messages : [];
  if (!messages.length) return res.status(400).json({ error: 'empty_messages' });

  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), 55000);
  try {
    const r = await fetch(ARK_URL, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', Authorization: 'Bearer ' + key },
      body: JSON.stringify({
        model: body.model || DEFAULT_MODEL,
        input: toInput(body.system, messages),
        thinking: { type: 'disabled' },
        temperature: typeof body.temperature === 'number' ? body.temperature : 0.6,
        max_output_tokens: body.max_tokens || 4096
      }),
      signal: controller.signal
    });
    const data = await r.json().catch(() => ({}));
    if (!r.ok) return res.status(r.status).json({ error: 'ark_error', detail: data });
    const text = pickText(data).trim();
    if (!text) return res.status(502).json({ error: 'empty_output', detail: data });
    return res.status(200).json({ text });
  } catch (e) {
    return res.status(504).json({ error: 'ark_unreachable', message: String((e && e.message) || e) });
  } finally {
    clearTimeout(timer);
  }
};