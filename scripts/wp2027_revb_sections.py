#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""WP 2027 REV-B sections generator (DM11-TBW-A3).

Law S0 clean: zero em/en dashes, zero double hyphens in prose, zero spaced hyphens.
Pure UTF-8 LF.
"""

import html
import re
from pathlib import Path


# Canonical web3 identifiers for validation (add as needed)
CANONICAL_WEB3_IDENTIFIERS = (
    "TandaToken.sol",
    "TandaToken.burn()",
    "FounderExcluded()",
    "TandaBillV2",
    "TandaBillFactory",
    "TandaRouter",
    "TandaRiverVaultV2",
    "POLVault104",
    "TandaGenesisSunsetRegistry",
    "sponsorCommitment",
    "delegationDepth",
    "verifiedFloorBp",
    "assuranceLowerBoundBp",
    "isTombstoned",
    "onAct2RomeoFinalSunset",
    "CTSLP_300S_SESSION_LEASE",
    "TANDAPOC_CLAIM_V2",
    "claimWithCommitmentV2",
    "0xaffed0e0",
    "0x000000000022D473030F116dDEE9F6B43aC78BA3",
    "0x9a59fD7274084429fA11EA5575C509a7682062B3",
    "0x4edC9dd38117702303fB78Ab0Db8118b28cCfcD1",
    "0x3339c511143da4c1654d6a5210A1BBACFa10e1f3",
    "0xb3d6c7745D84bCD845dbbc996994fE698Dd171F8",
    "0x2cFc85d8E48F8EAB294be644d9E25C3030863003",
)


def revb_header_controls_html(git_sha: str, policy_hash: str) -> str:
    """Generate header controls with lens bar and utility strip."""
    sha_short = git_sha[:12] if len(git_sha) >= 12 else git_sha
    
    return f'''<div class="wp35-header-controls">
<div class="wp35-print-stamp" aria-hidden="true">
Whitepaper v3.6.1 Canon | {sha_short} | {policy_hash}
</div>

<div id="wp35-lens-bar" class="wp35-lens-bar" role="toolbar" aria-label="Lens controls">
<button type="button" class="wp35-lens-btn" data-set-lens="all" aria-pressed="true">All Canon</button>
<button type="button" class="wp35-lens-btn" data-set-lens="human" aria-pressed="false">Curious Human · 4m</button>
<button type="button" class="wp35-lens-btn" data-set-lens="builder" aria-pressed="false">Builder &amp; Agent</button>
<button type="button" class="wp35-lens-btn" data-set-lens="academic" aria-pressed="false">Academic &amp; Auditor</button>
</div>
<div id="wp35-agent-toolbar" class="wp35-agent-toolbar" role="toolbar" aria-label="Agent and Researcher Tools">
<a href="/llms-full.txt" class="wp35-util-pill" download>Machine Corpus (llms-full.txt)</a>
<a href="/whitepaper/manifest.sha256.json" class="wp35-util-pill" download>SHA Manifest</a>
<a href="#falsification-lab" class="wp35-util-pill">Jump to Live Attack &amp; Falsification Labs</a>
</div>
<span id="wp35-lens-status" class="wp35-lens-note">Showing complete canonical v3.6.1 specification (Parts I to IV, 17 theorems, 50/50 proofs).</span>

<details class="wp35-tools-drawer"><summary><span>Researcher &amp; Agent Tools</span><span aria-hidden="true">&#9662;</span></summary>
<div id="wp35-utility-strip" class="wp35-utility-strip" role="toolbar" aria-label="Utility controls">
<a href="/llms-full.txt" class="wp35-util-pill" download>Machine Corpus</a>
<button type="button" class="wp35-util-pill" data-copy-verify-cmd="true">Copy 50 Proof Runner</button>
<a href="/whitepaper/manifest.sha256.json" class="wp35-util-pill" download>SHA Manifest</a>
<button type="button" class="wp35-util-pill" data-trigger-print="true">Print Academic PDF</button>
<button type="button" class="wp35-util-pill" data-toggle-cite="true">Cite Specification</button>
</div></details>

</div>'''




def build_mathml_equation_cards():
    """Generate 4 compact MathML equation cards for key theorems."""
    return """<div class="wp35-mathml-cards" data-lens="human builder academic all" style="display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 16px; margin: 24px 0;">
<div class="wp35-card" style="padding: 16px; background: rgba(15, 20, 31, 0.6); border-radius: 8px;">
<h4 style="margin: 0 0 8px 0; font-size: 1rem;">Entropy Decay (E_t)</h4>
<math display="block">
<mrow><msub><mi>E</mi><mi>t</mi></msub><mo>=</mo><msub><mi>E</mi><mn>0</mn></msub><msup><mi>e</mi><mrow><mo>&#x2212;</mo><mi>&#x3BB;</mi><mi>t</mi></mrow></msup></mrow>
</math>
<p class="wp27-sub" style="margin: 8px 0 0 0; font-size: 0.9rem;">Inactive behavioral evidence decays exponentially toward zero at rate lambda, never below zero.</p>
<a href="#falsification-lab" class="wp35-util-pill" style="display: inline-flex; align-items: center; min-height: 44px; margin-top: 8px;">Test in Falsification Lab</a>
</div>
<div class="wp35-card" style="padding: 16px; background: rgba(15, 20, 31, 0.6); border-radius: 8px;">
<h4 style="margin: 0 0 8px 0; font-size: 1rem;">HBS Trust Score (S_HBS)</h4>
<math display="block">
<mrow><msub><mi>S</mi><mi>HBS</mi></msub><mo>=</mo><munderover><mo>&#x2211;</mo><mrow><mi>i</mi><mo>=</mo><mn>1</mn></mrow><mi>n</mi></munderover><msub><mi>w</mi><mi>i</mi></msub><mo>&#x22C5;</mo><msub><mi>x</mi><mi>i</mi></msub></mrow>
</math>
<p class="wp27-sub" style="margin: 8px 0 0 0; font-size: 0.9rem;">Weighted sum of behavioral signals across n dimensions.</p>
<a href="#falsification-lab" class="wp35-util-pill" style="display: inline-flex; align-items: center; min-height: 44px; margin-top: 8px;">Test in Falsification Lab</a>
</div>
<div class="wp35-card" style="padding: 16px; background: rgba(15, 20, 31, 0.6); border-radius: 8px;">
<h4 style="margin: 0 0 8px 0; font-size: 1rem;">Zero Jacobian (J=0)</h4>
<math display="block">
<mrow><msub><mi>J</mi><mi>B</mi></msub><mo>=</mo><mfrac><mrow><mo>&#x2202;</mo><msub><mi>S</mi><mi>HBS</mi></msub></mrow><mrow><mo>&#x2202;</mo><mi>B</mi></mrow></mfrac><mo>=</mo><mn>0</mn></mrow>
</math>
<p class="wp27-sub" style="margin: 8px 0 0 0; font-size: 0.9rem;">Trust score is invariant to wallet balance and held TANDA (d(PoT)/d(Balance)=0).</p>
<a href="#falsification-lab" class="wp35-util-pill" style="display: inline-flex; align-items: center; min-height: 44px; margin-top: 8px;">Test in Falsification Lab</a>
</div>
<div class="wp35-card" style="padding: 16px; background: rgba(15, 20, 31, 0.6); border-radius: 8px;">
<h4 style="margin: 0 0 8px 0; font-size: 1rem;">Pool 3 CVaR_0.10</h4>
<math display="block">
<mrow><msub><mi>CVaR</mi><mn>0.10</mn></msub><mo>=</mo><mfrac><mn>1</mn><mn>0.10</mn></mfrac><msubsup><mo>&#x222B;</mo><mn>0</mn><mn>0.10</mn></msubsup><mi>VaR</mi><mo>(</mo><mi>&#x3B1;</mi><mo>)</mo><mi>d</mi><mi>&#x3B1;</mi></mrow>
</math>
<p class="wp27-sub" style="margin: 8px 0 0 0; font-size: 0.9rem;">Conditional Value-at-Risk for the worst 10% of outcomes in Pool 3.</p>
<a href="#falsification-lab" class="wp35-util-pill" style="display: inline-flex; align-items: center; min-height: 44px; margin-top: 8px;">Test in Falsification Lab</a>
</div>
</div>"""


def revb_cite_drawer_html(git_sha: str) -> str:
    """Generate citation drawer HTML."""
    sha_short = git_sha[:12] if len(git_sha) >= 12 else git_sha
    
    return f'''<details id="wp35-cite-drawer" class="wp35-cite-drawer">
<summary class="wp35-cite-summary"><span class="wp35-cite-title">Cite Whitepaper v3.6.1 (TANDA Unified Edition)</span><button type="button" class="wp35-cite-close-x" data-close-cite="true" aria-label="Close citation drawer">Close &#10005;</button></summary>
<div class="wp35-cite-content">
<p class="wp35-apa-cite"><strong>APA:</strong> FluxNimbusAi Research Collective. (2026). <em>TANDA Whitepaper v3.6.1: Zero-Jacobian Proof and Active-PoC Trust Engine</em> (Commit {sha_short}). <a href="https://tandabill.world/whitepaper/">https://tandabill.world/whitepaper/</a></p>

<pre id="wp35-bibtex-code"><code>@techreport{{fluxnimbusai2026whitepaper,
  title={{TANDA Whitepaper v3.6.1: Zero-Jacobian Proof and Active-PoC Trust Engine}},
  author={{FluxNimbusAi Research Collective}},
  year={{2026}},
  month={{dec}},
  note={{Pinned commit {sha_short}. Available at https://tandabill.world/whitepaper/}},
  type={{technical report}},
  url={{https://tandabill.world/whitepaper/}}
}}</code></pre>

<div class="wp35-cite-actions"><button type="button" class="wp35-cite-btn" data-copy-bibtex="true">Copy BibTeX</button>
<button type="button" class="wp35-cite-btn" data-copy-sha="{sha_short}">Copy SHA</button>
<button type="button" class="wp35-cite-btn wp35-cite-close-btn" data-close-cite="true">Close</button></div>

<p><small>For formal verification details see <a href="/docs/SR11_7_ZERO_JACOBIAN_BRIEF.html">Federal Reserve SR 11-7 Zero-Jacobian MRM Brief</a>.</small></p>
</div>
</details>'''


def revb_master_notation_html(golden_md_text: str) -> str:
    """Parse canonical 14-row master notation table and render section."""
    
    # Fix L62 parser bug: skip blank lines, inspect pipe rows correctly
    lines = golden_md_text.split('\n')
    idx = None
    for i, line in enumerate(lines):
        if '## Canonical 14-Row Master Notation Table' in line:
            idx = i + 1
            break
    
    if idx is None:
        raise ValueError("Canonical 14-Row Master Notation Table not found")
    
    rows = []
    for j in range(idx, len(lines)):
        line = lines[j].strip()
        
        # Skip blank lines
        if not line:
            continue
            
        # Only process pipe-delimited rows
        if not line.startswith('|'):
            break
            
        # Skip header row (contains "Symbol")
        if 'Symbol' in line and '|' in line[1:-1]:
            continue
            
        # Skip separator row (contains "---")
        if '---' in line:
            continue
            
        # Extract cells from pipe row
        cells = [cell.strip() for cell in line.split('|')[1:-1]]
        rows.append(cells)
    
    # Assert exactly 14 data rows
    assert len(rows) == 14, f"Expected 14 notation rows, got {len(rows)}"
    
    # Build master notation table with all 4 columns, converting backticks to <code>
    def _convert_backticks(cell_text):
        """Convert `...` markdown backticks to <code>...</code> after html.escape."""
        escaped = html.escape(cell_text)
        parts = re.split(r'`([^`]+)`', escaped)
        result_parts = []
        for i, part in enumerate(parts):
            if i % 2 == 1:
                result_parts.append(f'<code>{part}</code>')
            else:
                result_parts.append(part)
        return ''.join(result_parts)
    
    table_rows_html = []
    for row in rows:
        if len(row) < 4:
            continue
        symbol, value_range, location, description = row[:4]
        
        table_rows_html.append(f'''<tr>
<td data-label="Symbol">{_convert_backticks(symbol)}</td>
<td data-label="Value / Range">{_convert_backticks(value_range)}</td>
<td data-label="Location">{_convert_backticks(location)}</td>
<td data-label="Description">{_convert_backticks(description)}</td>
</tr>''')
    
    table_body = '\n'.join(table_rows_html)
    
    return f'''<section id="sec-notation"><h2 id="h-notation">1.7 Unified 14-Row Master Notation &amp; Units Table</h2>

<div class="wp35-table-scroll" role="region" aria-label="14-Row Master Notation Table">
<table id="master-notation-table" class="wp35-notation-table wp35-stack-table">
<thead>
<tr>
<th scope="col">Symbol</th>
<th scope="col">Value/Range</th>
<th scope="col">Location</th>
<th scope="col">Description</th>
</tr>
</thead>
<tbody>
{table_body}
</tbody>
</table>
</div></section>'''


def revb_two_chamber_seam_html() -> str:
    """Generate two-chamber IP seam HTML."""
    
    chamber_html = '''<section id="two-chamber-ip-seam" class="wp35-seam-section"><h2 class="wp35-seam-heading">Two-Chamber IP &amp; Governance Boundary</h2><div class="wp35-chamber-grid"><div class="chamber-panel chamber-left"><h3>Chamber A (Proprietary Oracle): FluxNimbusAi TandaHBS Engine</h3><p>The Proof of Trust engine establishes cryptographic guarantees for balance invariants. The derivative relationship d(PoT)/d(Balance)==0 ensures trust scores stay invariant to balance fluctuations, preventing gaming through account manipulation.</p><p class="math-note">Key identity: <code>d(PoT)/d(Balance) == 0</code></p></div><div class="chamber-panel chamber-right"><h3>Chamber B (Community Protocol): 0%-Insider Active-PoC $TANDA</h3><p>The token distribution model eliminates insider allocation entirely. All tokens enter circulation through verifiable Proof of Contribution mechanisms. The minting function is independent of TandaHBS standing band (B1 to B5), so trust scores buy zero tokens.</p><p>Zone A depends on 0 balanceOf; Zone B uses availableEarned post-TRAIN-2 Pool-1 quorum draft with activeSeats &lt;= 3, forming an ePoST firewall.</p><p class="math-note">Key identity: <code>d($TANDA_mint)/d(Band) == 0</code></p><p class="status-badge">TRAIN-2 PAUSED_NO_GO</p></div></div></section>'''
    
    return chamber_html


def revb_two_chamber_and_notation_html(golden_md_text: str) -> str:
    """Return both master notation and two-chamber seam HTML."""
    
    notation = revb_master_notation_html(golden_md_text)
    seam = revb_two_chamber_seam_html()
    
    return f'{notation}\n\n{seam}'


def revb_eq33_html() -> str:
    """Generate EQ 3.3 Pool 1 Per-Bucket Saturation Valve formula card."""
    
    return '''<figure id="eq-pool1-saturation" class="wp35-formula-card tri-layer" data-theorem-id="T15">
<figcaption class="wp35-eq-head">
  <span class="wp35-eq-id">EQ 3.3</span>
  <span class="wp35-eq-title">Decoupled Queue Backpressure (&tau;<sub>b</sub> = 25 Items) &amp; Per-Bucket Effort Saturation (K<sub>b</sub> = 300 &middot; w<sub>0,b</sub> Units)</span>
  <a class="wp35-verify-chip" href="#T15" data-verify-preset="T15">Verify Live &rarr;</a>
</figcaption>
<div class="wp35-eq-body" role="math" aria-label="K_b equals 300 times w_0,b and tau_b equals Q_target equals 25 open backlog items">
  <div><var>K</var><sub>b</sub> = 300 &middot; <var>w</var><sub>0,b</sub></div>
  <div style="margin-top:6px"><var>&tau;</var><sub>b</sub> = Q<sub>target</sub> = 25 open backlog items (|Delta w<sub>b,t</sub>| &lt;= 0.05, gamma_bp = 0.35)</div>
</div>
<p class="wp35-eq-takeaway" data-i18n="takeaway_pool1_saturation"><strong>Plain-English Takeaway:</strong> Each bucket has its own capacity cap K_b = 300 * w_{0,b} in {18, 24, 114, 42, 36, 66}, summing to 300 work units, while backpressure tau_b = Q_target = 25 open items with saturation sigma_b = W_{b,t} / (W_{b,t} + K_b). This prevents empty-bucket sniping while allowing real work across all 6 stages.</p>
<div class="wp35-eq-foot">
  <span class="wp35-theorem-ref">Theorem T15</span>
  <span class="wp35-tests-ref">Tests: test_42, test_43</span>
  <span class="wp35-xref">Cross-Reference: KZN-WP27-015</span>
</div>
</figure>'''


def revb_eq34_html() -> str:
    """Generate EQ 3.4 Zero Jacobian Condition formula card."""
    
    return '''<figure id="eq-zero-jacobian" class="wp35-formula-card tri-layer" data-theorem-id="T7">
<figcaption class="wp35-eq-head">
  <span class="wp35-eq-id">EQ 3.4</span>
  <span class="wp35-eq-title">Zero Jacobian Condition (Exact 2x2)</span>
  <a class="wp35-verify-chip" href="#T7" data-verify-preset="T7">Verify Live &rarr;</a>
</figcaption>
<div class="wp35-eq-body" role="math" aria-label="Partial derivatives equal zero for PoT vs B, PoT vs TANDA_held, TANDA_mint vs PoT_tip, and TANDA_mint vs B">
  <div>&part;PoT / &part;Balance = 0, &emsp; &part;PoT / &part;$TANDA<sub>held</sub> = 0</div>
  <div style="margin-top:6px">&part;$TANDA<sub>mint</sub> / &part;PoT<sub>tip</sub> = 0, &emsp; &part;$TANDA<sub>mint</sub> / &part;Band = 0</div>
</div>
<p class="wp35-eq-takeaway" data-i18n="takeaway_zero_jacobian"><strong>Plain-English Takeaway:</strong> This is the core security guarantee: trust scores and tips buy zero tokens, and holding tokens buys zero trust points. Both relationships are identically zero, eliminating major attack vectors.</p>
<div class="wp35-eq-foot">
  <span class="wp35-theorem-ref">Theorem T7</span>
  <span class="wp35-tests-ref">Tests: test_25, test_26</span>
  <span class="wp35-xref">Cross-Reference: KZN-WP27-007</span>
</div>
</figure>'''


def revb_formula_cards_html() -> str:
    """Generate exactly 2 Tri-Layer formula cards."""
    
    eq33 = revb_eq33_html()
    eq34 = revb_eq34_html()
    
    return f'''<div class="wp35-formula-cards">

{eq33}

{eq34}

</div>'''


def revb_participation_ramp_html() -> str:
    """Generate participation ramp section."""
    
    return '''<section id="participation-ramp" class="wp35-ramp">
<h2>4.2 Three-Lane Participation Ramp (Humans, Agents &amp; Researchers)</h2>
<p class="wp27-sub">Three zero-gatekeeping entry points across live production surfaces, preserving <code>50/100 B1</code> newcomer dignity (<code>0</code> paid boosts, <code>0</code> invitation trust-transfer gates) and <code>$0.00</code> (<code>0 bps</code>) consumer checkout:</p>

<div class="ramp-cards">
<div class="ramp-card">
<div>
<h3><a href="/invite/">1. Verified Humans &amp; Group Splits</a></h3>
<p><code>$0.00</code> (<code>0 bps</code>) non-custodial group splits in canonical <code>USDC</code> and <code>WLD</code> across <code>4</code> cultural presets (<code>EN</code>, <code>ES</code>, <code>PT</code>, <code>ID</code>) with live <code>EIP-6963</code> multi-wallet guest join, exact <code>BigInt</code> remainder preview, <code>50/100 B1</code> starter dignity, and unpausable <code>72h</code> <code>refundExpired()</code> self-rescue (<code>Delta_rescue = 0</code>).</p>
</div>
<div class="ramp-links">
<a class="wp35-cta-blue" href="/invite/">Preview 4-Locale Split</a>
<a class="wp35-cta-pink" href="https://app.tandabill.world" rel="noopener">Open World Mini App</a>
</div>
</div>

<div class="ramp-card">
<div>
<h3><a href="/agents.md">2. A2A Builders &amp; Autonomous Agents</a></h3>
<p><code>5</code>-line <code>@tandabill/trust-guard/x402-v2</code> pre-payment counterparty check, <code class="wp35-nowrap">12-tool MCP 1.1.0</code>, zero-gas <code>15</code>-minute (<code>slot900s</code>) <code>ReadyHeartbeatV1</code> leases, and <code>6</code>-chain native Circle <code>USDC</code> plus Chain-<code>480</code> <code>WLD</code> (<code class="wp35-hex wp35-addr42">0x2cFc85d8E48F8EAB294be644d9E25C3030863003</code>) settlement under <code>CTSLP_300S_SESSION_LEASE</code>.</p>
</div>
<div class="ramp-links">
<a class="wp35-cta-blue" href="/agents.md">Read /agents.md</a>
<a class="wp35-cta-pink" href="https://fluxnimbusai.com/mcp" rel="noopener">Connect MCP 1.1.0</a>
</div>
</div>

<div class="ramp-card">
<div>
<h3><a href="/trust/#erc8004-trust-scanner">3. Researchers, Auditors &amp; SWE Falsifiers</a></h3>
<p>Keyless <code>6</code>-chain <a href="/trust/#erc8004-trust-scanner"><code>#erc8004-trust-scanner</code></a>, live <a href="/trust/#pool1-opportunity-radar">Pool-1 <code>6</code>-Bucket Opportunity Radar</a>, <code>0.15s</code> <code>50</code>-proof standalone <a href="/whitepaper/verify_whitepaper_theorems.py">Python stdlib verifier</a>, and local-RAM <code>83</code>-byte <code>TANDAPOC_CLAIM_V2</code> Stage-0 Proof of Contribution submission on <a href="/support/"><code>/support/</code></a> (<code>0</code> PII bytes).</p>
</div>
<div class="ramp-links">
<a class="wp35-cta-blue" href="/trust/#erc8004-trust-scanner">6-Chain Scanner &amp; Radar</a>
<a class="wp35-cta-pink" href="/support/">Submit 83B Stage-0 PoC</a>
</div>
</div>
</div>
</section>'''


def revb_theorem_anchors_html() -> str:
    """Generate theorem anchors T1..T17."""
    
    anchors = []
    anchors.append('<div id="wp35-t-anchors" class="visually-hidden" aria-hidden="true">')
    for i in range(1, 18):
        anchors.append(f'<a id="T{i}" href="#wp27-tab-T{i}" data-verify-preset="T{i}">T{i}</a>')
    anchors.append('</div>')
    
    return '\n'.join(anchors)


def post_upgrade_canon_html(sec_html: str, svg2_html: str) -> str:
    """Post-upgrade canon injection."""
    
    # Inject svg2 after part-2-tandahbs-proof-of-trust section
    inject_point = '<section id="part-2-tandahbs-proof-of-trust">'
    if inject_point in sec_html:
        parts = sec_html.split(inject_point, 1)
        sec_html = parts[0] + inject_point + svg2_html + parts[1]
    
    # Add data-theorem-id to existing canon formula figures (guard against duplicates)
    theorem_map = {
        'eq-hill-entropy': 'T2',
        'eq-helmholtz-dirichlet': 'T13',
        'eq-psti-concurrent': 'T3',
        'eq-utilization-valve': 'T9',
        'eq-pool3-stewardship': 'T14'
    }
    
    for fig_id, theorem_id in theorem_map.items():
        # Find the figure and add data-theorem-id attribute only if not already present
        pattern = f'<figure[^>]*id="{fig_id}"[^>]*>'
        
        match = re.search(pattern, sec_html)
        if match:
            old_tag = match.group(0)
            # Guard: only add if data-theorem-id not already present
            if 'data-theorem-id=' not in old_tag:
                new_tag = old_tag[:-1] + f' data-theorem-id="{theorem_id}">'
                sec_html = sec_html.replace(old_tag, new_tag, 1)
    
    # NOTE: Removed harmonic-note injection per spec
    
    # Inject MCP 1.1.0 note after part-2-attestation-v2 anchor
    attestation_anchor = '<div id="part-2-attestation-v2" class="wp35-anchor"></div>'
    mcp_note = '''<div class="wp35-mcp-note">
<p><strong>MCP 1.1.0 Update:</strong> Added kaizen_fetch_next_challenge endpoint for continuous improvement workflows.</p>
</div>'''
    
    if 'kaizen_fetch_next_challenge' not in sec_html:
        sec_html = sec_html.replace(attestation_anchor, 
                                    attestation_anchor + mcp_note, 1)
    
    # Transform tables inside tbl-wrap divs based on th count
    def _transform_tbl_wrap(match):
        full_match = match.group(0)
        th_count = len(re.findall(r'<th[^>]*>', full_match))
        
        if True:
            # Narrow table: add wp35-stack-table class and data-label attributes
            full_match = re.sub(
                r'(<table)(\s+class="[^"]*")?', 
                lambda m: '<table class="wp35-stack-table"' + (m.group(2) or '') if not m.group(2) else m.group(0),
                full_match, count=1
            )
            # Add data-label to each td using stripped header text from preceding th
            headers = re.findall(r'<th[^>]*>(.*?)</th>', full_match, re.DOTALL)
            header_labels = [re.sub(r'<[^>]+>', '', h).strip() for h in headers]
            
            # Assign labels sequentially per row (fix L409 SOH bug: check if data-label already exists)
            td_parts = re.split(r'(<td[^>]*>.*?</td>)', full_match, flags=re.DOTALL)
            result_parts = []
            td_idx = 0
            for part in td_parts:
                if part.startswith('<td'):
                    label = header_labels[td_idx % len(header_labels)] if header_labels else ""
                    # Only add data-label if not already present
                    if 'data-label=' not in part:
                        part = re.sub(r'<td([^>]*)>', rf'<td data-label="{label}"\1>', part, count=1)
                    td_idx += 1
                result_parts.append(part)
            full_match = ''.join(result_parts)
        # Add wp35-regime-table or wp35-contracts-table class based on content
        if "baseline_organic_50yr" in full_match:
            full_match = full_match.replace('class="wp35-stack-table"', 'class="wp35-stack-table wp35-regime-table"', 1)
        elif "0x720febe8D0856AC74f2c191e4a3Ee6130fAea0b6" in full_match:
            full_match = full_match.replace('class="wp35-stack-table"', 'class="wp35-stack-table wp35-contracts-table"', 1)
        return full_match
    
    sec_html = re.sub(
        r'<div[^>]*class="[^"]*tbl-wrap[^"]*"[^>]*>\s*<table[^>]*>.*?</table>\s*</div>',
        _transform_tbl_wrap,
        sec_html,
        flags=re.DOTALL
    )
    
    # Text replacements in sec_html
    sec_html = sec_html.replace('<code>&part;&eta;<sub>t</sub> / &part;Band = 0</code>', '<span class="wp35-inline-math">&part;<var>&eta;</var><sub>t</sub> / &part;Band = 0</span>')
    sec_html = sec_html.replace('"settlement custody"', '"non-custodial settlement"')
    sec_html = sec_html.replace('"Non-Custodial Escrow Custody"', '"Non-Custodial Escrow Settlement"')
    sec_html = sec_html.replace('"Proof-of-Contribution"', '"Proof of Contribution"')
    
    # Final prose hygiene: case-sensitive replacements (lowercase anchors stay untouched)
    sec_html = sec_html.replace('Non-Custodial Escrow Custody', 'Non-Custodial Escrow Settlement')
    sec_html = sec_html.replace('settlement custody', 'non-custodial settlement')
    sec_html = sec_html.replace('Proof-of-Contribution', 'Proof of Contribution').replace('Proof-of-Trust', 'Proof of Trust')
    sec_html = sec_html.replace('proof-of-contribution network', 'Proof of Contribution network')
    
    # Nimbus Tier-B sec_html replacement BEFORE hex tagging
    sec_html = sec_html.replace(
        'and Nimbus Active Attester (<code>0x4edC9dd38117702303fB78Ab0Db8118b28cCfcD1</code>) remain hard-coded at <code>0 $TANDA</code> forever.',
        'Nimbus Tier-A Sovereign Trinity Canary (<code>0x4edC9dd38117702303fB78Ab0Db8118b28cCfcD1</code>), and paired Tier-B Epoch-1 OracleKeyManifest runtime hot attester (<code>0x9a59fD7274084429fA11EA5575C509a7682062B3</code>, burn-and-replace operational signer) remain hard-coded at <code>0 $TANDA</code> forever.'
    )
    
    # Normalize <code>/trust</code> -> <code>/trust/</code> and similar paths
    sec_html = re.sub(r'<code>(/trust)</code>', r'<code>\1/</code>', sec_html)
    sec_html = re.sub(r'<code>(/proofs)</code>', r'<code>\1/</code>', sec_html)
    sec_html = re.sub(r'<code>(/invite)</code>', r'<code>\1/</code>', sec_html)
    sec_html = re.sub(r'<code>(/whitepaper)</code>', r'<code>\1/</code>', sec_html)
    
    # Replace standalone hex codes with wp35-hex class
    # Split hex codes into 40-hex (addresses) and 64-hex (hashes)
    sec_html = re.sub(r'<code>(0x[0-9a-fA-F]{40})</code>', r'<code class="wp35-hex wp35-addr42">\1</code>', sec_html)
    sec_html = re.sub(r'<code>(0x[0-9a-fA-F]{64})</code>', r'<code class="wp35-hex wp35-hex64 wp35-hash64">\1</code>', sec_html)
    # Tag plain <code>...</code> tokens (1-34 chars, no whitespace) as wp35-id
    sec_html = re.sub(r'<code>([^<\s]{1,34})</code>', r'<code class="wp35-id">\1</code>', sec_html)
    # Wrap ValueError in wp35-nowrap span
    def wrap_valueerror(match):
        return f'<span class="wp35-nowrap">{match.group(1)}</span>'
    sec_html = re.sub(r'(<code class="wp35-id">ValueError</code>)', wrap_valueerror, sec_html)
    
    return sec_html


def assert_revb_invariants(page_html: str):
    """Real assertions for REVB invariant checks."""
    
    # Check SVG IDs exist
    svg_ids = ['svg-dual-pillar-map', 'svg-hbs-pipeline', 'svg-tanda-conservation', 'svg-zk-smt-ruler']
    for svg_id in svg_ids:
        assert f'id="{svg_id}"' in page_html, f"Missing SVG ID: {svg_id}"
    
    # Check Axiom 1..5 present
    for i in range(1, 6):
        assert f'Axiom {i}' in page_html, f"Missing Axiom {i}"
    
    # Check HBR shield count >= 1 and HBR present
    hbr_count = page_html.count('HBR')
    assert hbr_count >= 1, f"HBR count {hbr_count} < 1"
    
    # Check mondrian (case-insensitive)
    assert 'mondrian' in page_html.lower(), "Missing mondrian reference"
    
    # Check kaizen_fetch_next_challenge present
    assert 'kaizen_fetch_next_challenge' in page_html, "Missing kaizen_fetch_next_challenge"
    
    # Check all 11 Sec-8 symbols present
    sec8_symbols = [
        'PSTI_ESCALATION_VELOCITY_RATIO',
        'PSTI_TRAILING_WINDOW_EPOCHS',
        'PSTI_EPOCH_MAX_STEP_TABLE',
        'CLUSTER_CONCURRENT_DAMPING_CURVE',
        'SLEEPER_DUAL_GATE_THRESHOLDS',
        'RECOVERY_FAST_TRACK_COOLDOWN_SEC',
        'POH_VESTING_NODE_TABLE',
        'POC_STANDING_CONCAVITY_PARAMS',
        'RIVER_SIGNAL_Q_DELTA_EDGES',
        'ASSURANCE_BP_BUCKET_QUANTILES',
        'MONDRIAN_STRATA_MIN_DIAGNOSTICS'
    ]
    
    for symbol in sec8_symbols:
        assert symbol in page_html, f"Missing Sec-8 symbol: {symbol}"
    
    # Check data-theorem-id count >= 23
    theorem_count = len(re.findall(r'data-theorem-id=', page_html))
    assert theorem_count >= 23, f"data-theorem-id count {theorem_count} < 23"
    
    # Check zero href="/monograph
    assert 'href="/monograph' not in page_html, "Found forbidden /monograph link"
    
    # Check zero raw unicode em/en dash
    assert '\u2014' not in page_html and '\u2013' not in page_html, "Found raw em/en dash"
    
    # Check zero "proof-of-stake" (case-insensitive)
    assert 'proof-of-stake' not in page_html.lower(), "Found forbidden proof-of-stake"
    
    # Check zero "Staking"
    assert re.search(r'\bstaking\b', page_html, re.IGNORECASE) is None, "Found forbidden Staking"
    
    # Check no REDACTED_KEY
    assert 'REDACTED_KEY' not in page_html, "Found REDACTED_KEY"
    
    # Check zero tandabill.app
    assert 'tandabill.app' not in page_html, "Found forbidden tandabill.app"
    
    # Check zero bandwidth (case-insensitive)
    assert 'bandwidth' not in page_html.lower(), "Found forbidden bandwidth"

    # NEW: 12-landmark order check
    order_ids = [
        'id="part-1-executive-thesis"',
        'id="contracts-480-table"',
        'id="master-notation-table"',
        'id="part-2-tandahbs-proof-of-trust"',
        'id="spend-comfort-table"',
        'id="two-chamber-ip-seam"',
        'id="part-3-tanda-proof-of-contribution"',
        'id="sec-5"',
        'id="sec-cornerstone"',
        'id="part-4-verifier-workbench"',
        'id="sec-v53-appendix"',
        'id="part-3-works-cited"',
        'id="wp35-cite-drawer"'
    ]
    
    prev_pos = -1
    for landmark in order_ids:
        pos = page_html.find(landmark)
        assert pos != -1, f"Missing landmark: {landmark}"
        assert pos > prev_pos, f"Landmark out of order: {landmark} at {pos}, previous at {prev_pos}"
        prev_pos = pos

    # NEW: Check no SOH character
    assert '\x01' not in page_html, "Found SOH character \\x01"
    
    # NEW: Check no 'See evidence_source field' text
    assert 'See evidence_source field' not in page_html, "Found forbidden 'See evidence_source field'"
    
    # NEW: Check spend-comfort-table appears exactly once
    assert page_html.count('id="spend-comfort-table"') == 1, f"spend-comfort-table count != 1"
    
    # NEW: Check no '2. 10.2' or '<li>10.2' patterns
    assert '2. 10.2' not in page_html and '<li>10.2' not in page_html, "Found forbidden numbering pattern"
    
    # NEW: Check no 'Pool 3 (25%): Active Network' text (excluding inline JS)
    html_before_script = page_html.split('<script>')[0] if '<script>' in page_html else page_html
    assert 'Pool 3 (25%): Active Network' not in html_before_script, "Found forbidden Pool 3 text"
    
    # NEW: Check no corrupted strings
    assert 'TandaBil1V2' not in page_html and 'Oxaffed0e0' not in page_html and 'epochld' not in page_html, "Found corrupted string"
    
    # NEW: Check standalone hex codes (40 or 64 chars) are properly formatted
    import re as re_module
    hex_pattern = r'(?<!\w)(0x[0-9a-fA-F]{17,})(?!\w)'
    for match in re_module.finditer(hex_pattern, page_html):
        hex_str = match.group(1)
        hex_len = len(hex_str) - 2  # subtract '0x'
        
        # Skip if followed by ... (truncation indicator)
        end_pos = match.end()
        if end_pos + 3 <= len(page_html) and page_html[end_pos:end_pos+3] == '...':
            continue
        
        # Assert valid length: must be exactly 40 or 64 characters after '0x'
        assert hex_len in (40, 64), f"Invalid hex token length {hex_len}: {hex_str[:50]}..."
    
    # Check zero wp35-anchor
    assert 'class="wp35-anchor"' not in page_html, "Found forbidden wp35-anchor"

    # Check zero double-escaped ampersands
    assert '&amp;amp;' not in page_html, "Found double-escaped &amp;amp;"

    # Check zero WhitePaper (must be Whitepaper)
    assert 'WhitePaper' not in page_html, "Found forbidden WhitePaper (should be Whitepaper)"

    # Check required references present
    for ref in ('SR 11-7', 'CIS-8004', 'RFC 6962', 'RFC 8785'):
        assert ref in page_html, f"Missing required reference: {ref}"
    
    # NEW: Check no [object Object] in page
    assert "[object Object]" not in page_html, "Found [object Object] in page HTML"
    
    # NEW: Check zero literal backticks inside any <td>...</td> cell
    td_matches = re.findall(r'<td[^>]*>(.*?)</td>', page_html, re.DOTALL)
    for td_content in td_matches:
        assert '`' not in td_content, f"Found literal backtick in <td>: {td_content[:50]}..."
    
    # NEW: Check zero forbidden patterns and no double-backslash corruption
    html_before_script = page_html.split('<script>')[0] if '<script>' in page_html else page_html
    
    forbidden_patterns = [
        "never write",
        "hard-blocked by airgapped draft-only",
        "reputation-weighted invitations",
        "extend trust capital",
        "Proof-of-Contribution",
        "Proof-of-Trust",
        "Part II: FluxNimbusAi TandaHBS Engine",
        "\\\\1"  # literal double-backslash followed by digit (corruption indicator)
    ]
    
    for pattern in forbidden_patterns:
        assert pattern not in html_before_script, f"Found forbidden pattern '{pattern}' in page HTML"
        assert pattern not in page_html, f"Found forbidden pattern '{pattern}' in full page HTML"

    # NEW: Check specific section headers and values appear in order
    idx_elim = page_html.find('3.1.3 Elimination')
    idx_complete = page_html.find('3.1.4 Complete')
    idx_500k = page_html.find('500,000')
    idx_exact = page_html.find('3.1.5 Exact')
    assert idx_elim != -1 and idx_complete != -1 and idx_500k != -1 and idx_exact != -1, "Missing required section headers/values"
    assert idx_elim < idx_complete < idx_500k < idx_exact, f"Section order incorrect: {idx_elim}, {idx_complete}, {idx_500k}, {idx_exact}"

    # NEW: Check no '1.5x rescue_72h_audit' and no double 'to to'
    assert '1.5x rescue_72h_audit' not in page_html, "Found forbidden '1.5x rescue_72h_audit'"
    assert re.search(r'\bto\s+to\b', page_html, re.I) is None, "Found forbidden double 'to to'"


def assert_web3_identifier_and_challenge_gate(page_html, llms_txt="", challenges_doc=None):
    """Assert web3 identifier and challenge gate constraints."""
    import re
    
    # Check for canonical web3 identifiers (if provided)
    if CANONICAL_WEB3_IDENTIFIERS:
        for ident in CANONICAL_WEB3_IDENTIFIERS:
            assert ident in page_html, f"Missing canonical web3 identifier: {ident}"
    
    # Check for forbidden corrupt patterns
    FORBIDDEN_CORRUPT_PATTERNS = [
        r'\\\\[0-9]',  # double-backslash followed by digit (regex corruption)
        r'<code>\\\\',  # code tag with literal backslash
    ]
    
    for pattern in FORBIDDEN_CORRUPT_PATTERNS:
        matches = re.findall(pattern, page_html)
        assert len(matches) == 0, f"Found {len(matches)} matches for forbidden pattern '{pattern}'"
    
    # Check wp35-id class elements have <=34 chars and no whitespace in content
    wp35_id_matches = re.findall(r'<code class="wp35-id">([^<]+)</code>', page_html)
    for match in wp35_id_matches:
        assert len(match) <= 34, f"wp35-id content exceeds 34 chars: {match}"
        assert not any(c.isspace() for c in match), f"wp35-id contains whitespace: {repr(match)}"
    
    # Check challenges document if provided
    if challenges_doc is not None:
        # Unwrap if dict with "challenges" key
        challenges_list = challenges_doc.get("challenges", []) if isinstance(challenges_doc, dict) else challenges_doc
        
        assert len(challenges_list) == 17, f"Expected 17 challenges, got {len(challenges_list)}"
        
        for idx, challenge in enumerate(challenges_list):
            title = challenge.get("title", "")
            claim_under_test = challenge.get("claim_under_test", "")
            
            # Check no leading ^T\d+\s+ prefix on title and claim_under_test
            assert not re.match(r'^T\d+\s+', title), f"Challenge {idx} title has leading T-digit prefix: {title[:50]}"
            assert not re.match(r'^T\d+\s+', claim_under_test), f"Challenge {idx} claim_under_test has leading T-digit prefix: {claim_under_test[:50]}"


def self_test():
    """Self-test against golden markdown."""
    
    golden_path = Path('docs/TANDA_WHITEPAPER_2027_GOLDEN.md')
    if not golden_path.exists():
        print("FAIL: Golden markdown not found")
        return False
    
    golden_text = golden_path.read_text(encoding='utf-8')
    
    try:
        # Test two-chamber parser
        result_html = revb_two_chamber_and_notation_html(golden_text)
        
        # Count table rows in output
        row_pattern = r'<tr>'
        tr_matches = re.findall(row_pattern, result_html)
        
        # Subtract 1 for header row
        data_rows = len(tr_matches) - 1
        
        assert data_rows == 14, f"Expected 14 data rows, got {data_rows}"
        
        # Check each row has 4 td cells
        td_pattern = r'<td[ >]'
        for i, row_match in enumerate(re.finditer(r'<tr>.*?</tr>', result_html, re.DOTALL)):
            if i == 0:  # Skip header
                continue
            row_text = row_match.group(0)
            td_count = len(re.findall(td_pattern, row_text))
            assert td_count == 4, f"Row {i+1} has {td_count} cells, expected 4"
        
        print("PASS: Self-test successful")
        return True
        
    except Exception as e:
        print(f"FAIL: {e}")
        return False




def build_revc_parts(raw_sec_html: str, svgs_mod, golden_md: str, cornerstone_html: str) -> tuple[str, str]:
    """Transform canon sections_html into REVC parts with inline SVGs and equations.
    
    Returns (parts_1_to_3_html, works_cited_html).
    """
    import re
    
    # Step 1: Run post_upgrade_canon_html (without SVG injection at top)
    sec_html = post_upgrade_canon_html(raw_sec_html, "")
    
    # Step 2: Replace → with &rarr; and fix degraded -> patterns
    sec_html = sec_html.replace('\u2192', '&rarr;')
    sec_html = re.sub(r'degraded -&gt; (REASON_[A-Z_0-9]+)', r'degraded to \1', sec_html)
    
    # Step 3: Extract works-cited section and remove from sec_html
    works_cited_match = re.search(r'<section id="part-3-works-cited">.*?</section>', sec_html, re.DOTALL)
    if not works_cited_match:
        raise ValueError("Could not find part-3-works-cited section")
    
    works_cited_html = works_cited_match.group(0)
    
    # Strip manual <li>\d+\. prefixes to <li>
    works_cited_html = re.sub(r'<li>\d+\.\s*', '<li>', works_cited_html)
    
    # Remove works-cited from sec_html (keep outer </section> balanced)
    sec_html = sec_html[:works_cited_match.start()] + sec_html[works_cited_match.end():]
    
    # Step 4: Extract the 5 canon equation figures
    eq_figures = {}
    eq_ids = ['eq-hill-entropy', 'eq-helmholtz-dirichlet', 'eq-psti-concurrent', 
              'eq-utilization-valve', 'eq-pool3-stewardship']
    
    for eq_id in eq_ids:
        pattern = f'<figure[^>]*id="{eq_id}"[^>]*>.*?</figure>'
        match = re.search(pattern, sec_html, re.DOTALL)
        if match:
            eq_figures[eq_id] = match.group(0)
            # Remove from current position
            sec_html = sec_html[:match.start()] + sec_html[match.end():]
    

    # Define Algorithm 1 HTML for injection after eq-helmholtz-dirichlet
    alg_1_html = '<div class="wp36-algo-card wp35-alg" id="alg-quotient-hodge" role="region" aria-label="Algorithm 1: 6-Chain Quotient Hodge Netting and Mondrian Standing"><div class="wp35-alg-cap"><span>Algorithm 1</span> 6-Chain Quotient Hodge Netting &amp; 4-Strata Mondrian Standing (<code>T13</code>, <code>T17</code>)</div><button type="button" class="wp36-verify-chip" data-verify-preset="T17" aria-label="Verify T17 Live">Verify T17 Live</button><div class="wp35-alg-io"><strong>Input:</strong> Multi-chain CAIP-10 settlements &amp; relays across chains <code>{1, 480, 8453, 137, 42161, 10}</code>; PoH &amp; gas signals. <strong>Output:</strong> Coarse bucket <code>Q_Delta</code>, band <code>B_k</code>, signed <code>TrustAttestationV2</code>.</div><ol><li><strong>CAIP-10 DSU Contraction:</strong> Merge accounts sharing pure-EOA 20B hex, verified bilateral <code>CrossChainLinkV1</code> or <code>(controllerRoot, initCodeHash)</code>, shared <code>sponsorCommitment</code> / <code>nullifierHash</code> / <code>72h</code> gas-seed (<code>&ge;80%</code> share), or <code>&le;900s</code> CCTP V2 self-relay into super-nodes <var>V</var><sub>quot</sub>, dropping self-loops.</li><li><strong>Two-Pass Anti-Parallel Netting:</strong> Sum parallel directed super-node flows and cancel 2-cycle wash, retaining strictly positive net directed edges <var>f</var><sub>e</sub> &gt; 0.</li><li><strong>Component Hodge Potential Solve:</strong> Solve (<var>B</var><sup>&top;</sup><var>W</var><var>B</var>)<var>&phi;</var> = <var>B</var><sup>&top;</sup><var>f</var> per component and extract acyclic flow <var>f</var><sub>acyc,e</sub> = max(0, min(<var>f</var><sub>e</sub>, <var>&phi;</var><sub>v</sub> &minus; <var>&phi;</var><sub>u</sub>)).</li><li><strong>SPD Screened Dirichlet Grounding:</strong> Solve (<var>L</var><sub>acyc</sub> + diag(<var>g</var><sub>eff</sub> + 0.25&middot;<var>V</var><sub>raw</sub> + 10<sup>&minus;3</sup><strong>1</strong>))<var>p</var> = <var>g</var><sub>eff</sub> and set <var>&psi;</var><sub>u</sub> = tanh(4<var>p</var><sub>u</sub>) &isin; [0, 1).</li><li><strong>Economic Hill Breadth (<var>q</var> = 1):</strong> Apply $25 Ethereum L1 and $10 L2 floors to compute <var>N</var><sub>eff</sub><sup>(econ)</sup> = exp(&minus;&sum;<sub>c</sub> <var>p</var><sub>c</sub> ln <var>p</var><sub>c</sub>).</li><li><strong>Monotone Synthesis &amp; 4-Strata Mondrian Gate:</strong> Map pure-bytecode neutral features (<code>[A3]</code>) through <var>C</var><sup>1</sup> PCHIP curves and Empirical-Bayes shrinkage to assign <code>B0..B5</code> (<code>50/100 B1</code> cold-start dignity, <code>d(PoT)/d(Balance) == 0</code>).</li></ol></div>'

    # Step 5: Re-insert equations at reading positions
    # eq-hill-entropy before <h3>4.3
    if 'eq-hill-entropy' in eq_figures:
        h3_43_match = re.search(r'<h3[^>]*>4\.3', sec_html)
        if h3_43_match:
            sec_html = sec_html[:h3_43_match.start()] + eq_figures['eq-hill-entropy'] + '\n' + sec_html[h3_43_match.start():]
    
    # eq-helmholtz-dirichlet before <h2 id="part-2-psti-proofs">
    if 'eq-helmholtz-dirichlet' in eq_figures:
        psti_proofs_match = re.search(r'<h2 id="part-2-psti-proofs">', sec_html)
        if psti_proofs_match:
            sec_html = sec_html[:psti_proofs_match.start()] + eq_figures['eq-helmholtz-dirichlet'] + '\n' + alg_1_html + '\n' + sec_html[psti_proofs_match.start():]
    
    # eq-psti-concurrent before <h3>5.3
    if 'eq-psti-concurrent' in eq_figures:
        h3_53_match = re.search(r'<h3[^>]*>5\.3', sec_html)
        if h3_53_match:
            sec_html = sec_html[:h3_53_match.start()] + eq_figures['eq-psti-concurrent'] + '\n' + sec_html[h3_53_match.start():]
    
    # eq-utilization-valve before <h3>4.3 Elimination
    if 'eq-utilization-valve' in eq_figures:
        h3_43_elim_match = re.search(r'<h3[^>]*>4\.3 Elimination', sec_html)
        if h3_43_elim_match:
            sec_html = sec_html[:h3_43_elim_match.start()] + eq_figures['eq-utilization-valve'] + '\n' + sec_html[h3_43_elim_match.start():]
    
    # revb_eq34_html() right after <h3>5.0...</h3>
    h3_50_match = re.search(r'<h3[^>]*>5\.0.*?</h3>', sec_html, re.DOTALL)
    if h3_50_match:
        eq34_html = revb_eq34_html()
        insert_pos = h3_50_match.end()
        sec_html = sec_html[:insert_pos] + '\n' + eq34_html + sec_html[insert_pos:]
    
    # revb_eq33_html() before <h3>5.2 Pool 2
    if 'eq-pool3-stewardship' in eq_figures:
        h3_52_match = re.search(r'<h3[^>]*>5\.2 Pool 2', sec_html)
        if h3_52_match:
            eq33_html = revb_eq33_html()
            sec_html = sec_html[:h3_52_match.start()] + eq33_html + '\n' + sec_html[h3_52_match.start():]
    
    # eq-pool3-stewardship before <h3>5.4 UX Spend
    if 'eq-pool3-stewardship' in eq_figures:
        h3_54_match = re.search(r'<h3[^>]*>5\.4 UX Spend', sec_html)
        if h3_54_match:
            sec_html = sec_html[:h3_54_match.start()] + eq_figures['eq-pool3-stewardship'] + '\n' + sec_html[h3_54_match.start():]
    
    # Step 6: Inline all 4 SVGs
    # revb_svg_dual_pillar() before </section> of #sec-0
    sec0_end = sec_html.find('</section>', sec_html.find('id="sec-0"'))
    if sec0_end != -1:
        svg_dual = svgs_mod.revb_svg_dual_pillar()
        sec_html = sec_html[:sec0_end] + svg_dual + '\n' + sec_html[sec0_end:]
    
    # revb_svg_hbs_pipeline() right before <h2 id="part-2-symbolic-engine">
    symbolic_engine_match = re.search(r'<h2 id="part-2-symbolic-engine">', sec_html)
    if symbolic_engine_match:
        svg_hbs = svgs_mod.revb_svg_hbs_pipeline()
        sec_html = sec_html[:symbolic_engine_match.start()] + svg_hbs + '\n' + sec_html[symbolic_engine_match.start():]
    
    # revb_svg_conservation() before </section> of #sec-5
    sec5_end = sec_html.find('</section>', sec_html.find('id="sec-5"'))
    if sec5_end != -1:
        svg_conservation = svgs_mod.revb_svg_conservation()
        sec_html = sec_html[:sec5_end] + svg_conservation + '\n' + sec_html[sec5_end:]
    
    # revb_svg_zk_smt_ruler() before </section> of #sec-7
    sec7_end = sec_html.find('</section>', sec_html.find('id="sec-7"'))
    if sec7_end != -1:
        svg_zk = svgs_mod.revb_svg_zk_smt_ruler()
        
        # Inject Algorithm 3 card right before SVG ruler
        alg_3_html = '''<div class="wp36-algo-card wp35-alg" id="alg-smt-claim-v2" role="region" aria-label="Algorithm 3: verifyStewardPocNInfo and 97-Byte RFC 6962 Bitmap Claim">
    <div class="wp35-alg-cap"><span>Algorithm 3</span> <code>verifyStewardPocNInfo</code> &amp; 97-Byte RFC 6962 Bitmap Claim (<code>T8</code>, <code>T10</code>, <code>T16</code>)</div>
    <div class="wp35-alg-io"><strong>Input:</strong> <code>epochId</code>, <code>leafIndex</code>, <code>(pool1Wei, pool2Wei, pool3Wei, flags)</code>, <code>claimSecret</code> or EIP-712 <code>claimerSig</code>, 256-level sibling witness. <strong>Output:</strong> Off-chain <code>n_info</code> verification or Phase-2 <code>claimWithCommitmentV2</code> transfer.</div>
    <ol>
      <li><strong>Zero-Pin &amp; Sunset Gate:</strong> Revert with <code>FounderExcluded()</code> if <code>recipient</code> or signer is in the 6-address zero-pin set; enforce Phase-2 On-Chain Vault Held Behind 5 Objective Launch Gates until Gates <code>G1..G5</code> clear.</li>
      <li><strong>Bitmap Replay Check:</strong> Compute <code>word = leafIndex &gt;&gt; 8</code> and <code>mask = 1 &lt;&lt; (leafIndex &amp; 255)</code>; revert with <code>ERR_ALREADY_CLAIMED</code> if <code>(claimedBitmap[epochId][word] &amp; mask) != 0</code>.</li>
      <li><strong>83-Byte Client-ZK Commitment:</strong> Compute <code>claimCommitment = keccak256("TANDAPOC_CLAIM_V2" || uint64(480) || address(vault) || uint64(epochId) || bytes32(claimSecret))</code> (83 bytes, 0 PII bytes).</li>
      <li><strong>Mempool Front-Run Immunity:</strong> Verify lower-half <code>secp256k1</code> EIP-712 <code>PocClaimV2</code> signature over <code>(epochId, leafIndex, recipient, totalWei, deadline)</code> so mempool observers cannot redirect payout.</li>
      <li><strong>97-Byte RFC 6962 Leaf &amp; Depth-256 Walk:</strong> Hash <code>leaf = keccak256(0x00 || uint64(epochId) || claimCommitment || uint128(pool1Wei) || uint128(pool2Wei) || uint128(pool3Wei) || uint64(flags))</code> (97 bytes) and fold 256 levels via <code>keccak256(0x01 || left || right)</code> (Phase-1 off-chain mirror uses tagged SHA-256 <code>TSE-P1-LF</code> / <code>TSE-P1-N0</code>); assert equality with <code>epochRoots[epochId]</code>.</li>
      <li><strong>CEI Latch &amp; Exact Transfer:</strong> Set <code>claimedBitmap[epochId][word] |= mask</code> before transferring <code>totalWei = pool1Wei + pool2Wei + pool3Wei</code> via <code>SafeERC20.safeTransfer</code> (<code>0</code> wei conservation drift).</li>
      <li><strong>O(1) 26-Epoch Dormant Close:</strong> After <code>H_claim = 26</code> active epochs (+ <code>90d</code> World ID 4.0 recovery hold), <code>sweepExpiredEpoch(epochId)</code> burns 50% of unclaimed residual and routes 50% to the FIFO FP Appeal Buffer in <code>&lt;40k</code> gas.</li>
    </ol>
  </div>'''
        
        sec_html = sec_html[:sec7_end] + alg_3_html + '\n' + svg_zk + '\n' + sec_html[sec7_end:]
    
    # Step 7: Move <section id="sec-4"> immediately before <section id="sec-3">
    sec4_match = re.search(r'<section id="sec-4">.*?</section>', sec_html, re.DOTALL)
    sec3_match = re.search(r'<section id="sec-3">.*?</section>', sec_html, re.DOTALL)
    
    if sec4_match and sec3_match:
        sec4_html = sec4_match.group(0)
        # Remove sec-4 from current position
        sec_html = sec_html[:sec4_match.start()] + sec_html[sec4_match.end():]
        
        # Re-find sec-3 position after removal
        sec3_match = re.search(r'<section id="sec-3">.*?</section>', sec_html, re.DOTALL)
        if sec3_match:
            # Insert sec-4 before sec-3
            sec_html = sec_html[:sec3_match.start()] + sec4_html + '\n' + sec_html[sec3_match.start():]
    
    # Step 8: Insert revb_master_notation_html right before closing </div> of #part-1-executive-thesis
    part1_start = sec_html.find('id="part-1-executive-thesis"')
    if part1_start != -1:
        # Find the closing </div> for part-1
        part2_start = sec_html.find('id="part-2-tandahbs-proof-of-trust"', part1_start)
        if part2_start != -1:
            # Find last </div> before part-2
            search_range = sec_html[part1_start:part2_start]
            last_div_close = search_range.rfind('</div>')
            if last_div_close != -1:
                insert_pos = part1_start + last_div_close
                notation_html = revb_master_notation_html(golden_md)
                sec_html = sec_html[:insert_pos] + notation_html + '\n' + sec_html[insert_pos:]
    
    # Step 9: Insert revb_two_chamber_seam_html between part-2 and part-3
    part2_end = sec_html.find('</section>', sec_html.find('id="part-2-tandahbs-proof-of-trust"'))
    part3_start = sec_html.find('<section id="part-3-tanda-proof-of-contribution">')
    
    if part2_end != -1 and part3_start != -1:
        two_chamber_html = revb_two_chamber_seam_html()
        # Insert after part-2 closing </section>
        insert_pos = part2_end + len('</section>')
        sec_html = sec_html[:insert_pos] + '\n' + two_chamber_html + sec_html[insert_pos:]
    
    # Step 10: Add id="spend-comfort-table" to the table in 5.1 Spend Comfort Ceilings
    spend_comfort_section = re.search(r'<h3[^>]*>5\.1 Spend Comfort Ceilings.*?</h3>(.*?)<h3', sec_html, re.DOTALL)
    if spend_comfort_section:
        section_content = spend_comfort_section.group(0)
        # Find the table and add id
        table_match = re.search(r'<table([^>]*)>', section_content)
        if table_match and 'id="spend-comfort-table"' not in table_match.group(0):
            new_table_tag = f'<table{table_match.group(1)} id="spend-comfort-table">'
            updated_section = section_content.replace(table_match.group(0), new_table_tag, 1)
            sec_html = sec_html.replace(section_content, updated_section, 1)
    
    # Step 11: Remove duplicate B1..B5 table in 5.4 UX Spend Comfort Ladder
    ux_spend_section = re.search(r'<h3[^>]*>5\.4 UX Spend Comfort Ladder.*?</h3>(.*?)<h3', sec_html, re.DOTALL)
    if ux_spend_section:
        section_content = ux_spend_section.group(0)
        # Find and remove the tbl-wrap div with table
        tbl_wrap_match = re.search(r'<div[^>]*class="tbl-wrap"[^>]*>.*?</table></div>', section_content, re.DOTALL)
        if tbl_wrap_match:
            replacement = '<p style="margin:.65rem 0;max-width:52rem">Canonical Spend Comfort bounds (<code>B1</code> to <code>B5</code>) are defined once in <a href="#spend-comfort-table">Section 2.3.1 Spend Comfort Ceilings</a> above.</p>'
            updated_section = section_content.replace(tbl_wrap_match.group(0), replacement, 1)
            sec_html = sec_html.replace(section_content, updated_section, 1)
    
    # Step 12: Transform 7.2 Universal Agentic Settlement Standard list
    settlement_section = re.search(r'<h3[^>]*>7\.2 Universal Agentic Settlement Standard.*?</h3>.*?(?=<h[23]|</section>)', sec_html, re.DOTALL)
    if settlement_section:
        section_content = settlement_section.group(0)
        # Find the <ol> and transform it
        ol_match = re.search(r'<ol[^>]*>(.*?)</ol>', section_content, re.DOTALL)
        if ol_match:
            ol_content = ol_match.group(1)
            # Extract items
            li_items = re.findall(r'<li[^>]*>(.*?)</li>', ol_content, re.DOTALL)
            
            if len(li_items) >= 12:
                # Item 1 and 2 become <p>, Algorithm 2 card, then item 12 becomes <p>
                new_html = f'<p>{li_items[0]}</p>\n<p>{li_items[1]}</p>\n'
                
                # Inject Algorithm 2 card here
                alg_2_html = '''<div class="wp36-algo-card wp35-alg" id="alg-verify-standing" role="region" aria-label="Algorithm 2: verifyTandaStanding 9-Step Pre-Settlement Verifier">
    <div class="wp35-alg-cap"><span>Algorithm 2</span> <code>verifyTandaStanding</code> Deterministic 9-Step Pre-Settlement Verifier (<code>T1</code>, <code>T3</code>, <code>T12</code>)</div>
    <div class="wp35-alg-io"><strong>Input:</strong> Signed 10-field EIP-712 v4 <code>TrustAttestationV2</code> lease, request tuple <code>(chainId, caller, callContextHash, amountUsdcMicros)</code>. <strong>Output:</strong> <code>OK_STANDING_VERIFIED</code> or deterministic fail-closed revert/veto code.</div>
    <ol>
      <li><strong>Signature &amp; Dual-Epoch Key Check:</strong> Verify lower-half <code>secp256k1</code> EIP-712 signature (<code>version: "4.0"</code>, <code>chainId: 480</code>) against active or 48h-overlap <code>OracleKeyManifest</code> signer; reject revoked keys with <code>ERR_ORACLE_KEY_REVOKED</code>.</li>
      <li><strong>Cross-Chain Scope Bitmask Check:</strong> Assert target execution network bit is enabled in attestation scope; else reject with <code>ERR_CHAIN_SCOPE_MISMATCH</code>.</li>
      <li><strong>Temporal &amp; Finalized-Block Freshness:</strong> Assert <code>iat &le; nowSec &le; exp</code> (<code>TTL &le; 300s</code>); on upstream RPC/indexer lag without hard veto, degrade calmly to <code>REASON_DEGRADED_B1_SAFE</code> ($50 <code>B1</code> cap, never false $0 quarantine).</li>
      <li><strong>Scoped Actuation Nonce Check (Proposition 5):</strong> Consume atomic 4-tuple <code>(actuationNonce, chainId, caller, callContextHash)</code> + <code>TANDAHBS_AUD_V1</code> <code>taskNonce</code>, blocking cross-chain and EIP-7702 nested-context replays.</li>
      <li><strong>Hard Veto &amp; Identity-Drift Check:</strong> Assert <code>bandCode != 0</code>, <code>capUsdcMicros &gt; 0</code>, and zero uncooled ERC-8004 <code>M1/M2/M3</code> mutation (<code>Quarantined_B0</code>).</li>
      <li><strong>Epistemic Assurance Floor:</strong> Assert 4-Strata Mondrian lower bound <code>assuranceLowerBoundBp</code> meets required transaction stratum floor (<code>&ge; 6000 bp</code> for Paradiso evaluator seats).</li>
      <li><strong>Live HBA Sponsor Kill-Switch:</strong> If actor is a sponsored HBA (<code>delegationDepth &ge; 1</code>), assert <code>mandateRegistry.isActive(mandateId) == true</code> and heartbeat age <code>&le; 900s</code>.</li>
      <li><strong>Integer Micro-USDC CTSLP Headroom:</strong> Assert <code>amountUsdcMicros &le; min(capUsdcMicros, exposureHeadroomMicros, Cap_HBA_live)</code> under atomic 300s sliding-window lineage reservation (<code>BigInt</code> micro-USDC, zero floats).</li>
      <li><strong>Audit Receipt Emission:</strong> Commit reservation slice and emit signed approval receipt <code>OK_STANDING_VERIFIED</code> in sub-5ms local verification time.</li>
    </ol>
  </div>'''
                
                new_html += alg_2_html + '\n'
                new_html += f'<p>{li_items[12]}</p>'
                
                updated_section = section_content.replace(ol_match.group(0), new_html, 1)
                sec_html = sec_html.replace(section_content, updated_section, 1)
    
    # Step 13: Replace sec-10 with new omnichannel intake section
    sec10_pattern = r'<section id="sec-10">.*?</section>'
    sec10_match = re.search(sec10_pattern, sec_html, re.DOTALL)
    if sec10_match:
        new_sec10 = '''<section id="sec-10"><span id="sec-3-4-omnichannel"></span><h2>3.4 10-Channel Sovereign Omnichannel Intake, Airlock v2 &amp; Appeal Protocol</h2>
<p style="margin:.65rem 0;max-width:52rem">Phase-1 Proof of Contribution River attribution is <strong>active off-chain today</strong> across 10 live channels with deterministic airlock normalization and zero-backscatter AgentMail routing.</p>

<h3>Plane-0 Airlock Normalizer v2 + Zero-Tool Q-LLM</h3>
<p>All submissions pass through <code>airlock_normalizer_v2</code> with zero-tool Q-LLM extraction, ensuring deterministic sanitization and zero raw HTML echoing.</p>

<h3>3-Pod Scoped AgentMail Keys &amp; Silent HTTP 202 Zero-Backscatter Quarantine</h3>
<p>Three pod-isolated, least-privilege AgentMail API keys (physically separated from CI-only <code>valorcorp</code>) grant <code>inbox_read</code>, <code>message_read</code>, and poller-only <code>message_send</code> while fixing <code>label_spam_read</code>, <code>label_blocked_read</code>, and <code>label_unauthenticated_read</code> to <code>False</code>, omitting <code>message_delete</code>, and withholding quarantine-release rights. Outbound diagnostic replies enforce positive <code>SPF == pass</code>, <code>DKIM/DMARC == pass</code>, <code>Reply-To == From</code> alignment, <code>48h</code> <code>event_id</code> deduplication, and deterministic <code>Idempotency-Key</code> headers; unauthenticated or spoofed traffic enters silent <code>HTTP 202</code> quarantine (<code>0</code> bounce replies, <code>0</code> reflection backscatter).</p>

<h3>16-Hex Salted Zero-PII + 83B TANDAPOC_CLAIM_V2 &rarr; 97B RFC-6962 SMT Leaves</h3>
<p>Claims use 16-hex salted zero-PII identifiers with 83-byte <code>TANDAPOC_CLAIM_V2</code> payloads transformed into 97-byte RFC-6962 Sparse Merkle Tree leaves.</p>

<h3>Blinded ERC-8183 Appeal Triads (&lambda;_min &ge; 0.20)</h3>
<p>Appeals use blinded ERC-8183 triads with minimum lambda threshold <code>lambda_min &gt;= 0.20</code>, gated by explicit <code>[HUMAN_GATE]</code> authorization (zero Founder handles).</p>

<h3>Priority Tiers P0..P3</h3>
<table id="watchtower-sla-table" class="wp35-stack-table">
<thead><tr><th data-label="Tier">Tier</th><th data-label="SLA Target">SLA Target</th><th data-label="Attribution">Attribution</th><th data-label="Routing">Routing</th></tr></thead>
<tbody>
<tr><td><code>P0</code></td><td><code>&lt; 1h</code></td><td><code>[RESCUE-72H] Settlement &amp; Self-Rescue</code></td><td>Permissionless 72h refundExpired() self-rescue (Delta_rescue = 0) and incident alert</td></tr>
<tr><td><code>P1</code></td><td><code>&lt; 24h</code></td><td><code>Support &amp; Manifest Doctor</code></td><td>SPF/DKIM/DMARC-verified diagnostic reply with 0 PII bytes stored</td></tr>
<tr><td><code>P2</code></td><td><code>Epoch batch (5s sandbox)</code></td><td><code>Stage-0 Kaizen &amp; PoC Intake</code></td><td>83B TANDAPOC_CLAIM_V2 commitment &rarr; 5s sandbox &rarr; 97B RFC 6962 SMT leaf</td></tr>
<tr><td><code>P3</code></td><td><code>&lt; 15m alert / &lt; 2h brief</code></td><td><code>OCC Part 15 &amp; SR 11-7 Advisory</code></td><td>Zero-Jacobian MRM brief, regulatory boundary check, and blinded ERC-8183 appeal triad</td></tr>
</tbody>
</table>

<div class="hero-ctas" style="margin-top:1.1rem">
<button type="button" class="hc hc1" data-open-poc-drawer>Submit PoC Contribution</button>
<a class="hc hc2" href="mailto:tandabill@agentmail.to?subject=%5BPOC%5D">Email Lane</a>
</div>
</section>'''
        sec_html = sec_html.replace(sec10_match.group(0), new_sec10, 1)
    
    # Step 14: Transform sec-11 list and renumber headings
    sec11_pattern = r'<section id="sec-11">.*?</section>'
    sec11_match = re.search(sec11_pattern, sec_html, re.DOTALL)
    if sec11_match:
        # Replace with Two-Act Cryptographic Genesis Key Tombstone & Sovereign Sunset section
        new_sec_3_4_sunset = '''<section id="sec-3-4-sunset"><span id="sec-3-5-sunset"></span><span id="sec-11"></span><h2>3.5 Two-Act Cryptographic Genesis Key Tombstone &amp; Sovereign Sunset</h2><p>Irreversible Two-Act sunset ratchets active Genesis publishers <code>2 &rarr; 1 &rarr; 0</code> via <code>TandaGenesisSunsetRegistry</code> (<code>isTombstoned</code> latch to <code>0x000000000000000000000000000000000000dEaD</code>). Act II atomically invokes <code>TandaRiverVaultV2</code>.<code>onAct2RomeoFinalSunset</code> and sets <code>POLVault104</code> <code>owner() == address(0)</code> after 7 clusters, 26 epochs, and 91-day soak, while <code>72h refundExpired()</code> remains permanently unhooked and all Sovereign Trinity addresses stay hard-pinned at <code>0 $TANDA</code> forever.</p></section>'''
        sec_html = sec_html.replace(sec11_match.group(0), new_sec_3_4_sunset, 1)
    
    # Remove sec-9 (V3.3 QA table) and insert Verified Zero-Leak Public Boundary paragraph before closing </section> of #part-2-tandahbs-proof-of-trust
    sec9_pattern = r'<section id="sec-9">.*?</section>'
    sec9_match = re.search(sec9_pattern, sec_html, re.DOTALL)
    if sec9_match:
        sec_html = sec_html[:sec9_match.start()] + sec_html[sec9_match.end():]
    
    # Find closing </section> of part-2-tandahbs-proof-of-trust and insert Verified Zero-Leak paragraph before it
    part2_start = sec_html.find('id="part-2-tandahbs-proof-of-trust"')
    if part2_start != -1:
        part2_section_end = sec_html.find('</section>', part2_start)
        if part2_section_end != -1:
            verified_zero_leak_para = '<span id="sec-9"></span><p style="margin:.65rem 0;max-width:52rem"><em>Verified Zero-Leak Public Boundary</em> (<code>v3.6.1</code>): All canonical outputs are validated against zero-leak boundary conditions with deterministic audit trails.</p>'
            sec_html = sec_html[:part2_section_end] + '\n' + verified_zero_leak_para + sec_html[part2_section_end:]
    
    # Step 15: Renumber headings cleanly with Part I/II/III split at part-3-tanda-proof-of-contribution
    
    # First-Things-First Relocation of sec-8 into Part I Section 1.3
    sec8_match = re.search(r'<section id="sec-8">.*?</section>', sec_html, re.DOTALL)
    if sec8_match:
        sec8_content = sec8_match.group(0)
        
        # Remove sec-8 from current position
        sec_html = sec_html[:sec8_match.start()] + sec_html[sec8_match.end():]
        
        # Renumber headings within sec-8 content
        sec8_content = re.sub(r'<h2>7\. Live Chain-', '<h2>1.3 Live Chain-', sec8_content)
        sec8_content = re.sub(r'<h3>7\.1 ', '<h3>1.3.1 ', sec8_content)
        sec8_content = re.sub(r'<h3>7\.2 ', '<h3>1.3.2 ', sec8_content)
        sec8_content = re.sub(r'<h3>7\.3 ', '<h3>1.3.3 ', sec8_content)
        
        # Replace opening tag with new id and span anchor
        sec8_content = sec8_content.replace('<section id="sec-8">', '<section id="sec-1-3-live-escrow"><span id="sec-8"></span>', 1)
        
        # Find sec-1 end position in Part I and insert sec-8 after it
        sec1_end_match = re.search(r'<section id="sec-1">.*?</section>', sec_html, re.DOTALL)
        if sec1_end_match:
            insert_pos = sec1_end_match.end()
            sec_html = sec_html[:insert_pos] + '\n' + sec8_content + sec_html[insert_pos:]
    
    # Split sec_html at '<section id="part-3-tanda-proof-of-contribution">' for zero-overlap renumbering
    part3_split_marker = '<section id="part-3-tanda-proof-of-contribution">'
    part3_index = sec_html.find(part3_split_marker)
    
    if part3_index != -1:
        # Part I/II slice (before part-3)
        part_i_ii_slice = sec_html[:part3_index]
        
        # Step 15a: Renumber Part I/II headings via literal prefix mappings
        part_i_ii_mappings = [
            ('0. Five-Layer Consensus Thesis:', '1.1 Five-Layer Consensus Thesis:'),
            ('<h2>Executive Reality Check:', '<h2>1.2 Executive Reality Check:'),
            ('<h2>1. 90-Second Fiduciary', '<h2>1.4 90-Second Fiduciary'),
            ('<h3>1.1 Empirical Crypto', '<h3>1.4.1 Empirical Crypto'),
            ('<h2>3. Constitutional Principles', '<h2>1.5 Constitutional Principles'),
            ('<h2>2. Plain-English Fiduciary', '<h2>1.6 Plain-English Fiduciary'),
            ('>3. Dual-Crown Architecture', '>2.1 Dual-Crown Architecture'),
            ('<h3>The Five Ethical Axioms</h3>', '<h3>2.1.1 The Five Ethical Axioms</h3>'),
            ('>4. Symbolic Behavioral Engine', '>2.2 Symbolic Behavioral Engine'),
            ('<h3>4.1 Pure-Bytecode', '<h3>2.2.1 Pure-Bytecode'),
            ('<h3>4.2 Temporal Kinematics', '<h3>2.2.2 Temporal Kinematics'),
            ('<h3>4.3 Counterparty Graph', '<h3>2.2.3 Counterparty Graph'),
            ('>5. Positive-Sum Trust Inequality', '>2.3 Positive-Sum Trust Inequality'),
            ('<h3>5.1 Spend Comfort', '<h3>2.3.1 Spend Comfort'),
            ('<h3>5.2 Formal Definition', '<h3>2.3.2 Formal Definition'),
            ('<h3>5.3 Formal Symbolic', '<h3>2.3.3 Formal Symbolic'),
            ('<h3>5.4 Counterweight Coupling', '<h3>2.3.4 Counterweight Coupling'),
            ('>6. Constitutional HBR Fairness', '>2.4 Constitutional HBR Fairness'),
            ('<h3>6.1 Seven Constitutional', '<h3>2.4.1 Seven Constitutional'),
            ('<h3>6.2 World ID', '<h3>2.4.2 World ID'),
            ('>7. Open Agentic Discovery', '>2.5 Open Agentic Discovery'),
            ('<h3>7.1 Zero-Key MCP', '<h3>2.5.1 Zero-Key MCP'),
            ('<h3>7.2 Universal Agentic', '<h3>2.5.2 Universal Agentic'),
            ('>8. Strictly Separated Private Calibration', '>2.6 Strictly Separated Private Calibration')
        ]
        
        for old_prefix, new_prefix in part_i_ii_mappings:
            if old_prefix in part_i_ii_slice:
                part_i_ii_slice = part_i_ii_slice.replace(old_prefix, new_prefix, 1)

        # Part III slice (from part-3 onwards)
        part_iii_slice = sec_html[part3_index:]
        
        # Step 15b: Renumber Part III headings via literal prefix mappings
        part_iii_mappings = [
            ('<h3>Pool Evolution:', '<h3>3.0 Pool Evolution:'),
            ('<h2>4. Genesis Supply', '<h2>3.1 Genesis Supply'),
            ('<h3>4.1 Genesis', '<h3>3.1.1 Genesis'),
            ('<h3>4.2 Utilization-Gated', '<h3>3.1.2 Utilization-Gated'),
            ('<h3>4.3 Elimination', '<h3>3.1.3 Elimination'),
            ('<h3>4.4 Complete', '<h3>3.1.4 Complete'),
            ('<h3>4.5 Exact', '<h3>3.1.5 Exact'),
            ('<h2>5. Effort-Fair', '<h2>3.2 Effort-Fair'),
            ('<h3>5.0 Four-Channel', '<h3>3.2.0 Four-Channel'),
            ('<h3>5.1 Unified Pool 1', '<h3>3.2.1 Unified Pool 1'),
            ('<h3>5.2 Pool 2', '<h3>3.2.2 Pool 2'),
            ('<h3>5.3 Pool 3', '<h3>3.2.3 Pool 3'),
            ('<h3>5.4 UX Spend', '<h3>3.2.4 UX Spend'),
            ('<h2>6. Dimensionless', '<h2>3.3 Dimensionless'),
            ('<h3>6.1 Closed-Loop', '<h3>3.3.1 Closed-Loop'),
            ('<h3>6.2 Chain-', '<h3>3.3.2 Chain-'),
            ('<h2>7. Live Chain-', '<h2>3.4 Live Chain-'),
            ('<h3>7.1 Verified', '<h3>3.4.1 Verified'),
            ('<h3>7.2 Security', '<h3>3.4.2 Security'),
            ('<h3>7.3 Scientific', '<h3>3.4.3 Scientific'),
            ('<h2>8. Adversarial Review', '<h2>3.5 Adversarial Review'),
            ('<h2>10. Canonical Proof', '<h2>3.7 Canonical Proof')
        ]
        
        for old_prefix, new_prefix in part_iii_mappings:
            if old_prefix in part_iii_slice:
                part_iii_slice = part_iii_slice.replace(old_prefix, new_prefix, 1)
        
        # Recombine
        sec_html = part_i_ii_slice + part_iii_slice
    else:
        print("WARNING: Could not find part-3-tanda-proof-of-contribution marker")
    
    # Part II: 2.1..2.6 and 2.2.1..2.5.2
    # Part III: 3.1 #sec-5 3.1.1..3.1.5, 3.2 #sec-6 3.2.0..3.2.4, etc.
    # This is complex - we'll add part headers and cornerstone
    
    # Add .wp35-part-header for Part II and Part III
    part2_header = '<h2 class="wp35-part-header">Part II: TandaHBS Proof of Trust Engine</h2>\n'
    part2_inject = sec_html.find('<section id="part-2-tandahbs-proof-of-trust">')
    if part2_inject != -1:
        sec_html = sec_html[:part2_inject] + part2_header + sec_html[part2_inject:]
    
    part3_header = '<h2 class="wp35-part-header">Part III: $TANDA Proof of Contribution</h2>\n'
    part3_inject = sec_html.find('<section id="part-3-tanda-proof-of-contribution">')
    if part3_inject != -1:
        sec_html = sec_html[:part3_inject] + part3_header + sec_html[part3_inject:]
    
    # Append cornerstone_html right before closing </section> of #part-3-tanda-proof-of-contribution
    part3_end = sec_html.rfind('</section>')
    if part3_end != -1:
        sec_html = sec_html[:part3_end] + cornerstone_html + '\n' + sec_html[part3_end:]
    
    return (sec_html, works_cited_html)



if __name__ == '__main__':
    import sys
    success = self_test()
    sys.exit(0 if success else 1)