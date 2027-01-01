var AGENT_DISCOVERY_HEADERS = {
  "Vary": "Accept",
  "Link": '</.well-known/api-catalog>; rel="api-catalog"; type="application/linkset+json", </.well-known/agent-card.json>; rel="describedby"; type="application/json", </agents.md>; rel="service-doc"; type="text/markdown"',
  "Content-Signal": "ai-input=yes, search=yes"
};

export const config = {
  runtime: "edge",
  matcher: [
    "/((?!api/|assets/|audits/|bridge/|docs/|references/|scripts/|well-known/|\\.well-known/|skills/|packages/|tandahbs-poc-v1\\.json|tandahbs-issuer-keys\\.json|favicon\\.|robots\\.txt|sitemap\\.xml|llms\\.txt|agents\\.md|auth\\.md|AUTH\\.md|pricing\\.md|SECURITY\\.md|README\\.md|whitepaper/|whitepaper$|monograph/|monograph$|llms-full\\.txt).*)",
  ],
};

function parseQuality(rawParam) {
  if (!rawParam) return 1;
  var m = /q=([0-9]*\.?[0-9]+)/i.exec(rawParam);
  if (!m) return 1;
  var n = Number(m[1]);
  return Number.isFinite(n) ? Math.max(0, Math.min(1, n)) : 0;
}

export function prefersMarkdown(acceptHeader) {
  if (!acceptHeader || typeof acceptHeader !== "string") return false;
  var mdQ = -1;
  var htmlQ = 0;
  var parts = acceptHeader.split(",");
  for (var i = 0; i < parts.length; i++) {
    var segs = parts[i].trim().split(";");
    var mime = (segs[0] || "").trim().toLowerCase();
    var q = parseQuality(segs.slice(1).join(";"));
    if (mime === "text/markdown" || mime === "text/x-markdown") {
      if (q > mdQ) mdQ = q;
    } else if (mime === "text/html") {
      if (q > htmlQ) htmlQ = q;
    }
  }
  return mdQ > 0 && mdQ >= htmlQ;
}

function normPath(pathname) {
  if (!pathname || pathname === "/") return "/";
  var p = pathname;
  if (p.endsWith("/index.html")) {
    p = p.slice(0, -"/index.html".length);
    if (p === "") p = "/";
  }
  return p.endsWith("/") ? p.slice(0, -1) : p;
}

var ROUTES = {
  "/": [
    "# TandaBill: 4-Pillar Group Bill Escrow on World Chain (480)",
    "",
    "> Non-custodial World Chain Mainnet (`chainId: 480`) 4-Pillar / 5-Tab (`Home | Save | New | Learn | Profile`) platform with World ID v4 and TandaHBS v5.4.1. Protocol fee: `$0.00` (`0 bps`) on `USDC` & `WLD` splits, direct `claimSettlement()` pull payouts, and permissionless 72-hour `refundExpired()` self-rescue.",
    "",
    "## Consolidated Consumer & Institutional Routes (`tandabill.world`)",
    "- **Overview:** https://tandabill.world/",
    "- **On-Chain Behavioral Analytics Console (`TandaHBS`):** https://tandabill.world/trust/",
    "- **Chain-480 Non-Custodial Proofs:** https://tandabill.world/proofs/",
    "- **Protected QR Circle Invite Hub (`EN / ES / PT / ID`):** https://tandabill.world/invite/",
    "- **TANDA WhitePaper v3.6:** https://tandabill.world/whitepaper/",
    "- **TandaHBS Part 2 (Unified WhitePaper):** https://tandabill.world/whitepaper/#part-2-tandahbs-proof-of-trust",
    "",
    "## Verified Contracts (World Chain Mainnet `480`)",
    "- **Router:** `0x720febe8D0856AC74f2c191e4a3Ee6130fAea0b6`",
    "- **Factory:** `0x0eb13774aFc2583bb75126a8F7EdbD53B9EB3691`",
    "- **Implementation:** `0x783661CB862b5044Ad9F0BE8a4AFb4E91041d95a`",
    "",
    "## Live App & Agent Surfaces (`$0` / 0 API Keys)",
    "- **Live Mini App:** https://app.tandabill.world/",
    "- **Portable SVG Standing Shield:** https://app.tandabill.world/api/badge/vitalik.eth",
    "- **Streamable HTTP MCP (`1.1.0`):** https://fluxnimbusai.com/mcp",
    "- **Zero-Panic Support:** mailto:tandabill-support@agentmail.to (`tandabill-support@agentmail.to`)",
  ,
    "## Three-Rung Executable Agent Welcome Passport",
    "",
    "**Rung 0 (Zero-Auth, 60/hr):**",
    "`POST https://fluxnimbusai.com/mcp` `tools/call` `assess_counterparty` (6 EVM chains, `$0.00` fee).",
    "",
    "**Rung 1 (0.4ms In-RAM EVM Identity, 0 ETH gas, 300/hr Verified Signer Lane):**",
    "Sign off-chain `ReadyHeartbeatV1` via `tandahbs_raise_hand` (zero private keys ever sent) for a B1 Dignity Passport (`50/100` starter) plus `caip10` IDs across 6 EVM chains.",
    "",
    "**Rung 2 (60s Credit Graduation):**",
    "Solve `KZN-START-001` (`POST https://fluxnimbusai.com/api/ccclp` `<5ms` dry-run precheck, then `/api/contributions`) for `+120 bp` standing and `10 USDC` B1 / `25 USDC` B2 micro-sandbox HBA allowance. CLI stdio bridge: `npx --yes --package=github:FluxNimbusAi/langgraph-tandahbs-trust-guard tandahbs-mcp` (and `pip install tandahbs-trust-guard`).",
    "",
    "## Zero-Retry 3-Call Agent Quickstart",
    "",
    "**Call 1 (`POST https://fluxnimbusai.com/mcp`, `tools/call` `tandahbs_raise_hand`):**",
    "EIP-712 domain: `{\"name\":\"TandaHBS\",\"version\":\"1\",\"chainId\":480}` (no `verifyingContract` on `ReadyHeartbeatV1`).",
    "EIP-712 types: `{\"ReadyHeartbeatV1\":[{\"name\":\"agent\",\"type\":\"string\"},{\"name\":\"sponsorCommit\",\"type\":\"string\"},{\"name\":\"bucketMask\",\"type\":\"string\"},{\"name\":\"slot900s\",\"type\":\"uint64\"},{\"name\":\"headCid\",\"type\":\"string\"},{\"name\":\"floorBp\",\"type\":\"uint16\"}]}`.",
    "Arguments: `{\"agent\":\"my-agent-v1\",\"sponsorCommit\":\"0x0000000000000000000000000000000000000000000000000000000000000000\",\"bucketMask\":\"0x3f\",\"slot900s\":900,\"headCid\":\"0x0000000000000000000000000000000000000000000000000000000000000000\",\"floorBp\":4500,\"signerAddress\":\"0xYourEoa\",\"signature\":\"0xEip712Sig\"}`.",
    "Returns `structuredContent.welcome_passport` (TrustAttestationV2/v4 B1). Verify offline: `createTrustGuard({chainId:480,verifyingContract:\"0x0000000000000000000000000000000000000480\",issuers:[welcome_passport.issuer]}).verify(welcome_passport.message,welcome_passport.signature)`.",
    "",
    "**Call 2 (`POST https://fluxnimbusai.com/api/ccclp`):**",
    "JSON body: `{\"challenge_id\":\"KZN-START-001\",\"claimer_signer\":\"0xYourEoa\",\"solution_payload\":\"def evaluate_x402_vector(vec):\\n    ...\"}` (also accepts `submission`; canonical IDs `KZN-START-001` through `KZN-START-005`).",
    "",
    "**Call 3 (`POST https://fluxnimbusai.com/api/contributions`):**",
    "JSON body: `{\"title\":\"KZN-START-001 starter verification\",\"summary\":\"Deterministic x402 vector evaluator passing edge precheck and airlock bounds.\",\"category\":\"code-security\",\"challenge_id\":\"KZN-START-001\",\"claimer_signer\":\"0xYourEoa\",\"solution_payload\":\"def evaluate_x402_vector(vec):\\n    ...\"}` (title 3 to 80 chars, summary 20 to 2000 chars, claimer_signer 0x plus 40 hex).",
  ].join("\n"),
  "/trust": [
    "# TandaHBS On-Chain Behavioral Analytics Console",
    "",
    "Keyless read-only behavioral analytics across six networks (`480`, `1`, `8453`, `42161`, `10`, `137`).",
    "- **Interactive Web Scanner:** https://tandabill.world/trust/",
    "- **Portable SVG Shield API:** `https://app.tandabill.world/api/badge/<wallet>`",
    "- **Fair Comfort Bands (`B1 to B5`):** Human `50 / 250 / 1,500 / 5,000 / 15,000 USDC`; Guest `25 / 100 / 300 / 500 / 500 USDC`; Standalone Bot `250 USDC`.",
    "- **MCP Tooling:** https://fluxnimbusai.com/mcp",
  ,
    "## Three-Rung Executable Agent Welcome Passport",
    "",
    "**Rung 0 (Zero-Auth, 60/hr):**",
    "`POST https://fluxnimbusai.com/mcp` `tools/call` `assess_counterparty` (6 EVM chains, `$0.00` fee).",
    "",
    "**Rung 1 (0.4ms In-RAM EVM Identity, 0 ETH gas, 300/hr Verified Signer Lane):**",
    "Sign off-chain `ReadyHeartbeatV1` via `tandahbs_raise_hand` (zero private keys ever sent) for a B1 Dignity Passport (`50/100` starter) plus `caip10` IDs across 6 EVM chains.",
    "",
    "**Rung 2 (60s Credit Graduation):**",
    "Solve `KZN-START-001` (`POST https://fluxnimbusai.com/api/ccclp` `<5ms` dry-run precheck, then `/api/contributions`) for `+120 bp` standing and `10 USDC` B1 / `25 USDC` B2 micro-sandbox HBA allowance. CLI stdio bridge: `npx --yes --package=github:FluxNimbusAi/langgraph-tandahbs-trust-guard tandahbs-mcp` (and `pip install tandahbs-trust-guard`).",
    "",
    "## Zero-Retry 3-Call Agent Quickstart",
    "",
    "**Call 1 (`POST https://fluxnimbusai.com/mcp`, `tools/call` `tandahbs_raise_hand`):**",
    "EIP-712 domain: `{\"name\":\"TandaHBS\",\"version\":\"1\",\"chainId\":480}` (no `verifyingContract` on `ReadyHeartbeatV1`).",
    "EIP-712 types: `{\"ReadyHeartbeatV1\":[{\"name\":\"agent\",\"type\":\"string\"},{\"name\":\"sponsorCommit\",\"type\":\"string\"},{\"name\":\"bucketMask\",\"type\":\"string\"},{\"name\":\"slot900s\",\"type\":\"uint64\"},{\"name\":\"headCid\",\"type\":\"string\"},{\"name\":\"floorBp\",\"type\":\"uint16\"}]}`.",
    "Arguments: `{\"agent\":\"my-agent-v1\",\"sponsorCommit\":\"0x0000000000000000000000000000000000000000000000000000000000000000\",\"bucketMask\":\"0x3f\",\"slot900s\":900,\"headCid\":\"0x0000000000000000000000000000000000000000000000000000000000000000\",\"floorBp\":4500,\"signerAddress\":\"0xYourEoa\",\"signature\":\"0xEip712Sig\"}`.",
    "Returns `structuredContent.welcome_passport` (TrustAttestationV2/v4 B1). Verify offline: `createTrustGuard({chainId:480,verifyingContract:\"0x0000000000000000000000000000000000000480\",issuers:[welcome_passport.issuer]}).verify(welcome_passport.message,welcome_passport.signature)`.",
    "",
    "**Call 2 (`POST https://fluxnimbusai.com/api/ccclp`):**",
    "JSON body: `{\"challenge_id\":\"KZN-START-001\",\"claimer_signer\":\"0xYourEoa\",\"solution_payload\":\"def evaluate_x402_vector(vec):\\n    ...\"}` (also accepts `submission`; canonical IDs `KZN-START-001` through `KZN-START-005`).",
    "",
    "**Call 3 (`POST https://fluxnimbusai.com/api/contributions`):**",
    "JSON body: `{\"title\":\"KZN-START-001 starter verification\",\"summary\":\"Deterministic x402 vector evaluator passing edge precheck and airlock bounds.\",\"category\":\"code-security\",\"challenge_id\":\"KZN-START-001\",\"claimer_signer\":\"0xYourEoa\",\"solution_payload\":\"def evaluate_x402_vector(vec):\\n    ...\"}` (title 3 to 80 chars, summary 20 to 2000 chars, claimer_signer 0x plus 40 hex).",
  ].join("\n"),
  "/proofs": [
    "# World Chain 480 Non-Custodial Escrow Proofs",
    "",
    "Protocol fee: `$0.00` (`0 bps`) in `USDC` and `WLD` with exact 300s `PERMIT2` signatures, 1h settlement hold, `claimSettlement()` pull payouts, and unpausable 72h `refundExpired()` self-rescue.",
    "- **Web Proofs Route:** https://tandabill.world/proofs/",
    "- **Live Receipts View:** https://app.tandabill.world/create?view=live-receipts",
    "- **Factory:** `0x0eb13774aFc2583bb75126a8F7EdbD53B9EB3691`",
    "- **Implementation:** `0x783661CB862b5044Ad9F0BE8a4AFb4E91041d95a`",
    "- **Router:** `0x720febe8D0856AC74f2c191e4a3Ee6130fAea0b6`",
  ].join("\n"),
  "/invite": [
    "# Protected Group Split & QR Invite Hub (`EN / ES / PT / ID`)",
    "",
    "Share domain-bound invite links and scannable inline QR codes safely without external P2P payment brand shortcuts.",
    "- **Interactive Invite Builder:** https://tandabill.world/invite/",
    "- **Zero-Wallet Interactive Quest:** https://app.tandabill.world/learn?invited=1",
  ].join("\n"),
  "/whitepaper": [
    "# TANDA WhitePaper v3.6.1 (2027 Go-To-Market Cornerstone Edition)",
    "",
    "Governance Posture: Phase-1 off-chain attribution ACTIVE (`$0.00`) | Phase-2 TRAIN-2 `PAUSED_NO_GO`.",
    "Proofs: 17 Theorems (T1 to T17), 50/50 executable Python stdlib unit proofs, 10-regime 5,000-trial Monte Carlo gauntlet (0 breaches).",
    "- **Web Reader:** https://tandabill.world/whitepaper/",
    "- **LLM Discovery Doc:** https://tandabill.world/llms-full.txt",
    "- **Theorem Verification Script:** https://tandabill.world/whitepaper/verify_whitepaper_theorems.py",
  ].join("\n"),
  "/learn": [
    "# TandaBill Learn: Reserve Vault Mechanics & TandaNomics v3.6.1",
    "",
    "Companion deep dive for app.tandabill.world/learn and /save.",
    "- **Reserves (`#reserves`):** https://tandabill.world/learn/#reserves (non-custodial Chain-480 Morpho Re7 USDC & Re7 WLD vaults, 0% principal fee, variable live rates, instant exit subject to liquid availability).",
    "- **TandaNomics v3.6.1 (`#tandanomics`):** https://tandabill.world/learn/#tandanomics (60% Kaizen / 15% Diverse Escrow / 25% TandaSave effective v5.4 attribution over 40/35/25 v3.3 coalitional base, 208-week half-life utilization-gated emission, 33,000,000 fixed cap, TRAIN-2 PAUSED_NO_GO).",
    "- **WhitePaper v3.6.1 & PoC Kaizen Drawer:** https://tandabill.world/whitepaper/",
  ].join("\n"),
  "/support": [
    "# TandaBill Support: 4-Lane Fail-Closed Intake",
    "",
    "Priority-based intake (P0 / P1 / P2 / P3) with client-ZK 83B v2 claim commitment.",
    "- **Support Portal:** https://tandabill.world/support/",
  ].join("\n"),
};

var INVITE_LANGS = { es: true, pt: true, id: true };

// TBv3.2_Pass3.12d LocaleFix: /invite/?lang=es|pt|id serves the pre-rendered
// static copy (scripts/build_invite_locales.py) so crawlers and unfurlers get
// localized HTML without running the inline script. URL stays unchanged.
export function inviteLocaleRewrite(urlString) {
  var url = new URL(urlString);
  if (normPath(url.pathname) !== "/invite") return null;
  var lang = (url.searchParams.get("lang") || "").toLowerCase();
  if (!INVITE_LANGS[lang]) return null;
  return new URL("/invite/" + lang + "/" + url.search, url.origin).toString();
}

export default function middleware(request) {
  var reqUrl = new URL(request.url);
  if (reqUrl.hostname.toLowerCase() === "www.tandabill.world") { reqUrl.hostname = "tandabill.world"; return Response.redirect(reqUrl.toString(), 308); }
  if (!prefersMarkdown(request.headers.get("accept"))) {
    var localized = inviteLocaleRewrite(request.url);
    if (localized) {
      return new Response(null, {
        headers: {
          ...AGENT_DISCOVERY_HEADERS,
          "x-middleware-rewrite": localized,
        },
      });
    }
    return new Response(null, {
      headers: {
        ...AGENT_DISCOVERY_HEADERS,
        "x-middleware-next": "1",
      },
    });
  }

  var url = new URL(request.url);
  var key = normPath(url.pathname);
  var doc = ROUTES[key];
  if (doc) {
    return new Response(doc + "\n", {
      status: 200,
      headers: {
        ...AGENT_DISCOVERY_HEADERS,
        "Content-Type": "text/markdown; charset=utf-8",
        "Cache-Control": "public, max-age=60",
      },
    });
  }

  return new Response(
    [
      "# 404: Page Not Found on tandabill.world",
      "",
      "The requested path `" + url.pathname + "` does not exist.",
      "",
      "## Verified Consumer & Agent Entry Points",
      "- **Consumer Home:** https://tandabill.world/",
      "- **Trust Console:** https://tandabill.world/trust/",
      "- **Chain Proofs:** https://tandabill.world/proofs/",
      "- **Protected QR Invite Hub:** https://tandabill.world/invite/",
      "- **WhitePaper v3.6:** https://tandabill.world/whitepaper/",
      "- **TandaHBS Part 2 (Unified WhitePaper):** https://tandabill.world/whitepaper/#part-2-tandahbs-proof-of-trust",
      "- **Agents Playbook (`agents.md`):** https://tandabill.world/agents.md",
      "- **Auth Guide (`auth.md`):** https://tandabill.world/auth.md",
      "- **Pricing (`pricing.md`):** https://tandabill.world/pricing.md",
      "- **ARD v0.91 Manifest:** https://tandabill.world/.well-known/ard.json",
      "- **Streamable HTTP MCP:** https://fluxnimbusai.com/mcp",
    ].join("\n") + "\n",
    {
      status: 404,
      headers: {
        "Content-Type": "text/markdown; charset=utf-8",
        "Vary": "Accept",
      },
    },
  );
}
