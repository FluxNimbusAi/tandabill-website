# TandaBill Pricing & Zero-Fee Separation (`tandabill.world`)

TandaBill separates everyday group bill settlement from speculative tokens. Consumer escrow checkout costs `$0.00` today and never requires holding `$TANDA`.

## Fee Schedule

| Surface | Cost / Protocol Fee | Notes |
| :--- | :--- | :--- |
| **TandaBill Group Split Checkout (`USDC` / `WLD`)** | `$0.00` (`0 bps`) | World Chain Mainnet (`480`); isolated per-bill escrow; direct `claimSettlement()` pull payouts; unpausable 72-hour `refundExpired()` self-rescue with zero standing penalty. |
| **TandaHBS v5.4.1 6-Chain Standing Checks** | `$0.00` (keyless) | Zero API keys across `480`, `1`, `8453`, `42161`, `10`, and `137`; portable `380x88` SVG shields at `/api/badge/<wallet>`. |
| **TandaSave x Morpho Non-Custodial Reserves** | `0%` TandaBill principal fee | Variable on-chain protocol reserve rate on Re7 `USDC` and Re7 `WLD` vaults (never guaranteed; isolated from `$0.00` splits). |
| **Streamable HTTP MCP 1.1.0 (`fluxnimbusai.com/mcp`)** | `$0.00` (keyless) | 12 zero-key behavioral analytics, circle readiness, attestation verification, and split preparation tools. |
| **`$TANDA` Community River (`Phase 2`)** | `0` presale / `0` paid boosts | Proposed `33,000,000` fixed cap (`40%` Kaizen, `35%` Diverse Escrow, `25%` TandaSave, `0%` Founder via `FounderExcluded()`). Currently `TRAIN-2 PAUSED_NO_GO` (`$0` extractable market value today). |

## What Users Never Pay

- Zero subscription paywalls for consumer group splits.
- Zero paid boosts to raise TandaHBS standing.
- Zero penalty fee when exercising 72-hour `refundExpired()` self-rescue.
- Zero network fees added by TandaBill (standard World Chain L2 network fees apply when signing directly outside sponsored app flows).

## Reference Links

- **Consumer Home:** `https://tandabill.world/`
- **Live Mini App:** `https://app.tandabill.world/`
- **Agent Authentication Guide:** `https://tandabill.world/auth.md`
- **Whitepaper v3.6 (Unified Monograph & 2027 Edition):** `https://tandabill.world/whitepaper/`
- **Support:** `mailto:tandabill-support@agentmail.to`
