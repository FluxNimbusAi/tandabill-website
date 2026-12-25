#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""WP 2027 REV-B sections generator (DM11-TBW-A3).

Law S0 clean: zero em/en dashes, zero double hyphens in prose, zero spaced hyphens.
Pure UTF-8 LF.
"""

import html
import re
from pathlib import Path


def revb_header_controls_html(git_sha: str, policy_hash: str) -> str:
    """Generate header controls with lens bar and utility strip."""
    sha_short = git_sha[:12] if len(git_sha) >= 12 else git_sha
    
    return f'''<div class="wp35-header-controls">
<div class="wp35-print-stamp" aria-hidden="true">
Whitepaper v3.5 Canon | {sha_short} | {policy_hash}
</div>

<div id="wp35-lens-bar" class="wp35-lens-bar" role="toolbar" aria-label="Lens controls">
<button type="button" class="wp35-lens-btn" data-set-lens="all" aria-pressed="true">All Layers</button>
<button type="button" class="wp35-lens-btn" data-set-lens="human" aria-pressed="false">Human Reader</button>
<button type="button" class="wp35-lens-btn" data-set-lens="builder" aria-pressed="false">Builder</button>
<button type="button" class="wp35-lens-btn" data-set-lens="academic" aria-pressed="false">Academic</button>
</div>
<span id="wp35-lens-status" class="wp35-lens-note">Showing complete canonical v3.5 specification (Parts I to IV, 16 theorems, 46/46 proofs).</span>

<details class="wp35-tools-drawer"><summary><span>Researcher &amp; Agent Tools</span><span aria-hidden="true">&#9662;</span></summary>
<div id="wp35-utility-strip" class="wp35-utility-strip" role="toolbar" aria-label="Utility controls">
<a href="/llms-full.txt" class="wp35-util-pill" download>Machine Corpus</a>
<button type="button" class="wp35-util-pill" data-copy-verify-cmd="true">Copy 46 Proof Runner</button>
<a href="/whitepaper/manifest.sha256.json" class="wp35-util-pill" download>SHA Manifest</a>
<button type="button" class="wp35-util-pill" data-trigger-print="true">Print Academic PDF</button>
<button type="button" class="wp35-util-pill" data-toggle-cite="true">Cite Specification</button>
</div></details>

<details id="wp35-cite-drawer" class="wp35-cite-drawer">
<summary>Cite Whitepaper v3.5</summary>
<div class="wp35-cite-content">
<p><strong>APA:</strong> FluxNimbusAi (2026). <em>Whitepaper v3.5: Zero Jacobian Proof and Active PoC Trust Engine</em>. Pinned commit {sha_short}. Retrieved from https://tandabill.world/whitepaper/</p>

<pre id="wp35-bibtex-code"><code>@techreport{{fluxnimbusai2026whitepaper,
  title={{Whitepaper v3.5: Zero Jacobian Proof and Active PoC Trust Engine}},
  author={{FluxNimbusAi Research Collective}},
  year={{2026}},
  month={{dec}},
  note={{Pinned commit {sha_short}. Available at https://tandabill.world/whitepaper/}},
  type={{technical report}},
  url={{https://tandabill.world/whitepaper/}}
}}</code></pre>

<button type="button" class="wp35-cite-btn" data-copy-bibtex="true">Copy BibTeX</button>
<button type="button" class="wp35-cite-btn" data-copy-sha="{sha_short}">Copy SHA</button>

<p><small>For formal verification details see <a href="/docs/SR11_7_ZERO_JACOBIAN_BRIEF.html">SR11.7 Zero Jacobian Brief</a>.</small></p>
</div>
</details>
</div>'''


def revb_two_chamber_and_notation_html(golden_md_text: str) -> str:
    """Parse canonical 14-row master notation table and render two-chamber grid."""
    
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
    
    # Build two-chamber seam HTML
    chamber_html = '''<div id="two-chamber-ip-seam" class="wp35-chamber-grid">
<div class="chamber-panel chamber-left">
<h3>Part II: FluxNimbusAi Trust Engine</h3>
<p>The proof-of-trust engine establishes cryptographic guarantees for balance invariants. The derivative relationship d(PoT)/d(Balance)==0 ensures that trust scores are invariant to balance fluctuations, preventing gaming through account manipulation.</p>
<p class="math-note">Key identity: d(PoT)/d(Balance) == 0</p>
</div>

<div class="chamber-panel chamber-right">
<h3>Part III: 0%-Insider Active-PoC $TANDA</h3>
<p>The token distribution model eliminates insider allocation entirely. All tokens enter circulation through verifiable Proof of Contribution mechanisms. The minting function is independent of TandaHBS standing band (B1 to B5), so trust scores buy zero tokens.</p>
<p class="math-note">Key identity: d(TANDA_mint)/d(Band) == 0</p>
<p class="status-badge">TRAIN-2 PAUSED_NO_GO</p>
</div>
</div>'''
    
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
    
    return f'''{chamber_html}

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
</div>'''


def revb_formula_cards_html() -> str:
    """Generate exactly 2 Tri-Layer formula cards."""
    
    return '''<div class="wp35-formula-cards">

<figure id="eq-pool1-saturation" class="wp35-formula-card tri-layer" data-theorem-id="T15">
<div class="card-header">
<span class="theorem-badge">Theorem T15</span>
<h4>EQ 3.3: Pool 1 Per-Bucket Saturation Valve</h4>
</div>

<div class="math-display">
<p><strong>Formula:</strong></p>
<math display="block">
<mrow>
<msub><mi>K</mi><mi>b</mi></msub>
<mo>=</mo>
<mn>300</mn>
<mo>&#8901;</mo>
<msub><mi>w</mi><mtext>0,b</mtext></msub>
</mrow>
</math>

<p><strong>Where:</strong></p>
<ul class="var-list">
<li><var>K<sub>b</sub></var>: Per-bucket saturation capacity for bucket b</li>
<li><var>w<sub>0</sub></var> = <code>[0.06, 0.08, 0.38, 0.14, 0.12, 0.22]</code>: Base weight vector across 6 buckets</li>
<li><var>Q<sub>target</sub></var> = <code>25</code>: Target queue depth per bucket</li>
</ul>

<p><strong>Verification Tests:</strong> test_42, test_43</p>
<p><strong>Cross-Reference:</strong> KZN-WP27-015</p>
</div>

<div class="plain-english">
<p>In simple terms: each bucket has its own capacity cap determined by 300 times its base weight. This prevents empty-bucket sniping while allowing real work across all 6 stages.</p>
</div>

<a href="#T15" class="wp35-verify-chip" data-verify-preset="T15">Verify T15 →</a>
</figure>

<figure id="eq-zero-jacobian" class="wp35-formula-card tri-layer" data-theorem-id="T7">
<div class="card-header">
<span class="theorem-badge">Theorem T7</span>
<h4>EQ 3.4: Zero Jacobian Condition (Exact 2x2)</h4>
</div>

<div class="math-display">
<p><strong>Formula:</strong></p>
<math display="block">
<mtable columnalign="left left" rowspacing=".2em" columnspacing="1em">
<mtr>
<mtd>
<mfrac>
<msup><mi mathvariant="normal">&#8706;</mi><mtext>PoT</mtext></msup>
<msub><mi mathvariant="normal">&#8706;</mi><mi>B</mi></msub>
</mfrac>
</mtd>
<mtd>
<mo>=</mo>
<mn>0</mn>
</mtd>
</mtr>
<mtr>
<mtd>
<mfrac>
<msup><mi mathvariant="normal">&#8706;</mi><mtext>PoT</mtext></msup>
<msub><mi mathvariant="normal">&#8706;</mi><mtext>TANDA_held</mtext></msub>
</mfrac>
</mtd>
<mtd>
<mo>=</mo>
<mn>0</mn>
</mtd>
</mtr>
<mtr>
<mtd>
<mfrac>
<msup><mi mathvariant="normal">&#8706;</mi><mtext>TANDA_mint</mtext></msup>
<msub><mi mathvariant="normal">&#8706;</mi><mtext>PoT_tip</mtext></msub>
</mfrac>
</mtd>
<mtd>
<mo>=</mo>
<mn>0</mn>
</mtd>
</mtr>
<mtr>
<mtd>
<mfrac>
<msup><mi mathvariant="normal">&#8706;</mi><mtext>TANDA_mint</mtext></msup>
<msub><mi mathvariant="normal">&#8706;</mi><mi>B</mi></msub>
</mfrac>
</mtd>
<mtd>
<mo>=</mo>
<mn>0</mn>
</mtd>
</mtr>
</mtable>
</math>

<p><strong>Jacobian Matrix J = 0 implies:</strong></p>
<ul class="var-list">
<li>Trust scores are completely independent of balance holdings</li>
<li>TANDA minting is independent of PoT tips and standing band</li>
<li>No partial derivatives exist between these variable pairs</li>
</ul>

<p><strong>Verification Tests:</strong> test_25, test_26</p>
<p><strong>Cross-Reference:</strong> KZN-WP27-007</p>
</div>

<div class="plain-english">
<p>This is the core security guarantee: trust scores and tips buy zero tokens, and holding tokens buys zero trust points. Both relationships are identically zero, eliminating major attack vectors.</p>
</div>

<a href="#T7" class="wp35-verify-chip" data-verify-preset="T7">Verify T7 →</a>
</figure>

</div>'''


def revb_participation_ramp_html() -> str:
    """Generate participation ramp section."""
    
    return '''<section id="participation-ramp" class="wp35-ramp">
<h2>Participation Ramp</h2>
<p>Three entry points for different contributor profiles:</p>

<div class="ramp-cards">
<div class="ramp-card">
<h3><a href="/invite/">Invite System</a></h3>
<p>Community-driven onboarding with reputation-weighted invitations. Existing members extend trust capital to new participants.</p>
</div>

<div class="ramp-card">
<h3><a href="/agents.md">Agent Protocol</a></h3>
<p>Autonomous agent integration specification. Machine-readable contract for AI participants in the Proof of Contribution network.</p>
</div>

<div class="ramp-card">
<h3><a href="/trust/">Trust Dashboard</a></h3>
<p>Real-time trust score visualization and historical trend analysis. Monitor your contribution impact across all layers.</p>
</div>
</div>
</section>'''


def revb_theorem_anchors_html() -> str:
    """Generate theorem anchors T1..T16."""
    
    anchors = []
    anchors.append('<div id="wp35-t-anchors" class="visually-hidden" aria-hidden="true">')
    for i in range(1, 17):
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
    
    # Add data-theorem-id to existing canon formula figures
    theorem_map = {
        'eq-hill-entropy': 'T2',
        'eq-helmholtz-dirichlet': 'T13',
        'eq-psti-concurrent': 'T3',
        'eq-utilization-valve': 'T9',
        'eq-pool3-stewardship': 'T14'
    }
    
    for fig_id, theorem_id in theorem_map.items():
        # Find the figure and add data-theorem-id attribute
        pattern = f'<figure[^>]*id="{fig_id}"[^>]*>'
        replacement = f'<figure data-theorem-id="{theorem_id}"'
        
        # Match opening tag and add attribute
        match = re.search(pattern, sec_html)
        if match:
            old_tag = match.group(0)
            new_tag = old_tag[:-1] + f' data-theorem-id="{theorem_id}">'
            sec_html = sec_html.replace(old_tag, new_tag, 1)
    
    # Append harmonic-log note inside eq-pool3-stewardship figure
    pool3_pattern = r'(<figure[^>]*id="eq-pool3-stewardship"[^>]*>.*?)(</figure>)'
    pool3_note = '\n<p class="harmonic-note">W_P3(w) harmonic-log contribution weighting applied.</p>\n'
    
    match = re.search(pool3_pattern, sec_html, re.DOTALL)
    if match:
        before_close = match.group(1)
        close_tag = match.group(2)
        sec_html = sec_html.replace(before_close + close_tag, 
                                    before_close + pool3_note + close_tag, 1)
    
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
        
        if th_count <= 4:
            # Narrow table: add wp35-stack-table class and data-label attributes
            full_match = re.sub(
                r'(<table)(\s+class="[^"]*")?', 
                lambda m: '<table class="wp35-stack-table"' + (m.group(2) or '') if not m.group(2) else m.group(0),
                full_match, count=1
            )
            # Add data-label to each td using stripped header text from preceding th
            headers = re.findall(r'<th[^>]*>(.*?)</th>', full_match, re.DOTALL)
            header_labels = [re.sub(r'<[^>]+>', '', h).strip() for h in headers]
            
            def add_td_label(td_match, labels=header_labels):
                td_content = td_match.group(1)
                # Find which column this is (approximate by counting tds before it)
                return f'<td data-label="{labels[0] if labels else ""}">{td_content}</td>'
            
            # Simple approach: assign labels sequentially per row
            td_parts = re.split(r'(<td[^>]*>.*?</td>)', full_match, flags=re.DOTALL)
            result_parts = []
            td_idx = 0
            for part in td_parts:
                if part.startswith('<td'):
                    label = header_labels[td_idx % len(header_labels)] if header_labels else ""
                    # Insert data-label into existing td tag
                    part = re.sub(r'<td([^>]*)>', f'<td data-label="{label}"\1>', part, count=1)
                    td_idx += 1
                result_parts.append(part)
            full_match = ''.join(result_parts)
        else:
            # Wide table: insert swipe-cue before table inside tbl-wrap
            swipe_cue = '<div class="wp35-swipe-cue" aria-hidden="true">Swipe horizontally for all columns &rarr;</div>'
            full_match = re.sub(
                r'(<div[^>]*class="[^"]*tbl-wrap[^"]*"[^>]*>)\s*(<table)',
                lambda m: m.group(1) + '\n' + swipe_cue + '\n' + m.group(2),
                full_match, count=1
            )
        
        return full_match
    
    sec_html = re.sub(
        r'<div[^>]*class="[^"]*tbl-wrap[^"]*"[^>]*>\s*<table[^>]*>.*?</table>\s*</div>',
        _transform_tbl_wrap,
        sec_html,
        flags=re.DOTALL
    )
    
    # Text replacements in sec_html
    sec_html = sec_html.replace('<code>d eta_t / d Band == 0</code>', '<code>&part;&eta;<sub>t</sub> / &part;Band = 0</code>')
    sec_html = sec_html.replace('"settlement custody"', '"non-custodial settlement"')
    sec_html = sec_html.replace('"Non-Custodial Escrow Custody"', '"Non-Custodial Escrow Settlement"')
    sec_html = sec_html.replace('"Proof-of-Contribution"', '"Proof of Contribution"')
    
    # Final prose hygiene: case-sensitive replacements (lowercase anchors stay untouched)
    sec_html = sec_html.replace('Non-Custodial Escrow Custody', 'Non-Custodial Escrow Settlement')
    sec_html = sec_html.replace('settlement custody', 'non-custodial settlement')
    sec_html = sec_html.replace('Proof-of-Contribution', 'Proof of Contribution')
    sec_html = sec_html.replace('proof-of-contribution network', 'Proof of Contribution network')
    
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
    
    # Check specific hash value
    assert '0xaffed0e0' in page_html, "Missing 0xaffed0e0 reference"
    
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

    # Check section order: part-1 < part-2 < sec-5 < part-3 < part-4
    assert page_html.index('id="part-1-executive-thesis"') < page_html.index('id="part-2-tandahbs-proof-of-trust"') < page_html.index('id="part-3-tanda-proof-of-contribution"') < page_html.index('id="sec-5"') < page_html.index('id="part-4-verifier-workbench"'), "Section order mismatch"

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


if __name__ == '__main__':
    import sys
    success = self_test()
    sys.exit(0 if success else 1)