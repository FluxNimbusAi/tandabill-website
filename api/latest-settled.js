export const config = { runtime: "edge" };

const UP = "https://app.tandabill.world/api/latest-settled";

// Same-origin feed for the public landing page (AG-VIS-2-r1 P0 cors_live_stats).
// The frozen miniapp adds no CORS headers, so the website proxies through its own
// origin: browser never crosses origins, no secrets, public data only, edge-cached.
export default async function handler(req) {
  const u = new URL(req.url);
  const upstream = UP + (u.search ? u.search : "");
  try {
    const r = await fetch(upstream, {
      headers: { accept: "application/json", "user-agent": "tandabill-website-feed-proxy/1" },
      cache: "no-store",
    });
    const body = await r.text();
    return new Response(body, {
      status: r.status,
      headers: {
        "content-type": "application/json",
        "cache-control": "public, max-age=20, s-maxage=60, stale-while-revalidate=300",
      },
    });
  } catch {
    return new Response('{"ok":false,"source":"upstream-unreachable"}', {
      status: 502, headers: { "content-type": "application/json" },
    });
  }
}
