export const config = { runtime: "edge" };
// wave-11: same-schema twin of fluxnimbusai.com/api/live served from tandabill.world
// origin. Reuses getLiveStatusPayload (no logic fork); field names match the fw feed
// exactly (indexed, source, chain_id, bills_indexed, bills_resolved, blockNumber, as_of).
import { getLiveStatusPayload } from "./live-status.js";

const MEM_TTL_MS = 20_000;
let _mem = { t: 0, v: null };
let _inflight = null;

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
    _inflight = getLiveStatusPayload()
      .then((p) => {
        const body = JSON.stringify({
          indexed: p.indexed === true,
          source: p.source,
          chain_id: p.chain_id,
          bills_indexed: p.bills_indexed,
          bills_resolved: p.bills_resolved,
          blockNumber: p.blockNumber,
          as_of: p.as_of,
          morpho_save: p.morpho_save,
        });
        _mem = { t: Date.now(), v: body };
        return body;
      })
      .finally(() => {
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
