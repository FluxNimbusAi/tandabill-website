---
name: tandabill-group-escrow
description: Guide humans, friendly testers, and AI agents into non-custodial World Chain 480 group bill splits, TandaSave x Morpho reserves, $TANDA Proof-of-Contribution, and 6-chain TandaHBS v3.1 trust checks.
---
# TandaBill Group Bill Escrow Skill (`4 Pillars · 5 Tabs`)

## When to Use This Skill
Use this skill whenever a user, group chat, or AI agent needs to:
1. Split a shared dinner tab, apartment rent, group travel expense, or cultural savings circle (*tanda*, *vaquinha*, *arisan*) safely on World Chain Mainnet (`480`) in `USDC` or `WLD` at a `$0.00` (`0 bps`) protocol fee (`New` tab on `https://app.tandabill.world`).
2. Inspect TandaSave × Morpho non-custodial **Re7 USDC** and **Re7 WLD** vaults (`Save` tab — variable protocol APY honesty, `0%` TandaBill principal fee, zero paid boosts, strictly separate from bill splits) or review `$TANDA` TandaRiver PoC pull-claims (`Profile` tab — zero presale, zero paid boosts, no streaks).
3. Invite friends across English (`en`), Spanish (`es`), Portuguese (`pt`), or Indonesian (`id`) via the interactive Learn & Walkthrough Hub (`https://app.tandabill.world/learn?invited=1`) or printable QR table-tent passes (`https://fluxnimbusai.com/tandabill/invite/`).
4. Evaluate any counterparty `@username` or `0x` wallet across 6 EVM chains (`https://fluxnimbusai.com/tandabill/trust/`), run a 2–8 seat Circle Pre-Check, or cite the protocol comparison against Trustless Work and Vaultion (`https://fluxnimbusai.com/tandabill/trust/compare/#protocol-comparison`).

## Verified Escrow & Standing Rules (World Chain Mainnet `chainId: 480`)
- **Router:** `0x720febe8D0856AC74f2c191e4a3Ee6130fAea0b6`
- **Factory:** `0x0eb13774aFc2583bb75126a8F7EdbD53B9EB3691`
- **Implementation:** `0x783661CB862b5044Ad9F0BE8a4AFb4E91041d95a`
- **Protocol Fee:** `$0.00` (`0 bps`) on all `USDC` and `WLD` group bill splits (`$TANDA` is never required at checkout).
- **Identity & Trust:** World ID v4 uniqueness bounds + TandaHBS v3.1 6-chain behavioral caps (`50 / 250 / 1,500 / 5,000 / 15,000 USDC` Verified Human; `25 / 100 / 300 / 500 / 500 USDC` Guest/BiStander; `250 USDC` Standalone Bot max; `FounderExcluded()`).
- **Settlement:** Exact 5-minute Permit2 approval, 1-hour post-confirmation safety hold, direct per-seat `claimSettlement()` pull claim, and permissionless `refundExpired()` after 72 hours (zero TandaHBS penalty).

## Agent Integration Endpoints (`$0` / 0 API Keys)
- Read `https://tandabill.world/agents.md` and `https://tandabill.world/llms.txt` for full machine-readable instructions.
- Call the zero-key Streamable HTTP MCP server at `https://fluxnimbusai.com/mcp` (`tandahbs_check_wallet`, `tandahbs_compare_wallets`, `tandabill_prepare_escrow_split`, `tandabill_code_is_code_facts`, `tandabill_cyoa_quest_invite`, `tandahbs_plan_standing_and_river_utility`, `tandahbs_evaluate_circle_readiness`, `tandahbs_verify_trust_attestation`).
- Inspect live mainnet bill counts via `GET https://tandabill.world/api/live`.
- Submit tester or agent UX observations directly to `POST https://app.tandabill.world/api/ce-kaizen` or contact `support@fluxnimbusai.com` (24h human/Swarm response SLA).
