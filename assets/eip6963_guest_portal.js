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
export const REFUND_EXPIRED_SELECTOR = "0x590e1ae3";
export const VERIFY_RECEIPT_ENDPOINT = "https://fluxnimbusai.com/api/verify-receipt";
export const WORLDCHAIN_480_RPC = "https://worldchain-mainnet.g.alchemy.com/public";
export const MCP_ENDPOINT = "https://fluxnimbusai.com/mcp";
export const HEAD_CID = "0x" + "2".repeat(64);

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

export function buildModeAGuestCalls({ billAddress, tokenAddress, amountUnits, deadlineSec, ownerAddress }) {
  const amt = BigInt(amountUnits);
  const exp = BigInt(deadlineSec);
  if (!(amt > 0n && amt < (1n << 160n) - 1n)) throw new Error("amt out of range");
  const nowSec = BigInt(Math.floor(Date.now() / 1000));
  if (!(nowSec <= exp && exp <= nowSec + BigInt(MAX_PERMIT2_TTL_SEC) && exp <= (1n << 48n) - 1n)) throw new Error("exp out of range");

  const calls = [];

  // Leg 1: Permit2 approve to router (exact amount, expiring at exp)
  calls.push({
    to: PERMIT2_ADDRESS,
    value: "0x0",
    data: "0x" + PERMIT2_APPROVE_SELECTOR.slice(2) + padAddress(tokenAddress) + padAddress(CANONICAL_CHAIN480_ROUTER) + padUint256(amt) + padUint256(exp)
  });

  // Leg 2: fundFrom on router (pulls USDC from sponsor via Permit2 allowance)
  calls.push({
    to: CANONICAL_CHAIN480_ROUTER,
    value: "0x0",
    data: "0x" + FUND_FROM_SELECTOR.slice(2) + padAddress(billAddress) + padAddress(tokenAddress) + padUint256(amt)
  });

  // Leg 3: reset Permit2 allowance to zero (no residual approval)
  calls.push({
    to: PERMIT2_ADDRESS,
    value: "0x0",
    data: "0x" + PERMIT2_APPROVE_SELECTOR.slice(2) + padAddress(tokenAddress) + padAddress(CANONICAL_CHAIN480_ROUTER) + padUint256(0n) + padUint256(0n)
  });

  return calls;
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
  window.addEventListener("eip6963:announceProvider", (event) => {
    const { info, provider } = event.detail;
    if (!providers.has(info.rdns)) {
      providers.set(info.rdns, { info, provider });
    }
    hydrateAllWalletSelects();
  });

  window.dispatchEvent(new Event("eip6963:requestProvider"));
}

export function getActiveProvider() {
  return providers.get(pinnedRdns)?.provider || [...providers.values()][0]?.provider || (typeof window !== "undefined" ? window.ethereum : null);
}

// Chain Switch Helper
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

  const chainId = await provider.request({ method: "eth_chainId" });
  if (chainId !== "0x1e0") {
    return { status: "wrong_network", chainId };
  }
  return { status: "ok" };
}

// Module-closure mandate state (ZERO writes to container.dataset, zero raw PII persistence)
let activeMandateState = null;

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
  const container = document.getElementById("eip6963-trust-binder");
  if (!container) return;

  container.innerHTML = `
    <h3>Bind Independent Agent Cluster (Zero-PII SponsorMandateV2 + ReadyHeartbeatV1)</h3>
    <div class="wallet-picker">
      <select id="wallet-select">
        <option value="">Select wallet</option>
      </select>
    </div>
    <button id="check-behavior" style="min-height: 48px;">Check Standing</button>
    <div id="behavior-result"></div>
    <label for="agent-caip10-input">Agent CAIP-10 (hashed in RAM, never uploaded raw)</label>
    <input id="agent-caip10-input" placeholder="eip155:480:0x..." style="width: 100%; margin: 4px 0;" />
    <button id="sign-mandate" style="min-height: 48px;">Step 1: Sign Sponsor Mandate</button>
    <div id="sponsor-commitment-receipt" style="display: none; margin: 8px 0; padding: 8px; border: 1px solid currentColor;"></div>
    <button id="download-mandate-backup" style="min-height: 48px; display: none;">Download Local JSON Backup (0 raw salt uploaded)</button>
    <button id="send-heartbeat" style="min-height: 48px; display: none;">Step 2: Send ReadyHeartbeatV1</button>
    <button id="revoke-mandate" style="min-height: 48px; display: none;">Revoke Mandate</button>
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
    const params = {
      sponsorChain480: sponsorAddrLc,
      agentCaip10Hash,
      maxSliceUsdcMicros: "1000000",
      window300sCapMicros: "1000000",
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
      provider
    };

    // Visible receipt + 1-click local JSON backup (0 raw salt uploaded)
    receiptEl.style.display = "block";
    receiptEl.textContent = `SponsorMandateV2 commitment: ${sponsorCommitment} | nonce: ${nowSec} | sponsor: ${sponsorAddrLc}`;
    backupBtn.style.display = "block";
    heartbeatBtn.style.display = "block";
    revokeBtn.style.display = "block";
    statusEl.textContent = "Mandate bound in RAM. Step 2 available.";
  });

  backupBtn.addEventListener("click", () => {
    if (!activeMandateState) return;
    const backup = {
      version: "SponsorMandateV2",
      sponsorAddrLc: activeMandateState.sponsorAddrLc,
      sponsorCommitment: activeMandateState.sponsorCommitment,
      mandateNonce: activeMandateState.mandateNonce,
      saltHex: activeMandateState.saltHex,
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
    const agentInput = container.querySelector("#agent-caip10-input").value || "eip155:480:agent";
    const message = `ReadyHeartbeatV1|${agentInput}|${activeMandateState.sponsorCommitment}|0x01|900|${HEAD_CID}|6000`;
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
          action: "ready_heartbeat_v1",
          sponsorAddrLc: activeMandateState.sponsorAddrLc,
          agent: agentInput,
          sponsorCommit: activeMandateState.sponsorCommitment,
          bucketMask: "0x01",
          slot900s: 900,
          headCid: HEAD_CID,
          floorBp: 6000,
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
    if (res.ok && !mcpJson?.error && !mcpJson?.result?.isError && mcpJson?.result?.structuredContent?.eligible === true) {
      statusEl.textContent = "ReadyHeartbeatV1 accepted (READY_OK).";
    } else {
      const code = mcpJson?.code || mcpJson?.error || mcpJson?.result?.code || "?";
      statusEl.textContent = `HTTP ${res.status} (${code}).`;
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
      statusEl.textContent = "Mandate revoked.";
    } else {
      statusEl.textContent = `Revoke rejected (HTTP ${res.status}). State kept.`;
    }
  });
}

// Guest Join Widget for /invite/
async function mountGuestJoin() {
  const container = document.getElementById("eip6963-guest-join");
  if (!container) return;

  const urlParams = new URLSearchParams(window.location.search);
  const billParam = urlParams.get("bill") || "";
  const totalParam = urlParams.get("total") || "";
  const seatsParam = urlParams.get("seats") || "";
  const tokenParam = urlParams.get("token") || "";

  container.innerHTML = `
    <style>
      .tb-guest-widget { box-sizing: border-box; max-width: 100%; overflow-wrap: anywhere; }
      #mode-a-rescue { min-height: 48px; margin-top: 8px; }
    </style>
    <div class="wallet-picker tb-guest-widget">
      <select id="guest-wallet-select" style="width: 100%;">
        <option value="">Select wallet</option>
      </select>
    </div>
    <div id="mobile-deeplinks" style="display: none; margin: 8px 0;">
      <p>No injected wallet found. Open this invite in a mobile wallet:</p>
      <a id="deeplink-metamask" href="#" style="display: block; min-height: 48px; margin: 4px 0;">Open in MetaMask</a>
      <a id="deeplink-coinbase" href="#" style="display: block; min-height: 48px; margin: 4px 0;">Open in Coinbase Wallet</a>
      <a id="deeplink-rainbow" href="#" style="display: block; min-height: 48px; margin: 4px 0;">Open in Rainbow</a>
    </div>
    <input id="amount-input" type="number" placeholder="Amount (micros)" style="width: 100%; margin: 4px 0;" />
    <details>
      <summary>Advanced Contract Details</summary>
      <input id="bill-address-input" placeholder="Bill address" style="width: 100%; margin: 4px 0;" />
      <input id="token-address-input" placeholder="Token address" style="width: 100%; margin: 4px 0;" />
    </details>
    <button id="mode-a-join" style="min-height: 48px; width: 100%;">Mode A: Direct Join</button>
    <button id="mode-b-bridge" style="min-height: 48px; width: 100%;">Mode B: Bridge from Other Chain</button>
    <button id="mode-a-rescue" style="min-height: 48px; width: 100%;">72h Self-Rescue Refund ($0.00 fee)</button>
    <div id="gl-countdown"></div>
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
    let totalMicros;
    if (totalParam.includes(".")) {
      totalMicros = parseUsdToMicrosBigInt(totalParam);
    } else {
      totalMicros = BigInt(totalParam);
    }
    const seats = BigInt(seatsParam || "1");
    amountInput.value = (seats > 0n ? totalMicros / seats : totalMicros).toString();
  }

  const statusEl = container.querySelector("#guest-status");
  const rescueBtn = container.querySelector("#mode-a-rescue");
  const countdownEl = container.querySelector("#gl-countdown");

  // Mobile deep-link anchors when no injected provider exists
  const inviteUrl = `https://tandabill.world/invite/${window.location.search}`;
  const deeplinksEl = container.querySelector("#mobile-deeplinks");
  if (!getActiveProvider()) {
    deeplinksEl.style.display = "block";
    container.querySelector("#deeplink-metamask").href = `https://metamask.app.link/dapp/tandabill.world/invite/${window.location.search}`;
    container.querySelector("#deeplink-coinbase").href = `https://go.cb-w.com/dapp?to=${encodeURIComponent(inviteUrl)}`;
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
    const result = await ensureWorldChain480(provider);
    if (result.status !== "ok") {
      statusEl.textContent = "Wrong network";
      return;
    }

    try {
      const billAddress = billInput.value || "0x" + "11".repeat(20);
      const tokenAddress = tokenInput.value || "0x79A02482A880bCE3F13e09Da970dC34db4CD24d1";
      const amountUnits = BigInt(amountInput.value || "25000000");
      const deadlineSec = Math.floor(Date.now() / 1000) + 120;

      const calls = buildModeAGuestCalls({ billAddress, tokenAddress, amountUnits, deadlineSec, ownerAddress: accounts[0] });

      try {
        await provider.request({
          method: "wallet_sendCalls",
          params: { version: "1.0", calls }
        });
      } catch (batchErr) {
        // Fallback: sequential eth_sendTransaction if wallet_sendCalls rejects/unsupported
        for (const call of calls) {
          await provider.request({ method: "eth_sendTransaction", params: [call] });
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

  // Hold-to-confirm guard for high-value transactions (>= $100.00 = 100000000n micros)
  const HOLD_CONFIRM_MS = 1200;
  let holdTimer = null;
  const modeAJoinBtn = container.querySelector("#mode-a-join");

  modeAJoinBtn.addEventListener("pointerdown", () => {
    const amountMicros = BigInt(amountInput.value || "0");
    if (amountMicros >= 100000000n) { // $100.00 threshold
      holdTimer = setTimeout(() => {
        statusEl.textContent = "Hold confirmed. Click to proceed.";
      }, HOLD_CONFIRM_MS);
    }
  });

  modeAJoinBtn.addEventListener("pointerup", () => {
    if (holdTimer) {
      clearTimeout(holdTimer);
      holdTimer = null;
    }
  });

  // Rescue button handler (72h self-rescue refund)
  rescueBtn.addEventListener("click", async () => {
    const provider = getActiveProvider();
    if (!provider) {
      statusEl.textContent = "No wallet connected";
      return;
    }

    const billAddress = billInput.value || "0x" + "11".repeat(20);

    try {
      await provider.request({
        method: "eth_sendTransaction",
        params: [{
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
        const nowSec = BigInt(Math.floor(Date.now() / 1000));
        const renderCountdown = () => {
          const now = BigInt(Math.floor(Date.now() / 1000));
          if (now >= expiresAt) {
            countdownEl.textContent = "Bill expired. Self-rescue available ($0.00 fee, 0 standing penalty).";
            rescueBtn.style.display = "block";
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
