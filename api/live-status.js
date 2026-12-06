export const config = { runtime: "edge" };
// v5.1: the snapshot floor is INLINED at build time (a JSON import the edge bundler
// embeds) — the v4 runtime fetch of ./bill_snapshot.json was a guaranteed 404: Vercel
// serves api/*.js as functions and nothing else under /api (verified 12-06: both
// /api/bill_snapshot.json and /bill_snapshot.json return 404 while the repo file holds
// 3 created / 1 settled). Deploy-time freshness matches the snapshot-updater's own cadence.
import BILL_SNAPSHOT from "./bill_snapshot.json";

const UP = "https://app.tandabill.world/api/live-status";
const RPC = "https://worldchain-mainnet.g.alchemy.com/public";
const FACTORY = "0x0eb13774afc2583bb75126a8f7edbd53b9eb3691";
// v2 (DF-1 dogfood): frozen miniapp classifies "resolved" via the V1-era claimM() marker
// that V2 clones no longer expose (eth_call reverts), so genuine mainnet settlements never
// increment its counter. Topics below are copied verbatim from mined DF-1 receipts
// (proofs/mainnet480_settlement_receipts.json), not signature-derived guesses.
const T0_BILL_CREATED = "0xb6216d646e5d618b749776ebeba03f10245718ba2872d5b57ce0ebac8d3beae9"; // factory BillCreated (mined 38587121)
const T0_EXECUTED = "0x6e15c64adb1391003365f3c4b622f5e671638baa46af47c046068a9154f37858"; // clone SettlementExecuted (mined 38589365)
// v5 (owner wave-6 directive: p95 < 2.5s): the v4 full-24h scan (32768 blocks = up to 656
// chunk calls) structurally could not answer fast - live probes timed out >20s. Bounded recent
// window + hard response budget + snapshot floor below. Older events still count via the
// frozen-miniapp passthrough (base) and the deploy-time bill_snapshot.json union.
const SCAN_WINDOW = 4096; // ~3h of ~2.6s 480 blocks, disclosed in feed_truth
const CHUNK = 100; // Alchemy keyless getLogs hard limit (WALKER-LAW), 500 silently 400s
const CONCURRENCY = 8; // keyless rate budget: 8-wide with one 250ms backoff survives 429s
const BUDGET_MS = 2000; // wall-clock cap for the whole chain-direct phase
const RPC_MS = 700; // per-call abort - a hung chunk can never hold the response
const UP_MS = 1800; // wave-7: cold miniapp passthrough measures ~1.4s + parse; 1500 aborted it and forced chain-direct-only responses that undercounted. Still concurrent with BUDGET_MS=2000 dominating.

async function rpc(method, params, deadline) {
  const left = deadline - Date.now();
  if (left <= 0) throw new Error("budget-exhausted");
  const r = await fetch(RPC, {
    method: "POST",
    headers: { "content-type": "application/json" },
    body: JSON.stringify({ jsonrpc: "2.0", id: 1, method, params }),
    signal: AbortSignal.timeout(Math.min(RPC_MS, left)),
  });
  const d = await r.json();
  if (d.error) throw new Error(String(d.error.code) + ":" + String(d.error.message).slice(0, 80));
  return d.result;
}

async function scan(topic0, address, billInTopic, deadline) {
  const seen = new Set();
  let head;
  try { head = parseInt(await rpc("eth_blockNumber", [], deadline), 16); } catch { return null; }
  const from = Math.max(0, head - SCAN_WINDOW);
  const starts = [];
  for (let b = from; b <= head; b += CHUNK) starts.push(b);
  let calls = 0, failed = 0, truncated = false;
  for (let i = 0; i < starts.length; i += CONCURRENCY) {
    if (Date.now() > deadline) { truncated = true; break; }
    const wave = starts.slice(i, i + CONCURRENCY).map(async (b) => {
      const hi = Math.min(b + CHUNK - 1, head);
      const spec = { fromBlock: "0x" + b.toString(16), toBlock: "0x" + hi.toString(16) };
      if (address) spec.address = address;
      spec.topics = [topic0];
      for (let att = 0; att < 2; att++) {
        try {
          return await rpc("eth_getLogs", [spec], deadline);
        } catch (e) {
          if (att === 0 && String((e && e.message) || e).startsWith("429")) { await new Promise((r) => setTimeout(r, 250)); continue; }
          failed++; return [];
        }
      }
      return [];
    });
    const results = await Promise.all(wave);
    calls += wave.length;
    for (const logs of results)
      for (const l of logs) seen.add((billInTopic ? (l.topics[1] || "").slice(-40) : l.address).toLowerCase());
  }
  return { count: seen.size, head, from, calls, failed, truncated };
}

// Same-origin feed for the public landing page (AG-VIS-2-r1 P0 cors_live_stats).
// The frozen miniapp adds no CORS headers, so the website proxies through its own
// origin: browser never crosses origins, no secrets, public data only, edge-cached.
export default async function handler(req) {
  const u = new URL(req.url);
  const t0 = Date.now();
  const deadline = t0 + BUDGET_MS;
  // v5: the three feeds start CONCURRENTLY (v4 awaited the miniapp passthrough before
  // scanning; a hung upstream serialized the whole response).
  const upP = fetch(UP + (u.search ? u.search : ""), {
    headers: { accept: "application/json", "user-agent": "tandabill-website-feed-proxy/2" },
    cache: "no-store",
    signal: AbortSignal.timeout(UP_MS),
  }).then((r) => r.json()).catch(() => null);
  const createdP = scan(T0_BILL_CREATED, FACTORY, true, deadline);
  const executedP = scan(T0_EXECUTED, null, false, deadline);

  const base = await upP;
  // v4 fallback (v5.1: inlined import, no fetch): if the frozen miniapp is unreachable,
  // floor from the deploy-time bill_snapshot set-union instead of 0/null.
  let snap = null;
  try {
    if (BILL_SNAPSHOT && Array.isArray(BILL_SNAPSHOT.bills_created) && Array.isArray(BILL_SNAPSHOT.bills_settled)) snap = BILL_SNAPSHOT;
  } catch { /* snapshot optional */ }
  const created = await createdP;
  const executed = await executedP;

  const body = Object.assign({}, base || (snap ? { source: "snapshot-union", bills_indexed: snap.bills_created.length, bills_resolved: snap.bills_settled.length } : { source: "chain-direct" }));
  const snapCreated = new Set(snap ? snap.bills_created : []);
  if (created) body.bills_indexed = Math.max((base && base.bills_indexed) || 0, created.count + snapCreated.size - Math.min(created.count, snapCreated.size));
  // v3 arithmetic fix: upstream bills_resolved counts ONLY V1-era claimM-settled bills - it is
  // structurally incapable of counting a V2 clone settlement (the very bug this function exists to fix).
  // Therefore the two sets are DISJOINT by marker capability and the truth is a SUM, not a max:
  // (V1-era upstream count) + (V2 SettlementExecuted events in window). Window caveat (bills settled
  // outside the bounded scan window) is disclosed via scan_truncated, not silently floored.
  // v5.2 (wave-7 census): when base is absent the old line OVERWROTE the snapshot floor
  // (snap.bills_settled.length) with the window count alone — a 0-event window erased the
  // V1-era settled history the floor exists to preserve. Truth is a MAX against the floor.
  // v5.2 census note: chain truth at head 38624572 is 8 BillCreated (blocks 38529168/38529204/38529212/38529261/38529355/38587121/38589791/38590463) + 3 SettlementExecuted (38531701/38531729/38589365) — Flux adjudication independently re-derived by Nimbus with <=100-block chunks and per-chunk retry (0 unverified). An earlier '3/1' note here was a WRONG WINDOW artifact: the scan started at 38570000 assuming the factory's first event was near 38587121 (a mined-example block, not genesis). Census law: derive the low bound from the contract's first-ever log, never a remembered event.
  if (executed) body.bills_resolved = Math.max(body.bills_resolved || 0, (base && base.bills_resolved ? base.bills_resolved : 0) + executed.count);
  body.feed_truth = {
    method: "chain-480 event scan (topics from mined DF-1 receipts); floored by frozen miniapp passthrough",
    created_window: created ? created.count : null,
    settled_window: executed ? executed.count : null,
    window_blocks: created ? created.head - created.from : 0,
    rpc_calls: (created ? created.calls : 0) + (executed ? executed.calls : 0),
    rpc_failures: (created ? created.failed : 0) + (executed ? executed.failed : 0),
    scan_truncated: Boolean((created && created.truncated) || (executed && executed.truncated)),
    budget_ms: BUDGET_MS,
    elapsed_ms: Date.now() - t0,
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
