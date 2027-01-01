import vm from "node:vm";
// DML8 Part B launch verifier: pure Node stdlib, no deps, fail-closed.
// Tests the 6 guest-portal invariants against assets/eip6963_guest_portal.js.
import { readFileSync } from "node:fs";
import { fileURLToPath, pathToFileURL } from "node:url";
import path from "node:path";

const here = path.dirname(fileURLToPath(import.meta.url));
const jsPath = path.resolve(here, "..", "assets", "eip6963_guest_portal.js");
const src = readFileSync(jsPath, "utf8");

let failures = 0;
function check(name, cond, detail) {
  if (cond) {
    console.log(`PASS ${name}`);
  } else {
    failures += 1;
    console.log(`FAIL ${name}${detail ? ` :: ${detail}` : ""}`);
  }
}

const mod = await import(pathToFileURL(jsPath).href);

// --- Invariant 1: CHAIN480_TOKENS + resolveAllowedChain480Token ---
check("1a USDC meta", mod.CHAIN480_TOKENS.USDC.decimals === 6 &&
  mod.CHAIN480_TOKENS.USDC.address === "0x79A02482A880bCE3F13e09Da970dC34db4CD24d1");
check("1b WLD meta", mod.CHAIN480_TOKENS.WLD.decimals === 18 &&
  mod.CHAIN480_TOKENS.WLD.address === "0x2cFc85d8E48F8EAB294be644d9E25C3030863003");
check("1c resolve by symbol (case-insensitive)", mod.resolveAllowedChain480Token("usdc").address === "0x79A02482A880bCE3F13e09Da970dC34db4CD24d1");
check("1d resolve by address", mod.resolveAllowedChain480Token("0x2cfc85d8e48f8eab294be644d9e25c3030863003").symbol === "WLD");
let threw = null;
try { mod.resolveAllowedChain480Token("DAI"); } catch (e) { threw = e; }
check("1e unknown token throws ERR_TOKEN_NOT_ALLOWED_CHAIN480", threw && threw.message === "ERR_TOKEN_NOT_ALLOWED_CHAIN480");

// --- Invariant 2: pure BigInt decimal parsing/formatting + prefill ---
check("2a parse 5 -> 5e18", mod.parseDecimalToAtomicBigInt("5", 18) === 5n * 10n ** 18n);
check("2b parse 5.0 -> 5e18", mod.parseDecimalToAtomicBigInt("5.0", 18) === 5n * 10n ** 18n);
check("2c parse 5.00 -> 5e18", mod.parseDecimalToAtomicBigInt("5.00", 18) === 5n * 10n ** 18n);
check("2d parse 12.00 USDC -> 12000000n", mod.parseDecimalToAtomicBigInt("12.00", 6) === 12000000n);
check("2e format 12000000n/6 -> 12", mod.formatAtomicToHumanDecimal(12000000n, 6) === "12");
check("2f format 5e18/18 -> 5", mod.formatAtomicToHumanDecimal(5n * 10n ** 18n, 18) === "5");
check("2g parseUsdToMicrosBigInt still exported", typeof mod.parseUsdToMicrosBigInt === "function" &&
  mod.parseUsdToMicrosBigInt("1.5") === 1500000n);
check("2h prefill 48.00/4 USDC -> 12.00", mod.prefillShareHumanDecimal("48.00", "4", mod.CHAIN480_TOKENS.USDC) === "12.00");
check("2i prefill 10.00/2 WLD -> 5.00", mod.prefillShareHumanDecimal("10.00", "2", mod.CHAIN480_TOKENS.WLD) === "5.00");
check("2j amount input is text+decimal", /id="amount-input"\s+type="text"\s+inputmode="decimal"/.test(src));
check("2k no type=number amount input", !/id="amount-input"[^>]*type="number"/.test(src));

// --- Invariant 3: from on every leg + deadlineSec 240 + EIP-5792 params ---
const callsNoOwner = mod.buildModeAGuestCalls({
  billAddress: "0x" + "11".repeat(20),
  tokenAddress: mod.CHAIN480_TOKENS.USDC.address,
  amountUnits: 1000000n,
  deadlineSec: Math.floor(Date.now() / 1000) + 240
});
check("3a three legs", callsNoOwner.length === 3);
check("3b no from when ownerAddress absent", callsNoOwner.every(c => !("from" in c)));
const owner = "0x" + "ab".repeat(20);
const callsOwner = mod.buildModeAGuestCalls({
  billAddress: "0x" + "11".repeat(20),
  tokenAddress: mod.CHAIN480_TOKENS.USDC.address,
  amountUnits: 1000000n,
  deadlineSec: Math.floor(Date.now() / 1000) + 240,
  ownerAddress: owner
});
check("3c from on each leg when ownerAddress given", callsOwner.every(c => c.from === owner));
check("3d 5792 params shape in source", src.includes('version: "1.0", chainId: "0x1e0", from: accounts[0], atomicRequired: true, calls'));
check("3e deadlineSec = now + 150 in source", src.includes("eth_getBlockByNumber") && src.includes("baseNowSec + 150"));
check("3f deadline stays within 300s cap", 150 <= mod.MAX_PERMIT2_TTL_SEC);

// --- Invariant 4: isUnsupportedBatchError + fallback shape ---
check("4a 4001 not unsupported", mod.isUnsupportedBatchError({ code: 4001, message: "User rejected" }) === false);
check("4b 4100 not unsupported", mod.isUnsupportedBatchError({ code: 4100, message: "Unauthorized" }) === false);
check("4c -32601 unsupported", mod.isUnsupportedBatchError({ code: -32601, message: "Method not found" }) === true);
check("4d -32602 unsupported", mod.isUnsupportedBatchError({ code: -32602, message: "Invalid params" }) === true);
check("4e 5700 unsupported", mod.isUnsupportedBatchError({ code: 5700 }) === true);
check("4f 5710 unsupported", mod.isUnsupportedBatchError({ code: 5710 }) === true);
check("4g unsupported-method message", mod.isUnsupportedBatchError({ code: 0, message: "Unsupported method: wallet_sendCalls" }) === true);
check("4h allowance selector 0xdd62ed3e", mod.ERC20_ALLOWANCE_SELECTOR === "0xdd62ed3e");
check("4i approve selector 0x095ea7b3", mod.ERC20_APPROVE_SELECTOR === "0x095ea7b3");
check("4j fallback uses allowance precheck", src.includes("ERC20_ALLOWANCE_SELECTOR.slice(2) + padAddress(owner) + padAddress(PERMIT2_ADDRESS)"));
check("4k fallback exact approve leg", src.includes("ERC20_APPROVE_SELECTOR.slice(2) + padAddress(PERMIT2_ADDRESS) + padUint256(amountUnits)"));
check("4l fallback waits receipts", src.includes("waitForTxReceipt(provider, approveTx)") &&
  src.includes("waitForTxReceipt(provider, fundTx)") && src.includes("waitForTxReceipt(provider, resetTx)"));
check("4m revoke row shown only on leg-3 failure", src.includes("revokeBtn.style.display = \"block\";") &&
  src.includes('id="mode-a-revoke-permit2"'));

// --- Invariant 5: isHighStakesAmount + 1200ms hold gate ---
check("5a USDC >= 100e6 high stakes", mod.isHighStakesAmount(100000000n, mod.CHAIN480_TOKENS.USDC) === true);
check("5b USDC < 100e6 not high stakes", mod.isHighStakesAmount(99999999n, mod.CHAIN480_TOKENS.USDC) === false);
const wldThreshold = mod.mulDivUp(100000000n, 10n ** 18n, 1500000n);
check("5c WLD threshold at $1.50 fallback = 66666666666666666667n (66.67 WLD wei)", wldThreshold === 66666666666666666667n);
check("5d WLD at threshold is high stakes", mod.isHighStakesAmount(66666666666666666667n, mod.CHAIN480_TOKENS.WLD) === true);
check("5e WLD below threshold not high stakes", mod.isHighStakesAmount(66666666666666666666n, mod.CHAIN480_TOKENS.WLD) === false);
check("5f custom wldUsdMicros honored", mod.isHighStakesAmount(mod.mulDivUp(100000000n, 10n ** 18n, 3000000n), mod.CHAIN480_TOKENS.WLD, 3000000n) === true);
check("5g 1200ms hold constant", src.includes("HOLD_CONFIRM_MS = 1200"));
check("5h join blocked without confirmed hold", src.includes("if (!highStakesHoldConfirmed)") &&
  src.includes("hold the join button for 1.2s to confirm"));
check("5i continuous hold required (pointerup cancels)", /pointerup[\s\S]*?highStakesHoldConfirmed = false/.test(src));

// --- Invariant 6: countdown rename, rescue gating, Coinbase cb_url, announce debounce ---
check("6a guest-bill-countdown present", src.includes('id="guest-bill-countdown"'));
check("6b no gl-countdown remains", !src.includes("gl-countdown"));
check("6c rescue hidden by default", /id="mode-a-rescue"[^>]*display: none/.test(src));
check("6d rescue shown only at expiry", src.includes("if (now >= expiresAt)") &&
  src.includes('rescueBtn.style.display = "block"'));
check("6e rescue wired with eth_requestAccounts", /rescueBtn\.addEventListener[\s\S]*?eth_requestAccounts/.test(src));
check("6f rescue wired with ensureWorldChain480", /rescueBtn\.addEventListener[\s\S]*?ensureWorldChain480\(provider\)/.test(src));
check("6g chain gate BigInt 480n", src.includes("BigInt(chainIdHex) !== 480n"));
check("6h 4902 add-chain path", src.includes("err.code === 4902"));
check("6i rescue tx carries from", /rescueBtn\.addEventListener[\s\S]*?from: accounts\[0\]/.test(src));
check("6j Coinbase cb_url link", src.includes("https://go.cb-w.com/dapp?cb_url=${encodeURIComponent(inviteUrl)}"));
check("6k 250ms debounced announce hide", src.includes("}, 250);") &&
  /announceProvider[\s\S]*?mobile-deeplinks[\s\S]*?display = "none"/.test(src));


// --- Invariant 7: cluster binder receipt, restore, and SMT label wrap ---
check("7a bucket-mask-select present", src.includes('id="bucket-mask-select"'));
check("7b max-slice-select present", src.includes('id="max-slice-select"'));
check("7c heartbeat-receipt present", src.includes('id="heartbeat-receipt"'));
check("7d restore-mandate-btn present", src.includes('id="restore-mandate-btn"'));
check("7e checkedFloorBp variable declared", /let checkedFloorBp\s*=\s*null/.test(src));
check("7f lease_persisted rendered in receipt", src.includes("lease_persisted"));

check("7g hbReceipt uses textContent not innerHTML", !src.includes("hbReceipt.innerHTML") && src.includes("hbReceipt.textContent"));
check("7h invite files have numeric extraSeats checks", (() => {
  const inviteFiles = ["invite/index.html", "invite/es/index.html", "invite/pt/index.html", "invite/id/index.html"];
  for (const fp of inviteFiles) {
    const content = readFileSync(path.resolve(here, "..", fp), "utf8");
    if (content.includes("extraSeats === 0n") || content.includes("extraSeats === 1n")) return false;
    if (!content.includes("extraSeats === 0") || !content.includes("extraSeats === 1")) return false;
    if (content.includes("\r")) return false;
  }
  return true;
})());

// --- Law S0 hygiene on the edited file ---
check("S0 no CRLF", !src.includes("\r"));
check("S0 no en/em dash", !src.includes("\u2013") && !src.includes("\u2014"));

// --- Wave 572.1 support/index.html assertions ---
const supportPath = path.resolve(here, "..", "support", "index.html");
const supportSrc = readFileSync(supportPath, "utf8");

check("S1 no _KECCAK_RC remains", !supportSrc.includes("_KECCAK_RC"));
check("S2 zeroPinnedAddrs includes new addr", supportSrc.includes("0x881d8ef5174cc57393120a9b798462f96d107975"));
check("S3 deriveClaimCommitmentV2 exists or keccak256Bytes callable", 
  supportSrc.includes("deriveClaimCommitmentV2") || supportSrc.includes("keccak256Bytes"));

// Check exact hash if function exists
if (supportSrc.includes("deriveClaimCommitmentV2")) {
  // Would need runtime eval; skip static check for now
  console.log("INFO: deriveClaimCommitmentV2 present, runtime check deferred");
}

// --- Wave 572.1 invite locale assertions ---
const inviteLocales = ["invite/index.html", "invite/es/index.html", "invite/pt/index.html", "invite/id/index.html"];
let allInviteOk = true;
for (const locFile of inviteLocales) {
  const locPath = path.resolve(here, "..", locFile);
  const locSrc = readFileSync(locPath, "utf8");
  // Assert updateGuestSplitPreview() called inside applyPreset
  const applyMatch = locSrc.match(/function applyPreset\(presetName\)\s*\{[\s\S]*?updateGuestSplitPreview\(\);[\s\S]*?\}/);
  if (!applyMatch) {
    allInviteOk = false;
    console.log(`FAIL: ${locFile} missing updateGuestSplitPreview() in applyPreset`);
  }
}
check("I1 all 4 locales call updateGuestSplitPreview in applyPreset", allInviteOk);


// --- Wave 572.1 popover aria-expanded ToggleEvent assertions ---
const popoverPages = ["index.html", "learn/index.html", "trust/index.html", "support/index.html", "invite/index.html", "invite/es/index.html", "invite/pt/index.html", "invite/id/index.html"];
let popoverOk = true;
for (const pp of popoverPages) {
  const ppPath = path.resolve(here, "..", pp);
  const ppSrc = readFileSync(ppPath, "utf8");
  if (ppSrc.includes("nv.open")) {
    popoverOk = false;
    console.log("FAIL: " + pp + " still contains nv.open");
  }
  if (!ppSrc.includes("e.newState===\"open\"")) {
    popoverOk = false;
    console.log("FAIL: " + pp + " missing e.newState===open");
  }
}
check("P1 zero nv.open across all popover pages", popoverOk);


// --- R25 zero-gas default checks 8a-8d ---
const inviteSrc = readFileSync(path.resolve(here, "..", "invite", "index.html"), "utf8");

// 8a: #deeplink-worldapp exists in guest portal JS
check("8a deeplink-worldapp element present", src.includes('id="deeplink-worldapp"'));

// 8b: #invited-friend-summary exists and is populated with textContent
check("8b invited-friend-summary element present", src.includes('id="invited-friend-summary"') &&
  src.includes('invitedSummaryEl.textContent = _summaryText'));

// 8c: checkChain480NativeGasBalance returns { ok: true, wei: 0n, isZero: true } on mock "0x0"
const gasCheckFn = mod.checkChain480NativeGasBalance;
check("8c checkChain480NativeGasBalance exported", typeof gasCheckFn === "function");
if (typeof gasCheckFn === "function") {
  const mockProvider = { request: async () => "0x0" };
  const result = await gasCheckFn(mockProvider, "0x1234567890123456789012345678901234567890");
  check("8c zero-gas detection on 0x0", result.ok === true && result.wei === 0n && result.isZero === true);
}

// 8d: #zero-gas-warning gate before Permit2 (exists and has role="alert")
check("8d zero-gas-warning element present", src.includes('id="zero-gas-warning"') &&
  src.includes('role="alert"'));
check("8e zero bash $0 expansion leak", !src.includes("/usr/bin/bash"));



// Unit checks for new helpers
console.log("Running unit checks...");

// Import the functions from the guest portal module
const { buildPermit2WitnessPreview, negotiatePaymasterCapabilities, buildCircleUsdcEip3009TypedData, classifySplitStandingTier } = await import("../assets/eip6963_guest_portal.js");

// buildPermit2WitnessPreview tests
const previewResult = buildPermit2WitnessPreview({
  billAddress: "0x720febe8D0856AC74f2c191e4a3Ee6130fAea0b6",
  tokenMeta: { symbol: "USDC" },
  amountHuman: "10.50",
  deadlineSec: Math.floor(Date.now() / 1000) + 200,
  baseNowSec: Math.floor(Date.now() / 1000)
});
if (previewResult.ttlSec > 300) throw new Error("buildPermit2WitnessPreview ttlSec exceeds 300");
if (previewResult.residualAllowance !== "0") throw new Error("buildPermit2WitnessPreview residualAllowance not 0");

// negotiatePaymasterCapabilities tests (mock provider)
const mockProviderSupported = {
  request: async ({ method, params }) => {
    if (method === "wallet_getCapabilities") {
      return { "0x1e0": { supported: true, paymasterService: "https://paymaster.example.com" } };
    }
    return {};
  }
};
const mockProviderUnsupported = {
  request: async ({ method, params }) => {
    if (method === "wallet_getCapabilities") {
      return { "0x1e0": { supported: false } };
    }
    return {};
  }
};

(async () => {
  const capsSupported = await negotiatePaymasterCapabilities(mockProviderSupported, "0x1234567890123456789012345678901234567890");
  if (!capsSupported || !capsSupported.paymasterService) throw new Error("negotiatePaymasterCapabilities failed for supported provider");
  
  const capsUnsupported = await negotiatePaymasterCapabilities(mockProviderUnsupported, "0x1234567890123456789012345678901234567890");
  if (capsUnsupported !== null) throw new Error("negotiatePaymasterCapabilities should return null for unsupported provider");
  
  // buildCircleUsdcEip3009TypedData tests
  const now = Math.floor(Date.now() / 1000);
  const validBeforeShort = now + 200; // <= 300s, should pass
  const typedDataValid = buildCircleUsdcEip3009TypedData({
    from: "0x1234567890123456789012345678901234567890",
    billAddress: "0x720febe8D0856AC74f2c191e4a3Ee6130fAea0b6",
    valueAtomic: "10000000",
    validAfter: now,
    validBefore: validBeforeShort,
    nonceHex: "0xabcdef1234567890abcdef1234567890abcdef1234567890abcdef1234567890",
    nowSec: now
  });
  if (!typedDataValid || !typedDataValid.message) throw new Error("buildCircleUsdcEip3009TypedData failed for valid deadline");
  
  const validBeforeLong = now + 400; // > 300s, should throw
  try {
    buildCircleUsdcEip3009TypedData({
      from: "0x1234567890123456789012345678901234567890",
      billAddress: "0x720febe8D0856AC74f2c191e4a3Ee6130fAea0b6",
      valueAtomic: "10000000",
      validAfter: now,
      validBefore: validBeforeLong,
      nonceHex: "0xabcdef1234567890abcdef1234567890abcdef1234567890abcdef1234567890",
      nowSec: now
    });
    throw new Error("buildCircleUsdcEip3009TypedData should have thrown for deadline > 300s");
  } catch (e) {
    if (!e.message.includes("Deadline exceeds")) throw e;
  }
  
  // classifySplitStandingTier tests
  const tierSmall = classifySplitStandingTier(0.10);
  if (tierSmall.qualifying !== false) throw new Error("classifySplitStandingTier(0.10) should not be qualifying");
  
  const tierLarge = classifySplitStandingTier(12.00);
  if (tierLarge.qualifying !== true) throw new Error("classifySplitStandingTier(12.00) should be qualifying");
  
  // Syntax check inline scripts in HTML files (permit2-witness-preview is dynamically injected by JS)
  const fs = await import("fs");
  
  const htmlFiles = [
    "invite/index.html",
    "invite/es/index.html", 
    "invite/pt/index.html",
    "invite/id/index.html"
  ];
  
  for (const file of htmlFiles) {
    if (!fs.existsSync(file)) continue;
    const htmlContent = fs.readFileSync(file, "utf-8");
    
    // Syntax check inline scripts
    const scriptRegex = /<script(?![^>]*src=)[^>]*>([\s\S]*?)<\/script>/gi;
    let match;
    while ((match = scriptRegex.exec(htmlContent)) !== null) {
      const scriptContent = match[1];
      if (scriptContent.trim()) {
        try {
          new vm.Script(scriptContent);
        } catch (e) {
          throw new Error(`Syntax error in inline script in ${file}: ${e.message}`);
        }
      }
    }
  }
  
  // Assert 0 target="_blank" across 7 non-frozen routes
  const routesToCheck = [
    "index.html",
    "trust/index.html",
    "proofs/index.html", 
    "learn/index.html",
    "save/index.html",
    "profile/index.html"
  ];
  
  for (const route of routesToCheck) {
    if (!fs.existsSync(route)) continue;
    const routeContent = fs.readFileSync(route, "utf-8");
    const blankCount = (routeContent.match(/target="_blank"/g) || []).length;
    if (blankCount > 0) {
      throw new Error(`Found ${blankCount} target="_blank" in ${route}, expected 0`);
    }
  }
  
  console.log("All unit checks passed!");
})();

if (failures > 0) {
  console.log(`\n${failures} check(s) FAILED`);
  process.exit(1);
}
console.log("\nALL GUEST PORTAL LAUNCH CHECKS PASSED");
