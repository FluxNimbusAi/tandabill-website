export const config = { runtime: "edge" };

const VALID = new Set(["B", "C", "D1", "DF1"]);
const ALIASES = {
  "DF-1": "DF1",
  "D-1": "D1",
  "0XABE5154C7DAB3EF075ABF656F4BECABBD554208E": "B",
  "0XB9004D09003B1BE5EE6D0D6D5A9F2781A956283F": "C",
  "0XC0901CFD785C31DCB7C4F93620F46EAD11910222": "DF1",
  "0XFC584EB1E11F32BD9794FF5CAC67486D6E33E7FE": "D1",
};

function resolveBillKey(u) {
  if (!u.searchParams.has("bill")) return "DF1";
  const raw = String(u.searchParams.get("bill") || "").trim().toUpperCase();
  const canonical = ALIASES[raw] || raw;
  return VALID.has(canonical) ? canonical : null;
}

export default async function handler(req) {
  const u = new URL(req && req.url ? req.url : "https://tandabill.world/api/og", "https://tandabill.world");
  const key = resolveBillKey(u);
  if (!key) {
    return new Response(JSON.stringify({ error: "no settled bill by that id" }), {
      status: 404,
      headers: { "content-type": "application/json" },
    });
  }
  try {
    let r = await fetch("https://fluxnimbusai.com/api/og?bill=" + encodeURIComponent(key), {
      headers: { accept: "image/png,image/*;q=0.8" },
      signal: AbortSignal.timeout(3000),
    });
    if (r.status === 404 && key === "D1") {
      r = await fetch("https://app.tandabill.world/api/og?bill=D1", {
        headers: { accept: "image/png,image/*;q=0.8" },
        signal: AbortSignal.timeout(3000),
      });
    }
    if (r.status === 404) {
      return new Response(JSON.stringify({ error: "no settled bill by that id" }), {
        status: 404,
        headers: { "content-type": "application/json" },
      });
    }
    const ct = r.headers.get("content-type") || "";
    if (r.ok && ct.startsWith("image/")) {
      const buf = await r.arrayBuffer();
      return new Response(buf, {
        status: 200,
        headers: {
          "content-type": ct,
          "cache-control": "public, max-age=600, s-maxage=3600, stale-while-revalidate=86400",
        },
      });
    }
  } catch {
    /* upstream unavailable or timed out -> redirect to brand OG card */
  }
  return new Response(null, {
    status: 302,
    headers: {
      location: "/assets/brand/og-image.jpg",
      "cache-control": "public, max-age=60",
    },
  });
}
