export const config = { runtime: "edge" };
import { getLiveStatusPayload, isLiveStatusMemoHit } from "./live-status.js";

const ALLOW = ["indexed", "source", "chain_id", "bills_indexed", "bills_resolved", "blockNumber", "as_of"];

export default async function handler(req) {
  const hit = isLiveStatusMemoHit(req);
  const full = await getLiveStatusPayload(req);
  const out = {};
  for (const k of ALLOW) {
    if (full && full[k] !== undefined) out[k] = full[k];
  }
  const headers = {
    "content-type": "application/json",
    "cache-control": "public, max-age=20, s-maxage=60, stale-while-revalidate=300",
  };
  if (hit) headers["x-feed-memo"] = "hit";
  return new Response(JSON.stringify(out), {
    status: 200,
    headers,
  });
}
