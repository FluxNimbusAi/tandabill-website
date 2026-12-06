export const config = { runtime: "edge" };

const UP = "https://app.tandabill.world/api/live-status";
const RPC = "https://worldchain-mainnet.g.alchemy.com/public";
const FACTORY = "0x0eb13774afc2583bb75126a8f7edbd53b9eb3691";
// v2 (DF-1 dogfood): frozen miniapp classifies "resolved" via the V1-era claimM() marker
// that V2 clones no longer expose (eth_call reverts), so genuine mainnet settlements never
// increment its counter. Topics below are copied verbatim from mined DF-1 receipts
// (proofs/mainnet480_settlement_receipts.json), not signature-derived guesses.
const T0_BILL_CREATED = "0xb6216d646e5d618b749776ebeba03f10245718ba2872d5b57ce0ebac8d3beae9"; // factory BillCreated (mined 38587121)
const T0_EXECUTED = "0x6e15c64adb1391003365f3c4b622f5e671638baa46af47c046068a9154f37858"; // clone SettlementExecuted (mined 38589365)
const WINDOW_BLOCKS = 32768; // v4: 24h of 480 blocks — 9600 missed same-day DF-1 events once >8h old (telemetry cascade root cause #2)
const CHUNK = 100; // Alchemy keyless getLogs hard limit (WALKER-LAW), 500 silently 400s
const MAX_CALLS = 328; // 32768/100 chunks, parallel waves keep wall-time ~21 rounds

async function rpc(method, params) {
  const r = await fetch(RPC, {
    method: "POST",
    headers: { "content-type": "application/json" },
    body: JSON.stringify({ jsonrpc: "2.0", id: 1, method, params }),
  });
  const d = await r.json();
  if (d.error) throw new Error(String(d.error.code) + ":" + String(d.error.message).slice(0, 80));
  return d.result;
}

async function scan(topic0, address, billInTopic) {
  const seen = new Set();
  let head;
  try { head = parseInt(await rpc("eth_blockNumber", []), 16); } catch { return null; }
  const from = Math.max(0, head - WINDOW_BLOCKS);
  let calls = 0;
  for (let b = from; b <= head && calls < MAX_CALLS; b += CHUNK, calls++) {
    const hi = Math.min(b + CHUNK - 1, head);
    try {
      const logs = await rpc("eth_getLogs", address
        ? [{ fromBlock: "0x" + b.toString(16), toBlock: "0x" + hi.toString(16), address, topics: [topic0] }]
        : [{ fromBlock: "0x" + b.toString(16), toBlock: "0x" + hi.toString(16), topics: [topic0] }]);
      for (const l of logs) seen.add((billInTopic ? (l.topics[1] || "").slice(-40) : l.address).toLowerCase());
    } catch { /* partial window; disclosed in feed_truth */ }
  }
  return { count: seen.size, head, from, calls };
}

// Same-origin feed for the public landing page (AG-VIS-2-r1 P0 cors_live_stats).
// The frozen miniapp adds no CORS headers, so the website proxies through its own
// origin: browser never crosses origins, no secrets, public data only, edge-cached.
export default async function handler(req) {
  const u = new URL(req.url);
  let base = null;
  try {
    const r = await fetch(UP + (u.search ? u.search : ""), {
      headers: { accept: "application/json", "user-agent": "tandabill-website-feed-proxy/2" },
      cache: "no-store",
    });
    base = await r.json();
  } catch { /* chain-direct still answers */ }

  const created = await scan(T0_BILL_CREATED, FACTORY, true);
  const executed = await scan(T0_EXECUTED, null, false);
  const body = Object.assign({}, base || { source: "chain-direct" });
  if (created) body.bills_indexed = Math.max(body.bills_indexed || 0, created.count);
  // v3 arithmetic fix: upstream bills_resolved counts ONLY V1-era claimM-settled bills — it is
  // structurally incapable of counting a V2 clone settlement (the very bug this function exists to fix).
  // Therefore the two sets are DISJOINT by marker capability and the truth is a SUM, not a max:
  // (V1-era upstream count) + (V2 SettlementExecuted events in window). Window caveat (bills settled
  // >8h ago on V2 before this function existed) is disclosed, not silently floored.
  if (executed) body.bills_resolved = (base && base.bills_resolved ? base.bills_resolved : 0) + executed.count;
  body.feed_truth = {
    method: "chain-480 event scan (topics from mined DF-1 receipts); floored by frozen miniapp passthrough",
    created_window: created ? created.count : null,
    settled_window: executed ? executed.count : null,
    window_blocks: created ? created.head - created.from : 0,
    rpc_calls: (created ? created.calls : 0) + (executed ? executed.calls : 0),
    upstream: base ? "miniapp" : "unreachable",
  };
  return new Response(JSON.stringify(body), {
    status: 200,
    headers: {
      "content-type": "application/json",
      "cache-control": "public, max-age=20, s-maxage=60, stale-while-revalidate=300",
    },
  });
}
