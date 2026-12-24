# Agent Authentication & Verification Guide (`tandabill.world`)

TandaBill public web pages, Chain-480 proof feeds, 6-chain TandaHBS standing checks, and the companion Streamable HTTP MCP 1.1.0 server operate **keylessly** with zero API keys, zero accounts, and zero paywalls.

## 1. Keyless Read-Only Access (`schemes: ["none"]`)

- **Web & Markdown Negotiation:** Request `Accept: text/markdown` on `/`, `/trust/`, `/proofs/`, `/invite/`, `/learn/`, `/whitepaper/#part-2-tandahbs-proof-of-trust`, `/whitepaper/`, `/whitepaper/#part-2-tandahbs-proof-of-trust`, or `/v3-flagship/` (`Vary: Accept`).
- **Live Chain-480 Ledger Feed:** `GET https://tandabill.world/api/live` (public JSON, zero auth).
- **6-Chain TandaHBS Standing Check:** `GET https://app.tandabill.world/api/hbs-standing?address=<@handle_or_0x>` (public JSON, zero auth).
- **Portable SVG Standing Shield:** `GET https://app.tandabill.world/api/badge/<@handle_or_0x>` (`380x88` SVG with `X-TandaHBS-Verified-Floor` header).
- **Streamable HTTP MCP 1.1.0:** `POST https://fluxnimbusai.com/mcp` (JSON-RPC 2.0, zero API keys, 12 zero-key behavioral analytics, circle readiness, attestation verification, and split preparation tools).

## 2. Cryptographic Pre-Payment Verification (`x402` & EIP-712 v4)

For automated agents verifying signed capacity leases before settling a split:

- **Endpoint:** `POST https://app.tandabill.world/api/verify-receipt`
- **Protocol:** `tandahbs-eip712-attestation/v4` bound to World Chain Mainnet (`chainId: 480`).
- **Verification Scope:** Validates canonical digest, chain binding, expiry TTL, oracle seal, and non-quarantined standing (`0/100` veto blocks escrow).
- **Custody Model:** Non-custodial per-bill lockboxes. Protocol verification never takes custody of funds and never exposes private scoring weights.

## 3. Consumer Escrow Signatures (Human Wallet Actions)

- Human participants sign exact-share 5-minute (`300s`) Permit2 authorizations directly in World App or an EIP-1193 wallet at `https://app.tandabill.world/create`.
- Protocol fee is `$0.00` (`0 bps`) in `USDC` and `WLD`, with direct `claimSettlement()` pull payouts and unpausable 72-hour `refundExpired()` self-rescue (zero standing penalty).

## 4. Machine-Readable Indexes

- **A2A Agent Card:** `https://tandabill.world/.well-known/agent.json`
- **ARD v0.91:** `https://tandabill.world/.well-known/ard.json`
- **AI Catalog:** `https://tandabill.world/.well-known/ai-catalog.json`
- **Pricing Policy:** `https://tandabill.world/pricing.md`
- **Support:** `mailto:tandabill-support@agentmail.to`
