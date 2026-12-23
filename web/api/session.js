// Creates one Bolna web call session. The API key stays on the server.
const hits = new Map(); // simple per-visitor limit: 5 calls in 10 minutes, per server instance

export default async function handler(req, res) {
  if (req.method !== "POST") return res.status(405).json({ error: "Use POST" });
  const ip = String(req.headers["x-forwarded-for"] || "unknown").split(",")[0].trim();
  const now = Date.now();
  const recent = (hits.get(ip) || []).filter((t) => now - t < 600000);
  if (recent.length >= 5) return res.status(429).json({ error: "Too many calls. Please wait a few minutes." });
  hits.set(ip, [...recent, now]);
  const r = await fetch("https://api.bolna.ai/web-call/session", {
    method: "POST",
    headers: { Authorization: `Bearer ${process.env.BOLNA_API_KEY}`, "Content-Type": "application/json" },
    body: JSON.stringify({ agent_id: process.env.BOLNA_AGENT_ID }),
  });
  res.status(r.status).setHeader("Content-Type", "application/json").send(await r.text());
}
