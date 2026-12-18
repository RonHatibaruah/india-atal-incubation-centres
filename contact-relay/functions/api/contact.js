// Cloudflare Pages Function: POST /api/contact
// Receives the Flugelsoft Labs contact forms and emails them through Resend.
// Two forms use it, told apart by the `form` field:
//   (none)          the AIC Directory form
//   "crypto-grants" the Crypto Grants Worldwide form
// Secrets and settings (Cloudflare dashboard > Pages project > Settings > Variables, or wrangler):
//   RESEND_API_KEY  (secret, required)
//   TO_EMAIL        default advisory@flugelsoft.com
//   FROM_EMAIL      default "Flugelsoft Labs <onboarding@resend.dev>" (Resend's test sender;
//                   switch to e.g. "Flugelsoft Labs <contact@flugelsoft.com>" once the domain is verified)
//   ALLOWED_ORIGINS comma-separated, default below

const DEFAULT_ORIGINS = 'https://labs.flugelsoft.com,http://localhost:8765,http://127.0.0.1:8765';

const PROFILES = {
  aic: {
    source: 'the AIC Directory contact form',
    accent: '#d6127e',
    useCases: new Set([
      'Choosing an incubator or scheme', 'Application or pitch preparation', 'Team formation and hiring',
      'Product and tech stack development', 'Guidance, monitoring and advisory', 'Mentor or expert introduction',
      'Incubator or partner enquiry', 'Something else',
    ]),
    expertise: new Set([
      'Product and UX', 'Software engineering', 'AI and data', 'Cloud and DevOps', 'Hardware and IoT',
      'Go-to-market and sales', 'Fundraising and investor readiness', 'Legal and compliance', 'Finance and accounting',
    ]),
    stages: new Set(['Idea', 'Prototype', 'Early revenue', 'Growth', 'Incubator or ecosystem partner']),
    ecosystems: new Set(),
  },
  'crypto-grants': {
    source: 'the Crypto Grants Worldwide contact form',
    accent: '#e0b400',
    useCases: new Set([
      'Forming my team', 'Building the whole tech stack', 'Strengthening my existing tech team',
      'Applying for grants or accelerators', 'Fundraising and investor introductions',
      'Ongoing guidance, monitoring and advisory', 'Introductions to mentors or experts', 'Something else',
    ]),
    expertise: new Set([
      'Smart contracts', 'DeFi', 'Layer-1 / Layer-2 infrastructure', 'Tokenomics', 'Security and audits',
      'Wallets and payments', 'NFTs and gaming', 'AI and agents', 'Product and UX design',
      'Grant and accelerator applications', 'Fundraising', 'Legal and compliance', 'Marketing and community',
    ]),
    stages: new Set(['Idea', 'Building a prototype or MVP', 'Live product', 'Raising or applying for funding', 'Scaling',
      'Existing business adding blockchain']),
    ecosystems: new Set(['Ethereum or an Ethereum L2', 'Solana', 'Bitcoin or a Bitcoin L2', 'BNB Chain', 'Polygon',
      'Avalanche', 'Sui or Aptos', 'Polkadot', 'Cardano', 'Stellar', 'TON', 'Cosmos', 'Other']),
  },
};

const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const clean = (s, max) => String(s ?? '').replace(/[\u0000-\u0008\u000b\u000c\u000e-\u001f]/g, '').trim().slice(0, max);

function cors(request, env) {
  const origin = request.headers.get('Origin') || '';
  const allowed = (env.ALLOWED_ORIGINS || DEFAULT_ORIGINS).split(',').map((s) => s.trim());
  return {
    ok: allowed.includes(origin),
    headers: {
      'Access-Control-Allow-Origin': allowed.includes(origin) ? origin : allowed[0],
      'Access-Control-Allow-Methods': 'POST, OPTIONS',
      'Access-Control-Allow-Headers': 'Content-Type',
      'Access-Control-Max-Age': '86400',
      Vary: 'Origin',
    },
  };
}
const json = (body, status, headers) => new Response(JSON.stringify(body), { status, headers: { ...headers, 'Content-Type': 'application/json' } });

export const onRequestOptions = ({ request, env }) => new Response(null, { status: 204, headers: cors(request, env).headers });

export async function onRequestPost({ request, env }) {
  const c = cors(request, env);
  if (!c.ok) return json({ ok: false, error: 'Origin not allowed' }, 403, c.headers);
  if (!env.RESEND_API_KEY) return json({ ok: false, error: 'Contact form is not configured yet' }, 503, c.headers);

  let d;
  try { d = await request.json(); } catch { return json({ ok: false, error: 'Invalid request' }, 400, c.headers); }
  const key = d.form === 'crypto-grants' ? 'crypto-grants' : 'aic';
  const P = PROFILES[key];

  // Spam checks: hidden honeypot field must stay empty, and the form must have been open at least 3 seconds.
  if (d.website) return json({ ok: true }, 200, c.headers);
  if (Number(d.elapsed) < 3000) return json({ ok: false, error: 'Please take a moment to review your message, then send again.' }, 400, c.headers);

  const f = {
    name: clean(d.name, 100), email: clean(d.email, 200), phone: clean(d.phone, 40),
    startup: clean(d.startup ?? d.project, 120), location: clean(d.location, 120),
    useCase: clean(d.useCase, 80), stage: clean(d.stage, 60), ecosystem: clean(d.ecosystem, 60),
    expertise: (Array.isArray(d.expertise) ? d.expertise : []).map((x) => clean(x, 60)).filter((x) => P.expertise.has(x)),
    message: clean(d.message, 4000), consent: d.consent === true,
  };
  if (!f.name || !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(f.email) || f.message.length < 10 || !P.useCases.has(f.useCase) || !f.consent)
    return json({ ok: false, error: 'Please fill in your name, a valid email, how we can help, a short message and the consent box.' }, 400, c.headers);
  if (f.stage && !P.stages.has(f.stage)) f.stage = '';
  if (f.ecosystem && !P.ecosystems.has(f.ecosystem)) f.ecosystem = '';

  const rows = [['Name', f.name], ['Email', f.email], ['Phone', f.phone], [key === 'aic' ? 'Startup' : 'Project', f.startup],
    ['Location', f.location], ['Needs help with', f.useCase], ['Stage', f.stage], ['Ecosystem', f.ecosystem],
    ['Expertise needed', f.expertise.join(', ')]].filter(([, v]) => v);
  const text = rows.map(([k, v]) => `${k}: ${v}`).join('\n') + `\n\nMessage:\n${f.message}\n\nSent from ${P.source}.`;
  const html = `<h2 style="font-family:sans-serif">New enquiry: ${esc(f.useCase)}</h2><table style="font-family:sans-serif;font-size:14px;border-collapse:collapse">${rows
    .map(([k, v]) => `<tr><td style="padding:4px 12px 4px 0;color:#555">${esc(k)}</td><td style="padding:4px 0"><b>${esc(v)}</b></td></tr>`).join('')}</table>
    <p style="font-family:sans-serif;font-size:14px;white-space:pre-wrap;border-left:3px solid ${P.accent};padding-left:12px">${esc(f.message)}</p>
    <p style="font-family:sans-serif;font-size:12px;color:#777">Sent from ${esc(P.source)}. Reply to this email to answer ${esc(f.name)} directly.</p>`;
  const tag = key === 'aic' ? '[Flugelsoft Labs]' : '[Flugelsoft Labs · Crypto]';

  const r = await fetch('https://api.resend.com/emails', {
    method: 'POST',
    headers: { Authorization: `Bearer ${env.RESEND_API_KEY}`, 'Content-Type': 'application/json' },
    body: JSON.stringify({
      from: env.FROM_EMAIL || 'Flugelsoft Labs <onboarding@resend.dev>',
      to: [env.TO_EMAIL || 'advisory@flugelsoft.com'],
      reply_to: f.email,
      subject: `${tag} ${f.useCase}: ${f.name}${f.startup ? ' (' + f.startup + ')' : ''}`,
      text, html,
    }),
  });
  if (!r.ok) {
    console.log('Resend error', r.status, await r.text());
    return json({ ok: false, error: 'We could not send your message right now. Please email advisory@flugelsoft.com.' }, 502, c.headers);
  }
  return json({ ok: true }, 200, c.headers);
}
