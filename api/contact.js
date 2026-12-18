// Vercel serverless endpoint for the contact form.
// Mirrors the local server.mjs validation and sends mail through Resend when
// RESEND_API_KEY and EMAIL_FROM are set in the Vercel project.

const MAX_BODY_BYTES = 64 * 1024;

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
      receivedAt: new Date().toISOString(),
      name,
      email,
      company,
      projectType,
      message,
      contactPref,
      locale: cleanText(payload.locale, 8) || 'en',
      page: cleanText(payload.page, 500),
    },
  };
}

function escapeHtml(value) {
  return value
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');
}

async function readBody(req) {
  if (req.body && typeof req.body === 'object' && !Buffer.isBuffer(req.body)) return req.body;
  const chunks = [];
  let size = 0;
  for await (const chunk of req) {
    const buf = typeof chunk === 'string' ? Buffer.from(chunk) : chunk;
    size += buf.length;
    if (size > MAX_BODY_BYTES) return { tooLarge: true };
    chunks.push(buf);
  }
  try {
    return JSON.parse(Buffer.concat(chunks).toString('utf8'));
  } catch {
    return null;
  }
}

export default async function handler(req, res) {
  if (req.method !== 'POST') {
    res.status(405).json({ ok: false, error: 'Method not allowed.' });
    return;
  }

  let payload = await readBody(req);
  if (payload && payload.tooLarge) {
    res.status(413).json({ ok: false, error: 'Message is too large.' });
    return;
  }
  if (!payload || typeof payload !== 'object' || Array.isArray(payload)) {
    res.status(400).json({ ok: false, error: 'Invalid request.' });
    return;
  }

  // Honeypot field: silently accept bot submissions.
  if (typeof payload.website === 'string' && payload.website.trim() !== '') {
    res.status(200).json({ ok: true });
    return;
  }

  const { errors, record } = validateContact(payload);
  if (Object.keys(errors).length > 0) {
    res.status(422).json({ ok: false, errors });
    return;
  }

  const resendKey = process.env.RESEND_API_KEY;
  const emailFrom = process.env.EMAIL_FROM;
  if (!resendKey || !emailFrom) {
    console.error('[contact] Email relay is not configured (RESEND_API_KEY / EMAIL_FROM missing).');
    res.status(503).json({
      ok: false,
      error: 'The contact form is not available right now. Please email chavdajaydeep128@gmail.com.',
    });
    return;
  }

  const resendBase = process.env.RESEND_BASE_URL || process.env.RESEND_API_URL || 'https://api.resend.com';
  try {
    const response = await fetch(`${resendBase.replace(/\/$/, '')}/emails`, {
      method: 'POST',
      headers: {
        Authorization: `Bearer ${resendKey}`,
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        from: emailFrom,
        to: ['chavdajaydeep128@gmail.com'],
        reply_to: record.email,
        subject: `New contact: ${record.name} (${record.company})`,
        html:
          `<p><strong>Name:</strong> ${escapeHtml(record.name)}</p>` +
          `<p><strong>Email:</strong> ${escapeHtml(record.email)}</p>` +
          `<p><strong>Company:</strong> ${escapeHtml(record.company)}</p>` +
          `<p><strong>Type:</strong> ${escapeHtml(record.projectType)}</p>` +
          `<p><strong>Pref:</strong> ${escapeHtml(record.contactPref)}</p>` +
          `<p><strong>Message:</strong></p><p>${escapeHtml(record.message).replace(/\n/g, '<br>')}</p>`,
      }),
    });
    if (!response.ok) {
      console.error('[contact] Email relay failed:', response.status, await response.text());
      res.status(502).json({
        ok: false,
        error: 'Could not send your message. Please email chavdajaydeep128@gmail.com.',
      });
      return;
    }
  } catch (error) {
    console.error('[contact] Email relay error:', error.message);
    res.status(502).json({
      ok: false,
      error: 'Could not send your message. Please email chavdajaydeep128@gmail.com.',
    });
    return;
  }

  res.status(200).json({ ok: true });
}
