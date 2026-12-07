export const config = { runtime: "edge" };
// wave-11: zero-dep edge proxy to the canonical OG renderer on fluxnimbusai.com.
// Valid bills B|C|DF1 only; 3s timeout; on any upstream trouble 302 to the static
// brand card; unknown bill = 404 (never a silent wrong card).
const VALID = ["B", "C", "DF1"];
export default async function handler(req) {
  const raw = new URL(req.url).searchParams.get("bill") || "";
  const bill = raw.toUpperCase();
  if (VALID.indexOf(bill) < 0) {
    return new Response("unknown bill", { status: 404, headers: { "content-type": "text/plain" } });
  }
  try {
    const r = await fetch("https://fluxnimbusai.com/api/og?bill=" + bill, {
      headers: { accept: "image/png", "user-agent": "tandabill-website-og-proxy/1" },
      cache: "no-store",
      signal: AbortSignal.timeout(3000),
    });
    const ct = (r.headers.get("content-type") || "");
    if (!r.ok || ct.indexOf("image") < 0) throw 0;
    const buf = await r.arrayBuffer();
    return new Response(buf, { status: 200, headers: { "content-type": "image/png", "cache-control": "public, max-age=60, s-maxage=300" } });
  } catch {
    return new Response(null, { status: 302, headers: { location: "/assets/brand/og-image.jpg" } });
  }
}
