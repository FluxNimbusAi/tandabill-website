# -*- coding: utf-8 -*-
"""TBW-10R Rev-B SVG figures (Matte Obsidian). Pure stdlib, UTF-8 LF."""


def revb_svg_dual_pillar() -> str:
    """Dual Pillar Map: Rail A + TandaHBS | T7 J=0 | 33M allocation."""
    return '''<figure class="wp35-svg-card">
<svg id="svg-dual-pillar-map" viewBox="0 0 680 420" role="img" xmlns="http://www.w3.org/2000/svg">
<title>Dual Pillar Map</title>
<desc>Rail A infrastructure and TandaHBS trust layer with T7 verification and 33M token allocation split.</desc>
<rect class="wp35-svg-bg" width="680" height="420"/>
<rect class="wp35-svg-box" x="40" y="40" width="280" height="160" rx="8"/>
<text class="wp35-svg-ink" x="60" y="70" font-size="16" font-weight="bold">Rail A Infrastructure</text>
<text class="wp35-svg-muted" x="60" y="95" font-size="14">$0 Cost 72h Deployment</text>
<rect class="wp35-svg-box" x="360" y="40" width="280" height="160" rx="8"/>
<text class="wp35-svg-ink" x="380" y="70" font-size="16" font-weight="bold">TandaHBS Trust Layer</text>
<text class="wp35-svg-muted" x="380" y="95" font-size="14">Human Behavior Score Protocol</text>
<rect class="wp35-svg-box" x="200" y="220" width="280" height="60" rx="8"/>
<text class="wp35-svg-ink" x="220" y="250" font-size="14" font-weight="bold">T7 Verification J=0</text>
<rect class="wp35-svg-box" x="100" y="300" width="480" height="100" rx="8"/>
<text class="wp35-svg-ink" x="200" y="330" font-size="16" font-weight="bold">33M Token Allocation</text>
<text class="wp35-svg-muted" x="200" y="355" font-size="14">98% River | 2% POL | 0% Insider (TRAIN-2 PAUSED_NO_GO)</text>
</svg>
<figcaption>Dual Pillar architecture with T7 verification gate and 33M token distribution model.</figcaption>
</figure>'''


def revb_svg_hbs_pipeline() -> str:
    """HBS Pipeline: S1 ABI through S5 EIP-712."""
    return '''<figure class="wp35-svg-card">
<svg id="svg-hbs-pipeline" viewBox="0 0 680 480" role="img" xmlns="http://www.w3.org/2000/svg">
<title>HBS Pipeline</title>
<desc>Five-stage Human Behavior Score pipeline from ABI encoding to EIP-712 v4 signature under 80ms.</desc>
<rect class="wp35-svg-bg" width="680" height="480"/>
<rect class="wp35-svg-box" x="40" y="40" width="600" height="70" rx="8"/>
<text class="wp35-svg-ink" x="60" y="70" font-size="14" font-weight="bold">S1 [A3] ABI Encoding</text>
<text class="wp35-svg-muted" x="60" y="92" font-size="12">Standardized input serialization</text>
<rect class="wp35-svg-box" x="40" y="125" width="600" height="70" rx="8"/>
<text class="wp35-svg-ink" x="60" y="155" font-size="14" font-weight="bold">S2 Hill q=1 &amp; C1 Commitment</text>
<text class="wp35-svg-muted" x="60" y="177" font-size="12">Hill climbing optimization with commitment scheme</text>
<rect class="wp35-svg-box" x="40" y="210" width="600" height="70" rx="8"/>
<text class="wp35-svg-ink" x="60" y="240" font-size="14" font-weight="bold">S3 [A1] Hodge + F3R Fusion</text>
<text class="wp35-svg-muted" x="60" y="262" font-size="12">Hodge decomposition with F3R consensus</text>
<rect class="wp35-svg-box" x="40" y="295" width="600" height="70" rx="8"/>
<text class="wp35-svg-ink" x="60" y="325" font-size="14" font-weight="bold">S4 EB to 4-Strata Mondrian</text>
<text class="wp35-svg-muted" x="60" y="347" font-size="12">Evidence block to four-strata classification</text>
<rect class="wp35-svg-box" x="40" y="380" width="600" height="70" rx="8"/>
<text class="wp35-svg-ink" x="60" y="410" font-size="14" font-weight="bold">S5 EIP-712 v4 &lt;80ms</text>
<text class="wp35-svg-muted" x="60" y="432" font-size="12">Typed structured data signing under 80 milliseconds</text>
</svg>
<figcaption>Five-stage HBS pipeline from ABI encoding through EIP-712 v4 signature generation.</figcaption>
</figure>'''


def revb_svg_conservation() -> str:
    """Conservation: 33M token flow and burn mechanics."""
    return '''<figure class="wp35-svg-card">
<svg id="svg-tanda-conservation" viewBox="0 0 680 440" role="img" xmlns="http://www.w3.org/2000/svg">
<title>Tanda Conservation</title>
<desc>33M token conservation showing initial distribution, pool allocation, and triple burn mechanism.</desc>
<rect class="wp35-svg-bg" width="680" height="440"/>
<rect class="wp35-svg-box" x="40" y="40" width="600" height="100" rx="8"/>
<text class="wp35-svg-ink" x="60" y="70" font-size="16" font-weight="bold">Initial 33M Distribution</text>
<text class="wp35-svg-muted" x="60" y="95" font-size="14">98% River Rewards | 2% POL | 0% VC</text>
<rect class="wp35-svg-box" x="40" y="160" width="600" height="100" rx="8"/>
<text class="wp35-svg-ink" x="60" y="190" font-size="16" font-weight="bold">Pool Allocation 60/15/25</text>
<text class="wp35-svg-muted" x="60" y="215" font-size="14">60% Pool 1 Build &amp; Kaizen | 15% Pool 2 Diverse Escrow | 25% Pool 3 Stewardship</text>
<rect class="wp35-svg-box" x="40" y="280" width="600" height="120" rx="8"/>
<text class="wp35-svg-ink" x="60" y="310" font-size="16" font-weight="bold">Triple Burn + FP Appeal</text>
<text class="wp35-svg-muted" x="60" y="335" font-size="14">Triple burn mechanism with 50% Fair Proof appeal reserve</text>
<text class="wp35-svg-muted" x="60" y="360" font-size="12">Ensures long-term tokenomics sustainability</text>
</svg>
<figcaption>Tanda token conservation model showing distribution, allocation, and burn mechanics.</figcaption>
</figure>'''


def revb_svg_zk_smt_ruler() -> str:
    """ZK SMT Ruler: 83B claim to RFC-6962 leaf mapping."""
    return '''<figure class="wp35-svg-card">
<svg id="svg-zk-smt-ruler" viewBox="0 0 680 400" role="img" xmlns="http://www.w3.org/2000/svg">
<title>ZK SMT Ruler</title>
<desc>Zero-knowledge sparse Merkle tree ruler mapping 83-byte TANDAPOC_CLAIM_V2 to RFC-6962 leaf format.</desc>
<rect class="wp35-svg-bg" width="680" height="400"/>
<rect class="wp35-svg-box" x="40" y="40" width="600" height="90" rx="8"/>
<text class="wp35-svg-ink" x="60" y="70" font-size="16" font-weight="bold">83B TANDAPOC_CLAIM_V2</text>
<text class="wp35-svg-muted" x="60" y="95" font-size="14">Original claim vector format</text>
<rect class="wp35-svg-box" x="40" y="150" width="600" height="90" rx="8"/>
<text class="wp35-svg-ink" x="60" y="180" font-size="16" font-weight="bold">97B RFC-6962 0x00 Leaf</text>
<text class="wp35-svg-muted" x="60" y="205" font-size="14">RFC-6962 compliant leaf with zero prefix</text>
<rect class="wp35-svg-box" x="40" y="260" width="600" height="100" rx="8"/>
<text class="wp35-svg-ink" x="60" y="290" font-size="16" font-weight="bold">claimedBitmap[epochId][idx&gt;&gt;8]</text>
<text class="wp35-svg-muted" x="60" y="315" font-size="14">Sparse Merkle tree bitmap indexing by epoch and index</text>
<text class="wp35-svg-muted" x="60" y="340" font-size="12">Efficient zero-knowledge proof verification</text>
</svg>
<figcaption>ZK SMT ruler mapping TANDAPOC_CLAIM_V2 claims to RFC-6962 leaf format with bitmap indexing.</figcaption>
</figure>'''