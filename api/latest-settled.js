export const config = { runtime: "edge" };

const UP = "https://app.tandabill.world/api/latest-settled";
const MEM_TTL_MS = 20_000;
const DF1_FALLBACK = '{"top":{"amount_units":500000,"token":"0x79a02482a880bce3f13e09da970dc34db4cd24d1"},"via":"snapshot"}';
let _mem = null;

// Same-origin feed for the public landing page (AG-VIS-2-r1 P0 cors_live_stats).
// The frozen miniapp adds no CORS headers, so the website proxies through its own
// origin: browser never crosses origins, no secrets, public data only, edge-cached.
export default async function handler(req) {
  const u = new URL(req && req.url ? req.url : "https://tandabill.world/api/latest-settled", "https://tandabill.world");
  const key = u.search || "";
  const hdrs = {
    "content-type": "application/json",
    "cache-control": "public, max-age=20, s-maxage=60, stale-while-revalidate=300",
  };
  if (_mem && _mem.key === key && Date.now() - _mem.ts < MEM_TTL_MS) {
    return new Response(_mem.body, { status: 200, headers: { ...hdrs, "x-feed-memo": "hit" } });
  }
  try {
    const r = await fetch(UP + key, {
      headers: { accept: "application/json", "user-agent": "tandabill-website-feed-proxy/2" },
      cache: "no-store",
      signal: AbortSignal.timeout(1500),
    });
    if (r.ok) {
      const body = await r.text();
      const parsed = JSON.parse(body);
      if (parsed && parsed.top && typeof parsed.top.amount_units === "number" && Number.isFinite(parsed.top.amount_units)) {
        _mem = { key, ts: Date.now(), body };
        return new Response(body, { status: 200, headers: hdrs });
      }
    }
  } catch {
    /* upstream unreachable or timed out -> serve verified Chain-480 DF-1 snapshot */
  }
  _mem = { key, ts: Date.now(), body: DF1_FALLBACK };
  return new Response(DF1_FALLBACK, { status: 200, headers: hdrs });
}
