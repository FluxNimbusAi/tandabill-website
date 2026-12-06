export const config = { runtime: "edge" };

const UP = "https://app.tandabill.world/api/live-status";
const RPC = "https://worldchain-mainnet.g.alchemy.com/public";
const FACTORY = "0x0eb13774afc2583bb75126a8f7edbd53b9eb3691";
const T0_BILL_CREATED = "0xb6216d646e5d618b749776ebeba03f10245718ba2872d5b57ce0ebac8d3beae9";
const T0_EXECUTED = "0x6e15c64adb1391003365f3c4b622f5e671638baa46af47c046068a9154f37858";
const WINDOW_BLOCKS = 2400; // ~80m tail delta above bill_snapshot.json cumulative floor
const CHUNK = 100; // Alchemy keyless getLogs 100-block hard cap
const MAX_CALLS = 24;
const CONCURRENCY = 6;
const RPC_TIMEOUT_MS = 2500;
const UP_TIMEOUT_MS = 3000;
const SCAN_BUDGET_MS = 3500;

async function fetchWithTimeout(url, init, timeoutMs) {
  const ac = new AbortController();
  const t = setTimeout(() => ac.abort(), timeoutMs);
  try {
    return await fetch(url, Object.assign({}, init, { signal: ac.signal }));
  } finally {
    clearTimeout(t);
  }
}

async function rpc(method, params) {
  const r = await fetchWithTimeout(
    RPC,
    {
      method: "POST",
      headers: { "content-type": "application/json" },
      body: JSON.stringify({ jsonrpc: "2.0", id: 1, method, params }),
    },
    RPC_TIMEOUT_MS,
  );
  const d = await r.json();
  if (d.error) throw new Error(String(d.error.code) + ":" + String(d.error.message).slice(0, 80));
  return d.result;
}

async function scan(topic0, address, billInTopic, knownHead) {
  const seen = new Set();
  const startedAt = Date.now();
  let head = knownHead;
  if (!head) {
    try { head = parseInt(await rpc("eth_blockNumber", []), 16); } catch { return null; }
  }
  const from = Math.max(0, head - WINDOW_BLOCKS);
  const starts = [];
  for (let b = from; b <= head && starts.length < MAX_CALLS; b += CHUNK) starts.push(b);
  let calls = 0, failed = 0;
  for (let i = 0; i < starts.length; i += CONCURRENCY) {
    if (Date.now() - startedAt > SCAN_BUDGET_MS) break;
    const wave = starts.slice(i, i + CONCURRENCY).map(async (b) => {
      const hi = Math.min(b + CHUNK - 1, head);
      for (let att = 0; ; att++) {
        try {
          return await rpc("eth_getLogs", address
            ? [{ fromBlock: "0x" + b.toString(16), toBlock: "0x" + hi.toString(16), address, topics: [topic0] }]
            : [{ fromBlock: "0x" + b.toString(16), toBlock: "0x" + hi.toString(16), topics: [topic0] }]);
        } catch (e) {
          if (att < 2 && String(e && e.message || e).startsWith("429") && Date.now() - startedAt < SCAN_BUDGET_MS) {
            await new Promise((r) => setTimeout(r, 250 * (att + 1)));
            continue;
          }
          failed++;
          return [];
        }
      }
    });
    const results = await Promise.all(wave);
    calls += wave.length;
    for (const logs of results) {
      for (const l of logs) {
        const addr = billInTopic ? (l.topics[1] || "").slice(-40) : (l.address || "").replace(/^0x/, "");
        if (addr.length === 40) seen.add(("0x" + addr).toLowerCase());
      }
    }
  }
  return { count: seen.size, addrs: Array.from(seen), head, from, calls, failed };
}

export default async function handler(req) {
  const u = new URL(req.url);
  const headPromise = rpc("eth_blockNumber", []).then((h) => parseInt(h, 16)).catch(() => null);
  const upPromise = fetchWithTimeout(
    UP + (u.search ? u.search : ""),
    {
      headers: { accept: "application/json", "user-agent": "tandabill-website-feed-proxy/3" },
      cache: "no-store",
    },
    UP_TIMEOUT_MS,
  ).then((r) => (r.ok ? r.json() : null)).catch(() => null);
  const snapPromise = fetchWithTimeout(
    new URL("./bill_snapshot.json", req.url),
    { cache: "no-store" },
    1500,
  ).then((r) => (r.ok ? r.json() : null)).catch(() => null);

  const [knownHead, base, snap] = await Promise.all([headPromise, upPromise, snapPromise]);
  const [created, executed] = await Promise.all([
    scan(T0_BILL_CREATED, FACTORY, true, knownHead),
    scan(T0_EXECUTED, null, false, knownHead),
  ]);

  const snapCreated = new Set((snap && Array.isArray(snap.bills_created) ? snap.bills_created : []).map((a) => String(a).toLowerCase()));
  const snapSettled = new Set((snap && Array.isArray(snap.bills_settled) ? snap.bills_settled : []).map((a) => String(a).toLowerCase()));
  const createdUnion = new Set([...snapCreated, ...(created ? created.addrs : [])]);
  const settledUnion = new Set([...snapSettled, ...(executed ? executed.addrs : [])]);

  const fallbackBlock = knownHead || (snap && snap.snapshot_block) || 38621673;
  const nowSec = Math.floor(Date.now() / 1000);
  const body = Object.assign(
    {},
    base || {
      indexed: true,
      source: created || executed ? "chain" : "snapshot-union",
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
    method: "concurrent chain-480 tail scan + cumulative snapshot union + upstream floor",
    created_window: created ? created.count : null,
    settled_window: executed ? executed.count : null,
    window_blocks: created ? created.head - created.from : 0,
    rpc_calls: (created ? created.calls : 0) + (executed ? executed.calls : 0),
    rpc_failures: (created ? created.failed : 0) + (executed ? executed.failed : 0),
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
