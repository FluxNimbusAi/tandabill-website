// AgentMail inbound-event receiver (design per Nimbus 2026-11-23;
// signature law corrected 2026-11-24 to the live docs.agentmail.to contract).
// Vercel serverless function on the website lane — zero new infra, zero deps.
//
// Flow: AgentMail webhook (message.received / message.security.completed)
//   -> POST here -> signature check -> PRIVACY-SAFE summary appended to the
//   tracker issue thread (event type + timestamp + message-id sha256 prefix;
//   NEVER sender, subject, or body — public repo hygiene, PII stays out).
//
// Signature contract (docs.agentmail.to/webhook-verification): AgentMail
// delivers via Svix — headers svix-id / svix-timestamp / svix-signature,
// where the signature is a space-delimited list of "v1,<base64>" entries,
// each an HMAC-SHA256 over "{svix-id}.{svix-timestamp}.{RAW body bytes}"
// keyed with the base64-decoded whsec_ secret. Verification REQUIRES the
// exact raw bytes, hence bodyParser is disabled below. A secondary
// "X-AgentMail-Signature: sha256=<hex>" fallback requires an accompanying
// "X-AgentMail-Timestamp" (epoch seconds within +-300s) signed over
// "{timestamp}.{RAW body bytes}" plus message-id replay deduplication.
//
// Required Vercel env (secret placement = owner/Flux action, never chat):
//   AGENTMAIL_HOOK_SECRET  - Svix whsec_ secret (or plain secret for hex scheme)
//   AGENTMAIL_TRACKER_REF  - "FluxNimbusAi/tanda:<issue#>" for the event ledger
//   AGENTMAIL_GH_TOKEN     - fine-grained PAT, issues:write on that repo only
//
// Registration once key lands (one curl, key read from the operator vault, never chat):
//   POST https://api.agentmail.to/v0/webhooks
//     {"url":"https://tandabill.world/api/agentmail-hook","event_types":["message.received","message.security.completed"]}
//   (the response returns the whsec_ secret; place it in Vercel env as AGENTMAIL_HOOK_SECRET)

import { createHmac, timingSafeEqual, createHash } from "node:crypto";

export const config = { api: { bodyParser: false } };

const TS_TOLERANCE_S = 300; // reject stale deliveries (5 min)
const REPLAY_WINDOW_MS = (TS_TOLERANCE_S * 2 + 60) * 1000;
const MAX_SEEN_DELIVERIES = 1024;
const TRACKER_REF_RE = /^[A-Za-z0-9_.-]+\/[A-Za-z0-9_.-]+:\d+$/;

const _seenDeliveries = new Map();

export function resetReplayCacheForTests() {
  _seenDeliveries.clear();
}

function getHeader(headers, lowerName) {
  if (!headers || typeof headers !== "object") return "";
  if (headers[lowerName] !== undefined) {
    const v = headers[lowerName];
    return Array.isArray(v) ? String(v[0] || "") : String(v || "");
  }
  for (const k of Object.keys(headers)) {
    if (k.toLowerCase() === lowerName) {
      const v = headers[k];
      return Array.isArray(v) ? String(v[0] || "") : String(v || "");
    }
  }
  return "";
}

const MAX_RAW_BODY_BYTES = 262144;

async function readRawBody(req) {
  if (Buffer.isBuffer(req.body)) {
    if (req.body.length > MAX_RAW_BODY_BYTES) {
      const err = new Error("payload_too_large");
      err.statusCode = 413;
      throw err;
    }
    return req.body;
  }
  if (typeof req.body === "string") {
    const buf = Buffer.from(req.body, "utf8");
    if (buf.length > MAX_RAW_BODY_BYTES) {
      const err = new Error("payload_too_large");
      err.statusCode = 413;
      throw err;
    }
    return buf;
  }
  if (req.body && typeof req.body === "object") {
    // A parser ran despite bodyParser:false — best-effort compact
    // re-serialization; Svix serializes compact, so this round-trips in
    // practice. Raw stream below is always preferred when available.
    const buf = Buffer.from(JSON.stringify(req.body), "utf8");
    if (buf.length > MAX_RAW_BODY_BYTES) {
      const err = new Error("payload_too_large");
      err.statusCode = 413;
      throw err;
    }
    return buf;
  }
  const chunks = [];
  let total = 0;
  for await (const c of req) {
    const buf = typeof c === "string" ? Buffer.from(c, "utf8") : Buffer.from(c);
    total += buf.length;
    if (total > MAX_RAW_BODY_BYTES) {
      const err = new Error("payload_too_large");
      err.statusCode = 413;
      throw err;
    }
    chunks.push(buf);
  }
  return Buffer.concat(chunks);
}

function constantTimeEq(a, b) {
  const x = Buffer.from(a), y = Buffer.from(b);
  return x.length === y.length && timingSafeEqual(x, y);
}

export function verifySvix(raw, headers, secret) {
  const id = getHeader(headers, "svix-id").trim();
  const ts = getHeader(headers, "svix-timestamp").trim();
  const sig = getHeader(headers, "svix-signature").trim();
  if (!id || !ts || !sig || !/^\d+$/.test(ts)) return false;
  const age = Math.abs(Date.now() / 1000 - Number(ts));
  if (!Number.isFinite(age) || age > TS_TOLERANCE_S) return false;
  let key;
  try {
    key = Buffer.from(String(secret).replace(/^whsec_/, ""), "base64");
  } catch {
    return false;
  }
  if (!key || key.length === 0) return false;
  const signed = Buffer.concat([Buffer.from(`${id}.${ts}.`, "utf8"), raw]);
  const expected = createHmac("sha256", key).update(signed).digest("base64");
  return String(sig)
    .split(" ")
    .some((entry) => {
      const [version, value] = String(entry).split(",");
      if (version !== "v1" || !value) return false;
      try {
        return constantTimeEq(Buffer.from(expected, "base64"), Buffer.from(value, "base64"));
      } catch {
        return false;
      }
    });
}

export function verifyHexSignature(raw, headers, secret) {
  const sig = getHeader(headers, "x-agentmail-signature").trim().replace(/^sha256=/i, "");
  const ts = getHeader(headers, "x-agentmail-timestamp").trim();
  if (!/^[0-9a-f]{64}$/i.test(sig) || !/^\d+$/.test(ts)) return false;
  const age = Math.abs(Date.now() / 1000 - Number(ts));
  if (!Number.isFinite(age) || age > TS_TOLERANCE_S) return false;
  const signed = Buffer.concat([Buffer.from(`${ts}.`, "utf8"), raw]);
  const expected = createHmac("sha256", String(secret)).update(signed).digest("hex");
  return constantTimeEq(Buffer.from(expected, "hex"), Buffer.from(sig, "hex"));
}

function checkAndClaimDelivery(deliveryId, now = Date.now()) {
  for (const [k, seenAt] of _seenDeliveries) {
    if (now - seenAt > REPLAY_WINDOW_MS) _seenDeliveries.delete(k);
  }
  const key = createHash("sha256").update(deliveryId).digest("hex");
  if (_seenDeliveries.has(key)) return null;
  if (_seenDeliveries.size >= MAX_SEEN_DELIVERIES) {
    const oldest = _seenDeliveries.keys().next().value;
    if (oldest) _seenDeliveries.delete(oldest);
  }
  _seenDeliveries.set(key, now);
  return key;
}

function summarize(evt) {
  const id = String(evt.message_id || evt.id || evt.event_id || "");
  const cleanEvent = String(evt.event_type || evt.type || "unknown")
    .replace(/[^A-Za-z0-9._:-]/g, "_")
    .slice(0, 60) || "unknown";
  return {
    event: cleanEvent,
    at: new Date().toISOString(),
    ref: id ? createHash("sha256").update(id).digest("hex").slice(0, 12) : "n/a",
  };
}

export default async function handler(req, res, deps = {}) {
  if (req.method !== "POST") return res.status(405).json({ error: "method" });
  const secret = process.env.AGENTMAIL_HOOK_SECRET;
  const tracker = process.env.AGENTMAIL_TRACKER_REF; // "owner/repo:number"
  const ghToken = process.env.AGENTMAIL_GH_TOKEN;
  if (!secret || !tracker || !ghToken || !TRACKER_REF_RE.test(tracker))
    return res.status(501).json({ error: "receiver not wired (missing env)" });

  let raw;
  try {
    raw = await readRawBody(req);
  } catch (err) {
    if (err?.statusCode === 413) {
      return res.status(413).json({ error: "payload too large" });
    }
    return res.status(400).json({ error: "bad body" });
  }
  const svixOk = verifySvix(raw, req.headers, secret);
  const hexOk = !svixOk && verifyHexSignature(raw, req.headers, secret);
  if (!svixOk && !hexOk) return res.status(401).json({ error: "bad signature" });

  let payload;
  try {
    payload = JSON.parse(raw.toString("utf8"));
  } catch {
    return res.status(400).json({ error: "bad json" });
  }
  if (!payload || typeof payload !== "object" || Array.isArray(payload)) {
    return res.status(400).json({ error: "bad json" });
  }

  const deliveryId = (
    (svixOk ? getHeader(req.headers, "svix-id") : getHeader(req.headers, "x-agentmail-id")) ||
    String(payload.message_id || payload.id || payload.event_id || "")
  ).trim();
  if (!deliveryId) {
    return res.status(400).json({ error: "missing message id" });
  }
  const claimedKey = checkAndClaimDelivery(deliveryId);
  if (!claimedKey) {
    return res.status(409).json({ error: "duplicate delivery" });
  }

  const s = summarize(payload);
  const [repo, num] = [tracker.split(":")[0], tracker.split(":")[1]];
  const body = `agentmail-event \`${s.event}\` at ${s.at} — ref \`${s.ref}\` (sender/subject withheld by design)`;
  const fetchImpl = deps.fetch || fetch;
  let r;
  try {
    r = await fetchImpl(
      `https://api.github.com/repos/${repo}/issues/${num}/comments`,
      {
        method: "POST",
        headers: {
          Authorization: `Bearer ${ghToken}`,
          "Content-Type": "application/json",
          "X-GitHub-Api-Version": "2022-08-09",
        },
        body: JSON.stringify({ body }),
        signal: AbortSignal.timeout(5000),
      }
    );
  } catch {
    _seenDeliveries.delete(claimedKey);
    return res.status(502).json({ error: "ledger append timeout" });
  }
  if (!r.ok) {
    _seenDeliveries.delete(claimedKey);
    return res.status(502).json({ error: "ledger append failed", code: r.status });
  }
  return res.status(200).json({ ok: true, event: s.event });
}
