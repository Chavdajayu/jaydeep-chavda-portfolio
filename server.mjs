#!/usr/bin/env node
/**
 * Local server for Jaydeepsinh Chavda's portfolio (Atlas design clone).
 * - Serves the static site on http://localhost:3000 (default).
 * - Redirects / to /en/.
 * - Handles the contact form locally and stores messages in data/messages.jsonl.
 * - No external packages are required.
 */
import http from 'node:http';
import fs from 'node:fs';
import fsp from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { randomUUID } from 'node:crypto';

const ROOT = path.dirname(fileURLToPath(import.meta.url));
const PORT = Number(process.env.PORT) || 3000;
const HOST = process.env.HOST || '127.0.0.1';
const DATA_DIR = path.join(ROOT, 'data');
const MESSAGES_FILE = path.join(DATA_DIR, 'messages.jsonl');
const MAX_BODY_BYTES = 64 * 1024;

const MIME = {
  '.html': 'text/html; charset=utf-8',
  '.css': 'text/css; charset=utf-8',
  '.js': 'text/javascript; charset=utf-8',
  '.mjs': 'text/javascript; charset=utf-8',
  '.json': 'application/json; charset=utf-8',
  '.map': 'application/json; charset=utf-8',
  '.txt': 'text/plain; charset=utf-8',
  '.xml': 'application/xml; charset=utf-8',
  '.svg': 'image/svg+xml',
  '.png': 'image/png',
  '.jpg': 'image/jpeg',
  '.jpeg': 'image/jpeg',
  '.webp': 'image/webp',
  '.avif': 'image/avif',
  '.gif': 'image/gif',
  '.ico': 'image/x-icon',
  '.woff2': 'font/woff2',
  '.woff': 'font/woff',
  '.webm': 'video/webm',
  '.mp4': 'video/mp4',
  '.txt': 'text/plain; charset=utf-8',
};

// Only these paths may be served. Everything else stays private.
const PUBLIC_PREFIXES = [
  '/en/',
  '/assets/',
  '/_next/',
  '/brand/',
  '/clients/',
  '/cta/',
  '/founder/',
  '/hero/',
  '/services/',
  '/testimonials/',
  '/textures/',
  '/work/',
];
const PUBLIC_FILES = new Set(['/icon.svg', '/favicon.ico', '/robots.txt', '/sitemap.xml']);

function send(res, status, body, headers = {}) {
  const payload = body == null ? '' : body;
  res.writeHead(status, {
    'X-Content-Type-Options': 'nosniff',
    'Referrer-Policy': 'strict-origin-when-cross-origin',
    ...headers,
  });
  res.end(payload);
}

function sendJson(res, status, data) {
  send(res, status, JSON.stringify(data), {
    'Content-Type': 'application/json; charset=utf-8',
    'Cache-Control': 'no-store',
  });
}

function isPublicPath(pathname) {
  if (PUBLIC_FILES.has(pathname)) return true;
  return PUBLIC_PREFIXES.some((prefix) => pathname.startsWith(prefix));
}

function resolvePublicFile(pathname) {
  if (!isPublicPath(pathname)) return null;
  const target = path.resolve(ROOT, '.' + pathname);
  if (target !== ROOT && !target.startsWith(ROOT + path.sep)) return null;
  if (target === ROOT || target === DATA_DIR || target.startsWith(DATA_DIR + path.sep)) return null;
  return target;
}

async function statFile(file) {
  try {
    const info = await fsp.stat(file);
    return info.isFile() ? info : null;
  } catch {
    return null;
  }
}

async function serveFile(req, res, file, { cache = 'no-cache' } = {}) {
  const info = await statFile(file);
  if (!info) return false;
  const ext = path.extname(file).toLowerCase();
  const headers = {
    'Content-Type': MIME[ext] || 'application/octet-stream',
    'Content-Length': info.size,
    'Cache-Control': cache,
    'Accept-Ranges': 'bytes',
  };

  const range = req.headers.range;
  if (range) {
    const match = /^bytes=(\d*)-(\d*)$/.exec(range);
    if (match) {
      let start = match[1] === '' ? null : Number(match[1]);
      let end = match[2] === '' ? null : Number(match[2]);
      if (start === null && end !== null) {
        start = Math.max(0, info.size - end);
        end = info.size - 1;
      } else if (start !== null && end === null) {
        end = info.size - 1;
      }
      if (start === null || Number.isNaN(start) || Number.isNaN(end) || start > end || start >= info.size) {
        return send(res, 416, '', { 'Content-Range': `bytes */${info.size}` }), true;
      }
      end = Math.min(end, info.size - 1);
      res.writeHead(206, {
        ...headers,
        'Content-Length': end - start + 1,
        'Content-Range': `bytes ${start}-${end}/${info.size}`,
      });
      if (req.method === 'HEAD') return res.end(), true;
      fs.createReadStream(file, { start, end }).pipe(res);
      return true;
    }
  }

  res.writeHead(200, headers);
  if (req.method === 'HEAD') return res.end(), true;
  fs.createReadStream(file).pipe(res);
  return true;
}

async function handleStatic(req, res, url) {
  if (req.method !== 'GET' && req.method !== 'HEAD') {
    return send(res, 405, 'Method Not Allowed', { Allow: 'GET, HEAD' });
  }

  let pathname;
  try {
    pathname = decodeURIComponent(url.pathname);
  } catch {
    return send(res, 400, 'Bad Request');
  }
  if (pathname.includes('\0')) return send(res, 400, 'Bad Request');

  if (pathname === '/' || pathname === '/en') {
    const query = url.search || '';
    return send(res, 302, null, { Location: `/en/${query}` });
  }
  // Redirect legacy /fr routes to /en.
  if (pathname === '/fr' || pathname.startsWith('/fr/')) {
    const rest = pathname === '/fr' ? '/' : pathname.slice(3);
    return send(res, 301, null, { Location: `/en${rest}${url.search || ''}` });
  }

  // Keep directory URLs canonical (for example /en/work -> /en/work/).
  if (pathname.startsWith('/en/') && !pathname.endsWith('/') && !path.extname(pathname)) {
    return send(res, 301, null, { Location: `${pathname}/${url.search}` });
  }

  if (!isPublicPath(pathname)) return notFound(req, res);

  let file = resolvePublicFile(pathname);
  if (!file) return notFound(req, res);

  if (pathname.startsWith('/en/') || pathname.startsWith('/fr/')) {
    if (pathname.endsWith('/')) file = path.join(file, 'index.html');
    const ok = await serveFile(req, res, file, { cache: 'no-cache' });
    if (ok) return;
    return notFound(req, res);
  }

  const cache = pathname.startsWith('/_next/static/') ? 'public, max-age=31536000, immutable' : 'public, max-age=3600';
  const ok = await serveFile(req, res, file, { cache });
  if (ok) return;
  return notFound(req, res);
}

function notFound(req, res) {
  const html = `<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Page not found · Jaydeepsinh Chavda</title>
<style>
  :root{color-scheme:light}
  *{box-sizing:border-box}
  body{margin:0;min-height:100vh;display:grid;place-items:center;background:#f9f9f9;color:#1c1c1c;font-family:Geist,Inter,system-ui,-apple-system,"Segoe UI",sans-serif;padding:24px}
  main{text-align:center;max-width:560px}
  .code{font-size:13px;letter-spacing:.14em;text-transform:uppercase;color:#005840;font-weight:600;margin:0 0 18px}
  h1{font-size:clamp(38px,7vw,68px);line-height:1;letter-spacing:-.04em;font-weight:500;margin:0 0 18px}
  p{color:#5e5e5e;line-height:1.6;margin:0 auto 28px;max-width:42ch}
  a{display:inline-flex;align-items:center;gap:8px;background:#e7ff25;color:#1c1c1c;text-decoration:none;font-weight:600;padding:15px 26px;border-radius:999px;transition:transform .25s cubic-bezier(.16,1,.3,1)}
  a:hover{transform:translateY(-2px)}
</style></head>
<body><main><p class="code">404 · Jaydeepsinh Chavda</p><h1>This page is not here.</h1>
<p>The address may be mistyped, or the page may have moved. Go back to the portfolio home.</p>
<a href="/en/">Back to home <span aria-hidden="true">→</span></a></main></body></html>`;
  send(res, 404, html, { 'Content-Type': 'text/html; charset=utf-8', 'Cache-Control': 'no-store' });
}

function cleanText(value, max = 2000) {
  return typeof value === 'string' ? value.trim().slice(0, max) : '';
}

function validateContact(payload) {
  const errors = {};
  const name = cleanText(payload.name, 120);
  const email = cleanText(payload.email, 200);
  const company = cleanText(payload.company, 160);
  const projectType = cleanText(payload.projectType, 60);
  const message = cleanText(payload.message, 5000);
  const contactPref = payload.contactPref === 'WhatsApp' ? 'WhatsApp' : 'Email';

  if (name.length < 2) errors.name = 'Please enter your name.';
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) errors.email = 'Please enter a valid email address.';
  if (company.length < 2) errors.company = 'Please enter your company or project name.';
  if (!['Website', 'Web app', 'Full-stack', 'WordPress / Shopify', 'Other'].includes(projectType)) errors.projectType = 'Please choose a project type.';
  if (message.length < 30) errors.message = 'Please write at least 30 characters.';
  if (payload.consent !== true) errors.consent = 'Please accept the privacy policy.';

  return {
    errors,
    record: {
      id: randomUUID(),
      receivedAt: new Date().toISOString(),
      name,
      email,
      company,
      projectType,
      message,
      contactPref,
      consent: true,
      locale: cleanText(payload.locale, 8) || 'en',
      page: cleanText(payload.page, 500),
    },
  };
}

async function handleContact(req, res) {
  const chunks = [];
  let size = 0;
  for await (const chunk of req) {
    size += chunk.length;
    if (size > MAX_BODY_BYTES) {
      return sendJson(res, 413, { ok: false, error: 'Message is too large.' });
    }
    chunks.push(chunk);
  }

  let payload;
  try {
    payload = JSON.parse(Buffer.concat(chunks).toString('utf8'));
  } catch {
    return sendJson(res, 400, { ok: false, error: 'Invalid request.' });
  }
  if (!payload || typeof payload !== 'object' || Array.isArray(payload)) {
    return sendJson(res, 400, { ok: false, error: 'Invalid request.' });
  }

  // Honeypot field: silently accept bot submissions without storing them.
  if (typeof payload.website === 'string' && payload.website.trim() !== '') {
    return sendJson(res, 200, { ok: true });
  }

  const { errors, record } = validateContact(payload);
  if (Object.keys(errors).length > 0) {
    return sendJson(res, 422, { ok: false, errors });
  }

  try {
    await fsp.mkdir(DATA_DIR, { recursive: true });
    await fsp.appendFile(MESSAGES_FILE, JSON.stringify(record) + '\n', 'utf8');
  } catch (error) {
    console.error('[contact] Could not save message:', error.message);
    return sendJson(res, 500, { ok: false, error: 'Could not save your message. Please email chavdajaydeep128@gmail.com.' });
  }

  console.log(`[contact] Message saved (${record.id}) from ${record.email}`);

  // Optional: send through Antideploy's email relay when configured.
  const resendKey = process.env.RESEND_API_KEY;
  const resendBase = process.env.RESEND_BASE_URL || process.env.RESEND_API_URL || 'https://api.resend.com';
  const emailFrom = process.env.EMAIL_FROM;
  if (resendKey && emailFrom) {
    try {
      const res2 = await fetch(`${resendBase.replace(/\/$/, '')}/emails`, {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${resendKey}`,
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          from: emailFrom,
          to: ['chavdajaydeep128@gmail.com'],
          replyTo: record.email,
          subject: `New contact: ${record.name} (${record.company})`,
          html: `<p><strong>Name:</strong> ${record.name}</p><p><strong>Email:</strong> ${record.email}</p><p><strong>Company:</strong> ${record.company}</p><p><strong>Type:</strong> ${record.projectType}</p><p><strong>Pref:</strong> ${record.contactPref}</p><p><strong>Message:</strong></p><p>${record.message.replace(/\n/g, '<br>')}</p>`,
        }),
      });
      if (!res2.ok) {
        console.error('[contact] Email relay failed:', res2.status, await res2.text());
      } else {
        console.log('[contact] Email sent via relay');
      }
    } catch (e) {
      console.error('[contact] Email relay error:', e.message);
    }
  }

  return sendJson(res, 200, { ok: true });
}

const server = http.createServer(async (req, res) => {
  try {
    const url = new URL(req.url || '/', `http://${req.headers.host || 'localhost'}`);
    if (url.pathname === '/api/contact' || url.pathname === '/api/contact/') {
      if (req.method !== 'POST') {
        return sendJson(res, 405, { ok: false, error: 'Method not allowed.' });
      }
      return await handleContact(req, res);
    }
    return await handleStatic(req, res, url);
  } catch (error) {
    console.error('[server] Request failed:', error);
    if (!res.headersSent) send(res, 500, 'Internal Server Error');
    else res.end();
  }
});

server.on('error', (error) => {
  if (error.code === 'EADDRINUSE') {
    console.error(`Port ${PORT} is in use. Stop that process or run with a different port: PORT=3001 npm start`);
  } else {
    console.error(error.message);
  }
  process.exitCode = 1;
});

server.listen(PORT, HOST, () => {
  console.log(`Jaydeepsinh Chavda portfolio is running at http://localhost:${PORT}/`);
  console.log('Press Ctrl+C to stop.');
});
