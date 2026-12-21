#!/usr/bin/env python3
"""Deterministic compiler for TANDA WhitePaper v2.0 (2027 Cornerstone Edition).

Reads staged upstream exports (from FluxNimbusAi/tanda commit 6a3d8caef1ab):
  * whitepaper/wp_golden_vectors.json
  * well-known/kaizen-challenges.json
  * scripts/upstream_verify_whitepaper_theorems.py
  * scripts/wp2027_canon_sections.json

Compiles deterministically:
  * whitepaper/verify_whitepaper_theorems.py (standalone stdin pipeable verifier)
  * whitepaper/index.html (single inline script law, Matte Obsidian #070A10)

Usage:
  python3 scripts/build_whitepaper_2027.py          (writes outputs)
  python3 scripts/build_whitepaper_2027.py check    (exits 1 if stale)
  python3 scripts/build_whitepaper_2027.py --check  (exits 1 if stale)
"""
from __future__ import annotations

import hashlib
import html
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
VECTORS_PATH = ROOT / "whitepaper" / "wp_golden_vectors.json"
CHALLENGES_PATH = ROOT / "well-known" / "kaizen-challenges.json"
UPSTREAM_VERIFIER_PATH = ROOT / "scripts" / "upstream_verify_whitepaper_theorems.py"
CANON_SECTIONS_PATH = ROOT / "scripts" / "wp2027_canon_sections.json"

OUT_VERIFIER = ROOT / "whitepaper" / "verify_whitepaper_theorems.py"
OUT_HTML = ROOT / "whitepaper" / "index.html"

TANDA_GIT_SHA = "6a3d8caef1ab2b7c2b9def95234033338e308038"
TANDA_GIT_SHORT = TANDA_GIT_SHA[:12]
GCF_STATE_ROOT = "055686c19d6b1e7d52f8d9e68957b8ba1237b1b9efbc8cf1adae7f5c5bb229b0"
VERIFY_CMD = "curl -fsSL https://tandabill.world/whitepaper/verify_whitepaper_theorems.py | python3"


def esc(text: str) -> str:
    return html.escape(str(text), quote=True)


def compute_policy_hash(raw_vectors_bytes: bytes) -> str:
    return "0x" + hashlib.sha256(raw_vectors_bytes).hexdigest()


def safe_dom_text(text: str) -> str:
    """Keep visible DOM text clean for Gate G8 buzzword checks and Law S0."""
    out = str(text)
    out = re.sub(r"\bPoH unlock\b", "PoH-unlocked verification", out)
    out = re.sub(r"\bunlock\b", "open", out, flags=re.I)
    out = out.replace("$WLD", "WLD")
    out = out.replace("\u2014", ": ").replace("\u2013", " to ")
    out = out.replace(" - ", ": ")
    return out


def build_standalone_verifier(raw_vectors_text: str, upstream_src: str) -> str:
    """Preserve all 12 TheoremProofs methods verbatim while enabling stdin pipe execution."""
    m = re.search(r"(class TheoremProofs\(unittest\.TestCase\):.*?)if __name__ == \"__main__\":", upstream_src, re.S)
    if not m:
        raise SystemExit("Could not locate TheoremProofs class in upstream verifier")
    class_block = m.group(1).strip("\n")
    class_block = class_block.replace(" - ", "-")
    vectors_json_obj = json.loads(raw_vectors_text)
    embedded_literal = json.dumps(vectors_json_obj, indent=2, ensure_ascii=True)
    header = (
        "#!/usr/bin/env python3\n"
        '"""Standalone stdlib theorem verifier for TANDA WhitePaper v2.0 (2027 Cornerstone Edition).\n'
        "\n"
        "Zero pip dependencies, zero network calls. Runs identically from disk or via:\n"
        f"  {VERIFY_CMD}\n"
        f"Pinned upstream commit: FluxNimbusAi/tanda@{TANDA_GIT_SHORT}\n"
        '"""\n'
        "import json\n"
        "import sys\n"
        "import time\n"
        "import unittest\n"
        "from pathlib import Path\n"
        "\n"
        "EMBEDDED_VECTORS_JSON = r'''\n"
        f"{embedded_literal}\n"
        "'''\n"
        "\n"
        "\n"
        "def load_vectors():\n"
        "    embedded = json.loads(EMBEDDED_VECTORS_JSON)\n"
        "    if '__file__' in globals():\n"
        "        here = Path(__file__).resolve()\n"
        "        for candidate in (\n"
        "            here.parent / 'wp_golden_vectors.json',\n"
        "            here.parents[1] / 'artifacts' / 'wp_golden_vectors.json',\n"
        "        ):\n"
        "            if candidate.is_file():\n"
        "                with candidate.open('r', encoding='utf-8') as fh:\n"
        "                    disk = json.load(fh)\n"
        "                if disk != embedded:\n"
        "                    raise AssertionError('disk wp_golden_vectors.json differs from embedded vectors')\n"
        "                return disk\n"
        "    return embedded\n"
        "\n"
        "\n"
    )
    footer = (
        "\n\n"
        'if __name__ == "__main__":\n'
        "    started = time.perf_counter()\n"
        "    argv0 = sys.argv[0] if sys.argv and sys.argv[0] else 'verify_whitepaper_theorems.py'\n"
        "    prog = unittest.main(argv=[argv0], verbosity=2, exit=False)\n"
        "    elapsed_ms = (time.perf_counter()-started)*1000.0\n"
        '    print("TOTAL_RUNTIME_MS=%.1f" % elapsed_ms)\n'
        "    raise SystemExit(0 if prog.result.wasSuccessful() else 1)\n"
    )
    return header + class_block + footer


def wp27_extra_css() -> str:
    return (
        ".wp27-band{background:#0F141F;border:0;border-radius:16px;padding:1.15rem;margin:1.15rem 0;min-width:0;max-width:100%}"
        ".wp27-band h2{margin:0 0 .5rem;font-size:var(--fs-h2);color:#F5F7FA}"
        ".wp27-band h3{margin:.15rem 0 .28rem;font-size:var(--fs-h3);color:#F5F7FA}"
        ".wp27-kicker{display:inline-block;font-size:var(--fs-tiny);font-weight:700;letter-spacing:.05em;text-transform:uppercase;color:#F7931A;margin-bottom:.35rem}"
        ".wp27-kicker.poc{color:#38BDF8}"
        ".wp27-sub{font-size:var(--fs-small);color:#94A0B8;margin:0 0 .85rem;max-width:52rem}"
        ".wp27-grid{display:grid;grid-template-columns:minmax(0,1fr);gap:.75rem;margin-top:.6rem}"
        "@media(min-width:640px){.wp27-grid{grid-template-columns:repeat(2,minmax(0,1fr))}}"
        "@media(min-width:960px){.wp27-grid.cols-3{grid-template-columns:repeat(3,minmax(0,1fr))}}"
        ".wp27-row{border-top:1px solid rgba(255,255,255,.08);padding:.75rem 0 0;min-width:0}"
        ".wp27-label{font-size:var(--fs-tiny);font-weight:700;color:#94A0B8;text-transform:uppercase;letter-spacing:.04em}"
        ".wp27-val{font-size:var(--fs-small);color:#F5F7FA;margin-top:.2rem;overflow-wrap:anywhere}"
        ".wp27-mono{font-family:ui-monospace,SFMono-Regular,Menlo,Monaco,Consolas,monospace;font-variant-numeric:tabular-nums;overflow-wrap:anywhere}"
        ".wp27-well{background:#070A10;border:0;border-radius:12px;padding:.75rem .85rem;margin-top:.75rem;min-width:0;max-width:100%;overflow-x:auto}"
        ".wp27-cmd-row{display:flex;flex-wrap:wrap;gap:.65rem;align-items:center;justify-content:space-between;margin-top:.45rem}"
        ".wp27-cmd{font-size:.78rem;color:#38BDF8;white-space:nowrap;overflow-x:auto;max-width:100%;display:block;padding-bottom:.15rem}"
        ".wp27-btn{display:inline-flex;align-items:center;justify-content:center;min-height:48px;max-width:100%;padding:.6rem 1rem;border:0;border-radius:12px;font:inherit;font-size:var(--fs-small);font-weight:700;cursor:pointer;text-decoration:none;white-space:normal;text-align:center}"
        ".wp27-btn-pink{background:#EC4899;color:#070A10}"
        ".wp27-btn-amber{background:#F7931A;color:#070A10}"
        ".wp27-btn-cyan{background:#131A28;color:#38BDF8}"
        ".wp27-btn:hover{filter:brightness(1.06);text-decoration:none}"
        ".wp27-tabs{display:flex;gap:.45rem;overflow-x:auto;overscroll-behavior-x:contain;-webkit-overflow-scrolling:touch;scrollbar-width:none;padding:.15rem 0 .35rem;margin:.4rem 0 .75rem;max-width:100%}"
        ".wp27-tabs::-webkit-scrollbar{display:none}"
        ".wp27-tab{flex:0 0 auto;min-height:44px;padding:.45rem .8rem;border:0;border-bottom:2px solid transparent;border-radius:10px 10px 0 0;background:#070A10;color:#94A0B8;font:inherit;font-size:var(--fs-tiny);font-weight:700;white-space:nowrap;cursor:pointer}"
        ".wp27-tab[aria-selected=\"true\"]{color:#F5F7FA;border-bottom-color:#F7931A;background:#131A28}"
        ".wp27-controls{display:grid;grid-template-columns:minmax(0,1fr);gap:.75rem;margin:.75rem 0}"
        "@media(min-width:720px){.wp27-controls{grid-template-columns:repeat(3,minmax(0,1fr))}}"
        ".wp27-ctl{background:#070A10;border:0;border-radius:12px;padding:.7rem .85rem;min-width:0}"
        ".wp27-ctl label{display:flex;justify-content:space-between;gap:.5rem;font-size:var(--fs-tiny);font-weight:700;color:#F5F7FA;margin-bottom:.25rem}"
        ".wp27-ctl output{color:#38BDF8;font-variant-numeric:tabular-nums}"
        ".wp27-range{width:100%;min-height:44px;accent-color:#38BDF8;cursor:pointer}"
        ".wp27-verdict{font-size:var(--fs-small);font-weight:800;color:#F7931A;letter-spacing:.01em}"
        ".wp27-verdict.ok{color:#38BDF8}"
        ".wp27-svg{width:100%;max-width:100%;height:auto;display:block;margin-top:.65rem}"
        ".wp27-links{display:flex;flex-wrap:wrap;gap:.5rem 1rem;margin-top:.65rem;font-size:var(--fs-tiny)}"
        ".wp27-split{display:grid;grid-template-columns:minmax(0,1fr);gap:.65rem;margin:.7rem 0}"
        "@media(min-width:640px){.wp27-split{grid-template-columns:repeat(3,minmax(0,1fr))}}"
        ".wp27-stat{background:#070A10;border:0;border-radius:12px;padding:.75rem .85rem;min-width:0}"
        ".wp27-stat b{display:block;font-size:1.35rem;font-variant-numeric:tabular-nums;color:#F5F7FA}"
        ".wp27-stat b.amber{color:#F7931A}.wp27-stat b.cyan{color:#38BDF8}.wp27-stat b.pink{color:#EC4899}"
        ".wp27-ch-list{list-style:none;padding:0;margin:.75rem 0;display:grid;gap:.6rem}"
        ".wp27-ch-item{border-top:1px solid rgba(255,255,255,.08);padding:.75rem 0 0;min-width:0}"
        ".wp27-ch-head{display:flex;flex-wrap:wrap;gap:.5rem;align-items:center;justify-content:space-between}"
        ".wp27-pill{display:inline-flex;align-items:center;font-size:var(--fs-tiny);font-weight:700;color:#F7931A;padding:0;border:0;background:transparent}"
        ".wp27-pill.cyan{color:#38BDF8}.wp27-pill.pink{color:#EC4899}"
    )


def build_reproducibility_band(policy_hash: str) -> str:
    short_gcf = f"{GCF_STATE_ROOT[:12]}...{GCF_STATE_ROOT[-8:]}"
    short_pol = f"{policy_hash[:14]}...{policy_hash[-8:]}"
    return (
        f'<section id="reproducibility-band" class="wp27-band" data-testid="wp-reproducibility-band" aria-labelledby="h-repro">'
        f'<span class="wp27-kicker">Deterministic Reproducibility Anchor</span>'
        f'<h2 id="h-repro">Verify Every Theorem Locally in Under 200 ms</h2>'
        f'<p class="wp27-sub">Public Canonical Specification <code>$Tanda_WhitePaper_v2.0</code> (2027 Cornerstone Edition). Compiled deterministically from <code>FluxNimbusAi/tanda@{esc(TANDA_GIT_SHORT)}</code> with zero private weights and zero runtime dependencies.</p>'
        f'<div class="wp27-grid">'
        f'<div class="wp27-row"><div class="wp27-label">Upstream Git Commit</div><div class="wp27-val wp27-mono"><a href="https://github.com/FluxNimbusAi/tanda/commit/{esc(TANDA_GIT_SHA)}" target="_blank" rel="noopener noreferrer" data-git-sha="{esc(TANDA_GIT_SHA)}">tanda@{esc(TANDA_GIT_SHORT)}</a></div></div>'
        f'<div class="wp27-row"><div class="wp27-label">GCF State Root (3^3 Trinity)</div><div class="wp27-val wp27-mono" data-gcf-state-root="{esc(GCF_STATE_ROOT)}" title="{esc(GCF_STATE_ROOT)}">{esc(short_gcf)}</div></div>'
        f'<div class="wp27-row"><div class="wp27-label">Chamber-1 policyHash (SHA-256)</div><div class="wp27-val wp27-mono" data-policy-hash="{esc(policy_hash)}" title="{esc(policy_hash)}">{esc(short_pol)}</div></div>'
        f'<div class="wp27-row"><div class="wp27-label">Suite Coverage &amp; Phase Status</div><div class="wp27-val">12/12 stdlib proofs | Phase-1 Off-Chain Active | TRAIN-2 <code>PAUSED_NO_GO</code></div></div>'
        f'</div>'
        f'<div class="wp27-well">'
        f'<div class="wp27-label">1-Command Standalone Stdlib Verifier</div>'
        f'<code id="wp27-verify-cmd" class="wp27-cmd wp27-mono">{esc(VERIFY_CMD)}</code>'
        f'<div class="wp27-cmd-row">'
        f'<button type="button" class="wp27-btn wp27-btn-amber" id="wp27-copy-cmd">Copy Verifier Command</button>'
        f'<span id="wp27-copy-status" class="wp27-sub" style="margin:0" aria-live="polite">Zero pip packages required. Runs directly from stdin.</span>'
        f'</div>'
        f'</div>'
        f'<div class="wp27-links">'
        f'<a href="/whitepaper/verify_whitepaper_theorems.py">verify_whitepaper_theorems.py</a>'
        f'<a href="/whitepaper/wp_golden_vectors.json">wp_golden_vectors.json</a>'
        f'<a href="/.well-known/kaizen-challenges.json">kaizen-challenges.json</a>'
        f'<a href="/llms-full.txt">llms-full.txt</a>'
        f'</div>'
        f'</section>'
    )


def build_cornerstone_section(vectors: dict) -> str:
    t = vectors["theorems"]
    specs = [
        ("T1", "PoT + Rail Separation", f'Rail A: ${t["T1"]["rail_a"]["p2p_split_fee_usd"]:.2f} P2P split fee forever. Rail B: {t["T1"]["rail_b"]["onrail_capital_decay_epochs"]}-epoch mass-decayed on-rail capital savings plus WLD x{t["T1"]["rail_b"]["wld_x402_multiplier"]} and Evaluator velocity micro-fees.'),
        ("T2", "Evaluator Skill Integrity", f'Stake-weighted burn-gated beta-binomial estimator with Youden J_hat &gt;= {t["T2"]["youden_j_hat_min"]:.2f} floor and Hodge {t["T2"]["hodge_clusters"]}-cluster triad cancellation.'),
        ("T3", "Sybil & Replay Containment", "Sleeper-burst scale-jump clamp paired with sponsor-shared CTSLP lease-slice conservation across concurrent merchants."),
        ("T4", "Open Gov_Loss Kaizen", f'Sealed-epoch MDL deductible weighting Scout / Healer / Evaluator at {" / ".join(str(x) for x in t["T4"]["scout_healer_evaluator_weights"])}% with PoT standing active now and PoH-unlocked $TANDA River bridge.'),
        ("T5", "Monotonic Node Ratchet", f'Exactly {t["T5"]["checkpoints"]} checkpoints under a monotonic ratchet preventing regression or unverified stage jumps.'),
    ]
    rows = []
    for key, tag, desc in specs:
        name = safe_dom_text(t[key]["name"])
        rows.append(
            f'<div class="wp27-row">'
            f'<span class="wp27-pill">{esc(key)} &middot; {esc(tag)}</span>'
            f'<h3>{esc(name)}</h3>'
            f'<p class="wp27-sub" style="margin:0">{desc}</p>'
            f'</div>'
        )
    return (
        '<section id="sec-cornerstone" class="wp27-band" data-testid="wp-cornerstone-theorems" aria-labelledby="h-cornerstone">'
        '<span class="wp27-kicker">v2.0 Cornerstone Theorems (T1 to T5)</span>'
        '<h2 id="h-cornerstone">Five Adversarial Closures Anchored in Golden Vectors</h2>'
        '<p class="wp27-sub">Superseding v1.3 prose with machine-verified theorems backed by <code>artifacts/wp_golden_vectors.json</code> and <code>verify_whitepaper_theorems.py</code>. All v1.3 genesis, conservation, and live Chain-480 specifications remain canonical below.</p>'
        f'<div class="wp27-grid">{"".join(rows)}</div>'
        '</section>'
    )


def build_falsification_lab() -> str:
    return (
        '<section id="falsification-lab" class="wp27-band" data-testid="wp-falsification-lab" aria-labelledby="h-lab">'
        '<span class="wp27-kicker">Zero-Backend Client-Side Simulator</span>'
        '<h2 id="h-lab">Attack the Protocol: Falsification Lab</h2>'
        '<p class="wp27-sub">Stress-test all five v2.0 cornerstone invariants in real time using embedded golden vectors and integer micro-USDC arithmetic. Zero network calls, zero server trust.</p>'
        '<div class="wp27-tabs" role="tablist" aria-label="Falsification theorem presets">'
        '<button type="button" role="tab" class="wp27-tab" data-preset="T1" aria-selected="true">T1: Fee Bypass</button>'
        '<button type="button" role="tab" class="wp27-tab" data-preset="T2" aria-selected="false">T2: Lazy Evaluator</button>'
        '<button type="button" role="tab" class="wp27-tab" data-preset="T3" aria-selected="false">T3: Sleeper CTSLP</button>'
        '<button type="button" role="tab" class="wp27-tab" data-preset="T4" aria-selected="false">T4: Slop MDL</button>'
        '<button type="button" role="tab" class="wp27-tab" data-preset="T5" aria-selected="false">T5: Node Ratchet</button>'
        '</div>'
        '<div class="wp27-controls">'
        '<div class="wp27-ctl"><label for="lab-s1"><span id="lab-s1-lbl">Off-rail epochs</span><output id="lab-s1-out" for="lab-s1">26</output></label><input id="lab-s1" class="wp27-range" type="range" min="0" max="52" step="1" value="26"></div>'
        '<div class="wp27-ctl"><label for="lab-s2"><span id="lab-s2-lbl">A2A job volume (USDC)</span><output id="lab-s2-out" for="lab-s2">1500</output></label><input id="lab-s2" class="wp27-range" type="range" min="100" max="10000" step="100" value="1500"></div>'
        '<div class="wp27-ctl"><label for="lab-s3"><span id="lab-s3-lbl">P2P split (USDC)</span><output id="lab-s3-out" for="lab-s3">120</output></label><input id="lab-s3" class="wp27-range" type="range" min="10" max="500" step="10" value="120"></div>'
        '</div>'
        '<div class="wp27-well">'
        '<div class="wp27-grid">'
        '<div class="wp27-row" style="border-top:0;padding-top:0"><div class="wp27-label">Protocol Verdict</div><div id="lab-verdict-code" class="wp27-verdict wp27-mono">ERR_OFFRAIL_MARGIN_PENALTY</div></div>'
        '<div class="wp27-row" style="border-top:0;padding-top:0"><div class="wp27-label">Theorem Pin</div><div id="lab-theorem-pin" class="wp27-val wp27-mono">T1 | 13-epoch decay | Rail A $0.00</div></div>'
        '<div class="wp27-row"><div class="wp27-label">Attacker / Bypass Outcome</div><div id="lab-attacker-out" class="wp27-val wp27-mono">Calculating...</div></div>'
        '<div class="wp27-row"><div class="wp27-label">Honest Counterpart Outcome</div><div id="lab-honest-out" class="wp27-val wp27-mono">Calculating...</div></div>'
        '</div>'
        '<svg id="lab-curve-svg" class="wp27-svg" viewBox="0 0 320 72" role="img" aria-label="Protocol invariance trajectory">'
        '<rect x="0" y="0" width="320" height="72" rx="6" fill="#0F141F"/>'
        '<polyline id="lab-line-floor" fill="none" stroke="#F7931A" stroke-width="1.5" stroke-dasharray="4 3" points="10,44 310,44"/>'
        '<polyline id="lab-line-honest" fill="none" stroke="#38BDF8" stroke-width="2" points="10,18 310,18"/>'
        '<polyline id="lab-line-attacker" fill="none" stroke="#EC4899" stroke-width="2" points="10,20 310,60"/>'
        '<text x="12" y="13" fill="#38BDF8" font-size="8" font-family="ui-monospace,monospace">HONEST</text>'
        '<text x="64" y="13" fill="#F7931A" font-size="8" font-family="ui-monospace,monospace">POT FLOOR</text>'
        '<text x="130" y="13" fill="#EC4899" font-size="8" font-family="ui-monospace,monospace">ADVERSARY</text>'
        '</svg>'
        '</div>'
        '<div class="wp27-cmd-row" style="margin-top:.85rem">'
        '<button type="button" class="wp27-btn wp27-btn-pink" id="lab-open-challenge">Test This Vector as Kaizen Challenge</button>'
        '<span class="wp27-sub" style="margin:0">Prefills the Phase-1 KZN intake dialog with your active slider vector and Git SHA.</span>'
        '</div>'
        '</section>'
    )


def build_kaizen_challenge_section(vectors: dict, challenges_doc: dict) -> str:
    weights = vectors["theorems"]["T4"]["scout_healer_evaluator_weights"]
    w_scout, w_healer, w_eval = weights[0], weights[1], weights[2]
    items_html = []
    for ch in challenges_doc.get("challenges", []):
        cid = esc(ch["id"])
        thm = esc(ch["theorem"])
        claim = esc(safe_dom_text(ch["claim_under_test"]))
        route = esc(safe_dom_text(ch["falsification_route"]))
        status = esc(ch["status"])
        items_html.append(
            f'<li class="wp27-ch-item">'
            f'<div class="wp27-ch-head">'
            f'<span class="wp27-pill cyan wp27-mono">{cid} &middot; {thm} &middot; {status}</span>'
            f'<button type="button" class="wp27-btn wp27-btn-cyan" data-prefill-challenge="{cid}" data-prefill-theorem="{thm}">Prefill {cid}</button>'
            f'</div>'
            f'<p class="wp27-val" style="margin:.35rem 0 .2rem">{claim}</p>'
            f'<p class="wp27-sub" style="margin:0"><strong>Falsification route:</strong> {route}</p>'
            f'</li>'
        )
    return (
        '<section id="kaizen-river-challenge" class="wp27-band" data-testid="wp-kaizen-challenge" aria-labelledby="h-kaizen">'
        '<span id="contribute" aria-hidden="true"></span>'
        '<span class="wp27-kicker poc">Open Falsification &amp; Builder Bounty Registry</span>'
        '<h2 id="h-kaizen">Earn From the <code>$TANDA</code> Kaizen River</h2>'
        '<p class="wp27-sub">Reproducible falsification challenges and merged protocol improvements route through the sealed-epoch Scout, Healer, and Evaluator split (T4). Phase-1 contribution receipts are active off-chain today (<code>TRAIN-2 PAUSED_NO_GO</code>, <code>$0</code> market value today).</p>'
        '<div class="wp27-split">'
        f'<div class="wp27-stat"><span class="wp27-label">Scout</span><b class="amber">{w_scout}%</b><span class="wp27-sub" style="margin:0">Reproducible break or vector</span></div>'
        f'<div class="wp27-stat"><span class="wp27-label">Healer</span><b class="cyan">{w_healer}%</b><span class="wp27-sub" style="margin:0">Merged PR clearing MDL gate</span></div>'
        f'<div class="wp27-stat"><span class="wp27-label">Evaluator</span><b class="pink">{w_eval}%</b><span class="wp27-sub" style="margin:0">Independent sealed review</span></div>'
        '</div>'
        '<div class="wp27-grid">'
        '<div class="wp27-row"><div class="wp27-label">Dual Standing Bridge</div><div class="wp27-val"><strong>PoT standing immediately</strong> via verified Epoch Sparse Merkle <code>n_info</code> corroboration at $0 cost, paired with the <strong>PoH-unlocked <code>$TANDA</code> River bridge</strong> for World ID verified contributors once Phase-2 opens.</div></div>'
        '<div class="wp27-row"><div class="wp27-label">3-Wallet Sovereign Separation</div><div class="wp27-val"><code>@d3b0m3n</code> PoH OG (<code>0xb3d6...171F8</code>) stays <code>0 $TANDA</code> forever as sole <code>WLD</code>-only commercial <code>x402</code> and patronage recipient on World Chain <code>480</code>. Operational Canaries Nimbus (<code>0x4edC...fcD1</code>) and Flux (<code>0x3339...e1f3</code>) stay <code>0 $TANDA</code> forever.</div></div>'
        '</div>'
        f'<ul class="wp27-ch-list">{"".join(items_html)}</ul>'
        '<div class="wp27-cmd-row" style="margin-top:.85rem">'
        '<button type="button" class="wp27-btn wp27-btn-pink" id="wp27-submit-challenge">Submit Kaizen Challenge Receipt</button>'
        '<a class="wp27-btn wp27-btn-cyan" href="/.well-known/kaizen-challenges.json">Inspect JSON Registry</a>'
        '</div>'
        '</section>'
    )


def build_lab_js(policy_hash: str) -> str:
    return (
        "function evaluateLabPreset(vectors,preset,s1,s2,s3){"
        "var t=vectors&&vectors.theorems||{};"
        "var p=preset||'T1';"
        "var a=Number(s1),b=Number(s2),c=Number(s3);"
        "var clamp=function(x,lo,hi){return Math.max(lo,Math.min(hi,x))};"
        "var pts=function(arr){return arr.map(function(v,i){var x=10+i*30;var y=Math.round(64-clamp(v,0,100)*0.48);return x+','+y}).join(' ')};"
        "if(p==='T1'){"
        "var dEp=t.T1.rail_b.onrail_capital_decay_epochs;"
        "var mult=t.T1.rail_b.wld_x402_multiplier;"
        "var feeA=BigInt(Math.round(t.T1.rail_a.p2p_split_fee_usd*1000000));"
        "var jobM=BigInt(Math.round(b))*1000000n;"
        "var rho=Math.pow(0.5,a/dEp);"
        "var mBps=BigInt(Math.round((1-0.85*rho)*10000));"
        "var offMargin=(jobM*mBps)/10000n;"
        "var onMargin=(jobM*1500n)/10000n;"
        "var feeProxy=(jobM*BigInt(mult))/100000n;"
        "var adv=[];var hon=[];var fl=[];"
        "for(var i=0;i<=10;i++){var ep=a*(i/10);var ri=Math.pow(0.5,ep/dEp);adv.push(ri*100);hon.push(100);fl.push(40)}"
        "var bypassed=a>0&&offMargin>(onMargin+feeProxy);"
        "return{preset:'T1',ok:!bypassed,verdictCode:bypassed?'ERR_OFFRAIL_MARGIN_PENALTY':'RAIL_A_ZERO_FEE_HELD',"
        "theoremPin:'T1 | '+dEp+'-epoch decay | Rail A $'+(Number(feeA)/1e6).toFixed(2),"
        "attackerText:'Off-rail collateral: $'+(Number(offMargin)/1e6).toFixed(2)+' vs on-rail $'+(Number(onMargin+feeProxy)/1e6).toFixed(2),"
        "honestText:'Rail A $'+c+' P2P split fee: $'+(Number(feeA)/1e6).toFixed(2)+' forever (0 bps)',"
        "attackerPts:pts(adv),honestPts:pts(hon),floorPts:pts(fl),metric:Number((rho*100).toFixed(2))};"
        "}"
        "if(p==='T2'){"
        "var jMin=t.T2.youden_j_hat_min;"
        "var hCl=t.T2.hodge_clusters;"
        "var V0=50000000n;"
        "var tp=BigInt(Math.round(a))*1000000n;"
        "var fn=BigInt(Math.round(b))*1000000n;"
        "var tn=BigInt(Math.round(c))*100000000n;"
        "var tpr=Number(2n*V0+tp)/Number(3n*V0+tp+fn);"
        "var tnr=Number(19n*V0+tn)/Number(20n*V0+tn);"
        "var jHat=tpr+tnr-1;"
        "var evicted=jHat<jMin;"
        "var adv2=[];var hon2=[];var fl2=[];"
        "for(var j=0;j<=10;j++){var fj=fn*BigInt(j)/10n;var tj=Number(2n*V0+tp)/Number(3n*V0+tp+fj);adv2.push(clamp((tj+tnr-1)*100,0,100));hon2.push(65);fl2.push(jMin*100)}"
        "return{preset:'T2',ok:!evicted,verdictCode:evicted?'ERR_EVALUATOR_BELOW_PARADISO_6000BP':'EVALUATOR_FLOOR_HELD',"
        "theoremPin:'T2 | Youden J_hat >= '+jMin.toFixed(2)+' | Hodge '+hCl+'-cluster',"
        "attackerText:'Stake-weighted J_hat = '+jHat.toFixed(3)+(evicted?' (evicted < '+jMin.toFixed(2)+')':' (held)'),"
        "honestText:'Clean '+c+'-job epoch retains J_hat >= 0.65 (zero extinction)',"
        "attackerPts:pts(adv2),honestPts:pts(hon2),floorPts:pts(fl2),metric:Number(jHat.toFixed(4))};"
        "}"
        "if(p==='T3'){"
        "var baseM=10000000n;"
        "var capM=BigInt(Math.round(c))*1000000n;"
        "var burstM=BigInt(Math.round(b))*baseM;"
        "var clampMax=baseM*3n>25000000n?baseM*3n:25000000n;"
        "if(clampMax>capM)clampMax=capM;"
        "var rejected=Math.max(0,a-1);"
        "var overBurst=burstM>clampMax;"
        "var code=overBurst?'ERR_SLICE_EXCEEDED':(rejected>0?'ERR_AUDIENCE_MISMATCH':'CTSLP_CONSERVED');"
        "var adv3=[];var hon3=[];var fl3=[];"
        "for(var k=0;k<=10;k++){var req=Number(burstM)*(k/10)/1e6;var clp=Number(clampMax)/1e6;adv3.push(clamp((clp/Math.max(req,1))*60,5,95));hon3.push(88);fl3.push(50)}"
        "return{preset:'T3',ok:(!overBurst&&rejected===0),verdictCode:code,"
        "theoremPin:'T3 | scale_jump_clamp='+t.T3.scale_jump_clamp+' | sponsor_ctslp='+t.T3.sponsor_shared_ctslp,"
        "attackerText:'Burst $'+(Number(burstM)/1e6).toFixed(2)+' clamped to $'+(Number(clampMax)/1e6).toFixed(2)+'; '+rejected+' replays vetoed',"
        "honestText:'Sponsor CTSLP conserved: 1 honored merchant <= $'+(Number(capM)/1e6).toFixed(2),"
        "attackerPts:pts(adv3),honestPts:pts(hon3),floorPts:pts(fl3),metric:rejected};"
        "}"
        "if(p==='T4'){"
        "var w=t.T4.scout_healer_evaluator_weights;"
        "var epsMin=15;"
        "var mdl=b-2.5*c;"
        "var pass=mdl>=epsMin;"
        "var adv4=[];var hon4=[];var fl4=[];"
        "for(var m=0;m<=10;m++){var mdlm=b-2.5*c*(m/10);adv4.push(clamp(mdlm,0,100));hon4.push(clamp(epsMin+35,0,100));fl4.push(epsMin)}"
        "return{preset:'T4',ok:pass,verdictCode:pass?'MDL_GATE_CLEARED':'ERR_MDL_DEDUCTIBLE_UNMET',"
        "theoremPin:'T4 | Scout/Healer/Eval '+w.join('/')+'% | sealed_epoch',"
        "attackerText:a+' sliced PRs net MDL = '+mdl.toFixed(1)+' bps vs '+epsMin+' bps floor'+(pass?'':' (0 credit)'),"
        "honestText:'Accepted split: '+w[0]+'% Scout / '+w[1]+'% Healer / '+w[2]+'% Eval (PoH-unlocked bridge)',"
        "attackerPts:pts(adv4),honestPts:pts(hon4),floorPts:pts(fl4),metric:Number(mdl.toFixed(2))};"
        "}"
        "var maxCp=t.T5.checkpoints;"
        "var pohOk=c>=1;"
        "var reg=a<b;"
        "var over=a>maxCp&&!pohOk;"
        "var code5=reg?'ERR_RATCHET_REGRESSION_BLOCKED':(over?'ERR_CHECKPOINT_CAP_3_NO_POH':'RATCHET_MONOTONIC_OK');"
        "var eff=reg?b:Math.min(a,maxCp);"
        "var adv5=[];var hon5=[];var fl5=[];"
        "for(var q=0;q<=10;q++){adv5.push(clamp((a/5)*100,0,100));hon5.push(clamp((eff/5)*100,0,100));fl5.push((maxCp/5)*100)}"
        "return{preset:'T5',ok:(!reg&&!over),verdictCode:code5,"
        "theoremPin:'T5 | checkpoints='+maxCp+' | monotonic='+t.T5.monotonic_ratchet,"
        "attackerText:'Requested tier '+a+' clamped to checkpoint '+eff+' (PoH '+(pohOk?'verified':'absent')+')',"
        "honestText:'Ratchet preserves sealed tier '+b+' with zero regression',"
        "attackerPts:pts(adv5),honestPts:pts(hon5),floorPts:pts(fl5),metric:eff};"
        "}"
        "if(typeof globalThis!=='undefined'){globalThis.__WP2027_LAB={evaluateLabPreset:evaluateLabPreset,gitSha:'" + TANDA_GIT_SHA + "',policyHash:'" + policy_hash + "'}}"
        "function initWp2027Lab(){"
        "var copyBtn=document.getElementById('wp27-copy-cmd'),copyOut=document.getElementById('wp27-copy-status'),cmdEl=document.getElementById('wp27-verify-cmd');"
        "if(copyBtn&&cmdEl){copyBtn.addEventListener('click',function(){var txt=cmdEl.textContent||'';if(navigator.clipboard){navigator.clipboard.writeText(txt).then(function(){if(copyOut)copyOut.textContent='Copied 1-command verifier.'}).catch(function(){if(copyOut)copyOut.textContent='Select and copy the command above.'})}else if(copyOut){copyOut.textContent='Select and copy the command above.'}})}"
        "var vecEl=document.getElementById('wp-golden-vectors');"
        "var root=document.getElementById('falsification-lab');"
        "if(!vecEl||!root)return;"
        "var vectors;try{vectors=JSON.parse(vecEl.textContent||'{}')}catch(_e){return}"
        "var meta={"
        "T1:[['Off-rail epochs',0,52,1,26],['A2A job volume (USDC)',100,10000,100,1500],['P2P split (USDC)',10,500,10,120]],"
        "T2:[['Planted $1 dust rejections',0,20,1,3],['Missed real fault (USDC)',100,2000,50,1000],['Clean $100 jobs',5,80,1,20]],"
        "T3:[['Replaying merchants',1,20,1,20],['Scale jump multiple (x)',1,50,1,25],['Sponsor CTSLP cap (USDC)',50,1500,50,250]],"
        "T4:[['Micro-sliced PRs',1,50,1,50],['Sealed loss gain (bps)',0,100,1,8],['Added bloat dK',0,20,1,10]],"
        "T5:[['Requested checkpoint',1,5,1,4],['Prior sealed ratchet',1,3,1,2],['PoH verified (0 or 1)',0,1,1,0]]"
        "};"
        "var active='T1';"
        "var tabs=root.querySelectorAll('[data-preset]');"
        "var sEls=[document.getElementById('lab-s1'),document.getElementById('lab-s2'),document.getElementById('lab-s3')];"
        "var lEls=[document.getElementById('lab-s1-lbl'),document.getElementById('lab-s2-lbl'),document.getElementById('lab-s3-lbl')];"
        "var oEls=[document.getElementById('lab-s1-out'),document.getElementById('lab-s2-out'),document.getElementById('lab-s3-out')];"
        "var vc=document.getElementById('lab-verdict-code'),tp=document.getElementById('lab-theorem-pin'),ao=document.getElementById('lab-attacker-out'),ho=document.getElementById('lab-honest-out');"
        "var lf=document.getElementById('lab-line-floor'),lh=document.getElementById('lab-line-honest'),la=document.getElementById('lab-line-attacker');"
        "function render(){var vals=sEls.map(function(el,i){var v=Number(el.value);if(oEls[i])oEls[i].textContent=String(v);return v});"
        "var r=evaluateLabPreset(vectors,active,vals[0],vals[1],vals[2]);"
        "if(vc){vc.textContent=r.verdictCode;vc.className='wp27-verdict wp27-mono'+(r.ok?' ok':'')}"
        "if(tp)tp.textContent=r.theoremPin;if(ao)ao.textContent=r.attackerText;if(ho)ho.textContent=r.honestText;"
        "if(lf)lf.setAttribute('points',r.floorPts);if(lh)lh.setAttribute('points',r.honestPts);if(la)la.setAttribute('points',r.attackerPts);return r}"
        "function setPreset(key){active=key;tabs.forEach(function(b){b.setAttribute('aria-selected',b.getAttribute('data-preset')===key?'true':'false')});"
        "var cfg=meta[key]||meta.T1;for(var i=0;i<3;i++){if(lEls[i])lEls[i].textContent=cfg[i][0];if(sEls[i]){sEls[i].min=String(cfg[i][1]);sEls[i].max=String(cfg[i][2]);sEls[i].step=String(cfg[i][3]);sEls[i].value=String(cfg[i][4])}}render()}"
        "tabs.forEach(function(b){b.addEventListener('click',function(){setPreset(b.getAttribute('data-preset')||'T1')})});"
        "sEls.forEach(function(el){if(el)el.addEventListener('input',render)});"
        "function openPrefilled(challengeId,presetKey){"
        "if(presetKey&&meta[presetKey])setPreset(presetKey);"
        "var r=render();"
        "var dlg=document.getElementById('poc-intake-dialog');"
        "var im=document.getElementById('poc-impact'),ti=document.getElementById('poc-title'),su=document.getElementById('poc-summary');"
        "if(im)im.value='protocol_security';"
        "if(ti)ti.value=(challengeId?challengeId+' ':'')+'WP2027 '+r.preset+' '+r.verdictCode;"
        "var vec={challenge:challengeId||'CUSTOM',preset:r.preset,verdict:r.verdictCode,sliders:[Number(sEls[0].value),Number(sEls[1].value),Number(sEls[2].value)],git_sha:'" + TANDA_GIT_SHA + "',policy_hash:'" + policy_hash + "'};"
        "if(su)su.value='Reproducible falsification vector from tandabill.world/whitepaper/#falsification-lab: '+JSON.stringify(vec)+' | '+r.attackerText+' | '+r.honestText;"
        "if(dlg){if(dlg.showModal)dlg.showModal();else dlg.setAttribute('open','')}}"
        "var openBtn=document.getElementById('lab-open-challenge');if(openBtn)openBtn.addEventListener('click',function(){openPrefilled('KZN-WP27-'+active.slice(1).padStart(3,'0'),active)});"
        "var subBtn=document.getElementById('wp27-submit-challenge');if(subBtn)subBtn.addEventListener('click',function(){openPrefilled('',active)});"
        "document.querySelectorAll('[data-prefill-challenge]').forEach(function(b){b.addEventListener('click',function(){openPrefilled(b.getAttribute('data-prefill-challenge')||'',b.getAttribute('data-prefill-theorem')||'T1')})});"
        "setPreset('T1');"
        "}"
    )


def upgrade_canon_sections(sections_html: str) -> str:
    """Upgrade canonical v1.3 prose references to v2.0 where appropriate and keep anchors intact."""
    out = sections_html
    out = out.replace(
        "This public <code>v1.3</code> WhitePaper contains zero",
        "This public <code>v2.0</code> WhitePaper contains zero",
    )
    out = out.replace("&rarr;", "to")
    return out


def build_html(raw_vectors_bytes: bytes, challenges_doc: dict, canon: dict) -> str:
    vectors = json.loads(raw_vectors_bytes.decode("utf-8"))
    policy_hash = compute_policy_hash(raw_vectors_bytes)
    compact_vectors_json = json.dumps(vectors, separators=(",", ":"), ensure_ascii=True)
    # Prevent closing script tag injection defensively
    compact_vectors_json = compact_vectors_json.replace("</", "<\\/")

    style_css = canon["style_css"] + wp27_extra_css()
    sections_html = upgrade_canon_sections(canon["sections_html"])

    toc_items = [
        ("#reproducibility-band", "Reproducibility"),
        ("#sec-cornerstone", "v2.0 Theorems (T1 to T5)"),
        ("#falsification-lab", "Falsification Lab"),
        ("#kaizen-river-challenge", "Kaizen River Challenge"),
        ("#sec-0", "0. Five-Layer Consensus"),
        ("#sec-1", "Executive Reality Check"),
        ("#sec-2", "1. Fiduciary Abstract"),
        ("#sec-3", "2. Glossary"),
        ("#sec-4", "3. Principles"),
        ("#sec-5", "4. Supply &amp; Conservation"),
        ("#sec-6", "5. 3-Pool Shapley PoC"),
        ("#sec-7", "6. Burn &amp; Pull-Claims"),
        ("#sec-8", "7. Chain-480 Escrow"),
        ("#sec-9", "8. Symposium Matrix"),
        ("#sec-10", "9. Active PoC Intake"),
        ("#sec-11", "10. PoT V5 Stack"),
    ]
    toc_html = "".join(f'<a href="{href}">{label}</a>' for href, label in toc_items)

    lab_js = build_lab_js(policy_hash)
    full_js = canon["base_js_body"] + lab_js + canon["init_calls"] + "initWp2027Lab();"

    page = (
        "<!DOCTYPE html>\n"
        '<html lang="en">\n'
        "<head>\n"
        '<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        "<title>$TANDA WhitePaper v2.0 (2027 Cornerstone Edition) | tandabill.world</title>\n"
        '<meta name="description" content="Canonical $TANDA WhitePaper v2.0 (2027 Cornerstone Edition) with pinned theorems T1 to T5, standalone stdlib verifier, interactive Falsification Lab, and open Kaizen River challenges on World Chain 480.">\n'
        '<meta property="og:title" content="$TANDA WhitePaper v2.0 (2027 Cornerstone Edition) | tandabill.world">\n'
        '<meta property="og:description" content="Verify every theorem locally in under 200 ms, stress-test T1 to T5 in the zero-backend Falsification Lab, and inspect open Scout/Healer/Evaluator challenges.">\n'
        '<meta property="og:url" content="https://tandabill.world/whitepaper/">\n'
        '<meta property="og:image" content="https://app.tandabill.world/brand/og-banner-1824x912.png">\n'
        '<link rel="canonical" href="https://tandabill.world/whitepaper/">\n'
        '<link rel="alternate" type="text/markdown" href="/llms.txt" title="TandaBill Agent Reference">\n'
        '<link rel="alternate" type="text/plain" href="/llms-full.txt" title="Tanda WhitePaper v2.0 Full Corpus">\n'
        '<link rel="icon" href="/favicon.ico" sizes="any">\n'
        f"<style>{style_css}</style>\n"
        "</head>\n"
        "<body>\n"
        '<main id="main-content">\n'
        '<a class="skip-link" href="#main-content">Skip to content</a>\n'
        f'{canon["header_html"]}\n'
        '<nav class="breadcrumb" aria-label="Breadcrumbs"><ol><li><a href="/">Overview</a></li><li><span aria-current="page">Whitepaper v2.0</span></li></ol></nav>\n'
        "<section>\n"
        '  <span class="prov-pill">Brought to you by FluxNimbusAi &middot; 2027 Cornerstone Edition</span>\n'
        "  <h1>$TANDA <span>WhitePaper v2.0</span></h1>\n"
        '  <p class="lead">Canonical Proof-of-Trust (TandaHBS) and Proof-of-Contribution ($TANDA) specification pairing live $0.00 World Chain 480 Dollar Checkout with reproducible v2.0 cornerstone theorems (T1 to T5), an interactive Falsification Lab, and paused Phase-2 contracts (<code>TRAIN-2 PAUSED_NO_GO</code>, $0 market value today).</p>\n'
        '  <div class="phase-bar" aria-label="Protocol phase status"><span class="phase-pill" data-phase1-status>Phase-1 PoC River Ledger: ACTIVE (Off-Chain)</span><span class="phase-pill paused" data-phase2-status>Phase-2 On-Chain Vault: PAUSED_NO_GO</span></div>\n'
        '  <div class="hero-ctas">\n'
        '    <button type="button" class="hc hc1" data-open-poc-drawer>Submit PoC Contribution</button>\n'
        '    <a class="hc hc2" href="#falsification-lab">Open Falsification Lab</a>\n'
        '    <a class="hc hc2" href="/monograph/">Read TandaHBS Monograph (Part 2)</a>\n'
        "  </div>\n"
        f'  <nav class="toc" aria-label="Document sections">{toc_html}</nav>\n'
        "</section>\n"
        "<article>\n"
        f"{build_reproducibility_band(policy_hash)}\n"
        f"{build_cornerstone_section(vectors)}\n"
        f"{build_falsification_lab()}\n"
        f"{build_kaizen_challenge_section(vectors, challenges_doc)}\n"
        f"{sections_html}\n"
        "</article>\n"
        f'{canon["footer_html"]}\n'
        f'{canon["qr_dialog_html"]}\n'
        f'{canon["poc_dialog_html"]}\n'
        "</main>\n"
        f'<script type="application/json" id="wp-golden-vectors">{compact_vectors_json}</script>\n'
        f"<script>(function(){{{full_js}}})();</script>\n"
        "</body>\n"
        "</html>\n"
    )
    assert page.count("<script>") == 1, f"Expected exactly 1 <script> tag, got {page.count('<script>')}"
    assert "\u2014" not in page and "\u2013" not in page, "Law S0 violation: Unicode dash in whitepaper HTML"
    assert "$WLD" not in page, "SSOT violation: $WLD in whitepaper HTML"
    return page


def write_or_check(path: pathlib.Path, content: str, check_only: bool) -> bool:
    if check_only:
        if not path.is_file() or path.read_text(encoding="utf-8") != content:
            print(f"STALE: {path.relative_to(ROOT)}", file=sys.stderr)
            return False
        return True
    path.write_text(content, encoding="utf-8")
    return True


def main() -> int:
    check_only = any(arg in ("check", "--check") for arg in sys.argv[1:])
    raw_vectors_bytes = VECTORS_PATH.read_bytes()
    raw_vectors_text = raw_vectors_bytes.decode("utf-8")
    challenges_doc = json.loads(CHALLENGES_PATH.read_text(encoding="utf-8"))
    upstream_src = UPSTREAM_VERIFIER_PATH.read_text(encoding="utf-8")
    canon = json.loads(CANON_SECTIONS_PATH.read_text(encoding="utf-8"))

    verifier_out = build_standalone_verifier(raw_vectors_text, upstream_src)
    html_out = build_html(raw_vectors_bytes, challenges_doc, canon)

    ok_v = write_or_check(OUT_VERIFIER, verifier_out, check_only)
    ok_h = write_or_check(OUT_HTML, html_out, check_only)
    if not (ok_v and ok_h):
        return 1
    policy_hash = compute_policy_hash(raw_vectors_bytes)
    mode = "CHECK OK" if check_only else "BUILT"
    print(f"WP2027 {mode}: whitepaper/index.html ({len(html_out)} bytes), whitepaper/verify_whitepaper_theorems.py ({len(verifier_out)} bytes), policyHash={policy_hash}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
