// POST /api/register — valide, vérifie Turnstile, enregistre un inscrit dans D1.
export async function onRequestPost({ request, env }) {
  const json = (obj, status = 200) =>
    new Response(JSON.stringify(obj), {
      status,
      headers: { "Content-Type": "application/json; charset=utf-8" },
    });

  let body;
  try {
    body = await request.json();
  } catch {
    return json({ error: "Requête invalide." }, 400);
  }

  const str = (v, n) => (v == null ? "" : String(v)).trim().slice(0, n);
  const nom = str(body.nom, 80);
  const telephone = str(body.telephone, 30);
  const event = str(body.event, 60);
  const message = str(body.message, 500);
  const token = str(body["cf-turnstile-response"], 4096);
  const digits = (telephone.match(/\d/g) || []).length;

  if (nom.length < 2 || digits < 7 || !event) {
    return json({ error: "Champs manquants ou invalides." }, 400);
  }

  const ip = request.headers.get("CF-Connecting-IP") || "";

  // Vérification anti-robot Turnstile (si le secret est configuré).
  if (env.TURNSTILE_SECRET) {
    const form = new FormData();
    form.append("secret", env.TURNSTILE_SECRET);
    form.append("response", token);
    if (ip) form.append("remoteip", ip);
    let ok = false;
    try {
      const v = await fetch(
        "https://challenges.cloudflare.com/turnstile/v0/siteverify",
        { method: "POST", body: form }
      );
      ok = (await v.json()).success === true;
    } catch {
      ok = false;
    }
    if (!ok) return json({ error: "Vérification anti-robot échouée. Réessaie." }, 400);
  }

  if (!env.DB) return json({ error: "Base non configurée." }, 500);

  try {
    await env.DB.prepare(
      "INSERT INTO registrations (nom, telephone, event, message, ip) VALUES (?, ?, ?, ?, ?)"
    )
      .bind(nom, telephone, event, message, ip)
      .run();
  } catch (e) {
    return json({ error: "Enregistrement impossible." }, 500);
  }

  return json({ ok: true });
}
