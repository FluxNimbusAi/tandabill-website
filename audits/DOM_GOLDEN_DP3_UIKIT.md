# DOM GOLDEN DP3 — top bar rhythm

```html
BEFORE (header + hero)
<header class="site">
  <a class="wordmark" href="/" aria-label="TandaBill home">Tanda<b>Bill</b></a>
  <nav class="top" aria-label="Primary">
    <a href="#how">How it settles</a>
    <a href="#features">In the app</a>
    <a href="#mechanics">Mechanics</a>
    <a href="#truth">What's true</a>
    <a href="https://app.tandabill.world" data-testid="nav-app">Live App</a>
    <a href="https://github.com/FluxNimbusAi/tanda">GitHub</a>
  </nav>

<section>
  <span class="tag">World Chain · Sepolia testnet</span>
  <h1>Trade settlement that holds both sides to the proof.</h1>
  <p class="lead">TandaBill turns a bilateral deal — an invoice, a service, an escrowed promise — into a contract both parties settle with receipts, not trust. <b>Splitwise can't prove your counterparty is a human, and a chat IOU can't move money. TandaBill escrows the money first and releases it only on receipts.</b></p>
  <a class="cta" href="https://app.tandabill.world" data-testid="launch-app">Launch the app →</a>
  <a class="cta" href="https://github.com/FluxNimbusAi/tanda" data-testid="read-contracts" style="background:transparent;color:var(--ink);border:1px solid var(--muted)">Read the contracts →</a>

```

```html
AFTER (header + hero)
<header class="site">
  <a class="wordmark" href="/" aria-label="TandaBill home">Tanda<b>Bill</b></a>
  <nav class="top" aria-label="Primary">
    <a href="#how">How it settles</a>
    <a href="#features">In the app</a>
    <a href="#mechanics">Mechanics</a>
    <a href="#truth">What's true</a>
    <a href="https://app.tandabill.world" data-testid="launch-app" class="cta cta--pill">Launch the app →</a>
    <a href="https://github.com/FluxNimbusAi/tanda">GitHub</a>
  </nav>

<section>
  <span class="tag">World Chain · Sepolia testnet</span>
  <h1>Trade settlement that holds both sides to the proof.</h1>
  <p class="lead">TandaBill turns a bilateral deal — an invoice, a service, an escrowed promise — into a contract both parties settle with receipts, not trust. <b>Splitwise can't prove your counterparty is a human, and a chat IOU can't move money. TandaBill escrows the money first and releases it only on receipts.</b></p>
  <p class="lead-cta"><a class="cta" href="https://app.tandabill.world" data-testid="launch-app-secondary">Open the app again →</a></p>
  <a class="cta" href="https://github.com/FluxNimbusAi/tanda" data-testid="read-contracts" style="background:transparent;color:var(--ink);border:1px solid var(--muted)">Read the contracts →</a>

```
