# tandabill.world — landing site for TandaBill

Static, zero-framework landing page for [TandaBill](https://github.com/FluxNimbusAi/tanda): escrowed settlement between verified humans on World Chain.

## Rules of this repo

- The page itself is plain HTML/CSS — no client JS, no remotely loaded fonts or assets. Single file: `index.html`.
- Copy carries only what is true **today** (currently: World Chain Sepolia testnet, verified contracts, reproducible loop proofs). No mainnet or token claims.
- `api/` holds one server-side edge function (inbound webhook receiver, key from env — nothing committed).
- Layout law and template inspirations: `references/templates.md` (ideas captured, zero code copied).
- Public copy and security posture: [`SECURITY.md`](SECURITY.md), [`audits/`](audits/).

## Deploy

A Vercel project imports this repo; the domain `tandabill.world` is attached owner-side. Nothing in this repo contains credentials, and CI enforces that.
