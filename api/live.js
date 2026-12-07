export const config = { runtime: "edge" };
// wave-11: same-schema twin of fluxnimbusai.com/api/live served from tandabill.world
// origin. Reuses getLiveStatusPayload (no logic fork); field names match the fw feed
// exactly (indexed, source, chain_id, bills_indexed, bills_resolved, blockNumber, as_of).
import { getLiveStatusPayload } from "./live-status.js";

const MEM_TTL_MS = 20_000;
let _mem = new Map(); // wave-13A: search-keyed memo (no cross-query collisions)
export default async function handler(req) {
  const search = new URL(req.url).search;
  const hit = _mem.get(search);
  if (hit && Date.now() - hit.t < MEM_TTL_MS) {
    return new Response(hit.v, { status: 200, headers: { "content-type": "application/json", "cache-control": "public, max-age=20, s-maxage=60, stale-while-revalidate=300", "x-feed-memo": "hit" } });
  }
  const p = await getLiveStatusPayload(search);
  const body = JSON.stringify({
    indexed: p.indexed === true,
    source: p.source,
    chain_id: p.chain_id,
    bills_indexed: p.bills_indexed,
    bills_resolved: p.bills_resolved,
    blockNumber: p.blockNumber,
    as_of: p.as_of,
  });
  if (_mem.size > 32) _mem.clear();
  _mem.set(search, { t: Date.now(), v: body });
  return new Response(body, { status: 200, headers: { "content-type": "application/json", "cache-control": "public, max-age=20, s-maxage=60, stale-while-revalidate=300" } });
}
