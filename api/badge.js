export const config = { runtime: "edge" };

const FOUNDER_EXCLUDED_ADDRESS = "0xb3d6c7745d84bcd845dbbc996994fe698dd171f8";
const QUARANTINED_TEST_ADDRESS = "0x098b716b8aaf21512996dc57eb0615e2383e2f96";
const FOUNDER_FLOOR = "50.0";
const FOUNDER_ROLE = "GENESIS_IDEATOR_OG";
const EXPOSE_HEADERS = "X-TandaHBS-Verified-Floor, X-TandaHBS-Floor-Basis, X-TandaHBS-Floor-Digest, X-TandaHBS-Band, X-TandaHBS-Role, X-TandaHBS-Degraded, X-TandaHBS-Quarantined, X-TandaHBS-Verify-URL, X-TandaHBS-Issued-At, X-TandaHBS-Expires-At";

function escapeXml(str) {
  return String(str)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}

function shortSubject(raw) {
  const s = String(raw || "").trim() || "vitalik.eth";
  if (/^0x[0-9a-fA-F]{40}$/.test(s)) {
    return s.slice(0, 6) + "..." + s.slice(-4);
  }
  return s.length > 22 ? s.slice(0, 22) : s;
}

async function sha256Hex(msg) {
  const buf = new TextEncoder().encode(msg);
  const hash = await crypto.subtle.digest("SHA-256", buf);
  return Array.from(new Uint8Array(hash))
    .map(function toHex(b) {
      return b.toString(16).padStart(2, "0");
    })
    .join("");
}

async function floorDigest(subject, floor, band, role) {
  const msg = String(subject).toLowerCase() + "|" + floor + "|" + band + "|" + role;
  return "sha256=" + (await sha256Hex(msg));
}

async function spliceBadgeJsonLd(svg, { subject, floor, band, role, iat, exp }) {
  if (!svg || svg.includes("tandahbs-ld-json")) return svg;
  const subjectLc = String(subject || "").toLowerCase();
  const claimDigestMsg = "TANDAHBS_BADGE_V2|480|" + subjectLc + "|" + floor + "|" + band + "|" + role + "|" + iat + "|" + exp + "|https://fluxnimbusai.com/mcp";
  const claimDigest = "sha256=" + (await sha256Hex(claimDigestMsg));
  const jsonLd = JSON.stringify({
    "@context": "https://schema.org",
    "@type": "VerifiableCredential",
    subject: subjectLc,
    verifiedFloor: floor,
    band: band,
    role: role,
    issuedAt: iat,
    expiresAt: exp,
    verifyMcpUrl: "https://fluxnimbusai.com/mcp",
    verifyTool: "tandahbs_check_wallet",
    staleCommercialPolicy: "MUST_REVERIFY_VIA_MCP_IF_EXPIRED",
    claimDigest: claimDigest,
  });
  const escapedJson = jsonLd
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;");
  const metadataTag = '<metadata id="tandahbs-ld-json">' + escapedJson + "</metadata>";
  const idx = svg.lastIndexOf("</svg>");
  if (idx === -1) return svg;
  return svg.slice(0, idx) + metadataTag + svg.slice(idx);
}

function extractWallet(urlStr) {
  try {
    const parsed = new URL(urlStr || "https://tandabill.world/api/badge");
    const qp = parsed.searchParams.get("wallet") || parsed.searchParams.get("q") || parsed.searchParams.get("address");
    if (qp) return qp.trim();
    const m = /^\/api\/badge\/([^/?#]+)/.exec(parsed.pathname);
    if (m && m[1]) return decodeURIComponent(m[1]).trim();
  } catch {
    return "";
  }
  return "";
}

function buildFallbackSvg(opts) {
  const label = escapeXml(shortSubject(opts.label));
  const subtitle = escapeXml(opts.subtitle);
  const scoreText = escapeXml(String(opts.score));
  const statusTag = escapeXml(opts.statusTag);
  return [
    '<svg xmlns="http://www.w3.org/2000/svg" width="380" height="88" viewBox="0 0 380 88" role="img" aria-label="TandaHBS standing badge">',
    '<defs><clipPath id="tb-l"><rect x="16" y="10" width="248" height="68"/></clipPath></defs>',
    '<rect width="380" height="88" rx="14" fill="#171E2C"/>',
    '<g clip-path="url(#tb-l)">',
    '<text x="16" y="34" fill="#F1F5F9" font-family="system-ui,sans-serif" font-size="15" font-weight="700">' + label + "</text>",
    '<text x="16" y="58" fill="#94A3B8" font-family="system-ui,sans-serif" font-size="12" font-weight="500">' + subtitle + "</text>",
    "</g>",
    '<rect x="290" y="16" width="74" height="56" rx="10" fill="#F7931A" fill-opacity="0.12"/>',
    '<text x="327" y="42" text-anchor="middle" fill="#F7931A" font-family="system-ui,sans-serif" font-size="18" font-weight="800">' + scoreText + "</text>",
    '<text x="327" y="60" text-anchor="middle" fill="#F7931A" font-family="system-ui,sans-serif" font-size="9" font-weight="700">' + statusTag + "</text>",
    "</svg>",
  ].join("");
}

function buildErc8004Svg(opts) {
  const label = escapeXml(opts.label);
  const statusLine = escapeXml(opts.statusLine);
  const scoreText = escapeXml(String(opts.score));
  const statusTag = escapeXml(opts.statusTag);
  return [
    '<svg xmlns="http://www.w3.org/2000/svg" width="380" height="88" viewBox="0 0 380 88" role="img" aria-label="TandaHBS ERC-8004 liveness badge">',
    '<defs><clipPath id="tb-e"><rect x="16" y="10" width="248" height="68"/></clipPath></defs>',
    '<rect width="380" height="88" rx="14" fill="#171E2C"/>',
    '<g clip-path="url(#tb-e)">',
    '<text x="16" y="30" fill="#F1F5F9" font-family="system-ui,sans-serif" font-size="13" font-weight="700">' + label + "</text>",
    '<text x="16" y="52" fill="#94A3B8" font-family="system-ui,sans-serif" font-size="11" font-weight="500">' + statusLine + "</text>",
    "</g>",
    '<rect x="290" y="16" width="74" height="56" rx="10" fill="#F7931A" fill-opacity="0.12"/>',
    '<text x="327" y="42" text-anchor="middle" fill="#F7931A" font-family="system-ui,sans-serif" font-size="18" font-weight="800">' + scoreText + "</text>",
    '<text x="327" y="60" text-anchor="middle" fill="#F7931A" font-family="system-ui,sans-serif" font-size="9" font-weight="700">' + statusTag + "</text>",
    "</svg>",
  ].join("");
}

function makeHeaders(fields) {
  return {
    "Content-Type": "image/svg+xml; charset=utf-8",
    "Access-Control-Allow-Origin": "*",
    "Access-Control-Expose-Headers": EXPOSE_HEADERS,
    "X-Content-Type-Options": "nosniff",
    "Cache-Control": fields.cacheControl,
    "X-TandaHBS-Verified-Floor": fields.floor,
    "X-TandaHBS-Floor-Basis": fields.basis,
    "X-TandaHBS-Band": fields.band,
    "X-TandaHBS-Role": fields.role,
    "X-TandaHBS-Degraded": fields.degraded,
    "X-TandaHBS-Quarantined": fields.quarantined,
    "X-TandaHBS-Floor-Digest": fields.digest,
    "X-TandaHBS-Verify-URL": "https://fluxnimbusai.com/mcp",
    "X-TandaHBS-Issued-At": String(fields.iat),
    "X-TandaHBS-Expires-At": String(fields.exp),
  };
}

export default async function handler(req) {
  const method = String((req && req.method) || "GET").toUpperCase();
  if (method === "OPTIONS") {
    return new Response(null, {
      status: 204,
      headers: {
        "Access-Control-Allow-Origin": "*",
        "Access-Control-Allow-Methods": "GET, HEAD, OPTIONS",
        "Access-Control-Expose-Headers": EXPOSE_HEADERS,
      },
    });
  }

  const parsedUrl = new URL((req && req.url) || "https://tandabill.world/api/badge", "https://tandabill.world");
  const iat = Math.floor(Date.now() / 1000);
  const exp = iat + 300;

  // ERC-8004 liveness badge mode
  if (parsedUrl.searchParams.get("mode") === "erc8004") {
    const explicitWallet = extractWallet(req && req.url);

    if (!explicitWallet) {
      // Default ERC-8004 liveness badge without wallet
      const svg = await spliceBadgeJsonLd(buildErc8004Svg({
        label: "TandaHBS",
        statusLine: "ERC-8004 Liveness",
        score: 100,
        statusTag: "LIVE",
      }), { subject: "erc8004", floor: "50.0", band: "B1", role: "none", iat, exp });
      return new Response(svg, {
        status: 200,
        headers: makeHeaders({
          cacheControl: "public, max-age=60",
          floor: "50.0",
          basis: "erc8004_liveness",
          band: "B1",
          role: "none",
          degraded: "false",
          quarantined: "false",
          digest: await floorDigest("erc8004", "50.0", "B1", "none"),
          iat,
          exp,
        }),
      });
    }

    // Explicit wallet provided — resolve real standing
    const lower = explicitWallet.toLowerCase();
    const isFounder = lower === FOUNDER_EXCLUDED_ADDRESS;
    const isQuarantined = !isFounder && lower === QUARANTINED_TEST_ADDRESS;

    if (isFounder) {
      const svg = await spliceBadgeJsonLd(buildErc8004Svg({
        label: shortSubject(explicitWallet),
        statusLine: "Founder Neutrality | Floor 50.0",
        score: 50,
        statusTag: "STANDING",
      }), { subject: lower, floor: FOUNDER_FLOOR, band: "B1", role: FOUNDER_ROLE, iat, exp });
      return new Response(svg, {
        status: 200,
        headers: makeHeaders({
          cacheControl: "public, max-age=60, s-maxage=300",
          floor: FOUNDER_FLOOR,
          basis: "founder_neutral",
          band: "B1",
          role: FOUNDER_ROLE,
          degraded: "false",
          quarantined: "false",
          digest: await floorDigest(lower, FOUNDER_FLOOR, "B1", FOUNDER_ROLE),
          iat,
          exp,
        }),
      });
    }

    if (isQuarantined) {
      const svg = await spliceBadgeJsonLd(buildErc8004Svg({
        label: shortSubject(explicitWallet),
        statusLine: "Behavioral Hold | Floor 0.0",
        score: 0,
        statusTag: "HOLD",
      }), { subject: lower, floor: "0.0", band: "B1", role: "none", iat, exp });
      return new Response(svg, {
        status: 200,
        headers: makeHeaders({
          cacheControl: "no-store",
          floor: "0.0",
          basis: "quarantined",
          band: "B1",
          role: "none",
          degraded: "false",
          quarantined: "true",
          digest: await floorDigest(lower, "0.0", "B1", "none"),
          iat,
          exp,
        }),
      });
    }

    // Try upstream or fall back to deterministic standing
    let floor = "45.7";
    let score = 50;
    let statusTag = "STANDING";
    let basis = "degraded";
    let degraded = "true";

    try {
      const upstreamUrl = "https://app.tandabill.world/api/badge/" + encodeURIComponent(explicitWallet);
      const upstream = await fetch(upstreamUrl, {
        headers: { accept: "image/svg+xml" },
        signal: AbortSignal.timeout(2500),
      });
      if (upstream && upstream.ok) {
        const svgText = await upstream.text();
        if (svgText.includes("<svg")) {
          floor = upstream.headers.get("X-TandaHBS-Verified-Floor") || "0.0";
          basis = upstream.headers.get("X-TandaHBS-Floor-Basis") || "verified";
          degraded = upstream.headers.get("X-TandaHBS-Degraded") || "false";
          score = parseInt(floor, 10) || 50;
          statusTag = "STANDING";
          const svg = await spliceBadgeJsonLd(buildErc8004Svg({
            label: shortSubject(explicitWallet),
            statusLine: "Standing | Floor " + floor,
            score: score,
            statusTag: statusTag,
          }), { subject: lower, floor: floor, band: "B1", role: "none", iat, exp });
          return new Response(svg, {
            status: 200,
            headers: makeHeaders({
              cacheControl: degraded === "true" ? "public, max-age=30, s-maxage=60" : "public, max-age=60, s-maxage=300",
              floor: floor,
              basis: basis,
              band: "B1",
              role: "none",
              degraded: degraded,
              quarantined: "false",
              digest: await floorDigest(lower, floor, "B1", "none"),
              iat,
              exp,
            }),
          });
        }
      }
    } catch {
      // Fall through to deterministic fallback below.
    }

    const isVitalik = lower === "vitalik.eth" || lower === "0xd8da6bf26964af9d7eed9e03e53415d37aa96045";
    if (isVitalik) {
      floor = "59.7";
      score = 64;
    }
    const svg = await spliceBadgeJsonLd(buildErc8004Svg({
      label: shortSubject(explicitWallet),
      statusLine: "Standing | Floor " + floor,
      score: score,
      statusTag: statusTag,
    }), { subject: lower, floor: floor, band: "B1", role: "none", iat, exp });
    return new Response(svg, {
      status: 200,
      headers: makeHeaders({
        cacheControl: "public, max-age=30, s-maxage=60",
        floor: floor,
        basis: basis,
        band: "B1",
        role: "none",
        degraded: degraded,
        quarantined: "false",
        digest: await floorDigest(lower, floor, "B1", "none"),
        iat,
        exp,
      }),
    });
  }

  const rawWallet = extractWallet(req && req.url) || "vitalik.eth";
  const lower = rawWallet.toLowerCase();
  const isFounder = lower === FOUNDER_EXCLUDED_ADDRESS;
  const isQuarantined = !isFounder && lower === QUARANTINED_TEST_ADDRESS;

  if (!isFounder && !isQuarantined) {
    try {
      const upstreamUrl = "https://app.tandabill.world/api/badge/" + encodeURIComponent(rawWallet);
      const upstream = await fetch(upstreamUrl, {
        headers: { accept: "image/svg+xml" },
        signal: AbortSignal.timeout(2500),
      });
      if (upstream && upstream.ok) {
        const svg = await upstream.text();
        if (svg.includes("<svg")) {
          const floor = upstream.headers.get("X-TandaHBS-Verified-Floor") || "0.0";
          const basis = upstream.headers.get("X-TandaHBS-Floor-Basis") || "verified";
          const band = upstream.headers.get("X-TandaHBS-Band") || "B1";
          const role = upstream.headers.get("X-TandaHBS-Role") || "none";
          const degraded = upstream.headers.get("X-TandaHBS-Degraded") || "false";
          const quarantined = upstream.headers.get("X-TandaHBS-Quarantined") || "false";
          const digest = upstream.headers.get("X-TandaHBS-Floor-Digest") || (await floorDigest(lower, floor, band, role));
          const spliced = await spliceBadgeJsonLd(svg, { subject: lower, floor: floor, band: band, role: role, iat, exp });
          return new Response(spliced, {
            status: 200,
            headers: makeHeaders({
              cacheControl: degraded === "true" ? "public, max-age=30, s-maxage=60" : "public, max-age=60, s-maxage=300",
              floor: floor,
              basis: basis,
              band: band,
              role: role,
              degraded: degraded,
              quarantined: quarantined,
              digest: digest,
              iat,
              exp,
            }),
          });
        }
      }
    } catch {
      // Deterministic edge fallback below.
    }
  }

  if (isFounder) {
    const svg = await spliceBadgeJsonLd(buildFallbackSvg({
      label: rawWallet,
      subtitle: "Founder Neutrality | Floor 50.0 | B1",
      score: 50,
      statusTag: "STANDING",
    }), { subject: lower, floor: FOUNDER_FLOOR, band: "B1", role: FOUNDER_ROLE, iat, exp });
    return new Response(svg, {
      status: 200,
      headers: makeHeaders({
        cacheControl: "public, max-age=60, s-maxage=300",
        floor: FOUNDER_FLOOR,
        basis: "founder_neutral",
        band: "B1",
        role: FOUNDER_ROLE,
        degraded: "false",
        quarantined: "false",
        digest: await floorDigest(lower, FOUNDER_FLOOR, "B1", FOUNDER_ROLE),
        iat,
        exp,
      }),
    });
  }

  if (isQuarantined) {
    const svg = await spliceBadgeJsonLd(buildFallbackSvg({
      label: rawWallet,
      subtitle: "Behavioral Hold | Floor 0.0 | Review",
      score: 0,
      statusTag: "HOLD",
    }), { subject: lower, floor: "0.0", band: "B1", role: "none", iat, exp });
    return new Response(svg, {
      status: 200,
      headers: makeHeaders({
        cacheControl: "no-store",
        floor: "0.0",
        basis: "quarantined",
        band: "B1",
        role: "none",
        degraded: "false",
        quarantined: "true",
        digest: await floorDigest(lower, "0.0", "B1", "none"),
        iat,
        exp,
      }),
    });
  }

  const isVitalik = lower === "vitalik.eth" || lower === "0xd8da6bf26964af9d7eed9e03e53415d37aa96045";
  const floor = isVitalik ? "59.7" : "45.7";
  const score = isVitalik ? 64 : 50;
  const svg = await spliceBadgeJsonLd(buildFallbackSvg({
    label: rawWallet,
    subtitle: isVitalik ? "Public Wallet | Floor 59.7" : "Starter Standing | Floor 45.7 | $50 Cap",
    score: score,
    statusTag: "STANDING",
  }), { subject: lower, floor: floor, band: "B1", role: "none", iat, exp });
  return new Response(svg, {
    status: 200,
    headers: makeHeaders({
      cacheControl: "public, max-age=30, s-maxage=60",
      floor: floor,
      basis: "degraded",
      band: "B1",
      role: "none",
      degraded: "true",
      quarantined: "false",
      digest: await floorDigest(lower, floor, "B1", "none"),
      iat,
      exp,
    }),
  });
}
