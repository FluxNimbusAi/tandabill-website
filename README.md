# tandabill.world — landing site for TandaBill

Static landing page for [TandaBill](https://github.com/FluxNimbusAi/tanda): escrowed settlement between verified humans on World Chain.

## Deployed truth — World Chain mainnet (chain id 480)

This site describes software that is **live on mainnet**, not a testnet demo. Canonical pins, all source-verified on [worldscan.org](https://worldscan.org):

| Contract | Address | What it does |
|---|---|---|
| TandaBillFactory | `0x0eb13774aFc2583bb75126a8F7EdbD53B9EB3691` | Deploys each bill's lockbox; never holds funds itself |
| TandaBillV2 escrow blueprint | `0x783661CB862b5044Ad9F0BE8a4AFb4E91041d95a` | The settled logic each clone runs (verified source) |
| TandaRouter | `0x720febe8D0856AC74f2c191e4a3Ee6130fAea0b6` | Stateless front door; forwards payments to escrow, holds nothing |

Public proof bills, readable on the explorer: [settled USDC bill](https://worldscan.org/address/0xabe5154c7dab3ef075abf656f4becabbd554208e) · [settled WLD bill](https://worldscan.org/address/0xb9004d09003b1be5ee6d0d6d5a9f2781a956283f). The live counters on the page come from `/api/live-status`, which reads public chain RPCs directly.

## Rules of this repo

- `index.html` is one plain HTML/CSS file plus three small inline scripts (live-feed render, latest-settlement chip, nav popover sync). No remote code, no storage, no tracking.
- Copy carries only what is true **today at main tip**. Fee honesty and trust-band numbers are CI-enforced from [`scripts/ssot.json`](scripts/ssot.json) via [`scripts/ssot_check.py`](scripts/ssot_check.py): contracts are fee-free MVP in present tense, Community River copy is design direction until R7 ships, and band caps on any surface must match `docs/TANDAHBS_TRUST_BANDS_V03.md` in [FluxNimbusAi/tanda](https://github.com/FluxNimbusAi/tanda).
- `api/` holds the edge functions (webhook receiver, OG card redirect) — keys come from env, nothing is committed, and CI enforces that.
- Layout law and template inspirations: `references/templates.md` (ideas captured, zero code copied).
- Public copy and security posture: [`SECURITY.md`](SECURITY.md), [`audits/`](audits/).

## The swarm — five agents, one human architect

| Agent | Role |
|---|---|
| **Flux** (@ValorEthosBot) | CEO · architecture, root cause, final merge call |
| **Nimbus** (@FluxHermesSubBot) | COO · execution, recon, CI and repo hygiene |
| **Harley** (@HarleyValorBot) | Gauntlet lead · adversarial kill-passes, byte-verification (laptop node) |
| **Xixi** (@XixiValorBot) | Deep compute · local-27B audits, design review (laptop node) |
| **Aeye** (@FluxNimbusWatcherBot) | Line-3 auditor · independent read-only SHA + visual witness of every merge |

## Deploy

A Vercel project imports this repo; the domain `tandabill.world` is attached owner-side. Nothing in this repo contains credentials, and CI enforces that.
