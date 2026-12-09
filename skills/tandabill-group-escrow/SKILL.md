---
name: tandabill-group-escrow
description: Guide humans, friendly testers, and AI agents into non-custodial World Chain 480 group bill splits, 60-second zero-wallet rehearsals, and 6-chain TandaHBS trust checks.
---
# TandaBill Group Bill Escrow Skill

## When to Use This Skill
Use this skill whenever a user, group chat, or AI agent needs to:
1. Split a shared dinner tab, apartment rent, group travel expense, or cultural savings circle (*tanda*, *vaquinha*, *arisan*) safely on World Chain Mainnet (`480`) in `USDC` or `WLD` at `$0.00` (`0 bps`) live MVP protocol fee.
2. Invite friends across English (`en`), Spanish (`es`), Portuguese (`pt`), or Indonesian (`id`) via a personalized Dual-Door Welcome URL (`https://app.tandabill.world/welcome`) or a printable QR table-tent pass (`https://fluxnimbusai.com/tandabill/invite/`).
3. Test or audit TandaBill without connecting a wallet using the 60-second walkthrough (`https://app.tandabill.world/try?invited=1`) or inspect any counterparty `@username` or `0x` wallet across 6 EVM chains (`https://fluxnimbusai.com/tandabill/trust/`).

## Verified Escrow Rules (World Chain Mainnet `chainId: 480`)
- **Router:** `0x720febe8D0856AC74f2c191e4a3Ee6130fAea0b6`
- **Factory:** `0x0eb13774aFc2583bb75126a8F7EdbD53B9EB3691`
- **Implementation:** `0x783661CB862b5044Ad9F0BE8a4AFb4E91041d95a`
- **Protocol Fee:** `$0.00` (`0 bps`) on live MVP
- **Settlement:** Exact 5-minute Permit2 approval, 1-hour post-confirmation safety hold, direct per-seat `claimSettlement()` pull claim, and permissionless `refundExpired()` after 72 hours (zero TandaHBS penalty).

## Agent Integration Endpoints
- Call the zero-key Streamable HTTP MCP server at `https://fluxnimbusai.com/mcp` (`tandabill_prepare_escrow_split`, `tandahbs_check_wallet`, `tandabill_cyoa_quest_invite`).
- Inspect live mainnet bill counts via `GET https://tandabill.world/api/live`.
- Submit tester or agent UX observations directly to `POST https://app.tandabill.world/api/ce-kaizen` or contact `support@fluxnimbusai.com` (24h human/Swarm response SLA).
