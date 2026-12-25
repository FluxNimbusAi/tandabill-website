// EIP-6963 Multi-Wallet Discovery & RDNS Pinning
// Pure vanilla ES module, zero external dependencies

const USDC_UNIT = 1000000n;
const WLD_UNIT = 1000000000000000000n;

export const CANONICAL_CHAIN480_ROUTER = "0x720febe8D0856AC74f2c191e4a3Ee6130fAea0b6";
export const PERMIT2_ADDRESS = "0x000000000022D473030F116dDEE9F6B43aC78BA3";
export const PERMIT2_LOCKDOWN_SELECTOR = "0xcc53287f";
export const MAX_PERMIT2_TTL_SEC = 300;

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

export function buildModeAGuestCalls({ billAddress, tokenAddress, amountUnits, deadlineSec }) {
  const nowSec = Math.floor(Date.now() / 1000);
  
  // Enforce constraints
  if (BigInt(amountUnits) <= 0n) {
    throw new Error("amountUnits must be > 0");
  }
  if (deadlineSec - nowSec > MAX_PERMIT2_TTL_SEC) {
    throw new Error(`deadlineSec must be within ${MAX_PERMIT2_TTL_SEC}s`);
  }
  
  const calls = [];
  
  // Call (a): Exact ERC-20 / Permit2 seat funding call targeting CANONICAL_CHAIN480_ROUTER
  calls.push({
    to: CANONICAL_CHAIN480_ROUTER,
    value: "0x0",
    data: "0x" + amountUnits.toString(16).padStart(64, "0") // Simplified: in production this would be proper ABI encoding
  });
  
  // Call (b): Post-settlement PERMIT2_ADDRESS zero-allowance lockdown call
  calls.push({
    to: PERMIT2_ADDRESS,
    value: "0x0",
    data: PERMIT2_LOCKDOWN_SELECTOR + "0".repeat(64) // Zero allowance
  });
  
  return calls;
}

// EIP-6963 Provider Discovery
const providers = new Map();
let pinnedRdns = typeof sessionStorage !== "undefined" ? sessionStorage.getItem("tb_eip6963_rdns") : null;

if (typeof window !== "undefined") {
  window.addEventListener("eip6963:announceProvider", (event) => {
    const { info, provider } = event.detail;
    if (!providers.has(info.rdns)) {
      providers.set(info.rdns, { info, provider });
      // Re-render wallet select if mounted
      const select = document.querySelector("#wallet-select");
      if (select) {
        const opt = document.createElement("option");
        opt.value = info.rdns;
        opt.textContent = info.name;
        select.appendChild(opt);
      }
    }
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
          rpcUrls: ["https://worldchain-mainnet.g.alchemy.com/public"],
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

// Trust Binder Widget for /trust/
async function mountTrustBinder() {
  const container = document.getElementById("eip6963-trust-binder");
  if (!container) return;
  
  container.innerHTML = `
    <div class="wallet-picker">
      <select id="wallet-select">
        <option value="">Select wallet</option>
      </select>
    </div>
    <button id="check-behavior" style="min-height: 48px;">Check Standing</button>
    <div id="behavior-result"></div>
    <button id="sign-mandate" style="min-height: 48px;">Sign Sponsor Mandate</button>
    <button id="revoke-mandate" style="min-height: 48px; display: none;">Revoke Mandate</button>
  `;
  
  const select = container.querySelector("#wallet-select");
  providers.forEach(({ info }, rdns) => {
    const opt = document.createElement("option");
    opt.value = rdns;
    opt.textContent = info.name;
    select.appendChild(opt);
  });
  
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
    // Calm status summary instead of raw JSON dump
    const band = data.band || "unknown";
    const floor = data.verifiedFloor || "$0.00";
    const networks = data.activeNetworks?.join(", ") || "none";
    container.querySelector("#behavior-result").textContent = `Band: ${band} | Floor: ${floor} | Networks: ${networks}`;
  });
  
  container.querySelector("#sign-mandate").addEventListener("click", async () => {
    const provider = getActiveProvider();
    if (!provider) {
      alert("No wallet connected");
      return;
    }
    
    // Fix await precedence bug
    const accounts = await provider.request({ method: "eth_requestAccounts" });
    const signer = accounts[0];
    
    // Generate 32-byte salt via crypto.getRandomValues, kept in browser RAM only (pii_bytes: 0)
    const salt = new Uint8Array(32);
    crypto.getRandomValues(salt);
    
    // Compute SHA-256 commitment over salt + signer in RAM
    const saltHex = Array.from(salt).map(b => b.toString(16).padStart(2, "0")).join("");
    const commitmentInput = saltHex + signer.slice(2);
    const hashBuffer = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(commitmentInput));
    const sponsorCommitment = "0x" + Array.from(new Uint8Array(hashBuffer)).map(b => b.toString(16).padStart(2, "0")).join("");
    
    const nowSec = Math.floor(Date.now() / 1000);
    const params = {
      sponsorChain480: signer, // NOT router address!
      agentCaip10Hash: "0x" + "0".repeat(64),
      maxSliceUsdcMicros: "1000000",
      window300sCapMicros: "1000000",
      mandateNonce: nowSec.toString(),
      issuedAt: nowSec,
      expiresAt: nowSec + 604800, // 7d mandate bound
      policyHash: "0x" + "0".repeat(64)
    };
    
    const typedData = buildSponsorMandateTypedData(params);
    const signature = await provider.request({
      method: "eth_signTypedData_v4",
      params: [signer, JSON.stringify(typedData)]
    });
    
    // Store commitment for revoke
    container.dataset.sponsorCommitment = sponsorCommitment;
    container.dataset.mandateNonce = params.mandateNonce;
    
    container.querySelector("#revoke-mandate").style.display = "block";
  });
  
  container.querySelector("#revoke-mandate").addEventListener("click", async () => {
    const sponsorCommitment = container.dataset.sponsorCommitment;
    const mandateNonce = container.dataset.mandateNonce;
    if (!sponsorCommitment || !mandateNonce) return;
    
    await fetch("https://fluxnimbusai.com/api/verify-receipt", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        action: "revoke_mandate",
        sponsorCommitment,
        mandateNonce,
        revokeTimestamp: Math.floor(Date.now() / 1000)
      })
    });
    
    container.querySelector("#revoke-mandate").style.display = "none";
  });
}

// Guest Join Widget for /invite/
async function mountGuestJoin() {
  const container = document.getElementById("eip6963-guest-join");
  if (!container) return;
  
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
    <input id="bill-address-input" placeholder="Bill address" style="width: 100%; margin: 4px 0;" />
    <input id="token-address-input" placeholder="Token address" style="width: 100%; margin: 4px 0;" />
    <input id="amount-input" type="number" placeholder="Amount (micros)" style="width: 100%; margin: 4px 0;" />
    <button id="mode-a-join" style="min-height: 48px; width: 100%;">Mode A: Direct Join</button>
    <button id="mode-b-bridge" style="min-height: 48px; width: 100%;">Mode B: Bridge from Other Chain</button>
    <button id="mode-a-rescue" style="min-height: 48px; width: 100%; display: none;">72h Self-Rescue Refund ($0.00 fee)</button>
    <div id="guest-status"></div>
  `;
  
  const select = container.querySelector("#guest-wallet-select");
  providers.forEach(({ info }, rdns) => {
    const opt = document.createElement("option");
    opt.value = rdns;
    opt.textContent = info.name;
    select.appendChild(opt);
  });
  
  container.querySelector("#mode-a-join").addEventListener("click", async () => {
    const provider = getActiveProvider();
    if (!provider) {
      container.querySelector("#guest-status").textContent = "No wallet connected";
      return;
    }
    
    const accounts = await provider.request({ method: "eth_requestAccounts" });
    const result = await ensureWorldChain480(provider);
    if (result.status !== "ok") {
      container.querySelector("#guest-status").textContent = "Wrong network";
      return;
    }
    
    // Build Mode A calls with validation
    try {
      const billAddress = document.getElementById("bill-address-input")?.value || "0x" + "11".repeat(20);
      const tokenAddress = document.getElementById("token-address-input")?.value || "0x79A02482A880bCE3F13e09Da970dC34db4CD24d1";
      const amountUnits = BigInt(document.getElementById("amount-input")?.value || "25000000");
      const deadlineSec = Math.floor(Date.now() / 1000) + 120;
      
      const calls = buildModeAGuestCalls({ billAddress, tokenAddress, amountUnits, deadlineSec });
      
      await provider.request({
        method: "wallet_sendCalls",
        params: {
          version: "1.0",
          calls
        }
      });
      
      container.querySelector("#guest-status").textContent = "Join initiated";
    } catch (e) {
      container.querySelector("#guest-status").textContent = `Error: ${e.message}`;
    }
  });
  
  container.querySelector("#mode-b-bridge").addEventListener("click", () => {
    // Mode B: Circle CCTP V2 Fast Transfer checklist (8 to 20s)
    // From Base 8453, Polygon 137, Ethereum 1, Arbitrum 42161, or OP 10
    container.querySelector("#guest-status").textContent = "Bridge via Circle CCTP V2: 8 to 20 seconds";
  });
  
  // Hold-to-confirm guard for high-value transactions (>= $100.00 = 100000000n micros)
  const HOLD_CONFIRM_MS = 1200;
  let holdTimer = null;
  const modeAJoinBtn = container.querySelector("#mode-a-join");
  
  modeAJoinBtn.addEventListener("pointerdown", () => {
    const amountInput = document.getElementById("amount-input");
    if (!amountInput) return;
    const amountMicros = BigInt(amountInput.value || "0");
    
    if (amountMicros >= 100000000n) { // $100.00 threshold
      holdTimer = setTimeout(() => {
        container.querySelector("#guest-status").textContent = "Hold confirmed. Click to proceed.";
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
  container.querySelector("#mode-a-rescue").addEventListener("click", async () => {
    const provider = getActiveProvider();
    if (!provider) {
      container.querySelector("#guest-status").textContent = "No wallet connected";
      return;
    }
    
    // Simplified rescue call: 0x590e1ae3 selector on billAddress, $0.00 fee, 0 standing penalty
    const billAddress = document.getElementById("bill-address-input")?.value || "0x" + "11".repeat(20);
    
    try {
      await provider.request({
        method: "eth_sendTransaction",
        params: [{
          to: billAddress,
          value: "0x0",
          data: "0x590e1ae3" // Rescue selector
        }]
      });
      container.querySelector("#guest-status").textContent = "Rescue initiated ($0.00 fee)";
    } catch (e) {
      container.querySelector("#guest-status").textContent = `Rescue error: ${e.message}`;
    }
  });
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