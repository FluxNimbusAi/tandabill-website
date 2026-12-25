# -*- coding: utf-8 -*-
"""TBW-10R Rev-B SVG figures (Matte Obsidian). Pure stdlib, UTF-8 LF."""


def revb_svg_dual_pillar() -> str:
    """Dual Pillar Map: Rail A + TandaHBS | T7 J=0 | 33M allocation."""
    return '''<figure class="wp35-svg-card">
<svg id="svg-dual-pillar-map" viewBox="0 0 680 420" width="100%" style="display:block;width:100%;height:auto;min-height:170px;" role="img" xmlns="http://www.w3.org/2000/svg">
<title>Dual Pillar Map</title>
<desc>Rail A infrastructure and TandaHBS trust layer with T7 verification and 33M token allocation split.</desc>
<rect class="wp35-svg-bg" width="680" height="420" fill="#0B101B" stroke="#1E293B" stroke-width="1.5" rx="10"/>
<rect class="wp35-svg-box" x="40" y="40" width="280" height="160" fill="#162236" stroke="#38BDF8" stroke-width="1.75" rx="8"/>
<text class="wp35-svg-ink" x="60" y="70" font-size="16" font-weight="bold" fill="#F1F5F9" font-family="Inter, system-ui, sans-serif">Rail A Infrastructure</text>
<text class="wp35-svg-muted" x="60" y="95" font-size="14" fill="#94A3B8" font-family="Inter, system-ui, sans-serif">$0 Cost 72h Deployment</text>
<rect class="wp35-svg-box" x="360" y="40" width="280" height="160" fill="#162236" stroke="#FF2E93" stroke-width="1.75" rx="8"/>
<text class="wp35-svg-ink" x="380" y="70" font-size="16" font-weight="bold" fill="#F1F5F9" font-family="Inter, system-ui, sans-serif">TandaHBS Trust Layer</text>
<text class="wp35-svg-muted" x="380" y="95" font-size="14" fill="#94A3B8" font-family="Inter, system-ui, sans-serif">Human Behavior Score Protocol</text>
<line x1="180" y1="200" x2="260" y2="220" stroke="#38BDF8" stroke-width="2"/>
<polygon points="260,220 246,214 250,226" fill="#38BDF8"/>
<line x1="500" y1="200" x2="420" y2="220" stroke="#FF2E93" stroke-width="2"/>
<polygon points="420,220 434,214 430,226" fill="#FF2E93"/>
<rect class="wp35-svg-box" x="200" y="220" width="280" height="60" fill="#162236" stroke="#F7931A" stroke-width="1.75" rx="8"/>
<text class="wp35-svg-ink" x="220" y="250" font-size="14" font-weight="bold" fill="#F1F5F9" font-family="Inter, system-ui, sans-serif">T7 Verification J=0</text>
<rect class="wp35-svg-box" x="100" y="300" width="480" height="100" fill="#162236" stroke="#38BDF8" stroke-width="1.75" rx="8"/>
<text class="wp35-svg-ink" x="200" y="330" font-size="16" font-weight="bold" fill="#F1F5F9" font-family="Inter, system-ui, sans-serif">33M Token Allocation</text>
<text class="wp35-svg-muted" x="200" y="355" font-size="14" fill="#94A3B8" font-family="Inter, system-ui, sans-serif">98% River | 2% POL | 0% Insider (TRAIN-2 PAUSED_NO_GO)</text>
<line x1="340" y1="280" x2="340" y2="300" stroke="#F7931A" stroke-width="2"/>
<polygon points="340,300 334,286 346,286" fill="#F7931A"/>
<rect x="520" y="368" width="52" height="22" rx="11" fill="#FF2E93"/>
<text x="531" y="384" font-size="11" font-weight="700" fill="#0B101B" font-family="Inter, system-ui, sans-serif">T7</text>
</svg>
<figcaption>Dual Pillar architecture with T7 verification gate and 33M token distribution model.</figcaption>
</figure>'''


def revb_svg_hbs_pipeline() -> str:
    """HBS Pipeline: S1 ABI through S5 EIP-712."""
    return '''<figure class="wp35-svg-card">
<svg id="svg-hbs-pipeline" viewBox="0 0 680 480" width="100%" style="display:block;width:100%;height:auto;min-height:170px;" role="img" xmlns="http://www.w3.org/2000/svg">
<title>HBS Pipeline</title>
<desc>Five-stage Human Behavior Score pipeline from ABI encoding to EIP-712 v4 signature under 80ms.</desc>
<rect class="wp35-svg-bg" width="680" height="480" fill="#0B101B" stroke="#1E293B" stroke-width="1.5" rx="10"/>
<rect class="wp35-svg-box" x="40" y="40" width="600" height="70" fill="#162236" stroke="#38BDF8" stroke-width="1.75" rx="8"/>
<text class="wp35-svg-ink" x="60" y="70" font-size="14" font-weight="bold" fill="#F1F5F9" font-family="Inter, system-ui, sans-serif">S1 [A3] ABI Encoding</text>
<text class="wp35-svg-muted" x="60" y="92" font-size="12" fill="#94A3B8" font-family="Inter, system-ui, sans-serif">Standardized input serialization</text>
<line x1="340" y1="110" x2="340" y2="125" stroke="#38BDF8" stroke-width="2"/>
<polygon points="340,125 334,111 346,111" fill="#38BDF8"/>
<rect class="wp35-svg-box" x="40" y="125" width="600" height="70" fill="#162236" stroke="#FF2E93" stroke-width="1.75" rx="8"/>
<text class="wp35-svg-ink" x="60" y="155" font-size="14" font-weight="bold" fill="#F1F5F9" font-family="Inter, system-ui, sans-serif">S2 Hill q=1 &amp; C1 Commitment</text>
<text class="wp35-svg-muted" x="60" y="177" font-size="12" fill="#94A3B8" font-family="Inter, system-ui, sans-serif">Hill climbing optimization with commitment scheme</text>
<line x1="340" y1="195" x2="340" y2="210" stroke="#FF2E93" stroke-width="2"/>
<polygon points="340,210 334,196 346,196" fill="#FF2E93"/>
<rect class="wp35-svg-box" x="40" y="210" width="600" height="70" fill="#162236" stroke="#38BDF8" stroke-width="1.75" rx="8"/>
<text class="wp35-svg-ink" x="60" y="240" font-size="14" font-weight="bold" fill="#F1F5F9" font-family="Inter, system-ui, sans-serif">S3 [A1] Hodge + F3R Fusion</text>
<text class="wp35-svg-muted" x="60" y="262" font-size="12" fill="#94A3B8" font-family="Inter, system-ui, sans-serif">Hodge decomposition with F3R consensus</text>
<line x1="340" y1="280" x2="340" y2="295" stroke="#38BDF8" stroke-width="2"/>
<polygon points="340,295 334,281 346,281" fill="#38BDF8"/>
<rect class="wp35-svg-box" x="40" y="295" width="600" height="70" fill="#162236" stroke="#F7931A" stroke-width="1.75" rx="8"/>
<text class="wp35-svg-ink" x="60" y="325" font-size="14" font-weight="bold" fill="#F1F5F9" font-family="Inter, system-ui, sans-serif">S4 EB to 4-Strata Mondrian</text>
<text class="wp35-svg-muted" x="60" y="347" font-size="12" fill="#94A3B8" font-family="Inter, system-ui, sans-serif">Evidence block to four-strata classification</text>
<line x1="340" y1="350" x2="340" y2="380" stroke="#F7931A" stroke-width="2"/>
<polygon points="340,380 334,366 346,366" fill="#F7931A"/>
<rect class="wp35-svg-box" x="40" y="380" width="600" height="70" fill="#162236" stroke="#FF2E93" stroke-width="1.75" rx="8"/>
<text class="wp35-svg-ink" x="60" y="410" font-size="14" font-weight="bold" fill="#F1F5F9" font-family="Inter, system-ui, sans-serif">S5 EIP-712 v4 &lt;80ms</text>
<text class="wp35-svg-muted" x="60" y="432" font-size="12" fill="#94A3B8" font-family="Inter, system-ui, sans-serif">Typed structured data signing under 80 milliseconds</text>
<rect x="560" y="40" width="72" height="22" rx="11" fill="#F7931A"/>
<text x="570" y="56" font-size="11" font-weight="700" fill="#0B101B" font-family="Inter, system-ui, sans-serif">80ms</text>
</svg>
<figcaption>Five-stage HBS pipeline from ABI encoding through EIP-712 v4 signature generation.</figcaption>
</figure>'''


def revb_svg_conservation() -> str:
    """Conservation: 33M token flow and burn mechanics."""
    return '''<figure class="wp35-svg-card">
<svg id="svg-tanda-conservation" viewBox="0 0 680 440" width="100%" style="display:block;width:100%;height:auto;min-height:170px;" role="img" xmlns="http://www.w3.org/2000/svg">
<title>Tanda Conservation</title>
<desc>33M token conservation showing initial distribution, pool allocation, and triple burn mechanism.</desc>
<rect class="wp35-svg-bg" width="680" height="440" fill="#0B101B" stroke="#1E293B" stroke-width="1.5" rx="10"/>
<rect class="wp35-svg-box" x="40" y="40" width="600" height="100" fill="#162236" stroke="#38BDF8" stroke-width="1.75" rx="8"/>
<text class="wp35-svg-ink" x="60" y="70" font-size="16" font-weight="bold" fill="#F1F5F9" font-family="Inter, system-ui, sans-serif">Initial 33M Distribution</text>
<text class="wp35-svg-muted" x="60" y="95" font-size="14" fill="#94A3B8" font-family="Inter, system-ui, sans-serif">98% River Rewards | 2% POL | 0% VC</text>
<line x1="340" y1="140" x2="340" y2="160" stroke="#38BDF8" stroke-width="2"/>
<polygon points="340,160 334,146 346,146" fill="#38BDF8"/>
<rect class="wp35-svg-box" x="40" y="160" width="600" height="100" fill="#162236" stroke="#FF2E93" stroke-width="1.75" rx="8"/>
<text class="wp35-svg-ink" x="60" y="190" font-size="16" font-weight="bold" fill="#F1F5F9" font-family="Inter, system-ui, sans-serif">Pool Allocation 60/15/25</text>
<text class="wp35-svg-muted" x="60" y="215" font-size="14" fill="#94A3B8" font-family="Inter, system-ui, sans-serif">60% Pool 1 Build &amp; Kaizen | 15% Pool 2 Diverse Escrow | 25% Pool 3 Stewardship</text>
<line x1="340" y1="260" x2="340" y2="280" stroke="#FF2E93" stroke-width="2"/>
<polygon points="340,280 334,266 346,266" fill="#FF2E93"/>
<rect class="wp35-svg-box" x="40" y="280" width="600" height="120" fill="#162236" stroke="#F7931A" stroke-width="1.75" rx="8"/>
<text class="wp35-svg-ink" x="60" y="310" font-size="16" font-weight="bold" fill="#F1F5F9" font-family="Inter, system-ui, sans-serif">Triple Burn + FP Appeal</text>
<text class="wp35-svg-muted" x="60" y="335" font-size="14" fill="#94A3B8" font-family="Inter, system-ui, sans-serif">Triple burn mechanism with 50% Fair Proof appeal reserve</text>
<text class="wp35-svg-muted" x="60" y="360" font-size="12" fill="#94A3B8" font-family="Inter, system-ui, sans-serif">Ensures long-term tokenomics sustainability</text>
<rect x="560" y="288" width="72" height="22" rx="11" fill="#FF2E93"/>
<text x="572" y="304" font-size="11" font-weight="700" fill="#0B101B" font-family="Inter, system-ui, sans-serif">BURN</text>
</svg>
<figcaption>Tanda token conservation model showing distribution, allocation, and burn mechanics.</figcaption>
</figure>'''


def revb_svg_zk_smt_ruler() -> str:
    """ZK SMT Ruler: 83B claim to RFC-6962 leaf mapping."""
    return '''<figure class="wp35-svg-card">
<svg id="svg-zk-smt-ruler" viewBox="0 0 680 400" width="100%" style="display:block;width:100%;height:auto;min-height:170px;" role="img" xmlns="http://www.w3.org/2000/svg">
<title>ZK SMT Ruler</title>
<desc>Zero-knowledge sparse Merkle tree ruler mapping 83-byte TANDAPOC_CLAIM_V2 to RFC-6962 leaf format.</desc>
<rect class="wp35-svg-bg" width="680" height="400" fill="#0B101B" stroke="#1E293B" stroke-width="1.5" rx="10"/>
<rect class="wp35-svg-box" x="40" y="40" width="600" height="90" fill="#162236" stroke="#38BDF8" stroke-width="1.75" rx="8"/>
<text class="wp35-svg-ink" x="60" y="70" font-size="16" font-weight="bold" fill="#F1F5F9" font-family="Inter, system-ui, sans-serif">83B TANDAPOC_CLAIM_V2</text>
<text class="wp35-svg-muted" x="60" y="95" font-size="14" fill="#94A3B8" font-family="Inter, system-ui, sans-serif">Original claim vector format</text>
<line x1="340" y1="130" x2="340" y2="150" stroke="#38BDF8" stroke-width="2"/>
<polygon points="340,150 334,136 346,136" fill="#38BDF8"/>
<rect class="wp35-svg-box" x="40" y="150" width="600" height="90" fill="#162236" stroke="#FF2E93" stroke-width="1.75" rx="8"/>
<text class="wp35-svg-ink" x="60" y="180" font-size="16" font-weight="bold" fill="#F1F5F9" font-family="Inter, system-ui, sans-serif">97B RFC-6962 0x00 Leaf</text>
<text class="wp35-svg-muted" x="60" y="205" font-size="14" fill="#94A3B8" font-family="Inter, system-ui, sans-serif">RFC-6962 compliant leaf with zero prefix</text>
<line x1="340" y1="240" x2="340" y2="260" stroke="#FF2E93" stroke-width="2"/>
<polygon points="340,260 334,246 346,246" fill="#FF2E93"/>
<rect class="wp35-svg-box" x="40" y="260" width="600" height="100" fill="#162236" stroke="#F7931A" stroke-width="1.75" rx="8"/>
<text class="wp35-svg-ink" x="60" y="290" font-size="16" font-weight="bold" fill="#F1F5F9" font-family="Inter, system-ui, sans-serif">claimedBitmap[epochId][idx&gt;&gt;8]</text>
<text class="wp35-svg-muted" x="60" y="315" font-size="14" fill="#94A3B8" font-family="Inter, system-ui, sans-serif">Sparse Merkle tree bitmap indexing by epoch and index</text>
<text class="wp35-svg-muted" x="60" y="340" font-size="12" fill="#94A3B8" font-family="Inter, system-ui, sans-serif">Efficient zero-knowledge proof verification</text>
<rect x="560" y="48" width="72" height="22" rx="11" fill="#38BDF8"/>
<text x="570" y="64" font-size="11" font-weight="700" fill="#0B101B" font-family="Inter, system-ui, sans-serif">ZK</text>
</svg>
<figcaption>ZK SMT ruler mapping TANDAPOC_CLAIM_V2 claims to RFC-6962 leaf format with bitmap indexing.</figcaption>
</figure>'''