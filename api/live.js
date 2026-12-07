export const config = { runtime: "edge" };
// wave-11: same-schema twin of fluxnimbusai.com/api/live served from tandabill.world
// origin. Reuses getLiveStatusPayload (no logic fork); field names match the fw feed
// exactly (indexed, source, chain_id, bills_indexed, bills_resolved, blockNumber, as_of).
import { getLiveStatusPayload } from "./live-status.js";

let _mem = { t: 0, v: null };
export default async function handler(req) {
  const now = Date.now();
  if (now - _mem.t < 20000 && _mem.v) {
    return new Response(_mem.v, { status: 200, headers: { "content-type": "application/json", "cache-control": "public, max-age=20, s-maxage=60, stale-while-revalidate=300", "x-feed-memo": "hit" } });
  }
  const p = await getLiveStatusPayload(new URL(req.url).search);
  const body = JSON.stringify({
    indexed: p.indexed === true,
    source: p.source,
    chain_id: p.chain_id,
    bills_indexed: p.bills_indexed,
    bills_resolved: p.bills_resolved,
    blockNumber: p.blockNumber,
    as_of: p.as_of,
  });
  _mem = { t: now, v: body };
  return new Response(body, { status: 200, headers: { "content-type": "application/json", "cache-control": "public, max-age=20, s-maxage=60, stale-while-revalidate=300" } });
}
