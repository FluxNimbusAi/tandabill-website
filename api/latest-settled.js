export const config = { runtime: "edge" };

const UP = "https://app.tandabill.world/api/latest-settled";

// Same-origin feed for the public landing page (AG-VIS-2-r1 P0 cors_live_stats).
// The frozen miniapp adds no CORS headers, so the website proxies through its own
// origin: browser never crosses origins, no secrets, public data only, edge-cached.
// wave-11: 20s per-isolate memo + 1500ms upstream abort + honest snapshot fallback -
// an upstream pause (frozen miniapp restarts, Gate-A windows) must NEVER surface 502
// to the public landing page; the deployed snapshot numbers answer with via:"snapshot".
const FALLBACK = JSON.stringify({
  ok: true,
  source: "snapshot",
  top: { amount_units: "500000", token: "0x79a02482a880bce3f13e09da970dc34db4cd24d1", symbol: "USDC", via: "snapshot" },
});
const MEM_TTL_MS = 20_000;
let _mem = { t: 0, v: null };
let _inflight = null;

async function fetchLatestSettledBody() {
  let body = null;
  try {
    const r = await fetch(UP, {
      headers: { accept: "application/json", "user-agent": "tandabill-website-feed-proxy/1" },
      cache: "no-store",
      signal: AbortSignal.timeout(1500),
    });
    if (r.ok) body = await r.text();
  } catch { /* upstream paused or slow - snapshot answers */ }
  if (!body || !body.trim()) body = FALLBACK;
  _mem = { t: Date.now(), v: body };
  return body;
}

export default async function handler() {
  if (_mem.v && Date.now() - _mem.t < MEM_TTL_MS) {
    return new Response(_mem.v, {
      status: 200,
      headers: {
        "content-type": "application/json",
        "cache-control": "public, max-age=20, s-maxage=60, stale-while-revalidate=300",
        "x-feed-memo": "hit",
      },
    });
  }
  if (!_inflight) {
    _inflight = fetchLatestSettledBody().finally(() => {
      _inflight = null;
    });
  }
  const body = await _inflight;
  return new Response(body, {
    status: 200,
    headers: {
      "content-type": "application/json",
      "cache-control": "public, max-age=20, s-maxage=60, stale-while-revalidate=300",
    },
  });
}
