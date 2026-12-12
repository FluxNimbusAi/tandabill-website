export const config = {
  runtime: "edge",
  matcher: [
    "/((?!api/|assets/|audits/|bridge/|docs/|references/|scripts/|well-known/|\\.well-known/|skills/|favicon\\.|robots\\.txt|sitemap\\.xml|llms\\.txt|SECURITY\\.md|README\\.md).*)",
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
    "# TandaBill — Split Group Bills in Escrow on World Chain (480)",
    "",
    "> Zero-custody per-bill smart-contract escrow on World Chain Mainnet (`chainId: 480`). `$0.00` (`0 bps`) live MVP protocol fee, `USDC` & `WLD` only, direct `claimSettlement()` pull payouts, and permissionless 72-hour `refundExpired()` self-rescue.",
    "",
    "## Quick Front Doors (`EN · ES · PT · ID`)",
    "- **Consumer Mini App Welcome:** https://app.tandabill.world/welcome",
    "- **Web Dual-Door Concierge & Split Rehearsal:** https://fluxnimbusai.com/tandabill/welcome/",
    "- **Printable QR Circle & Friendly-Tester Invite Kit:** https://fluxnimbusai.com/tandabill/invite/",
    "- **60-Second Zero-Wallet Walkthrough:** https://app.tandabill.world/try?invited=1",
    "- **Zero-Wallet 6-Chain TandaHBS Trust Check:** https://fluxnimbusai.com/tandabill/trust/",
    "- **V3 Trust & Cap Simulator:** https://tandabill.world/v3-flagship/",
    "",
    "## Verified Contracts (World Chain Mainnet `480`)",
    "- **Router:** `0x720febe8D0856AC74f2c191e4a3Ee6130fAea0b6`",
    "- **Factory:** `0x0eb13774aFc2583bb75126a8F7EdbD53B9EB3691`",
    "- **Implementation:** `0x783661CB862b5044Ad9F0BE8a4AFb4E91041d95a`",
    "",
    "## Agent Discovery & Support (`24h` Reply SLA)",
    "- **llms.txt:** https://tandabill.world/llms.txt",
    "- **Agent Skill:** https://tandabill.world/skills/tandabill-group-escrow/SKILL.md",
    "- **A2A Agent Card:** https://tandabill.world/.well-known/agent.json",
    "- **Streamable HTTP MCP (`0` API keys):** https://fluxnimbusai.com/mcp",
    "- **Zero-Panic Support:** https://fluxnimbusai.com/tandabill/support/ (`support@fluxnimbusai.com`)",
  ].join("\n"),
  "/v3-flagship": [
    "# TandaBill V3 Trust & Fair Cap Simulator",
    "",
    "Interactive 5-band TandaHBS cap calculator and cold-start fairness explorer on World Chain Mainnet (`480`).",
    "- **Open in browser:** https://tandabill.world/v3-flagship/",
    "- **Full 6-Chain Trust Bureau:** https://fluxnimbusai.com/tandabill/trust/",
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
      "- **Personalized Welcome Studio:** https://app.tandabill.world/welcome",
      "- **60s Zero-Wallet Walkthrough:** https://app.tandabill.world/try?invited=1",
      "- **Printable QR Circle Invite Kit:** https://fluxnimbusai.com/tandabill/invite/",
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
