const ALLOWED_PREFIXES = [
  'https://technocore.chat/',
  'http://technocore.chat/',
  'https://faucet.flop.network/',
  'https://testnet.flop.network/',
  'https://gateway.testnet.flop.network/',
  'https://api.flop.network/'
];

export default async function handler(req, res) {
  res.setHeader('Access-Control-Allow-Origin', '*');
  res.setHeader('Access-Control-Allow-Methods', 'GET, POST, OPTIONS');
  res.setHeader('Access-Control-Allow-Headers', '*');
  res.setHeader('Cache-Control', 'no-cache, no-store, must-revalidate');

  if (req.method === 'OPTIONS') {
    return res.status(200).end();
  }

  const targetUrl = req.query.url;
  if (!targetUrl || !ALLOWED_PREFIXES.some((prefix) => targetUrl.startsWith(prefix))) {
    return res.status(400).send('Invalid target URL');
  }

  const method = req.method === 'POST' ? 'POST' : 'GET';
  const fetchOptions = {
    method,
    headers: {
      'User-Agent': 'Mozilla/5.0 (compatible; TechnocoreStudio/1.2)',
      'Accept': 'application/json, text/plain, */*'
    }
  };

  if (method === 'POST') {
    const rawBody = typeof req.body === 'string' ? req.body : JSON.stringify(req.body ?? {});
    fetchOptions.headers['Content-Type'] = 'application/json';
    fetchOptions.body = rawBody;
  }

  try {
    const upstream = await fetch(targetUrl, fetchOptions);
    const data = await upstream.text();
    const contentType = upstream.headers.get('content-type') || 'text/plain; charset=utf-8';

    res.setHeader('Content-Type', contentType);
    return res.status(upstream.status).send(data);
  } catch (err) {
    return res.status(502).send(`Proxy Error: ${err.message}`);
  }
}
