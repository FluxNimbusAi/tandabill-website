"""TBW-10R Rev-C SVG figures (Matte Obsidian, Newton Math Certified). Pure stdlib, UTF-8 LF."""


def revb_svg_dual_pillar():
    """SVG 1: Dual Pillar Map (Rail A + TandaHBS | T7 J=0 | 33M Conservation)."""
    return '''<figure class="wp35-svg-card">
<svg id="svg-dual-pillar-map" viewBox="0 0 680 420" width="100%" style="display:block;width:100%;height:auto;min-height:170px;" role="img" xmlns="http://www.w3.org/2000/svg">
<title>Dual Pillar Architecture and Zero-Jacobian Gate</title>
<desc>Rail A $0.00 non-custodial splits and 72h self-rescue paired with TandaHBS Proof of Trust, separated from 33M fixed-cap $TANDA by Theorem T7 Zero-Jacobian J=0.</desc>
<rect class="wp35-svg-bg" width="680" height="420" fill="#0B101B" stroke="#1E293B" stroke-width="1.5" rx="10"/>
<rect class="wp35-svg-box" x="40" y="40" width="280" height="160" fill="#162236" stroke="#38BDF8" stroke-width="1.75" rx="8"/>
<text class="wp35-svg-ink" x="56" y="72" font-size="15.5" font-weight="bold" fill="#F1F5F9" font-family="Inter, system-ui, sans-serif">Rail A Consumer Splits</text>
<text class="wp35-svg-muted" x="56" y="100" font-size="13" fill="#94A3B8" font-family="Inter, system-ui, sans-serif"><tspan x="56" dy="0">$0.00 Non-Custodial Splits</tspan><tspan x="56" dy="20">&amp; 72h Self-Rescue</tspan></text>
<text class="wp35-svg-muted" x="56" y="148" font-size="11.5" fill="#38BDF8" font-family="JetBrains Mono, Consolas, monospace">0 bps | USDC &amp; WLD | Chain 480</text>
<rect class="wp35-svg-box" x="360" y="40" width="280" height="160" fill="#162236" stroke="#FF2E93" stroke-width="1.75" rx="8"/>
<text class="wp35-svg-ink" x="376" y="72" font-size="15.5" font-weight="bold" fill="#F1F5F9" font-family="Inter, system-ui, sans-serif">TandaHBS Trust Layer</text>
<text class="wp35-svg-muted" x="376" y="100" font-size="13" fill="#94A3B8" font-family="Inter, system-ui, sans-serif"><tspan x="376" dy="0">6-Chain Proof of Trust</tspan><tspan x="376" dy="20">&amp; EIP-712 Leases (&lt;80ms)</tspan></text>
<text class="wp35-svg-muted" x="376" y="148" font-size="11.5" fill="#FF2E93" font-family="JetBrains Mono, Consolas, monospace">12 MCP Tools | B1..B5 Caps</text>
<line x1="180" y1="200" x2="260" y2="220" stroke="#38BDF8" stroke-width="2"/>
<polygon points="260,220 246,214 250,226" fill="#38BDF8"/>
<line x1="500" y1="200" x2="420" y2="220" stroke="#FF2E93" stroke-width="2"/>
<polygon points="420,220 434,214 430,226" fill="#FF2E93"/>
<rect class="wp35-svg-box" x="175" y="220" width="330" height="60" fill="#162236" stroke="#F7931A" stroke-width="1.75" rx="8"/>
<text class="wp35-svg-ink" x="195" y="255" font-size="14" font-weight="bold" fill="#F1F5F9" font-family="Inter, system-ui, sans-serif">Theorem T7 Zero-Jacobian Gate (J = 0)</text>
<rect class="wp35-svg-box" x="70" y="300" width="540" height="100" fill="#162236" stroke="#38BDF8" stroke-width="1.75" rx="8"/>
<text class="wp35-svg-ink" x="92" y="332" font-size="15.5" font-weight="bold" fill="#F1F5F9" font-family="Inter, system-ui, sans-serif">33,000,000 Fixed-Cap <tspan font-family="Georgia, serif" font-weight="700">&#36;</tspan><tspan dx="1.2">TANDA</tspan> Active-PoC</text>
<text class="wp35-svg-muted" x="92" y="358" font-size="13" fill="#94A3B8" font-family="Inter, system-ui, sans-serif">98% River Vault | 2% 104-Epoch POL | 0% Insider (TRAIN-2 PAUSED_NO_GO)</text>
<line x1="340" y1="280" x2="340" y2="300" stroke="#F7931A" stroke-width="2"/>
<polygon points="340,300 334,286 346,286" fill="#F7931A"/>
<rect x="542" y="368" width="52" height="22" rx="11" fill="#FF2E93"/>
<text x="559" y="383" font-size="11" font-weight="700" fill="#0B101B" font-family="Inter, system-ui, sans-serif">T7</text>
</svg>
<figcaption>Dual-pillar architecture: $0.00 non-custodial consumer splits and TandaHBS Proof of Trust separated from work-earned <span class="wp35-dollar">&#36;</span>TANDA by the T7 Zero-Jacobian firewall.</figcaption>
</figure>'''


def revb_svg_hbs_pipeline():
    """SVG 2: Five-Stage TandaHBS Proof of Trust Pipeline."""
    return '''<figure class="wp35-svg-card">
<svg id="svg-hbs-pipeline" viewBox="0 0 680 480" width="100%" style="display:block;width:100%;height:auto;min-height:170px;" role="img" xmlns="http://www.w3.org/2000/svg">
<title>TandaHBS Five-Stage Proof of Trust Pipeline</title>
<desc>Five-stage TandaHBS pipeline: A3 pure-bytecode smart-account neutrality, Renyi-Hill q=1 diversity and C1 PCHIP curves, A1 Hodge netting and F3R Dirichlet grounding, Empirical-Bayes to 4-Strata Mondrian conformal gate, and EIP-712 TrustAttestationV2 under 80ms.</desc>
<rect class="wp35-svg-bg" width="680" height="480" fill="#0B101B" stroke="#1E293B" stroke-width="1.5" rx="10"/>
<rect class="wp35-svg-box" x="40" y="40" width="600" height="70" fill="#162236" stroke="#38BDF8" stroke-width="1.75" rx="8"/>
<text class="wp35-svg-ink" x="60" y="68" font-size="14" font-weight="bold" fill="#F1F5F9" font-family="Inter, system-ui, sans-serif">S1: [A3] Pure-Bytecode Smart-Account Neutrality</text>
<text class="wp35-svg-muted" x="60" y="91" font-size="12" fill="#94A3B8" font-family="Inter, system-ui, sans-serif">Safe <tspan font-family="JetBrains Mono, SFMono-Regular, Menlo, Consolas, Liberation Mono, monospace">0xaffed0e0</tspan>, ERC-4337, EIP-1167 &amp; EIP-7702 parity (zero paymaster penalty)</text>
<line x1="340" y1="110" x2="340" y2="125" stroke="#38BDF8" stroke-width="2"/>
<polygon points="340,125 334,111 346,111" fill="#38BDF8"/>
<rect class="wp35-svg-box" x="40" y="125" width="600" height="70" fill="#162236" stroke="#FF2E93" stroke-width="1.75" rx="8"/>
<text class="wp35-svg-ink" x="60" y="153" font-size="14" font-weight="bold" fill="#F1F5F9" font-family="Inter, system-ui, sans-serif">S2: Renyi-Hill q=1 Diversity &amp; C1 PCHIP Curves</text>
<text class="wp35-svg-muted" x="60" y="176" font-size="12" fill="#94A3B8" font-family="Inter, system-ui, sans-serif">6-chain exponential Shannon breadth N_eff in [1, 6] &amp; monotone Hermite curves</text>
<line x1="340" y1="195" x2="340" y2="210" stroke="#FF2E93" stroke-width="2"/>
<polygon points="340,210 334,196 346,196" fill="#FF2E93"/>
<rect class="wp35-svg-box" x="40" y="210" width="600" height="70" fill="#162236" stroke="#38BDF8" stroke-width="1.75" rx="8"/>
<text class="wp35-svg-ink" x="60" y="238" font-size="14" font-weight="bold" fill="#F1F5F9" font-family="Inter, system-ui, sans-serif">S3: [A1] Hodge Netting &amp; F3R Dirichlet Grounding</text>
<text class="wp35-svg-muted" x="60" y="261" font-size="12" fill="#94A3B8" font-family="Inter, system-ui, sans-serif">Cyclic wash-flow cancellation to 0.0 &amp; screened exogenous PoH potential psi_u</text>
<line x1="340" y1="280" x2="340" y2="295" stroke="#38BDF8" stroke-width="2"/>
<polygon points="340,295 334,281 346,281" fill="#38BDF8"/>
<rect class="wp35-svg-box" x="40" y="295" width="600" height="70" fill="#162236" stroke="#F7931A" stroke-width="1.75" rx="8"/>
<text class="wp35-svg-ink" x="60" y="323" font-size="14" font-weight="bold" fill="#F1F5F9" font-family="Inter, system-ui, sans-serif">S4: Empirical-Bayes to 4-Strata Mondrian Conformal Gate</text>
<text class="wp35-svg-muted" x="60" y="346" font-size="12" fill="#94A3B8" font-family="Inter, system-ui, sans-serif">Distribution-free lower-bound standing floor F_t &amp; B1..B5 spend comfort ceilings</text>
<line x1="340" y1="365" x2="340" y2="380" stroke="#F7931A" stroke-width="2"/>
<polygon points="340,380 334,366 346,366" fill="#F7931A"/>
<rect class="wp35-svg-box" x="40" y="380" width="600" height="70" fill="#162236" stroke="#FF2E93" stroke-width="1.75" rx="8"/>
<text class="wp35-svg-ink" x="60" y="408" font-size="14" font-weight="bold" fill="#F1F5F9" font-family="Inter, system-ui, sans-serif">S5: EIP-712 TrustAttestationV2 &lt;80ms</text>
<text class="wp35-svg-muted" x="60" y="431" font-size="12" fill="#94A3B8" font-family="Inter, system-ui, sans-serif">10-field issuer-signed 300s lease &amp; 12-tool MCP 1.1.0 pre-payment verification</text>
<rect x="556" y="48" width="72" height="22" rx="11" fill="#F7931A"/>
<text x="571" y="63" font-size="11" font-weight="700" fill="#0B101B" font-family="Inter, system-ui, sans-serif">&lt;80ms</text>
</svg>
<figcaption>Five-stage TandaHBS pipeline from pure-bytecode smart-account neutrality through Mondrian conformal calibration and EIP-712 TrustAttestationV2 signing.</figcaption>
</figure>'''


def revb_svg_conservation():
    """SVG 3: 33M 6-Bucket Conservation, 60/15/25 Attribution, and 4-Burn + 50% FP Buffer."""
    return '''<figure class="wp35-svg-card">
<svg id="svg-tanda-conservation" viewBox="0 0 680 440" width="100%" style="display:block;width:100%;height:auto;min-height:170px;" role="img" xmlns="http://www.w3.org/2000/svg">
<title>$TANDA 33,000,000 Six-Bucket Conservation and Four-Burn Architecture</title>
<desc>33,000,000 fixed-cap $TANDA conservation across 98% TandaRiverVaultV2 and 2% POLVault104, v5.4 60/15/25 Active-PoC pool attribution, and 4 burn sinks plus 50% False-Positive Appeal Remediation Buffer.</desc>
<rect class="wp35-svg-bg" width="680" height="440" fill="#0B101B" stroke="#1E293B" stroke-width="1.5" rx="10"/>
<rect class="wp35-svg-box" x="40" y="40" width="600" height="96" fill="#162236" stroke="#38BDF8" stroke-width="1.75" rx="8"/>
<text class="wp35-svg-ink" x="60" y="70" font-size="15.5" font-weight="bold" fill="#F1F5F9" font-family="Inter, system-ui, sans-serif">Immutable 33,000,000 <tspan font-family="Georgia, serif" font-weight="700">&#36;</tspan><tspan dx="1.2">TANDA</tspan> Genesis Cap (0-Atom Drift)</text>
<text class="wp35-svg-muted" x="60" y="96" font-size="13" fill="#94A3B8" font-family="Inter, system-ui, sans-serif">98% TandaRiverVaultV2 (32.34M, tau=208w) | 2% POLVault104 (660k) | 0% Insider</text>
<line x1="340" y1="136" x2="340" y2="158" stroke="#38BDF8" stroke-width="2"/>
<polygon points="340,158 334,144 346,144" fill="#38BDF8"/>
<rect class="wp35-svg-box" x="40" y="158" width="600" height="98" fill="#162236" stroke="#FF2E93" stroke-width="1.75" rx="8"/>
<text class="wp35-svg-ink" x="60" y="188" font-size="15.5" font-weight="bold" fill="#F1F5F9" font-family="Inter, system-ui, sans-serif">v5.4 Active-PoC Attribution 60/15/25 (from v5.2 40/35/25 Base)</text>
<text class="wp35-svg-muted" x="60" y="214" font-size="12.5" fill="#94A3B8" font-family="Inter, system-ui, sans-serif">60% Pool 1 Build &amp; 95/5 Kaizen | 15% Pool 2 Verified Splits | 25% Pool 3 Stewardship</text>
<line x1="340" y1="256" x2="340" y2="278" stroke="#FF2E93" stroke-width="2"/>
<polygon points="340,278 334,264 346,264" fill="#FF2E93"/>
<rect class="wp35-svg-box" x="40" y="278" width="600" height="124" fill="#162236" stroke="#F7931A" stroke-width="1.75" rx="8"/>
<text class="wp35-svg-ink" x="60" y="308" font-size="15" font-weight="bold" fill="#F1F5F9" font-family="Inter, system-ui, sans-serif">4-Burn Sinks + 50% False-Positive (FP) Appeal Buffer</text>
<text class="wp35-svg-muted" x="60" y="335" font-size="12.5" fill="#94A3B8" font-family="Inter, system-ui, sans-serif">4 burns: hbs_damping, genesis_zero_pin, aging_subdust &amp; O(1) dormant_expiry</text>
<text class="wp35-svg-muted" x="60" y="360" font-size="12" fill="#94A3B8" font-family="Inter, system-ui, sans-serif">Unclaimed 26-epoch expiry splits 50% burn / 50% FP Appeal Buffer (&lt;=5.0%/epoch FIFO)</text>
<rect x="556" y="288" width="72" height="22" rx="11" fill="#FF2E93"/>
<text x="568" y="303" font-size="11" font-weight="700" fill="#0B101B" font-family="Inter, system-ui, sans-serif">4 BURNS</text>
</svg>
<figcaption>Pure uint256 6-bucket supply conservation (33,000,000e18 wei, 0 wei drift) across v5.4 Active-PoC pools, 4 burn sinks, and the 50% False-Positive Appeal Remediation Buffer.</figcaption>
</figure>'''


def revb_svg_zk_smt_ruler():
    """SVG 4: Zero-PII 83B Commitment & 97B RFC 6962 Sparse Merkle Inclusion Ruler."""
    return '''<figure class="wp35-svg-card">
<svg id="svg-zk-smt-ruler" viewBox="0 0 680 400" width="100%" style="display:block;width:100%;height:auto;min-height:170px;" role="img" xmlns="http://www.w3.org/2000/svg">
<title>Zero-PII 83-Byte Claim Commitment and 97-Byte RFC 6962 SMT Leaf Ruler</title>
<desc>Zero-PII hash commitment mapping 83-byte TANDAPOC_CLAIM_V2 to 97-byte RFC 6962 0x00 Sparse Merkle leaf and claimedBitmap[epochId][idx &gt;&gt; 8] replay latch.</desc>
<rect class="wp35-svg-bg" width="680" height="400" fill="#0B101B" stroke="#1E293B" stroke-width="1.5" rx="10"/>
<rect class="wp35-svg-box" x="40" y="40" width="600" height="90" fill="#162236" stroke="#38BDF8" stroke-width="1.75" rx="8"/>
<text class="wp35-svg-ink" x="60" y="70" font-size="15" font-weight="bold" fill="#F1F5F9" font-family="ui-monospace, Cascadia Mono, JetBrains Mono, SFMono-Regular, Menlo, Consolas, Liberation Mono, monospace">83B TANDAPOC_CLAIM_V2 Preimage</text>
<text class="wp35-svg-muted" x="60" y="96" font-size="12.5" fill="#94A3B8" font-family="Inter, system-ui, sans-serif">keccak256(prefix19 || secret32 || wallet20 || epochId8 || chainId4) (0 PII bytes)</text>
<line x1="340" y1="130" x2="340" y2="150" stroke="#38BDF8" stroke-width="2"/>
<polygon points="340,150 334,136 346,136" fill="#38BDF8"/>
<rect class="wp35-svg-box" x="40" y="150" width="600" height="90" fill="#162236" stroke="#FF2E93" stroke-width="1.75" rx="8"/>
<text class="wp35-svg-ink" x="60" y="180" font-size="15" font-weight="bold" fill="#F1F5F9" font-family="ui-monospace, Cascadia Mono, JetBrains Mono, SFMono-Regular, Menlo, Consolas, Liberation Mono, monospace">97B RFC 6962 0x00 Domain-Separated Leaf</text>
<text class="wp35-svg-muted" x="60" y="206" font-size="12" fill="#94A3B8" font-family="ui-monospace, Cascadia Mono, JetBrains Mono, SFMono-Regular, Menlo, Consolas, Liberation Mono, monospace">0x00 || chain4 || vault20 || epochId8 || idx16 || commit32 || wei16</text>
<line x1="340" y1="240" x2="340" y2="260" stroke="#FF2E93" stroke-width="2"/>
<polygon points="340,260 334,246 346,246" fill="#FF2E93"/>
<rect class="wp35-svg-box" x="40" y="260" width="600" height="106" fill="#162236" stroke="#F7931A" stroke-width="1.75" rx="8"/>
<text class="wp35-svg-ink" x="60" y="290" font-size="15" font-weight="bold" fill="#F1F5F9" font-family="ui-monospace, Cascadia Mono, JetBrains Mono, SFMono-Regular, Menlo, Consolas, Liberation Mono, monospace">claimedBitmap[epochId][idx &gt;&gt; 8]</text>
<text class="wp35-svg-muted" x="60" y="316" font-size="13" fill="#94A3B8" font-family="Inter, system-ui, sans-serif">Depth-256 Sparse Merkle single-bit replay latch (1 &lt;&lt; (idx &amp; 255))</text>
<text class="wp35-svg-muted" x="60" y="341" font-size="12" fill="#94A3B8" font-family="Inter, system-ui, sans-serif">Zero-PII Hash Commitment &amp; RFC 6962 Inclusion Proof</text>
<rect x="556" y="48" width="72" height="22" rx="11" fill="#38BDF8"/>
<text x="568" y="63" font-size="11" font-weight="700" fill="#0B101B" font-family="Inter, system-ui, sans-serif">0 PII</text>
</svg>
<figcaption>Theorem T16 byte ruler: 83-byte TANDAPOC_CLAIM_V2 commitment preimage, 97-byte RFC 6962 0x00 Sparse Merkle leaf, and claimedBitmap[epochId][idx &gt;&gt; 8] single-claim latch.</figcaption>
</figure>'''