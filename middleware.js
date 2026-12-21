export const config = {
  runtime: "edge",
  matcher: [
    "/((?!api/|assets/|audits/|bridge/|docs/|references/|scripts/|well-known/|\\.well-known/|skills/|packages/|tandahbs-poc-v1\.json|tandahbs-issuer-keys\.json|favicon\\.|robots\\.txt|sitemap\\.xml|llms\\.txt|agents\\.md|auth\\.md|AUTH\\.md|pricing\\.md|SECURITY\\.md|README\\.md).*)",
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
  return pathname.endsWith("/") ? pathname.slice(0, -1) : pathname;
}

var ROUTES = {
  "/": [
    "# TandaBill: 4-Pillar Group Bill Escrow on World Chain (480)",
    "",
    "> Non-custodial World Chain Mainnet (`chainId: 480`) 4-Pillar / 5-Tab (`Home | Save | New | Learn | Profile`) platform with World ID v4 and TandaHBS v3.1. Protocol fee: `$0.00` (`0 bps`) on `USDC` & `WLD` splits, direct `claimSettlement()` pull payouts, and permissionless 72-hour `refundExpired()` self-rescue.",
    "",
    "## Consolidated Consumer & Institutional Routes (`tandabill.world`)",
    "- **Overview:** https://tandabill.world/",
    "- **On-Chain Behavioral Analytics Console (`TandaHBS`):** https://tandabill.world/trust/",
    "- **Chain-480 Non-Custodial Proofs:** https://tandabill.world/proofs/",
    "- **Protected QR Circle Invite Hub (`EN / ES / PT / ID`):** https://tandabill.world/invite/",
    "- **$TANDA WhitePaper v1.1:** https://tandabill.world/whitepaper/",
    "- **TandaHBS Part 2 Public Monograph:** https://tandabill.world/monograph/",
    "- **V3 Trust & Cap Simulator:** https://tandabill.world/v3-flagship/",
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
  ].join("\n"),
  "/trust": [
    "# TandaHBS On-Chain Behavioral Analytics Console",
    "",
    "Keyless read-only behavioral analytics across six networks (`480`, `1`, `8453`, `42161`, `10`, `137`).",
    "- **Interactive Web Scanner:** https://tandabill.world/trust/",
    "- **Portable SVG Shield API:** `https://app.tandabill.world/api/badge/<wallet>`",
    "- **Fair Comfort Bands (`B1 to B5`):** Human `50 / 250 / 1,500 / 5,000 / 15,000 USDC`; Guest `25 / 100 / 300 / 500 / 500 USDC`; Standalone Bot `250 USDC`.",
    "- **MCP Tooling:** https://fluxnimbusai.com/mcp",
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
    "# $TANDA WhitePaper v1.1 (Canonical Architecture & Economic Constitution)",
    "",
    "Governance Posture: Phase 1 PoC River Ledger ACTIVE (off-chain attribution + `$0.00` Consumer Dollar Checkout Live on World Chain `480`) | Phase 2 Token & Vault Contracts `PAUSED_NO_GO` (`$0` Extractable Market Value Today, `33,000,000 $TANDA` fixed cap).",
    "- **Web Reader:** https://tandabill.world/whitepaper/",
    "- **PoC Kaizen Intake:** mailto:tandabill@agentmail.to (or PoC Drawer on `/whitepaper/`)",
  ].join("\n"),
  "/monograph": [
    "# TandaHBS Wallet Trust Score IP v1.0 (Part 2 Public Monograph)",
    "",
    "Symbolic behavioral trust architecture, Five Ethical Axioms, Aggregate Concurrent PSTI reservation locks, World ID 4.0 recovery dignity, and `TrustLeaseV2` capacity leases (`0` Part-1 private weights exposed).",
    "- **Web Reader:** https://tandabill.world/monograph/",
  ].join("\n"),
  "/learn": [
    "# TandaBill Learn: Reserve Vault Mechanics & TandaNomics v3.1",
    "",
    "Companion deep dive for app.tandabill.world/learn and /save.",
    "- **Reserves (`#reserves`):** https://tandabill.world/learn/#reserves (non-custodial Chain-480 Morpho Re7 USDC & Re7 WLD vaults, 0% principal fee, variable live rates, instant exit subject to liquid availability).",
    "- **TandaNomics v3.1 (`#tandanomics`):** https://tandabill.world/learn/#tandanomics (40% Kaizen / 35% Diverse Escrow / 25% TandaSave Phase 1 off-chain recognition, 33,000,000 fixed cap, TRAIN-2 PAUSED_NO_GO).",
    "- **WhitePaper v1.1 & PoC Kaizen Drawer:** https://tandabill.world/whitepaper/",
  ].join("\n"),
  "/v3-flagship": [
    "# TandaBill V3 Trust & Fair Cap Simulator",
    "",
    "Interactive 5-band TandaHBS cap calculator and cold-start fairness explorer on World Chain Mainnet (`480`).",
    "- **Open in browser:** https://tandabill.world/v3-flagship/",
    "- **On-Chain Behavioral Analytics Console:** https://tandabill.world/trust/",
    "- **Escrow Proofs & Comparison:** https://tandabill.world/proofs/",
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
  if (!prefersMarkdown(request.headers.get("accept"))) {
    var localized = inviteLocaleRewrite(request.url);
    if (localized) {
      return new Response(null, {
        headers: {
          "x-middleware-rewrite": localized,
          "Vary": "Accept",
        },
      });
    }
    return new Response(null, {
      headers: {
        "x-middleware-next": "1",
        "Vary": "Accept",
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
        "Content-Type": "text/markdown; charset=utf-8",
        "Vary": "Accept",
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
      "- **WhitePaper v1.1:** https://tandabill.world/whitepaper/",
      "- **Monograph Part 2:** https://tandabill.world/monograph/",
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
