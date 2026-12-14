export const config = {
  runtime: "edge",
  matcher: [
    "/((?!api/|assets/|audits/|bridge/|docs/|references/|scripts/|well-known/|\\.well-known/|skills/|favicon\\.|robots\\.txt|sitemap\\.xml|llms\\.txt|agents\\.md|SECURITY\\.md|README\\.md).*)",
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
    "# TandaBill — 4-Pillar Group Bill Escrow on World Chain (480)",
    "",
    "> Non-custodial World Chain Mainnet (`chainId: 480`) 4-Pillar / 5-Tab (`Home | Save | New | Learn | Profile`) platform with World ID v4 and TandaHBS v3.1. Protocol fee: `$0.00` (`0 bps`) on `USDC` & `WLD` splits, direct `claimSettlement()` pull payouts, and permissionless 72-hour `refundExpired()` self-rescue.",
    "",
    "## 4 Pillars (`app.tandabill.world`)",
    "- **Pillar 1 · TandaBill Escrow (`New` tab):** Per-bill lockboxes, `$0.00` fee, 5-min exact Permit2 witness, 1h hold, 72h self-rescue.",
    "- **Pillar 2 · TandaHBS v3.1 & World ID v4 (`Home` & `Profile`):** Zero-API 6-chain behavioral trust oracle (`50–15,000 USDC` Human; `25–500 USDC` BiStander; `250 USDC` Bot cap; zero paid boosts).",
    "- **Pillar 3 · TandaSave x Morpho (`Save` tab):** Non-custodial World Chain `480` Re7 `USDC` & `WLD` vaults (`https://app.tandabill.world/save`), variable protocol APY honesty, `0%` principal fee, zero paid boosts.",
    "- **Pillar 4 · $TANDA TandaRiver (`Profile`):** Proof-of-Contribution pull-claims, deflationary burn on unclaimed pools, zero presale, `$0.00` split fee, no streaks.",
    "",
    "## Quick Front Doors (`EN · ES · PT · ID`)",
    "- **Agents Playbook (`agents.md`):** https://tandabill.world/agents.md",
    "- **Mini App Learn Hub (`/welcome` & `/try` redirect here):** https://app.tandabill.world/learn?invited=1",
    "- **Web Dual-Door Concierge & Split Rehearsal:** https://fluxnimbusai.com/tandabill/welcome/",
    "- **Printable QR Circle & Friendly-Tester Invite Kit:** https://fluxnimbusai.com/tandabill/invite/",
    "- **Zero-Wallet 6-Chain TandaHBS Trust Check:** https://fluxnimbusai.com/tandabill/trust/",
    "- **Protocol Comparison Matrix (`TandaBill` vs. `Trustless Work` & `Vaultion`):** https://fluxnimbusai.com/tandabill/trust/compare/#protocol-comparison",
    "- **V3 Trust & Cap Simulator:** https://tandabill.world/v3-flagship/",
    "",
    "## Verified Contracts (World Chain Mainnet `480`)",
    "- **Router:** `0x720febe8D0856AC74f2c191e4a3Ee6130fAea0b6`",
    "- **Factory:** `0x0eb13774aFc2583bb75126a8F7EdbD53B9EB3691`",
    "- **Implementation:** `0x783661CB862b5044Ad9F0BE8a4AFb4E91041d95a`",
    "",
    "## Agent Discovery & Support (`24h` Reply SLA)",
    "- **llms.txt:** https://tandabill.world/llms.txt",
    "- **agents.md:** https://tandabill.world/agents.md",
    "- **Agent Skill:** https://tandabill.world/skills/tandabill-group-escrow/SKILL.md",
    "- **A2A Agent Card:** https://tandabill.world/.well-known/agent.json",
    "- **Streamable HTTP MCP (`0` API keys, 8 tools):** https://fluxnimbusai.com/mcp",
    "- **Zero-Panic Support:** https://fluxnimbusai.com/tandabill/support/ (`support@fluxnimbusai.com`)",
  ].join("\n"),
  "/v3-flagship": [
    "# TandaBill V3 Trust & Fair Cap Simulator",
    "",
    "Interactive 5-band TandaHBS cap calculator and cold-start fairness explorer on World Chain Mainnet (`480`).",
    "- **Open in browser:** https://tandabill.world/v3-flagship/",
    "- **Full 6-Chain Trust Bureau:** https://fluxnimbusai.com/tandabill/trust/",
    "- **Protocol Comparison Matrix:** https://fluxnimbusai.com/tandabill/trust/compare/#protocol-comparison",
  ].join("\n"),
};

export default function middleware(request) {
  if (!prefersMarkdown(request.headers.get("accept"))) {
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
      "# 404 — Page Not Found on tandabill.world",
      "",
      "The requested path `" + url.pathname + "` does not exist.",
      "",
      "## Verified Consumer & Agent Entry Points",
      "- **Consumer Home:** https://tandabill.world/",
      "- **Agents Playbook (`agents.md`):** https://tandabill.world/agents.md",
      "- **Interactive Learn & Walkthrough Hub:** https://app.tandabill.world/learn?invited=1",
      "- **Printable QR Circle Invite Kit:** https://fluxnimbusai.com/tandabill/invite/",
      "- **Protocol Comparison Matrix:** https://fluxnimbusai.com/tandabill/trust/compare/#protocol-comparison",
      "- **Agent Guide (`llms.txt`):** https://tandabill.world/llms.txt",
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
