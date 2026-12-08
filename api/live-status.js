export const config = { runtime: "edge" };
// v5.1: the snapshot floor is INLINED at build time (a JSON import the edge bundler
// embeds) — the v4 runtime fetch of ./bill_snapshot.json was a guaranteed 404: Vercel
// serves api/*.js as functions and nothing else under /api (verified 12-06: both
// /api/bill_snapshot.json and /bill_snapshot.json return 404 while the repo file holds
// 3 created / 1 settled). Deploy-time freshness matches the snapshot-updater's own cadence.
import BILL_SNAPSHOT from "./bill_snapshot.json";

const UP = "https://app.tandabill.world/api/live-status";
const RPCS = [
  "https://worldchain-mainnet.g.alchemy.com/public", // primary (keyed-tier throughput)
  "https://worldchain.drpc.org",                      // V3Guru wave-8 salvage: independent failover
  "https://worldchain-mainnet.gateway.tenderly.co",
];
const FACTORY = "0x0eb13774afc2583bb75126a8f7edbd53b9eb3691";
// v2 (DF-1 dogfood): frozen miniapp classifies "resolved" via the V1-era claimM() marker
// that V2 clones no longer expose (eth_call reverts), so genuine mainnet settlements never
// increment its counter. Topics below are copied verbatim from mined DF-1/D1 receipts
// (proofs/mainnet480_settlement_receipts.json + mainnet480_d1_refund_receipt.json), not guessed.
const T0_BILL_CREATED = "0xb6216d646e5d618b749776ebeba03f10245718ba2872d5b57ce0ebac8d3beae9"; // factory BillCreated (mined 38587121)
const T0_EXECUTED = "0x6e15c64adb1391003365f3c4b622f5e671638baa46af47c046068a9154f37858"; // clone SettlementExecuted (mined 38589365)
const T0_EXPIRED_RESCUE = "0x621cdceccffee978fe44dfcc547d1c06ea911d6eee5281e57d64e3edf40f263b"; // clone ExpiredRescueCompleted (mined 38666680)
// v5 (owner wave-6 directive: p95 < 2.5s): the v4 full-24h scan (32768 blocks = up to 656
// chunk calls) structurally could not answer fast - live probes timed out >20s. Bounded recent
// window + hard response budget + snapshot floor below. Older events still count via the
// frozen-miniapp passthrough (base) and the deploy-time bill_snapshot.json union.
const SCAN_WINDOW = 2048; // ~3h of ~2.6s 480 blocks, disclosed in feed_truth
const CHUNK = 100; // Alchemy keyless getLogs hard limit (WALKER-LAW), 500 silently 400s
const CONCURRENCY = 12; // keyless rate budget: 8-wide with one 250ms backoff survives 429s
const BUDGET_MS = 1450; // card t_a480f6c1: cold edge runs must finish <2.5s end-to-end
const RPC_MS = 550; // per-call abort - a hung chunk can never hold the response
const UP_MS = 950; // frozen miniapp passthrough cap - its burst path fails fast anyway

async function rpc(method, params, deadline) {
  const left = deadline - Date.now();
  if (left <= 0) throw new Error("budget-exhausted");
  const body = JSON.stringify({ jsonrpc: "2.0", id: 1, method, params });
  let lastErr = new Error("rpc-failed");
  for (const url of RPCS) {
    const spare = deadline - Date.now();
    if (spare <= 0) throw new Error("budget-exhausted");
    try {
      const r = await fetch(url, {
        method: "POST",
        headers: { "content-type": "application/json" },
        body,
        signal: AbortSignal.timeout(Math.min(RPC_MS, spare)),
      });
      if (r.status === 429 || r.status >= 500) { lastErr = new Error(String(r.status) + ":upstream"); continue; }
      const d = await r.json();
      if (d.error) { lastErr = new Error(String(d.error.code) + ":" + String(d.error.message).slice(0, 80)); continue; }
      if (d.result !== undefined) return d.result;
    } catch (e) { lastErr = e instanceof Error ? e : new Error(String(e)); }
  }
  throw lastErr;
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
          const spare = deadline - Date.now();
          if (att === 0 && String((e && e.message) || e).startsWith("429") && spare > 110) { await new Promise((r) => setTimeout(r, Math.min(250, spare - 60))); continue; }
          failed++; return [];
        }
      }
      return [];
    });
    const results = await Promise.all(wave);
    calls += wave.length;
    for (const logs of results)
      for (const l of logs) {
        const hex = billInTopic ? (l.topics[1] || "").slice(-40) : (l.address || "").replace(/^0x/i, "");
        if (hex.length === 40) seen.add(("0x" + hex).toLowerCase());
      }
  }
  return { count: seen.size, addrs: Array.from(seen), head, from, calls, failed, truncated };
}

// Same-origin feed for the public landing page (AG-VIS-2-r1 P0 cors_live_stats).
// The frozen miniapp adds no CORS headers, so the website proxies through its own
// origin: browser never crosses origins, no secrets, public data only, edge-cached.
export async function getLiveStatusPayload(reqOrUrl) {
  const urlStr = typeof reqOrUrl === "string"
    ? reqOrUrl
    : (reqOrUrl && reqOrUrl.url) ? reqOrUrl.url : "https://tandabill.world/api/live-status";
  const u = new URL(urlStr, "https://tandabill.world");
  const cacheKey = u.search || "";
  const t0 = Date.now();
  const deadline = t0 + BUDGET_MS;
  // v5: the three feeds start CONCURRENTLY (v4 awaited the miniapp passthrough before
  // scanning; a hung upstream serialized the whole response).
  const upP = fetch(UP + (u.search ? u.search : ""), {
    headers: { accept: "application/json", "user-agent": "tandabill-website-feed-proxy/2" },
    cache: "no-store",
    signal: AbortSignal.timeout(UP_MS),
  }).then((r) => (r.ok ? r.json() : null)).catch(() => null);
  const createdP = scan(T0_BILL_CREATED, FACTORY, true, deadline);
  const executedP = scan([T0_EXECUTED, T0_EXPIRED_RESCUE], null, false, deadline);

  const rawBase = await upP;
  // card t_a480f6c1: the frozen miniapp intermittently answers HTTP 200 with
  // {indexed:false, note:"both planes unavailable: fetch failed"} - REACHED but DEGRADED.
  // Passing it through injects nulls as "truth" and its indexed:false would mask ours.
  // Validity = explicit indexed===true + numeric counter; otherwise fall to chain/snapshot.
  const baseValid = Boolean(rawBase && rawBase.indexed === true && typeof rawBase.bills_indexed === "number");
  const base = baseValid ? rawBase : null;
  const upstreamState = rawBase ? (baseValid ? "miniapp" : "miniapp-degraded") : "unreachable";
  // v4 fallback (v5.1: inlined import, no fetch): if the frozen miniapp is unreachable
  // or omits V2 bills, set-union from the deploy-time bill_snapshot instead of 0/null.
  let snap = null;
  try {
    if (BILL_SNAPSHOT && Array.isArray(BILL_SNAPSHOT.bills_created) && Array.isArray(BILL_SNAPSHOT.bills_settled)) snap = BILL_SNAPSHOT;
  } catch { /* snapshot optional */ }
  const created = await createdP;
  const executed = await executedP;

  const snapCreated = new Set((snap ? snap.bills_created : []).map((a) => String(a).toLowerCase()));
  const snapSettled = new Set((snap ? snap.bills_settled : []).map((a) => String(a).toLowerCase()));
  const createdUnion = new Set([...snapCreated, ...(created ? created.addrs : [])]);
  const settledUnion = new Set([...snapSettled, ...(executed ? executed.addrs : [])]);

  const fallbackBlock = (created && created.head) || (executed && executed.head) || (snap && snap.snapshot_block) || 38621673;
  const nowSec = Math.floor(Date.now() / 1000);
  const body = Object.assign(
    {},
    base || {
      indexed: true,
      source: created || executed ? "chain-direct" : "snapshot-union",
      chainId: 480,
      blockNumber: fallbackBlock,
      indexedAt: new Date(nowSec * 1000).toISOString(),
      chain_id: 480,
      as_of: nowSec,
      bills_indexed: createdUnion.size,
      bills_resolved: settledUnion.size,
    },
  );
  body.bills_indexed = Math.max((base && base.bills_indexed) || 0, createdUnion.size);
  body.bills_resolved = Math.max((base && base.bills_resolved) || 0, settledUnion.size);
  if (!body.chain_id) body.chain_id = 480;
  if (!body.blockNumber) body.blockNumber = fallbackBlock;
  body.feed_truth = {
    method: "chain-480 event scan (topics from mined DF-1 receipts) + inlined snapshot set-union",
    created_window: created ? created.count : null,
    settled_window: executed ? executed.count : null,
    window_blocks: created ? created.head - created.from : 0,
    rpc_calls: (created ? created.calls : 0) + (executed ? executed.calls : 0),
    rpc_failures: (created ? created.failed : 0) + (executed ? executed.failed : 0),
    scan_truncated: Boolean((created && created.truncated) || (executed && executed.truncated)),
    budget_ms: BUDGET_MS,
    elapsed_ms: Date.now() - t0,
    upstream: upstreamState,
  };
  // Output contract (card t_a480f6c1): indexed:true is OUR claim - valid only when a finite
  // number ships. Under a degraded miniapp the chain-direct/snapshot-union legs still carry
  // 8/3-or-better counters, so the public feed keeps its truth flag honestly.
  // P2 degraded-truth disclosure (Flux ruling 2026-12-07, fold-in at next feed-touch):
  // Theoretical all-legs-fail state (chain scan + miniapp + snapshot all empty) would
  // report 0/0 WITH indexed:true. Structurally improbable - BILL_SNAPSHOT is a build-time
  // inlined import that cannot fetch-fail; only an empty-snapshot DEPLOY could produce it,
  // which is a build defect, not a runtime state. If counters ever read 0/0 while
  // feed_truth.upstream says the snapshot floor is live, treat the DEPLOY as suspect, not
  // the chain. Disclosure ships in feed_truth so consumers can grade it.
  if (body.bills_indexed === 0 && body.bills_resolved === 0 && body.feed_truth) {
    body.feed_truth.degraded_note = "zero counters across all legs - verify deploy artifact snapshot, not the chain";
  }
  if (Number.isFinite(Number(body.bills_indexed))) body.indexed = true;
  return body;
}

// wave-13A fold (#44 salvage): 20s SEARCH-KEYED memo — repeated edge hits on the same
// query answer from memory inside the cache window; different queries never collide.
const MEM_TTL_MS = 20_000;
let _mem = new Map(); // key -> {t, v}
function memoGet(search) {
  const e = _mem.get(search || "");
  if (e && Date.now() - e.t < MEM_TTL_MS) return e.v;
  return null;
}
function memoPut(search, v) {
  if (_mem.size > 32) _mem.clear(); // isolate-pressure guard: keyed lanes can multiply
  _mem.set(search || "", { t: Date.now(), v });
}
export function isLiveStatusMemoHit(reqOrUrl) {
  const urlStr = typeof reqOrUrl === "string" ? reqOrUrl : (reqOrUrl && reqOrUrl.url) || "";
  const search = urlStr ? new URL(urlStr, "https://tandabill.world").search : "";
  return memoGet(search) !== null;
}
export default async function handler(req) {
  const search = new URL(req.url).search;
  const hit = memoGet(search);
  if (hit) {
    return new Response(hit, { status: 200, headers: { "content-type": "application/json", "cache-control": "public, max-age=20, s-maxage=60, stale-while-revalidate=300", "x-feed-memo": "hit" } });
  }
  const body = await getLiveStatusPayload(search);
  const v = JSON.stringify(body);
  memoPut(search, v);
  return new Response(v, {
    status: 200,
    headers: {
      "content-type": "application/json",
      "cache-control": "public, max-age=20, s-maxage=60, stale-while-revalidate=300",
    },
  });
}
