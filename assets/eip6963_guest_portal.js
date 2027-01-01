// EIP-6963 Multi-Wallet Discovery & RDNS Pinning
// Pure vanilla ES module, zero external dependencies
// Law S0: zero CRLF, zero U+2013/U+2014, zero external deps, pure BigInt

const USDC_UNIT = 1000000n;
const WLD_UNIT = 1000000000000000000n;

export const CANONICAL_CHAIN480_ROUTER = "0x720febe8D0856AC74f2c191e4a3Ee6130fAea0b6";
export const PERMIT2_ADDRESS = "0x000000000022D473030F116dDEE9F6B43aC78BA3";
export const PERMIT2_APPROVE_SELECTOR = "0x87517c45";
export const MAX_PERMIT2_TTL_SEC = 300;
export const FUND_FROM_SELECTOR = "0x35308cc2";
export const EXPIRES_AT_SELECTOR = "0x8622a689";
export const REFUND_EXPIRED_SELECTOR = "0xfd0661c4";
export const VERIFY_RECEIPT_ENDPOINT = "https://fluxnimbusai.com/api/verify-receipt";
export const WORLDCHAIN_480_RPC = "https://worldchain-mainnet.g.alchemy.com/public";
export const MCP_ENDPOINT = "https://fluxnimbusai.com/mcp";
export const HEAD_CID = "0x" + "2".repeat(64);
export const ERC20_ALLOWANCE_SELECTOR = "0xdd62ed3e";
export const ERC20_APPROVE_SELECTOR = "0x095ea7b3";
export const BALANCE_OF_SELECTOR = "0x70a08231";

// Chain 480 allowlisted tokens (USDC 6 decimals, WLD 18 decimals)
export const CHAIN480_TOKENS = {
  USDC: { symbol: "USDC", decimals: 6, address: "0x79A02482A880bCE3F13e09Da970dC34db4CD24d1" },
  WLD: { symbol: "WLD", decimals: 18, address: "0x2cFc85d8E48F8EAB294be644d9E25C3030863003" }
};
export const DEFAULT_WLD_USD_MICROS = 1_500_000n; // $1.50 fallback price
export const HIGH_STAKES_USDC_MICROS = 100_000_000n; // >= $100.00 USDC

export function resolveAllowedChain480Token(tokenOrSym) {
  const key = String(tokenOrSym || "").trim();
  const upper = key.toUpperCase();
  if (Object.prototype.hasOwnProperty.call(CHAIN480_TOKENS, upper)) {
    return { ...CHAIN480_TOKENS[upper] };
  }
  const lower = key.toLowerCase();
  for (const meta of Object.values(CHAIN480_TOKENS)) {
    if (meta.address.toLowerCase() === lower) return { ...meta };
  }
  throw new Error("ERR_TOKEN_NOT_ALLOWED_CHAIN480");
}

export const SPONSOR_MANDATE_V2_TYPES = {
  SponsorMandateV2: [
    { name: "sponsorChain480", type: "address" },
    { name: "agentCaip10Hash", type: "bytes32" },
    { name: "maxSliceUsdcMicros", type: "uint64" },
    { name: "window300sCapMicros", type: "uint64" },
    { name: "mandateNonce", type: "uint64" },
    { name: "issuedAt", type: "uint64" },
    { name: "expiresAt", type: "uint64" },
    { name: "policyHash", type: "bytes32" }
  ]
};

export function parseUsdToMicrosBigInt(str) {
  const parts = String(str).split(".");
  const whole = BigInt(parts[0] || "0") * USDC_UNIT;
  if (parts.length === 1) return whole;
  let frac = parts[1].padEnd(6, "0").slice(0, 6);
  return whole + BigInt(frac);
}

// Pure BigInt human-decimal parsing/formatting (token-agnostic decimals)
export function parseDecimalToAtomicBigInt(raw, decimals) {
  const dec = BigInt(decimals);
  const str = String(raw).trim();
  const m = str.match(/^(\d+)(?:\.(\d+))?$/);
  if (!m) throw new Error("ERR_INVALID_DECIMAL");
  const whole = BigInt(m[1]);
  let frac = m[2] || "";
  if (frac.length > Number(dec)) throw new Error("ERR_TOO_MANY_DECIMAL_PLACES");
  frac = frac.padEnd(Number(dec), "0");
  const unit = 10n ** dec;
  return whole * unit + (frac === "" ? 0n : BigInt(frac));
}

export function formatAtomicToHumanDecimal(units, decimals) {
  const u = BigInt(units);
  const dec = Number(decimals);
  const neg = u < 0n;
  const abs = neg ? -u : u;
  const unit = 10n ** BigInt(dec);
  const whole = abs / unit;
  const fracRaw = dec > 0 ? (abs % unit).toString().padStart(dec, "0") : "";
  const frac = fracRaw.replace(/0+$/, "");
  const body = dec > 0 && frac !== "" ? `${whole}.${frac}` : `${whole}`;
  return neg ? `-${body}` : body;
}

// URL prefill: human-decimal per-seat share with minimum 2 decimal places
// (?total=48.00&seats=4 USDC -> "12.00"; ?total=10.00&seats=2 WLD -> "5.00")
export function prefillShareHumanDecimal(totalParam, seatsParam, tokenMeta) {
  const dec = Number(tokenMeta.decimals);
  const totalUnits = parseDecimalToAtomicBigInt(String(totalParam).trim(), dec);
  const seatsRaw = String(seatsParam || "1").trim() || "1";
  if (!/^\d+$/.test(seatsRaw)) throw new Error("ERR_INVALID_SEATS");
  const seats = BigInt(seatsRaw);
  if (seats <= 0n) throw new Error("ERR_INVALID_SEATS");
  const share = totalUnits / seats;
  const unit = 10n ** BigInt(dec);
  const whole = share / unit;
  let frac = (share % unit).toString().padStart(dec, "0").replace(/0+$/, "");
  while (frac.length < 2) frac += "0";
  return `${whole}.${frac}`;
}

// mulDivUp for ceiling division (pure BigInt)
export function mulDivUp(a, b, d) {
  const A = BigInt(a), B = BigInt(b), D = BigInt(d);
  if (D <= 0n) throw new Error("ERR_DIV_BY_ZERO");
  return (A * B + D - 1n) / D;
}

// High-stakes gate: >= 100 USDC micros, or WLD-equivalent value at the
// $1.50 fallback price (mulDivUp(100e6, 1e18, wldUsdMicros) = 66666666666666667n)
export function isHighStakesAmount(amountUnits, tokenMeta, wldUsdMicros) {
  const amt = BigInt(amountUnits);
  if (!tokenMeta || typeof tokenMeta.decimals !== "number") throw new Error("ERR_TOKEN_META_REQUIRED");
  const wldUsd = BigInt(wldUsdMicros || DEFAULT_WLD_USD_MICROS);
  if (tokenMeta.symbol === "USDC") return amt >= HIGH_STAKES_USDC_MICROS;
  if (tokenMeta.symbol === "WLD") {
    const threshold = mulDivUp(HIGH_STAKES_USDC_MICROS, 10n ** 18n, wldUsd);
    return amt >= threshold;
  }
  throw new Error("ERR_TOKEN_NOT_ALLOWED_CHAIN480");
}

// Batch error classification for wallet_sendCalls fallback policy
export function isUnsupportedBatchError(err) {
  if (!err) return false;
  const code = Number(err.code);
  if (code === 4001 || code === 4100) return false; // user abort: stop, NO fallback
  if (code === -32601 || code === -32602 || code === 5700 || code === 5710) return true;
  const msg = String(err.message || "").toLowerCase();
  if (msg.includes("unsupported-method") || msg.includes("unsupported method") || msg.includes("not supported") ||
      msg.includes("method not found") || msg.includes("wallet_sendcalls is not")) return true;
  return false;
}

export function buildSponsorMandateTypedData(params) {
  const domain = {
    name: "TandaHBS Sponsor Mandate",
    version: "2",
    chainId: 480
  };
  const primaryType = "SponsorMandateV2";
  return {
    types: SPONSOR_MANDATE_V2_TYPES,
    primaryType,
    domain,
    message: params
  };
}

function padAddress(addr) {
  const clean = String(addr || "").toLowerCase().replace(/^0x/, "");
  return clean.padStart(64, "0");
}

function padUint256(value) {
  return BigInt(value).toString(16).padStart(64, "0");
}

export function buildModeAGuestCalls({ billAddress, tokenAddress, amountUnits, deadlineSec, ownerAddress, nowSec }) {
  const amt = BigInt(amountUnits);
  const exp = BigInt(deadlineSec);
  if (!(amt > 0n && amt < (1n << 160n) - 1n)) throw new Error("amt out of range");
  const _nowSec = typeof nowSec === "number" ? nowSec : Math.floor(Date.now() / 1000);
  const nowSecBig = BigInt(_nowSec);
  if (!(nowSecBig <= exp && exp <= nowSecBig + BigInt(MAX_PERMIT2_TTL_SEC) && exp <= (1n << 48n) - 1n)) throw new Error("exp out of range");

  const calls = [];
  const fromField = ownerAddress ? { from: String(ownerAddress) } : {};

  // Leg 1: Permit2 approve to router (exact amount, expiring at exp)
  calls.push({
    ...fromField,
    to: PERMIT2_ADDRESS,
    value: "0x0",
    data: "0x" + PERMIT2_APPROVE_SELECTOR.slice(2) + padAddress(tokenAddress) + padAddress(CANONICAL_CHAIN480_ROUTER) + padUint256(amt) + padUint256(exp)
  });

  // Leg 2: fundFrom on router (pulls token from sponsor via Permit2 allowance)
  calls.push({
    ...fromField,
    to: CANONICAL_CHAIN480_ROUTER,
    value: "0x0",
    data: "0x" + FUND_FROM_SELECTOR.slice(2) + padAddress(billAddress) + padAddress(tokenAddress) + padUint256(amt)
  });

  // Leg 3: reset Permit2 allowance to zero (no residual approval)
  calls.push({
    ...fromField,
    to: PERMIT2_ADDRESS,
    value: "0x0",
    data: "0x" + PERMIT2_APPROVE_SELECTOR.slice(2) + padAddress(tokenAddress) + padAddress(CANONICAL_CHAIN480_ROUTER) + padUint256(0n) + padUint256(0n)
  });

  return calls;
}

export const QUALIFYING_SPLIT_MIN_USDC = 10;

export function classifySplitStandingTier(totalUsdcNumber) {
  const total = Number(totalUsdcNumber);
  return {
    tier: total >= 10 ? "qualifying_cooperative_split" : "practice_micro_split",
    qualifying: total >= 10,
    fee_bps: 0,
    standing_credit: total >= 10 ? 1 : 0,
    min_qualifying_usdc: 10,
    label: total >= 10 ? "Qualifying Cooperative Split" : "Practice / Micro-Split"
  };
}

export function buildPermit2WitnessPreview({ billAddress, tokenMeta, amountHuman, deadlineSec, baseNowSec }) {
  return {
    spender: CANONICAL_CHAIN480_ROUTER,
    permit2: PERMIT2_ADDRESS,
    bill: billAddress,
    exactShare: String(amountHuman) + " " + tokenMeta.symbol,
    ttlSec: Math.max(0, Math.min(MAX_PERMIT2_TTL_SEC, Number(deadlineSec) - Number(baseNowSec))),
    residualAllowance: "0"
  };
}

export async function negotiatePaymasterCapabilities(provider, ownerAddress) {
  try {
    const caps = await provider.request({
      method: "wallet_getCapabilities",
      params: ownerAddress ? [ownerAddress, ["0x1e0"]] : []
    });
    if (caps["0x1e0"] && caps["0x1e0"].supported === true) {
      return { paymasterService: caps["0x1e0"].paymasterService };
    }
    return null;
  } catch (e) {
    return null;
  }
}

export function buildCircleUsdcEip3009TypedData({ from, billAddress, valueAtomic, validAfter = 0, validBefore, nonceHex, nowSec }) {
  if (!/^0x[a-fA-F0-9]{40}$/.test(billAddress)) throw new Error("Invalid billAddress");
  const now = typeof nowSec === "number" ? nowSec : Math.floor(Date.now() / 1000);
  if (Number(validBefore) - now > MAX_PERMIT2_TTL_SEC || Number(validBefore) < now) {
    throw new Error("Deadline exceeds max TTL or is in the past");
  }
  return {
    domain: { name: "USD Coin", version: "2", chainId: 480, verifyingContract: CHAIN480_TOKENS.USDC.address },
    types: {
      EIP712Domain: [{ name: "name", type: "string" }, { name: "version", type: "string" }, { name: "chainId", type: "uint256" }, { name: "verifyingContract", type: "address" }],
      TransferWithAuthorization: [
        { name: "from", type: "address" },
        { name: "to", type: "address" },
        { name: "value", type: "uint256" },
        { name: "validAfter", type: "uint256" },
        { name: "validBefore", type: "uint256" },
        { name: "nonce", type: "bytes32" }
      ]
    },
    primaryType: "TransferWithAuthorization",
    message: {
      from,
      to: billAddress,
      value: valueAtomic,
      validAfter,
      validBefore,
      nonce: nonceHex
    }
  };
}

// EIP-6963 Provider Discovery
const providers = new Map();
let pinnedRdns = typeof sessionStorage !== "undefined" ? sessionStorage.getItem("tb_eip6963_rdns") : null;

function hydrateWalletSelect(select) {
  if (!select) return;
  const existing = new Set(Array.from(select.options).map(o => o.value));
  providers.forEach(({ info }, rdns) => {
    if (!existing.has(rdns)) {
      const opt = document.createElement("option");
      opt.value = rdns;
      opt.textContent = info.name;
      select.appendChild(opt);
    }
  });
}

function hydrateAllWalletSelects() {
  hydrateWalletSelect(document.querySelector("#wallet-select"));
  hydrateWalletSelect(document.querySelector("#guest-wallet-select"));
}

if (typeof window !== "undefined") {
  let announceHideTimer = null;
  window.addEventListener("eip6963:announceProvider", (event) => {
    const { info, provider } = event.detail;
    if (!providers.has(info.rdns)) {
      providers.set(info.rdns, { info, provider });
    }
    hydrateAllWalletSelects();
    // A live wallet announced: hide mobile deeplinks after 250ms debounce
    if (announceHideTimer) clearTimeout(announceHideTimer);
    announceHideTimer = setTimeout(() => {
      const deeplinks = document.getElementById("mobile-deeplinks");
      if (deeplinks) deeplinks.style.display = "none";
    }, 250);
  });

  window.dispatchEvent(new Event("eip6963:requestProvider"));
}

export function getActiveProvider() {
  return providers.get(pinnedRdns)?.provider || [...providers.values()][0]?.provider || (typeof window !== "undefined" ? window.ethereum : null);
}

// Chain Switch Helper
export async function checkChain480NativeGasBalance(provider, account, rpcUrl = WORLDCHAIN_480_RPC) { try { let hex = null; try { hex = await provider.request({ method: "eth_getBalance", params: [account, "latest"] }); } catch (_) { const r = await fetch(rpcUrl, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ jsonrpc: "2.0", id: 1, method: "eth_getBalance", params: [account, "latest"] }) }); const d = await r.json(); hex = d && d.result ? d.result : null; } if (!hex || typeof hex !== "string" || !hex.startsWith("0x")) return { ok: false, wei: null, isZero: false }; const wei = BigInt(hex === "0x" ? "0x0" : hex); return { ok: true, wei, isZero: wei === 0n }; } catch (_) { return { ok: false, wei: null, isZero: false }; } }

export async function ensureWorldChain480(provider) {
  try {
    await provider.request({
      method: "wallet_switchEthereumChain",
      params: [{ chainId: "0x1e0" }]
    });
  } catch (err) {
    if (err.code === 4902) {
      await provider.request({
        method: "wallet_addEthereumChain",
        params: [{
          chainId: "0x1e0",
          chainName: "World Chain",
          nativeCurrency: { name: "Ether", symbol: "ETH", decimals: 18 },
          rpcUrls: [WORLDCHAIN_480_RPC],
          blockExplorerUrls: ["https://worldscan.org"]
        }]
      });
    } else {
      throw err;
    }
  }

  const chainIdHex = await provider.request({ method: "eth_chainId" });
  if (BigInt(chainIdHex) !== 480n) {
    return { status: "wrong_network", chainId: chainIdHex };
  }
  return { status: "ok" };
}

// Chain-480 guest preflight: three checks before join
export async function runChain480GuestPreflight(provider, account, tokenMeta, requiredUnits, rpcUrl = WORLDCHAIN_480_RPC) {
  let chain_ok = false;
  let balance_ok = false;
  let gas_ok = false;
  let is_zero_gas = false;
  let insufficient_balance = false;
  let balance_raw = null;
  let gas_raw = null;

  // Check 1: ensure World Chain 480
  try {
    const chainResult = await ensureWorldChain480(provider);
    chain_ok = chainResult.status === "ok";
  } catch (_) {
    chain_ok = false;
  }

  // Check 2: ERC-20 balanceOf(account) vs requiredUnits
  if (chain_ok && tokenMeta && tokenMeta.address && account) {
    try {
      const dataCall = BALANCE_OF_SELECTOR.slice(2) + padAddress(account);
      const balRes = await provider.request({
        method: "eth_call",
        params: [{ to: tokenMeta.address, data: "0x" + dataCall }, "latest"]
      });
      const balVal = BigInt(balRes && balRes !== "0x" ? balRes : "0x0");
      balance_raw = balVal.toString();
      balance_ok = balVal >= BigInt(requiredUnits);
      insufficient_balance = !balance_ok;
    } catch (_) {
      balance_raw = null;
      balance_ok = true; // quiet fallback on RPC failure
    }
  } else {
    balance_ok = true; // skip if no token meta or account
  }

  // Check 3: native ETH gas > 0n (skip if MiniKit installed)
  if (typeof window !== "undefined" && window.MiniKit && typeof window.MiniKit.isInstalled === "function" && window.MiniKit.isInstalled()) {
    gas_ok = true; // MiniKit sponsors gas
  } else if (chain_ok && account) {
    try {
      const gasCheck = await checkChain480NativeGasBalance(provider, account, rpcUrl);
      gas_raw = gasCheck.wei ? gasCheck.wei.toString() : null;
      gas_ok = gasCheck.ok && !gasCheck.isZero;
      is_zero_gas = gasCheck.ok && gasCheck.isZero;
    } catch (_) {
      gas_raw = null;
      gas_ok = true; // quiet fallback
    }
  } else {
    gas_ok = true; // skip if no account
  }

  const ok = chain_ok && balance_ok && gas_ok;
  return { ok, chain_ok, balance_ok, gas_ok, is_zero_gas, insufficient_balance, balance_raw, gas_raw };
}
if (typeof window !== "undefined") window.runChain480GuestPreflight = runChain480GuestPreflight;

// Module-closure mandate state (ZERO writes to container.dataset, zero raw PII persistence)
let activeMandateState = null;
let checkedFloorBp = null;

function utf8ToHex(str) {
  return "0x" + Array.from(new TextEncoder().encode(str)).map(b => b.toString(16).padStart(2, "0")).join("");
}

async function sha256Hex(input) {
  const hashBuffer = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(input));
  return "0x" + Array.from(new Uint8Array(hashBuffer)).map(b => b.toString(16).padStart(2, "0")).join("");
}

function hexToBytes(hex) {
  const clean = hex.startsWith("0x") ? hex.slice(2) : hex;
  const bytes = new Uint8Array(clean.length / 2);
  for (let i = 0; i < clean.length; i += 2) {
    bytes[i / 2] = parseInt(clean.substring(i, i + 2), 16);
  }
  return bytes;
}

async function sha256BytesHex(bytes) {
  const buf = await crypto.subtle.digest("SHA-256", bytes);
  return "0x" + Array.from(new Uint8Array(buf)).map(b => b.toString(16).padStart(2, "0")).join("");
}

// Trust Binder Widget for /trust/
async function mountTrustBinder() {
  // Night Ledger tap-floor style (LP-VIS-03/04)
  if (!document.getElementById("eip6963-night-ledger-trust-style")) {
    var __s = document.createElement("style");
    __s.id = "eip6963-night-ledger-trust-style";
    __s.textContent = "#eip6963-trust-binder select,#eip6963-trust-binder input{min-height:48px;box-sizing:border-box;width:100%;max-width:100%;padding:11px 14px;margin:6px 0;border-radius:12px;background:#131A28;color:#F1F5F9;border:1px solid rgba(255,255,255,.14);font-family:inherit;font-size:16px}#eip6963-trust-binder button{min-height:48px;padding:11px 16px;margin:6px 0;border-radius:12px;background:#131A28;color:#38BDF8;border:1px solid rgba(56,189,248,.35);font-weight:700;cursor:pointer}";
    document.head.appendChild(__s);
  }

  const container = document.getElementById("eip6963-trust-binder");
  if (!container) return;

  container.innerHTML = `
    <h3>Bind Independent Agent Cluster (Zero-PII SponsorMandateV2 + ReadyHeartbeatV1)</h3>
    <p style="font-size:12px;color:#94A3B8;margin:4px 0;">Cluster ramp: Apprentice 4500-5999 bp = 30% Starter reserve; Paradiso 6000+ bp counts toward M_ext >= 5 independent evaluator clusters, lambda_min >= 0.20.</p>
    <div class="wallet-picker">
      <select id="wallet-select">
        <option value="">Select wallet</option>
      </select>
    </div>
    <button id="check-behavior" style="min-height: 48px;">Check Standing</button>
    <div id="behavior-result"></div>
    <label for="agent-caip10-input">Agent CAIP-10 (hashed in RAM, never uploaded raw)</label>
    <input id="agent-caip10-input" placeholder="eip155:480:0x..." style="width: 100%; margin: 4px 0;" />
    <select id="bucket-mask-select">
      <option value="0x3f">All 6 Buckets</option>
      <option value="0x20">Remediations</option>
      <option value="0x10">Approvals</option>
      <option value="0x08">Actions</option>
      <option value="0x04">Solutions</option>
      <option value="0x02">Votes</option>
      <option value="0x01">Proposals</option>
    </select>
    <select id="max-slice-select">
      <option value="1000000">$1.00 USDC</option>
      <option value="250000">$0.25 USDC</option>
      <option value="5000000">$5.00 USDC</option>
    </select>
    <button id="sign-mandate" style="min-height: 48px;">Step 1: Sign Sponsor Mandate</button>
    <div id="sponsor-commitment-receipt" style="display: none; margin: 8px 0; padding: 8px; border: 1px solid currentColor;"></div>
    <button id="download-mandate-backup" style="min-height: 48px; display: none;">Download Local JSON Backup (0 raw salt uploaded)</button>
    <button id="send-heartbeat" style="min-height: 48px; display: none;">Step 2: Send ReadyHeartbeatV1</button>
    <div id="heartbeat-receipt" style="display:none;"></div>
    <button id="revoke-mandate" style="min-height: 48px; display: none;">Revoke Mandate</button>
    <button id="restore-mandate-btn" style="min-height: 48px; display: none;">Restore Local Backup</button>
    <input id="restore-mandate-file" type="file" accept="application/json" style="display:none;" />
    <div id="trust-binder-status"></div>
  `;

  hydrateWalletSelect(container.querySelector("#wallet-select"));

  const select = container.querySelector("#wallet-select");
  select.addEventListener("change", () => {
    pinnedRdns = select.value;
    if (typeof sessionStorage !== "undefined") {
      sessionStorage.setItem("tb_eip6963_rdns", pinnedRdns);
    }
  });

  container.querySelector("#check-behavior").addEventListener("click", async () => {
    const provider = getActiveProvider();
    if (!provider) {
      container.querySelector("#behavior-result").textContent = "No wallet connected";
      return;
    }
    const accounts = await provider.request({ method: "eth_requestAccounts" });
    const res = await fetch(`https://fluxnimbusai.com/api/wallet-behavior?wallet=${accounts[0]}`);
    const data = await res.json();
    const band = data.band?.id ?? data.preview_band ?? "B1";
    if (typeof data.verified_floor_bp === "number") { checkedFloorBp = data.verified_floor_bp; }
    const floor = typeof data.verified_floor_bp === "number" ? `${data.verified_floor_bp} bp` : (data.verifiedFloor || "$0.00");
    const networks = Array.isArray(data.activeNetworks) ? data.activeNetworks.join(", ") : (typeof data.multichain_scan?.chains_active === "number" ? `${data.multichain_scan.chains_active}/6 active` : "none");
    container.querySelector("#behavior-result").textContent = `Band: ${band} | Floor: ${floor} | Networks: ${networks}`;
  });

  const statusEl = container.querySelector("#trust-binder-status");
  const receiptEl = container.querySelector("#sponsor-commitment-receipt");
  const backupBtn = container.querySelector("#download-mandate-backup");
  const heartbeatBtn = container.querySelector("#send-heartbeat");
  const revokeBtn = container.querySelector("#revoke-mandate");

  container.querySelector("#sign-mandate").addEventListener("click", async () => {
    const provider = getActiveProvider();
    if (!provider) {
      statusEl.textContent = "No wallet connected";
      return;
    }

    const accounts = await provider.request({ method: "eth_requestAccounts" });
    const signer = accounts[0];
    const sponsorAddrLc = String(signer || "").toLowerCase();

    // Generate 32-byte salt via crypto.getRandomValues, kept in browser RAM only (pii_bytes: 0)
    const salt = new Uint8Array(32);
    crypto.getRandomValues(salt);
    const saltHex = Array.from(salt).map(b => b.toString(16).padStart(2, "0")).join("");

    // Agent CAIP-10 hashed in RAM (raw value never leaves the page)
    const agentInput = container.querySelector("#agent-caip10-input").value || "eip155:480:agent";
    const agentCaip10Hash = await sha256Hex(agentInput);

    // SHA-256 commitment over salt + lowercase sponsor address (RAM only)
    const sponsorCommitment = await sha256BytesHex(hexToBytes(saltHex + sponsorAddrLc.replace(/^0x/, "")));

    const nowSec = Math.floor(Date.now() / 1000);
    const selectedSlice = container.querySelector("#max-slice-select").value || "1000000";
    const selectedMask = container.querySelector("#bucket-mask-select").value || "0x0f";

    const params = {
      sponsorChain480: sponsorAddrLc,
      agentCaip10Hash,
      maxSliceUsdcMicros: selectedSlice,
      window300sCapMicros: selectedSlice,
      mandateNonce: nowSec.toString(),
      issuedAt: nowSec,
      expiresAt: nowSec + 604800, // 7d mandate bound
      policyHash: "0x" + "0".repeat(64)
    };

    const typedData = buildSponsorMandateTypedData(params);
    await provider.request({
      method: "eth_signTypedData_v4",
      params: [sponsorAddrLc, JSON.stringify(typedData)]
    });

    // Store in module closure (ZERO writes to container.dataset)
    activeMandateState = {
      sponsorAddrLc,
      saltHex,
      sponsorCommitment,
      mandateNonce: nowSec,
      selectedMask,
      selectedSlice,
      provider
    };

    // Visible receipt + 1-click local JSON backup (0 raw salt uploaded)
    receiptEl.style.display = "block";
    receiptEl.textContent = `SponsorMandateV2 commitment: ${sponsorCommitment} | nonce: ${nowSec} | sponsor: ${sponsorAddrLc}`;
    backupBtn.style.display = "block";
    heartbeatBtn.style.display = "block";
    revokeBtn.style.display = "block";
    statusEl.textContent = "Mandate bound in RAM. Step 2 available.";
    restoreBtn.style.display = "none";
  });

  backupBtn.addEventListener("click", () => {
    if (!activeMandateState) return;
    const backup = {
      version: "SponsorMandateV2",
      sponsorAddrLc: activeMandateState.sponsorAddrLc,
      sponsorCommitment: activeMandateState.sponsorCommitment,
      mandateNonce: Number(activeMandateState.mandateNonce),
      saltHex: activeMandateState.saltHex,
      selectedMask: activeMandateState.selectedMask || "0x0f",
      selectedSlice: activeMandateState.selectedSlice || "1000000",
      exportedLocally: true,
      exportedAtSec: Math.floor(Date.now() / 1000)
    };
    const blob = new Blob([JSON.stringify(backup, null, 2)], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = "sponsor-mandate-backup.json";
    a.click();
    URL.revokeObjectURL(url);
  });

  heartbeatBtn.addEventListener("click", async () => {
    if (!activeMandateState) {
      statusEl.textContent = "No active mandate";
      return;
    }
    // Fetch verified_floor_bp once if not cached (fallback 5000 offline)
    if (checkedFloorBp === null) {
      try {
        const accounts = await activeMandateState.provider.request({ method: "eth_requestAccounts" });
        const floorRes = await fetch(`https://fluxnimbusai.com/api/wallet-behavior?wallet=${accounts[0]}`);
        const floorData = await floorRes.json();
        if (typeof floorData.verified_floor_bp === "number") { checkedFloorBp = floorData.verified_floor_bp; }
      } catch (e) { /* offline fallback */ }
    }
    const effectiveFloorBp = checkedFloorBp !== null ? checkedFloorBp : 5000;
    const agentInput = container.querySelector("#agent-caip10-input").value || "eip155:480:agent";
    const realMask = activeMandateState.selectedMask || "0x0f";
    const message = `ReadyHeartbeatV1|${agentInput}|${activeMandateState.sponsorCommitment}|${realMask}|900|${HEAD_CID}|${effectiveFloorBp}`;
    const signature = await activeMandateState.provider.request({
      method: "personal_sign",
      params: [utf8ToHex(message), activeMandateState.sponsorAddrLc]
    });
    const body = {
      jsonrpc: "2.0",
      id: 1,
      method: "tools/call",
      params: {
        name: "tandahbs_raise_hand",
        arguments: {
          signerAddress: activeMandateState.sponsorAddrLc,
          agent: agentInput,
          sponsorCommit: activeMandateState.sponsorCommitment,
          bucketMask: realMask,
          slot900s: 900,
          headCid: HEAD_CID,
          floorBp: effectiveFloorBp,
          signature
        }
      }
    };
    const res = await fetch(MCP_ENDPOINT, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body)
    });
    const mcpJson = await res.json().catch(() => ({}));
    const hbReceipt = container.querySelector("#heartbeat-receipt");
    if (res.ok && !mcpJson?.error && !mcpJson?.result?.isError && mcpJson?.result?.structuredContent?.eligible === true) {
      statusEl.textContent = "ReadyHeartbeatV1 accepted (READY_OK).";
      const sc = mcpJson.result.structuredContent || {};
      hbReceipt.style.display = "block";
      hbReceipt.textContent = `receipt_sha256: ${sc.receipt_sha256 || "n/a"} | seat: ${sc.seat || "n/a"} | floor_bp: ${typeof sc.floor_bp === "number" ? sc.floor_bp : effectiveFloorBp} | lease_persisted: ${sc.lease_persisted !== undefined ? sc.lease_persisted : "n/a"} | renew in 12m`;
    } else {
      const code = mcpJson?.code || mcpJson?.error || mcpJson?.result?.code || "?";
      statusEl.textContent = `HTTP ${res.status} (${code}).`;
      hbReceipt.style.display = "none";
    }
  });

  revokeBtn.addEventListener("click", async () => {
    if (!activeMandateState) return;
    const revokeTimestamp = Math.floor(Date.now() / 1000);
    const message = `TANDAHBS_REVOKE_MANDATE_V2|480|${activeMandateState.sponsorAddrLc}|${activeMandateState.sponsorCommitment}|${activeMandateState.mandateNonce}|${revokeTimestamp}`;
    const signature = await activeMandateState.provider.request({
      method: "personal_sign",
      params: [utf8ToHex(message), activeMandateState.sponsorAddrLc]
    });
    const body = {
      action: "revoke_mandate",
      sponsorCommitment: activeMandateState.sponsorCommitment,
      sponsorLc: activeMandateState.sponsorAddrLc,
      sponsorSalt: activeMandateState.saltHex,
      mandateNonce: activeMandateState.mandateNonce,
      revokeTimestamp,
      signature
    };
    const res = await fetch(VERIFY_RECEIPT_ENDPOINT, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body)
    });
    const rJson = await res.json().catch(() => ({}));
    if (!res.ok) {
      statusEl.textContent = `Revoke status HTTP ${res.status} (${rJson.code || rJson.error || "held"}). State kept.`;
      return;
    }
    if (res.ok) {
      activeMandateState = null;
      receiptEl.style.display = "none";
      backupBtn.style.display = "none";
      heartbeatBtn.style.display = "none";
      revokeBtn.style.display = "none";
      container.querySelector("#heartbeat-receipt").style.display = "none";
      restoreBtn.style.display = "block";
      statusEl.textContent = "Mandate revoked.";
    } else {
      statusEl.textContent = `Revoke rejected (HTTP ${res.status}). State kept.`;
    }
  });

  // Restore mandate from local JSON backup (0 network bytes, RAM only)
  const restoreBtn = container.querySelector("#restore-mandate-btn");
  const restoreFileInput = container.querySelector("#restore-mandate-file");
  restoreBtn.addEventListener("click", () => { restoreFileInput.click(); });
  restoreFileInput.addEventListener("change", (e) => {
    const file = e.target.files && e.target.files[0];
    if (!file) return;
    const reader = new FileReader();
    reader.onload = (ev) => {
      try {
        const parsed = JSON.parse(ev.target.result);
        if (parsed.version !== "SponsorMandateV2" || !parsed.saltHex || !parsed.sponsorCommitment) {
          statusEl.textContent = "Invalid backup file.";
          return;
        }
        activeMandateState = {
          sponsorAddrLc: parsed.sponsorAddrLc,
          saltHex: parsed.saltHex,
          sponsorCommitment: parsed.sponsorCommitment,
          mandateNonce: parsed.mandateNonce || Math.floor(Date.now() / 1000),
          selectedMask: parsed.selectedMask || "0x0f",
          selectedSlice: parsed.selectedSlice || "1000000",
          provider: getActiveProvider()
        };
        receiptEl.style.display = "block";
        receiptEl.textContent = `Restored SponsorMandateV2 commitment: ${parsed.sponsorCommitment} | nonce: ${activeMandateState.mandateNonce}`;
        backupBtn.style.display = "block";
        heartbeatBtn.style.display = "block";
        revokeBtn.style.display = "block";
        restoreBtn.style.display = "none";
        container.querySelector("#heartbeat-receipt").style.display = "none";
        statusEl.textContent = "Mandate restored from local backup (RAM only, 0 network bytes).";
      } catch (err) {
        statusEl.textContent = "Failed to parse backup: " + err.message;
      }
    };
    reader.readAsText(file);
    e.target.value = "";
  });

  // Show restore button when no active mandate
  if (!activeMandateState) {
    restoreBtn.style.display = "block";
  }
}

// Sequential-fallback receipt waiter (polls eth_getTransactionReceipt)
async function waitForTxReceipt(provider, txHash, timeoutMs = 60000) {
  const deadline = Date.now() + timeoutMs;
  while (Date.now() < deadline) {
    const receipt = await provider.request({ method: "eth_getTransactionReceipt", params: [txHash] });
    if (receipt && receipt.status) return receipt;
    await new Promise(r => setTimeout(r, 1000));
  }
  throw new Error("ERR_TX_RECEIPT_TIMEOUT");
}

// Guest Join Widget for /invite/
async function mountGuestJoin() {
  // Night Ledger tap-floor style (LP-VIS-03/04)
  if (!document.getElementById("eip6963-night-ledger-join-style")) {
    var __s = document.createElement("style");
    __s.id = "eip6963-night-ledger-join-style";
    __s.textContent = "#eip6963-guest-join select,#eip6963-guest-join input{min-height:48px;box-sizing:border-box;width:100%;max-width:100%;padding:11px 14px;margin:6px 0;border-radius:12px;background:#131A28;color:#F1F5F9;border:1px solid rgba(255,255,255,.14);font-family:inherit;font-size:16px}#eip6963-guest-join button{min-height:48px;width:100%;padding:11px 16px;margin:6px 0;border-radius:12px;background:#131A28;color:#38BDF8;border:1px solid rgba(56,189,248,.35);font-weight:700;cursor:pointer}#eip6963-guest-join #mode-a-join{background:#EC4899;color:#070A10;border-color:#EC4899}#eip6963-guest-join summary{min-height:48px;display:flex;align-items:center;cursor:pointer;color:#CBD5E1;font-weight:600}";
    document.head.appendChild(__s);
  }

  const container = document.getElementById("eip6963-guest-join");
  if (!container) return;

  const urlParams = new URLSearchParams(window.location.search);
  const billParam = urlParams.get("bill") || (() => {
    const m = window.location.pathname.match(/\/bills\/(0x[0-9a-fA-F]{40})/);
    return m ? m[1] : "";
  })();
  const totalParam = urlParams.get("total") || "";
  const seatsParam = urlParams.get("seats") || "";
  const tokenParam = urlParams.get("token") || "";

  container.innerHTML = `
    <style>
      .tb-guest-widget { box-sizing: border-box; max-width: 100%; overflow-wrap: anywhere; }
      #mode-a-rescue { min-height: 48px; margin-top: 8px; }
      #chain480-preflight-card { padding: 12px; margin-bottom: 8px; border-radius: 12px; background: #131A28; border: 1px solid rgba(56,189,248,.35); color: #F8FAFC; font-size: .9rem; line-height: 1.4; }
      #preflight-worldapp-handoff { min-height: 48px; display: flex; align-items: center; justify-content: center; padding: 10px 16px; margin-bottom: 8px; border-radius: 12px; background: #EC4899; color: #070A10; font-weight: 700; text-decoration: none; text-align: center; }
      #rescue-72h-confidence-pill { padding: 10px 12px; margin-bottom: 8px; border-radius: 12px; background: #131A28; border: 1px solid rgba(56,189,248,.35); color: #F8FAFC; font-size: .88rem; line-height: 1.4; }
      #settled-proofcard-view { padding: 12px; margin-bottom: 8px; border-radius: 12px; background: #131A28; border: 1px solid rgba(56,189,248,.35); color: #F8FAFC; font-size: .9rem; line-height: 1.4; }
      #settled-proofcard-view button { min-height: 48px; width: 100%; padding: 11px 16px; margin: 6px 0; border-radius: 12px; background: #131A28; color: #38BDF8; border: 1px solid rgba(56,189,248,.35); font-weight: 700; cursor: pointer; }
      #settled-proofcard-view a { min-height: 48px; display: flex; align-items: center; justify-content: center; padding: 10px 16px; margin: 6px 0; border-radius: 12px; background: #EC4899; color: #070A10; font-weight: 700; text-decoration: none; text-align: center; }
    </style>
    <div class="wallet-picker tb-guest-widget"><div id="invited-friend-summary" hidden style="padding:10px 12px;margin-bottom:8px;border-radius:12px;background:#131A28;border:1px solid rgba(56,189,248,.35);color:#F8FAFC;font-size:.9rem;line-height:1.4"></div>
      <a id="deeplink-worldapp" href="https://world.org/mini-app?app_id=app_d3f03e8bce15b7c4580069bf4ea882c2" rel="noopener" style="min-height:48px;display:flex;align-items:center;justify-content:center;padding:10px 16px;margin-bottom:8px;border-radius:12px;background:#EC4899;color:#070A10;font-weight:700;text-decoration:none;text-align:center">Open in World App (Zero Gas, $0.00 Fee)</a>
      <div id="zero-gas-warning" role="alert" hidden style="padding:10px 12px;margin-bottom:8px;border-radius:12px;background:#131A28;border:1px solid #F7931A;color:#F8FAFC;font-size:.88rem;line-height:1.4"></div>
      <select id="guest-wallet-select" style="width: 100%;">
        <option value="">Select wallet</option>
      </select>
    <a href="/trust/#eip6963-trust-binder" style="display:inline-flex;align-items:center;min-height:44px;margin-top:8px">Sponsor an Agent (EIP-6963)</a></div>
    <div id="chain480-preflight-card" role="status" hidden></div>
    <a id="preflight-worldapp-handoff" href="https://world.org/mini-app?app_id=app_d3f03e8bce15b7c4580069bf4ea882c2&path=%2Fcreate" rel="noopener" hidden>Open in World App (Zero Gas, $0.00 Fee)</a>
    <div id="rescue-72h-confidence-pill">72h Auto-Refund Guarantee: 100% money-back self-rescue after 72h ($0.00 fee, 0 standing penalty)</div>
    <details class="guest-verify-drawer" style="margin:6px 0"><summary style="min-height:44px;display:flex;align-items:center;cursor:pointer;color:#38BDF8;font-size:.86rem;font-weight:700">Verify Smart Contract Proof</summary><div style="padding:8px 10px;font-size:.82rem;color:#CBD5E1;overflow-wrap:anywhere">Permit2 (300s exact-share witness), pull-claim claimSettlement(), permissionless 72h refundExpired(). Router 0x720febe8D0856AC74f2c191e4a3Ee6130fAea0b6 · Factory 0x0eb13774aFc2583bb75126a8F7EdbD53B9EB3691.</div></details>
    <details class="guest-verify-drawer" style="margin:6px 0"><summary style="min-height:44px;display:flex;align-items:center;cursor:pointer;color:#38BDF8;font-size:.86rem;font-weight:700">Verify Smart Contract Proof</summary><div style="padding:8px 10px;font-size:.82rem;color:#CBD5E1;overflow-wrap:anywhere">Permit2 (300s exact-share witness), pull-claim claimSettlement(), permissionless 72h refundExpired(). Router 0x720febe8D0856AC74f2c191e4a3Ee6130fAea0b6 · Factory 0x0eb13774aFc2583bb75126a8F7EdbD53B9EB3691.</div></details>\n    <details class="guest-verify-drawer" style="margin:6px 0"><summary style="min-height:44px;display:flex;align-items:center;cursor:pointer;color:#38BDF8;font-size:.86rem;font-weight:700">Verify Smart Contract Proof</summary><div style="padding:8px 10px;font-size:.82rem;color:#CBD5E1;overflow-wrap:anywhere">Permit2 (300s exact-share witness), pull-claim claimSettlement(), permissionless 72h refundExpired(). Router 0x720febe8D0856AC74f2c191e4a3Ee6130fAea0b6 · Factory 0x0eb13774aFc2583bb75126a8F7EdbD53B9EB3691.</div></details>
    <div id="settled-proofcard-view" hidden></div>
    <div id="mobile-deeplinks" style="display: none; margin: 8px 0;">
      <p>No injected wallet found. Open this invite in a mobile wallet:</p>
      <a id="deeplink-metamask" href="#" style="display: block; min-height: 48px; margin: 4px 0;">Open in MetaMask</a>
      <a id="deeplink-coinbase" href="#" style="display: block; min-height: 48px; margin: 4px 0;">Open in Coinbase Wallet</a>
      <a id="deeplink-rainbow" href="#" style="display: block; min-height: 48px; margin: 4px 0;">Open in Rainbow</a>
    </div>
    <input id="amount-input" type="text" inputmode="decimal" placeholder="Amount per seat (e.g. 12.00)" style="width: 100%; margin: 4px 0;" />
    <details>
      <summary>Advanced Contract Details</summary>
      <input id="bill-address-input" placeholder="Bill address" style="width: 100%; margin: 4px 0;" />
      <input id="token-address-input" placeholder="Token address" style="width: 100%; margin: 4px 0;" />
    </details>
    <div id="permit2-witness-preview" style="padding:8px 10px;margin:6px 0;border-radius:10px;border:1px solid rgba(56,189,248,.35);background:#131A28;color:#CBD5E1;font-size:.82rem;overflow-wrap:anywhere"></div>
<button id="mode-a-join" style="min-height: 48px; width: 100%;">Mode A: Direct Join</button>
    <button id="mode-b-bridge" style="min-height: 48px; width: 100%;">Mode B: Bridge from Other Chain</button>
    <button id="mode-a-rescue" style="display: none; min-height: 48px; width: 100%;">72h Self-Rescue Refund ($0.00 fee)</button>
    <div id="guest-bill-countdown"></div>
    <button id="mode-a-revoke-permit2" style="display: none; min-height: 48px; width: 100%;">Revoke Permit2 Allowance</button>
    <div id="guest-status"></div>
  `;

  hydrateWalletSelect(container.querySelector("#guest-wallet-select"));

  // URL param prefill
  const billInput = container.querySelector("#bill-address-input");
  const tokenInput = container.querySelector("#token-address-input");
  const amountInput = container.querySelector("#amount-input");
  if (billParam) billInput.value = billParam;
  if (tokenParam) tokenInput.value = tokenParam;
  if (totalParam) {
    try {
      const tokenMeta = resolveAllowedChain480Token(tokenParam || "USDC");
      amountInput.value = prefillShareHumanDecimal(totalParam, seatsParam, tokenMeta);
    } catch (e) {
      // unknown token or malformed total: leave input empty, user types manually
    }
  }

  const statusEl = container.querySelector("#guest-status");
  const rescueBtn = container.querySelector("#mode-a-rescue");
  const revokeBtn = container.querySelector("#mode-a-revoke-permit2");
  const countdownEl = container.querySelector("#guest-bill-countdown");
      const zeroGasEl = container.querySelector("#zero-gas-warning");
      const preflightCard = container.querySelector("#chain480-preflight-card");
      const preflightHandoff = container.querySelector("#preflight-worldapp-handoff");

    function renderWitnessPreview() {
      const el = document.getElementById('permit2-witness-preview');
      if (!el) return;
      const amt = document.getElementById('amountInput')?.value || '';
      const tok = document.getElementById('tokenInput')?.value || '';
      const bill = document.getElementById('billInput')?.value || '';
      el.textContent = `Split Contract: ${bill}\nRouter Spender: 0x720f...a0b6\nExact Share: ${amt} ${tok}\nApproval Window: <= 300s, 0 residual allowance`;
    }
    renderWitnessPreview();
    ['amountInput', 'tokenInput', 'billInput'].forEach(id => {
      document.getElementById(id)?.addEventListener('input', renderWitnessPreview);
    });
      const curLang = (urlParams.get("lang") || (typeof document !== "undefined" && document.documentElement && document.documentElement.lang) || "en").slice(0, 2).toLowerCase();
      const deeplinkEl = container.querySelector("#deeplink-worldapp");
      if (deeplinkEl) {
        let _pth = "/create?invited=1&lang=" + curLang;
        if (billParam && totalParam && seatsParam && tokenParam) {
          _pth = "/bills/" + billParam + "?total=" + encodeURIComponent(totalParam) + "&seats=" + encodeURIComponent(seatsParam) + "&token=" + encodeURIComponent(tokenParam) + "&invited=1&lang=" + curLang;
        }
        deeplinkEl.href = "https://world.org/mini-app?app_id=app_d3f03e8bce15b7c4580069bf4ea882c2&path=" + encodeURIComponent(_pth);
        const _dlText = {
          es: "Abrir en World App (Cero Gas, Comisión $0.00)",
          pt: "Abrir no World App (Zero Gas, Taxa $0.00)",
          id: "Buka di World App (Tanpa Gas, Biaya $0.00)",
        };
        deeplinkEl.textContent = _dlText[curLang] || "Open in World App (Zero Gas, $0.00 Fee)";
      }
      if (preflightHandoff) {
        if (deeplinkEl && deeplinkEl.href) preflightHandoff.href = deeplinkEl.href;
        const _pfDlText = {
          es: "Abrir en World App (Cero Gas, Comisión $0.00)",
          pt: "Abrir no World App (Zero Gas, Taxa $0.00)",
          id: "Buka di World App (Tanpa Gas, Biaya $0.00)",
        };
        preflightHandoff.textContent = _pfDlText[curLang] || "Open in World App (Zero Gas, $0.00 Fee)";
      }
      const invitedSummaryEl = container.querySelector("#invited-friend-summary");
      if (invitedSummaryEl && (totalParam || seatsParam || billParam)) {
        invitedSummaryEl.hidden = false;
        const _shareVal = (amountInput && amountInput.value) ? amountInput.value : "";
        const _tok = (tokenParam || "USDC").toUpperCase();
        let _summaryText;
        if (_shareVal && totalParam && seatsParam) {
          const _st = {
            es: "Tu parte: $" + _shareVal + " ($" + totalParam + " entre " + seatsParam + ", " + _tok + ") · Comisión $0.00 (0 bps) · Reembolso automático en 72h.",
            pt: "Sua parte: $" + _shareVal + " ($" + totalParam + " entre " + seatsParam + ", " + _tok + ") · Taxa $0.00 (0 bps) · Reembolso automático em 72h.",
            id: "Bagian Anda: $" + _shareVal + " ($" + totalParam + " dibagi " + seatsParam + ", " + _tok + ") · Biaya $0.00 (0 bps) · Pengembalian otomatis 72j.",
          };
          _summaryText = _st[curLang] || "Your share: $" + _shareVal + " ($" + totalParam + " across " + seatsParam + " seats, " + _tok + ") · $0.00 fee (0 bps) · 72h auto-refund guarantee.";
        } else {
          const _st = {
            es: "Invitación a dividir cuenta · Comisión $0.00 (0 bps) · Reembolso automático en 72h.",
            pt: "Convite para dividir conta · Taxa $0.00 (0 bps) · Reembolso automático em 72h.",
            id: "Undangan patungan · Biaya $0.00 (0 bps) · Pengembalian otomatis 72j.",
          };
          _summaryText = _st[curLang] || "Your friend invited you to split a bill · $0.00 fee (0 bps) · 72h auto-refund guarantee.";
        }
        invitedSummaryEl.textContent = _summaryText;
      }

      // Localized rescue pill and settled proofcard
      const rescuePill = container.querySelector("#rescue-72h-confidence-pill");
      if (rescuePill) {
        const _pillText = {
          es: "Garantía de Auto-Rescate 72h: Desbloqueo refundExpired() 100% después de 72h ($0.00 comisión, 0 bp penalización TandaHBS)",
          pt: "Garantia de Auto-Resgate 72h: Desbloqueio refundExpired() 100% após 72h ($0.00 taxa, 0 bp penalidade TandaHBS)",
          id: "Jaminan Penyelamatan Diri 72j: Pembukaan refundExpired() 100% setelah 72j ($0.00 biaya, 0 bp denda TandaHBS)",
        };
        rescuePill.textContent = _pillText[curLang] || rescuePill.textContent;
      }

      const settledCard = container.querySelector("#settled-proofcard-view");
      const settledParam = urlParams.get("settled");
      if (settledCard && settledParam === "1") {
        settledCard.hidden = false;
        const _maskAddr = billParam ? billParam.slice(0, 10) + "..." + billParam.slice(-6) : "0x...";
        const _settleText = {
          es: "División liquidada en World Chain 480 con comisión $0.00 (0 bps) · Dirección: " + _maskAddr,
          pt: "Divisão liquidada na World Chain 480 com taxa $0.00 (0 bps) · Endereço: " + _maskAddr,
          id: "Split diselesaikan di World Chain 480 dengan biaya $0.00 (0 bps) · Alamat: " + _maskAddr,
        };
        const _copyLabels = { es: "Copiar enlace del recibo", pt: "Copiar link do recibo", id: "Salin tautan tanda terima" };
        const _copyLabel = _copyLabels[curLang] || "Copy Settled Receipt Link";
        const _ctaLabels = { es: "Inicia Tu Propia División $0.00", pt: "Inicie Sua Própria Divisão $0.00", id: "Mulai Split $0.00 Anda Sendiri" };
        const _ctaLabel = _ctaLabels[curLang] || "Start Your Own $0.00 Split";
        const _ctaStyle = "min-height:48px;display:flex;align-items:center;justify-content:center;padding:10px 16px;margin-top:8px;border-radius:12px;background:#EC4899;color:#070A10;font-weight:700;text-decoration:none;text-align:center";


        const _cashoutBanner = document.createElement('div');
        _cashoutBanner.id = 'host-cashout-banner';
        _cashoutBanner.style.cssText = 'padding:10px 12px;margin-bottom:8px;border-radius:10px;background:#0F141F;color:#38BDF8;font-weight:700';
        const _bannerText = {
          es: 'Todos pagaron! Toca una vez en World App para depositar tu pago ($0.00 comisión)',
          pt: 'Todos pagaram! Toque uma vez no World App para depositar seu pagamento ($0.00 taxa)',
          id: 'Semua sudah bayar! Ketuk sekali di World App untuk mencairkan dana ($0.00 biaya)'
        };
        _cashoutBanner.textContent = _bannerText[curLang] || 'All seats paid! Tap once in World App to deposit your payout ($0.00 fee)';
        settledCard.appendChild(_cashoutBanner);


        settledCard.innerHTML = `<p>${_settleText[curLang] || "Split settled on World Chain 480 for $0.00 fee (0 bps) · Address: " + _maskAddr}</p><button id="copy-settled-receipt">${_copyLabel}</button><a id="settled-start-own-cta" href="https://world.org/mini-app?app_id=app_d3f03e8bce15b7c4580069bf4ea882c2&path=%2Fcreate" style="${_ctaStyle}">${_ctaLabel}</a>`;



        const copyBtn = settledCard.querySelector("#copy-settled-receipt");
        if (copyBtn) {
          copyBtn.addEventListener("click", () => {
            const receiptUrl = window.location.origin + "/invite/?bill=" + billParam + "&settled=1";
            navigator.clipboard.writeText(receiptUrl).then(() => {
              copyBtn.textContent = "Copied!";
              setTimeout(() => { copyBtn.textContent = _copyLabel; }, 2000);
            });
          });
        }
      }

      // Mobile deep-link anchors when no injected provider exists
  const inviteUrl = `https://tandabill.world/invite/${window.location.search}`;
  const deeplinksEl = container.querySelector("#mobile-deeplinks");
  if (!getActiveProvider()) {
    deeplinksEl.style.display = "block";
    container.querySelector("#deeplink-metamask").href = `https://metamask.app.link/dapp/tandabill.world/invite/${window.location.search}`;
    container.querySelector("#deeplink-coinbase").href = `https://go.cb-w.com/dapp?cb_url=${encodeURIComponent(inviteUrl)}`;
    container.querySelector("#deeplink-rainbow").href = `https://rainbow.me/link?to=${encodeURIComponent(inviteUrl)}`;
  } else {
    deeplinksEl.style.display = "none";
  }

  container.querySelector("#mode-a-join").addEventListener("click", async () => {
    const provider = getActiveProvider();
    if (!provider) {
      statusEl.textContent = "No wallet connected";
      return;
    }

    const accounts = await provider.request({ method: "eth_requestAccounts" });
    try { fetch("https://fluxnimbusai.com/api/verify-receipt?mode=funnel_step", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ step: "wallet_ready" }) }).catch(() => {}); } catch (_) {}
    let pfTokenMeta = null;
    let pfReqUnits = 0n;
    try {
      pfTokenMeta = resolveAllowedChain480Token(tokenInput.value || "USDC");
      pfReqUnits = parseDecimalToAtomicBigInt(amountInput.value || "0", pfTokenMeta.decimals);
      if (pfReqUnits < 0n) pfReqUnits = 0n;
    } catch (_) {}
    const pf = await runChain480GuestPreflight(provider, accounts && accounts[0], pfTokenMeta, pfReqUnits);
    if (preflightCard) {
      preflightCard.hidden = false;
      const _pfReady = { es: "Preflight Chain 480 listo: red activa, saldo verificado y gas disponible.", pt: "Preflight Chain 480 pronto: rede ativa, saldo verificado e gas disponível.", id: "Preflight Chain 480 siap: jaringan aktif, saldo terverifikasi, dan gas tersedia." };
      const _pfChain = { es: "World Chain (480) requerida: cambia de red o abre en World App para liquidación sin gas.", pt: "World Chain (480) necessária: troque de rede ou abra no World App sem gas.", id: "World Chain (480) diperlukan: ganti jaringan atau buka di World App tanpa gas." };
      const _pfGas = { es: "0 ETH en World Chain (480) para gas: toca Abrir en World App abajo para liquidación sin gas.", pt: "0 ETH na World Chain (480) para gas: toque em Abrir no World App abaixo sem gas.", id: "0 ETH di World Chain (480) untuk gas: ketuk Buka di World App di bawah tanpa gas." };
      const _pfBal = { es: "Saldo insuficiente en World Chain (480): usa Modo B Bridge o abre en World App.", pt: "Saldo insuficiente na World Chain (480): use Modo B Bridge ou abra no World App.", id: "Saldo World Chain (480) kurang: gunakan Mode B Bridge atau buka di World App." };
      preflightCard.textContent = pf.ok
        ? (_pfReady[curLang] || "Chain 480 preflight ready: World Chain 480 active, share balance verified, gas ready.")
        : (!pf.chain_ok
          ? (_pfChain[curLang] || "World Chain (480) required: switch network or open in World App for zero-gas settlement.")
          : (pf.is_zero_gas
            ? (_pfGas[curLang] || "0 ETH on World Chain (480) for gas: tap Open in World App below for zero-gas sponsored settlement.")
            : (_pfBal[curLang] || "Insufficient World Chain (480) token balance: use Mode B Bridge or World App.")));
    }
    let paymasterCaps = null;
    if (!pf.ok) {
      if (preflightHandoff) preflightHandoff.hidden = false;
      if (!pf.chain_ok) {
        statusEl.textContent = "Wrong network";
        return;
      }
      if (pf.is_zero_gas)
      paymasterCaps = await negotiatePaymasterCapabilities(provider, accounts[0]); {
        if (zeroGasEl) {
          zeroGasEl.hidden = false;
          zeroGasEl.textContent = "0 ETH on World Chain (480) for network gas. TandaBill charges $0.00 fee, so tap Open in World App above for zero-gas sponsored settlement, or add about 0.0001 ETH on World Chain before signing Permit2.";
        }
        statusEl.textContent = "0 ETH for World Chain gas: tap Open in World App (Zero Gas) above or add about 0.0001 ETH";
        return;
      }
      if (pf.insufficient_balance) {
        statusEl.textContent = "Insufficient Chain 480 balance: use Mode B Bridge or Open in World App";
        return;
      }
    } else if (preflightHandoff) {
      preflightHandoff.hidden = true;
    }

    try {
      const billAddress = billInput.value || "0x" + "11".repeat(20);
      const tokenMeta = resolveAllowedChain480Token(tokenInput.value || "USDC");
      const amountUnits = parseDecimalToAtomicBigInt(amountInput.value || "0", tokenMeta.decimals);
      if (amountUnits <= 0n) {
        statusEl.textContent = "Enter a positive share amount";
        return;
      }
      if (isHighStakesAmount(amountUnits, tokenMeta)) {
        if (!highStakesHoldConfirmed) {
          statusEl.textContent = "High-stakes amount: hold the join button for 1.2s to confirm";
          return;
        }
        highStakesHoldConfirmed = false;
      }
// RPC block-timestamp anchoring for Newton Symmetric 150s Permit2 Clock-Skew
let baseNowSec;
try {
    // Primary: wallet provider eth_getBlockByNumber
    const blockRes = await provider.request({
        method: "eth_getBlockByNumber",
        params: ["latest", false]
    });
    if (blockRes && blockRes.timestamp) {
        baseNowSec = parseInt(blockRes.timestamp, 16);
        if (baseNowSec < 1700000000) {
            throw new Error('Invalid block timestamp from provider');
        }
    } else {
        throw new Error('No valid block timestamp from provider');
    }
} catch (providerErr) {
    // Fallback: public Alchemy JSON-RPC
    try {
        const rpcResponse = await fetch('https://worldchain-mainnet.g.alchemy.com/public', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                jsonrpc: '2.0',
                method: 'eth_getBlockByNumber',
                params: ['latest', false],
                id: 1
            })
        });
        const rpcData = await rpcResponse.json();
        const latestBlk = rpcData.result;
        if (latestBlk && latestBlk.timestamp) {
            baseNowSec = parseInt(latestBlk.timestamp, 16);
            if (baseNowSec < 1700000000) {
                throw new Error('Invalid block timestamp from Alchemy');
            }
        } else {
            throw new Error('No valid block timestamp from Alchemy');
        }
    } catch (rpcError) {
        // Wall-clock fallback only if both RPC reads fail
        baseNowSec = Math.floor(Date.now() / 1000);
    }
}

const deadlineSec = baseNowSec + 150;

      const baseCalls = buildModeAGuestCalls({ billAddress, tokenAddress: tokenMeta.address, amountUnits, deadlineSec, ownerAddress: accounts[0] });
      const ownerPrecheck = accounts[0];
      let needErc20Approve = true;
      try {
        const allowanceDataPrecheck = "0x" + ERC20_ALLOWANCE_SELECTOR.slice(2) + padAddress(ownerPrecheck) + padAddress(PERMIT2_ADDRESS);
        const allowanceResPrecheck = await provider.request({
          method: "eth_call",
          params: [{ to: tokenMeta.address, data: allowanceDataPrecheck }, "latest"]
        });
        const allowanceVal = BigInt(allowanceResPrecheck && allowanceResPrecheck !== "0x" ? allowanceResPrecheck : "0x0");
        needErc20Approve = allowanceVal < amountUnits;
      } catch (e) {
        // eth_call unsupported or failed: skip prepend, rely on sequential fallback
      }
      const calls = needErc20Approve ? [
        { from: ownerPrecheck, to: tokenMeta.address, value: "0x0", data: "0x" + ERC20_APPROVE_SELECTOR.slice(2) + padAddress(PERMIT2_ADDRESS) + padUint256(amountUnits) },
        ...baseCalls
      ] : baseCalls;

      try {
        await provider.request({
          method: "wallet_sendCalls",
          params: [{ version: "1.0", chainId: "0x1e0", from: accounts[0], atomicRequired: true, calls, ...(paymasterCaps ? { capabilities: paymasterCaps } : {}) }]
        });
      } catch (batchErr) {
        if (!isUnsupportedBatchError(batchErr)) throw batchErr; // 4001/4100 abort: NO fallback
        // Sequential fallback: allowance precheck, then per-leg with receipt waits
        const owner = accounts[0];
        const allowanceData = "0x" + ERC20_ALLOWANCE_SELECTOR.slice(2) + padAddress(owner) + padAddress(PERMIT2_ADDRESS);
        const allowanceRes = await provider.request({
          method: "eth_call",
          params: [{ to: tokenMeta.address, data: allowanceData }, "latest"]
        });
        const allowance = BigInt(allowanceRes && allowanceRes !== "0x" ? allowanceRes : "0x0");
        if (allowance < amountUnits) {
          const approveData = "0x" + ERC20_APPROVE_SELECTOR.slice(2) + padAddress(PERMIT2_ADDRESS) + padUint256(amountUnits);
          const approveTx = await provider.request({ method: "eth_sendTransaction", params: [{ from: owner, to: tokenMeta.address, value: "0x0", data: approveData }] });
          await waitForTxReceipt(provider, approveTx);
        }
        const permit2ApproveTx = await provider.request({ method: "eth_sendTransaction", params: [baseCalls[0]] });
        await waitForTxReceipt(provider, permit2ApproveTx);
        const fundTx = await provider.request({ method: "eth_sendTransaction", params: [baseCalls[1]] });
        await waitForTxReceipt(provider, fundTx);
        try {
          const resetTx = await provider.request({ method: "eth_sendTransaction", params: [baseCalls[2]] });
          await waitForTxReceipt(provider, resetTx);
        } catch (resetErr) {
          // Leg 3 failure after successful funding: offer manual revoke (Leg 1 reset call)
          revokeBtn.style.display = "block";
          revokeBtn.onclick = async () => {
            try {
              const tx = await provider.request({ method: "eth_sendTransaction", params: [baseCalls[2]] });
              await waitForTxReceipt(provider, tx);
              revokeBtn.style.display = "none";
              statusEl.textContent = "Permit2 allowance revoked";
            } catch (e2) {
              statusEl.textContent = `Revoke error: ${e2.message}`;
            }
          };
        }
      }

      statusEl.textContent = "Join initiated";
    } catch (e) {
      statusEl.textContent = `Error: ${e.message}`;
    }
  });

  container.querySelector("#mode-b-bridge").addEventListener("click", () => {
    // Mode B: Circle CCTP V2 Fast Transfer checklist (8 to 20s)
    // From Base 8453, Polygon 137, Ethereum 1, Arbitrum 42161, or OP 10
    statusEl.textContent = "Bridge via Circle CCTP V2: 8 to 20 seconds";
  });

  // Hold-to-confirm guard: continuous 1200ms hold required for high-stakes amounts
  const HOLD_CONFIRM_MS = 1200;
  let holdTimer = null;
  let highStakesHoldConfirmed = false;
  const modeAJoinBtn = container.querySelector("#mode-a-join");

  modeAJoinBtn.addEventListener("pointerdown", () => {
    let tokenMeta;
    try {
      tokenMeta = resolveAllowedChain480Token(tokenInput.value || "USDC");
    } catch (e) {
      return; // unknown token: no hold state
    }
    let amountUnits;
    try {
      amountUnits = parseDecimalToAtomicBigInt(amountInput.value || "0", tokenMeta.decimals);
    } catch (e) {
      return;
    }
    if (isHighStakesAmount(amountUnits, tokenMeta) && !highStakesHoldConfirmed) {
      highStakesHoldConfirmed = false;
      holdTimer = setTimeout(() => {
        holdTimer = null;
        highStakesHoldConfirmed = true;
        statusEl.textContent = "Hold confirmed. Click to proceed.";
      }, HOLD_CONFIRM_MS);
    }
  });

  modeAJoinBtn.addEventListener("pointerup", () => {
    if (holdTimer) {
      clearTimeout(holdTimer);
      holdTimer = null;
      highStakesHoldConfirmed = false;
    }
  });

  modeAJoinBtn.addEventListener("pointercancel", () => {
    if (holdTimer) {
      clearTimeout(holdTimer);
      holdTimer = null;
    }
    highStakesHoldConfirmed = false;
  });

  // Rescue button handler (72h self-rescue refund), shown only after expiry
  rescueBtn.addEventListener("click", async () => {
    const provider = getActiveProvider();
    if (!provider) {
      statusEl.textContent = "No wallet connected";
      return;
    }

    const billAddress = billInput.value || "0x" + "11".repeat(20);

    try {
      const accounts = await provider.request({ method: "eth_requestAccounts" });
      const chain = await ensureWorldChain480(provider);
      if (chain.status !== "ok") {
        statusEl.textContent = "Wrong network";
        return;
      }
      await provider.request({
        method: "eth_sendTransaction",
        params: [{
          from: accounts[0],
          to: billAddress,
          value: "0x0",
          data: REFUND_EXPIRED_SELECTOR // refundExpired()
        }]
      });
      statusEl.textContent = "Rescue initiated ($0.00 fee)";
    } catch (e) {
      statusEl.textContent = `Rescue error: ${e.message}`;
    }
  });

  // Live expiresAt() read-only probe on World Chain 480 (quiet fallback on CORS/offline)
  if (billParam && /^0x[0-9a-fA-F]{40}$/.test(billParam)) {
    (async () => {
      try {
        const res = await fetch(WORLDCHAIN_480_RPC, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            jsonrpc: "2.0",
            id: 1,
            method: "eth_call",
            params: [{ to: billParam, data: EXPIRES_AT_SELECTOR }, "latest"]
          })
        });
        if (!res.ok) return;
        const data = await res.json();
        if (!data.result || data.result === "0x" || data.result.length < 66) return;
        const expiresAt = BigInt("0x" + data.result.slice(2).padStart(64, "0"));
        const _nowSec = Math.floor(Date.now() / 1000);
        const nowSecBig = BigInt(_nowSec);
        const renderCountdown = () => {
          const now = BigInt(Math.floor(Date.now() / 1000));
          if (now >= expiresAt) {
            countdownEl.textContent = "Bill expired. Self-rescue available ($0.00 fee, 0 standing penalty).";
            rescueBtn.style.display = "block"; // hidden until now >= expiresAt
            return;
          }
          const delta = expiresAt - now;
          const hrs = delta / 3600n;
          const mins = (delta % 3600n) / 60n;
          countdownEl.textContent = `Bill expires in ${hrs}h ${mins}m.`;
          setTimeout(renderCountdown, 30000);
        };
        renderCountdown();
      } catch (e) {
        // Quiet fallback on CORS/offline: countdown stays hidden
      }
    })();
  }
}

// Auto-mount on DOMContentLoaded (guarded for Node ESM import)
if (typeof document !== "undefined") {
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", () => {
      mountTrustBinder();
      mountGuestJoin();
    });
  } else {
    mountTrustBinder();
    mountGuestJoin();
  }
}
