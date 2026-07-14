// GET /admin?token=… — liste des inscrits (protégée par token) + export CSV.
// CSV : /admin?token=…&format=csv
export async function onRequestGet({ request, env }) {
  const url = new URL(request.url);
  const token = url.searchParams.get("token") || "";

  if (!env.ADMIN_TOKEN || token !== env.ADMIN_TOKEN) {
    return new Response("Accès refusé — token invalide.", {
      status: 401,
      headers: { "Content-Type": "text/plain; charset=utf-8" },
    });
  }
  if (!env.DB) {
    return new Response("Base non configurée.", { status: 500 });
  }

  const { results } = await env.DB.prepare(
    "SELECT id, created_at, nom, telephone, event, message FROM registrations ORDER BY created_at DESC"
  ).all();
  const rows = results || [];

  // Export CSV (avec BOM pour Excel).
  if (url.searchParams.get("format") === "csv") {
    const esc = (v) => '"' + String(v == null ? "" : v).replace(/"/g, '""') + '"';
    const cols = ["id", "created_at", "nom", "telephone", "event", "message"];
    const csv = [cols.join(",")]
      .concat(rows.map((r) => cols.map((k) => esc(r[k])).join(",")))
      .join("\r\n");
    return new Response("﻿" + csv, {
      headers: {
        "Content-Type": "text/csv; charset=utf-8",
        "Content-Disposition": 'attachment; filename="inscriptions-dunamis.csv"',
      },
    });
  }

  const h = (v) =>
    String(v == null ? "" : v)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;");

  // Compte par événement.
  const byEvent = {};
  for (const r of rows) byEvent[r.event] = (byEvent[r.event] || 0) + 1;
  const chips = Object.entries(byEvent)
    .map(([e, n]) => `<span class="chip">${h(e)} · <b>${n}</b></span>`)
    .join("");

  const trs = rows
    .map(
      (r) => `<tr>
        <td>${h(r.created_at)}</td>
        <td>${h(r.nom)}</td>
        <td><a href="https://wa.me/${h(String(r.telephone).replace(/[^\d]/g, ""))}" target="_blank" rel="noopener">${h(r.telephone)}</a></td>
        <td>${h(r.event)}</td>
        <td>${h(r.message)}</td>
      </tr>`
    )
    .join("");

  const csvHref = `/admin?token=${encodeURIComponent(token)}&format=csv`;
  const html = `<!doctype html><html lang="fr"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex,nofollow">
<title>Inscriptions · Dunamis HolyDays 2026</title>
<style>
  :root{color-scheme:dark}
  body{font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif;background:#0b1734;color:#eef;margin:0;padding:24px}
  h1{font-size:22px;margin:0 0 4px}
  .muted{opacity:.7;font-size:14px}
  .bar{display:flex;flex-wrap:wrap;gap:10px;align-items:center;margin:18px 0}
  .chip{background:rgba(255,255,255,.08);border:1px solid rgba(255,255,255,.16);border-radius:20px;padding:6px 12px;font-size:13px}
  .btn{background:#F7B500;color:#12102A;font-weight:700;text-decoration:none;padding:9px 16px;border-radius:10px;font-size:14px}
  table{width:100%;border-collapse:collapse;margin-top:8px;font-size:14px}
  th,td{text-align:left;padding:10px 12px;border-bottom:1px solid rgba(255,255,255,.1);vertical-align:top}
  th{position:sticky;top:0;background:#0b1734;font-size:12px;text-transform:uppercase;letter-spacing:.05em;opacity:.75}
  tr:hover td{background:rgba(255,255,255,.04)}
  a{color:#7cc4ff}
  .empty{opacity:.6;padding:40px 0;text-align:center}
</style></head><body>
  <h1>Inscriptions — Dunamis HolyDays 2026</h1>
  <div class="muted">${rows.length} inscription(s) au total</div>
  <div class="bar">${chips}<a class="btn" href="${csvHref}">⬇ Exporter en CSV</a></div>
  ${
    rows.length
      ? `<table><thead><tr><th>Date</th><th>Nom</th><th>Téléphone</th><th>Événement</th><th>Message</th></tr></thead><tbody>${trs}</tbody></table>`
      : `<div class="empty">Aucune inscription pour le moment.</div>`
  }
</body></html>`;

  return new Response(html, {
    headers: { "Content-Type": "text/html; charset=utf-8" },
  });
}
