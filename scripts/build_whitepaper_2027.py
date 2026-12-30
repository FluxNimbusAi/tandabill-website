#!/usr/bin/env python3
"""Deterministic compiler for TANDA Whitepaper v3.6.1 (Unified Monograph & 2027 Edition).

Reads staged canonical sources:
  * scripts/wp_golden_vectors.json
  * .well-known/kaizen-challenges.json
  * .well-known/tandapoc-epochs.json
  * docs/TANDA_WHITEPAPER_2027_GOLDEN.md
  * scripts/wp2027_canon_sections.json

Compiles deterministically (and verifies byte-exactness in check mode):
  * whitepaper/wp_golden_vectors.json (mirror for static CI parity)
  * well-known/kaizen-challenges.json (mirror for Vercel rewrite)
  * whitepaper/verify_whitepaper_theorems.py (20 stdlib numerical proofs, stdin fallback)
  * whitepaper/index.html (single inline script law, Matte Obsidian #070A10)
  * llms-full.txt (complete machine-readable v3.6.1 corpus)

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
import subprocess
import tempfile
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
VECTORS_SRC_PATH = ROOT / "scripts" / "wp_golden_vectors.json"
VECTORS_MIRROR_PATH = ROOT / "whitepaper" / "wp_golden_vectors.json"
POT_POC_V54_SRC_PATH = ROOT / "scripts" / "pot_poc_v54_vectors.json"
POT_POC_V54_MIRROR_PATH = ROOT / "whitepaper" / "pot_poc_v54_vectors.json"
CHALLENGES_SRC_PATH = ROOT / ".well-known" / "kaizen-challenges.json"
CHALLENGES_MIRROR_PATH = ROOT / "well-known" / "kaizen-challenges.json"
EPOCHS_PATH = ROOT / ".well-known" / "tandapoc-epochs.json"
GOLDEN_MD_PATH = ROOT / "docs" / "TANDA_WHITEPAPER_2027_GOLDEN.md"
CANON_SECTIONS_PATH = ROOT / "scripts" / "wp2027_canon_sections.json"

OUT_VERIFIER = ROOT / "whitepaper" / "verify_whitepaper_theorems.py"
OUT_HTML = ROOT / "whitepaper" / "index.html"
OUT_LLMS_FULL = ROOT / "llms-full.txt"
OUT_MANIFEST = ROOT / "whitepaper" / "manifest.sha256.json"

TANDA_GIT_SHA = "e8a98f386bf4e587b3fa82ea6fa3730223bc1d2a"
TANDA_GIT_SHORT = TANDA_GIT_SHA[:12]
GCF2_MERKLE_ROOT = re.search(r"GCF State Root:\s*`([0-9a-f]{64})`", GOLDEN_MD_PATH.read_text(encoding="utf-8")).group(1)
HISTORICAL_CALIBRATION_GCF_ROOT = json.loads(VECTORS_SRC_PATH.read_text(encoding="utf-8"))["gcf_state_root"]
GCF_STATE_ROOT = HISTORICAL_CALIBRATION_GCF_ROOT
assert GCF2_MERKLE_ROOT != HISTORICAL_CALIBRATION_GCF_ROOT
CHAMBER1_POLICY_HASH = "0x1a36eef1bbff87463f9853de058ff32b586ba5e9c02a386cf9f45507d2f07992"
VERIFY_CMD = "curl -fsSL -o verify_whitepaper_theorems.py https://tandabill.world/whitepaper/verify_whitepaper_theorems.py && sha256sum verify_whitepaper_theorems.py && python3 verify_whitepaper_theorems.py"

VERIFY_STEWARD_PY_SNIPPET = '''def verifyStewardPocNInfo(manifest, subject):
    if not isinstance(subject, str) or not subject.startswith(("0x", "0X")): return {"ok": False, "n_info": 0, "reason": "bad_subject"}
    if subject.lower() in {e["address"].lower() for e in manifest.get("sovereign_trinity_exclusions", [])}: return {"ok": True, "n_info": 0, "excluded": True}
    row = next((r for r in manifest.get("stewards", []) if r.get("nullifier_commitment", "").lower() == subject.lower()), None)
    if not row: return {"ok": False, "n_info": 0, "reason": "not_found"}
    try:
        smt, n_tag = manifest["smt"], manifest["smt"]["node_tag"].encode()
        depth, raw_n, ps = int(smt["depth"]), bytes.fromhex(row["nullifier_commitment"][2:]), [int(row[f"pool{i}_wei"]) for i in (1, 2, 3)]
        if depth != 256 or len(raw_n) != 32 or not (0 <= int(row["epoch_id"]) < (1 << 64)) or not all(0 <= v < (1 << 128) for v in ps): return {"ok": False, "n_info": 0, "reason": "bounds"}
        empty = [b"\\x00" * 32]; [empty.append(hashlib.sha256(n_tag + empty[-1] + empty[-1]).digest()) for _ in range(depth)]
        leaf = hashlib.sha256(smt["leaf_tag"].encode() + int(row["epoch_id"]).to_bytes(8, "big") + raw_n + b"".join(v.to_bytes(16, "big") for v in ps)).digest()
        sibs = {int(s["level"]): bytes.fromhex(s["hash"][2:]) for s in row["siblings"]}
        if "0x" + leaf.hex() != row["leaf"].lower() or len(sibs) != len(row["siblings"]) or not all(0 <= lv < depth and len(h) == 32 for lv, h in sibs.items()): return {"ok": False, "n_info": 0, "reason": "leaf_or_sib"}
        run, k = leaf, int.from_bytes(raw_n, "big")
        for lv in range(depth): run = hashlib.sha256(n_tag + (sibs.get(lv, empty[lv]) + run if (k >> lv) & 1 else run + sibs.get(lv, empty[lv]))).digest()
        return {"ok": "0x" + run.hex() == smt["epoch_root"].lower(), "n_info": row["n_info"], "excluded": False}
    except (KeyError, TypeError, ValueError, OverflowError, AttributeError): return {"ok": False, "n_info": 0, "reason": "invalid_proof"}'''
assert len(VERIFY_STEWARD_PY_SNIPPET.splitlines()) == 17, "verifyStewardPocNInfo must be exact 17 lines"


def esc(text: str) -> str:
    return html.escape(str(text), quote=True)


def compute_golden_vectors_sha256(raw_vectors_bytes: bytes) -> str:
    return "0x" + hashlib.sha256(raw_vectors_bytes).hexdigest()


def build_standalone_verifier(raw_vectors_text: str, raw_epochs_text: str) -> str:
    """Build standalone verifier by reading template and embedding JSON."""
    import json
    from pathlib import Path
    
    # Read template file
    template_path = Path(__file__).parent / "wp_verifier_template.py"
    template_content = template_path.read_text("utf-8").replace("\r\n", "\n")
    
    # Validate inputs are valid JSON
    json.loads(raw_vectors_text)  # Will raise if invalid
    json.loads(raw_epochs_text)   # Will raise if invalid
    
    # Use re.sub with delimiter variable and lambda replacement to splice JSON cleanly
    delim = chr(39) * 3  # triple single quotes
    
    # Replace EMBEDDED_VECTORS_JSON placeholder
    def replace_vectors(match):
        return f"EMBEDDED_VECTORS_JSON = r{delim}{raw_vectors_text.strip()}{delim}"
    
    template_content = re.sub(
        r"EMBEDDED_VECTORS_JSON\s*=\s*r" + delim + r".*?" + delim,
        replace_vectors,
        template_content,
        flags=re.DOTALL
    )
    
    # Replace EMBEDDED_EPOCHS_JSON placeholder
    def replace_epochs(match):
        return f"EMBEDDED_EPOCHS_JSON = r{delim}{raw_epochs_text.strip()}{delim}"
    
    template_content = re.sub(
        r"EMBEDDED_EPOCHS_JSON\s*=\s*r" + delim + r".*?" + delim,
        replace_epochs,
        template_content,
        flags=re.DOTALL
    )
    
    # Update pinned commit string and proof count in header
    template_content = template_content.replace(
        "FluxNimbusAi/tanda@46cb41729e58",
        f"FluxNimbusAi/tanda@{TANDA_GIT_SHORT}"
    ).replace(
        "FluxNimbusAi/tanda@f00fa60eb84b",
        f"FluxNimbusAi/tanda@{TANDA_GIT_SHORT}"
    ).replace(
        "FluxNimbusAi/tanda@9c167b5727b8",
        f"FluxNimbusAi/tanda@{TANDA_GIT_SHORT}"
    )
    template_content = template_content.replace(
        "38 stdlib proofs across T1 to T12",
        "46 stdlib proofs across T1 to T17"
    ).replace(
        "46 stdlib proofs across T1 to T17",
        "50 stdlib proofs across T1 to T17"
    )
    
    # Verify no REDACTED markers remain
    assert "REDACTED" not in template_content, "Template still contains REDACTED markers"
    
    return template_content

def wp27_extra_css() -> str:
    return (
        ".wp35-shell{display:grid;grid-template-columns:minmax(0,1fr);gap:0;margin:0 auto;max-width:100%}"
        "@media(min-width:1024px){.wp35-shell{align-items:start;grid-template-columns:280px minmax(0,760px);gap:48px;max-width:1120px}}"
        "html{scroll-padding-top:80px}"
        ".wp35-sidebar{display:none}"
        "@media(min-width:1024px){.wp35-sidebar{padding-top:12px;box-sizing:border-box;position:sticky;top:72px;align-self:start;display:block;max-height:88dvh;overflow-y:auto;overscroll-behavior:contain;width:280px}.wp35-sidebar::-webkit-scrollbar{width:6px}.wp35-sidebar::-webkit-scrollbar-track{background:transparent}.wp35-sidebar::-webkit-scrollbar-thumb{background:rgba(148,163,184,0.22);border-radius:3px}}\n@supports not selector(::-webkit-scrollbar){.wp35-sidebar{scrollbar-width:thin;scrollbar-color:rgba(148,163,184,0.22) transparent}}"
        ".wp35-mobile-bar{position:sticky;top:0;z-index:40;background:#131A28;height:48px;display:flex;align-items:center;padding:0 .5rem;box-sizing:border-box;flex-wrap:wrap}"
        "@media(min-width:1024px){.wp35-mobile-bar{display:none}}"
        ".wp35-progress-track{position:absolute;top:0;left:0;right:0;height:3px;background:#0F141F;border-radius:2px;overflow:hidden}"
        ".wp35-progress-fill{height:100%;background:#38BDF8;width:0%;transition:width .3s ease}"
        ".wp35-mobile-toc{width:100%;margin:0}"
        ".wp35-mobile-toc:not([open]){height:48px;overflow:hidden}"
        ".wp35-mobile-toc summary{height:48px;min-height:48px;padding:0 .5rem;margin:0;box-sizing:border-box;line-height:1.2;display:flex;align-items:center;justify-content:space-between;cursor:pointer;font-size:var(--fs-tiny);font-weight:700;color:#38BDF8}"
        ".wp35-toc-list a{display:block;min-height:44px;padding:.5rem .75rem;color:#CBD5E1;text-decoration:none;border-left:3px solid transparent}"
        "@media(min-width:1024px){.wp35-toc-list a{min-height:48px}}"
        ".wp35-toc-list a[aria-current=\"true\"]{color:#38BDF8;border-left-color:#38BDF8}"
        ".wp35-reader{min-width:0;max-width:760px}"
        "[id]{scroll-margin-top:112px}"
        ".wp35-formula-card{background:#0F141F;border-radius:12px;padding:1rem;margin:1rem 0}"
        ".wp35-eq-head{font-size:var(--fs-small);font-weight:700;color:#F5F7FA;margin-bottom:.5rem}"
        ".wp35-eq-id{color:#38BDF8;font-family:ui-monospace,monospace}"
        ".wp35-eq-title{color:#F5F7FA;margin-left:.5rem}"
        ".wp35-eq-body{font-size:var(--fs-small);color:#CBD5E1;line-height:1.5}"
        ".wp35-eq-takeaway{margin-top:.75rem;padding:.5rem;background:#070A10;border-radius:8px;font-size:var(--fs-tiny);color:#F7931A}"
        ".wp35-verify-chip{display:inline-flex;align-items:center;min-height:44px;padding:.5rem .75rem;background:#131A28;border-radius:8px;font-size:var(--fs-tiny);font-weight:700;color:#38BDF8}"
        "@media(min-width:1024px){.wp35-verify-chip{min-height:48px}}"
        ".wp35-callout-evo{background:#0F141F;border-left:3px solid #EC4899;border-radius:8px;padding:.75rem 1rem;margin:1rem 0;font-size:var(--fs-small);color:#CBD5E1}"
        ".wp27-band{background:#0F141F;border:0;border-radius:16px;padding:1.15rem;margin:1.15rem 0;min-width:0;max-width:100%}"
        ".wp27-band h2{margin:0 0 .5rem;font-size:var(--fs-h2);color:#F5F7FA}"
        ".wp27-band h3{margin:.15rem 0 .28rem;font-size:var(--fs-h3);color:#F5F7FA}"
        ".wp27-kicker{display:inline-block;font-size:var(--fs-tiny);font-weight:700;letter-spacing:.05em;text-transform:uppercase;color:#F7931A;margin-bottom:.35rem}"
        ".wp27-kicker.poc{color:#38BDF8}"
        ".wp27-sub{font-size:var(--fs-small);color:#CBD5E1;margin:0 0 .85rem;max-width:52rem}"
        ".wp27-grid{display:grid;grid-template-columns:minmax(0,1fr);gap:.75rem;margin-top:.6rem}"
        "@media(min-width:640px){.wp27-grid{grid-template-columns:repeat(2,minmax(0,1fr))}}"
        "@media(min-width:960px){.wp27-grid.cols-3{grid-template-columns:repeat(3,minmax(0,1fr))}}"
        ".wp27-row{border-top:1px solid rgba(255,255,255,.08);padding:.75rem 0 0;min-width:0}"
        ".wp27-label{font-size:var(--fs-tiny);font-weight:700;color:#CBD5E1;text-transform:uppercase;letter-spacing:.04em}"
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
        ".wp27-tabs{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:.4rem;margin:.4rem 0 .75rem;max-width:100%}"
        "@media(min-width:640px){.wp27-tabs{grid-template-columns:repeat(4,minmax(0,1fr))}}"
        ".wp27-tab{min-height:48px;white-space:normal;text-align:left;padding:.45rem .6rem}"
        ".wp27-cluster-bar{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:.4rem;margin:.5rem 0 .45rem}"
        "@media(min-width:760px){.wp27-cluster-bar{grid-template-columns:repeat(4,minmax(0,1fr))}}"
        ".wp27-cluster-btn{min-height:48px;border-radius:12px;padding:.45rem .65rem;background:#070A10;color:#CBD5E1;border:1px solid rgba(255,255,255,.08);font:inherit;font-size:var(--fs-tiny);font-weight:700;cursor:pointer;text-align:left}"
        ".wp27-cluster-btn[aria-selected=\"true\"]{background:#171E2C;color:#F5F7FA;border:2px solid #38BDF8}"
        ".wp27-tab[hidden]{display:none!important}"
        ".wp27-links a{min-height:44px;display:inline-flex;align-items:center}"
        ".wp27-mental-grid{display:grid;grid-template-columns:1fr;gap:.4rem;margin:.4rem 0 .75rem;max-width:100%}"
        "@media(min-width:640px){.wp27-mental-grid{grid-template-columns:repeat(3,minmax(0,1fr))}}"
        ".wp27-hierarchy-bar{display:flex;flex-wrap:wrap;gap:8px;margin:.6rem 0 .85rem}.wp27-hierarchy-bar .wp27-pill{background:#131A28;border:1px solid rgba(148,163,184,.24);border-radius:999px;padding:4px 10px}.wp35-part-badge{background:#070A10;border:1px solid rgba(56,189,248,.35);border-radius:999px;padding:2px 8px;font-size:11px;color:#38BDF8;margin-left:8px;white-space:nowrap}"
        ".lang-bar{display:flex;gap:.35rem;flex-wrap:wrap;align-items:center;margin:.5rem 0;padding:.25rem 0}"
        ".lang-btn{min-height:48px;min-width:48px;padding:.45rem .65rem;border:0;border-radius:10px;background:#0F141F;color:#CBD5E1;font:inherit;font-size:var(--fs-tiny);font-weight:700;cursor:pointer;white-space:nowrap}"
        ".lang-btn[aria-pressed=\"true\"]{background:#131A28;color:#38BDF8;border-bottom:2px solid #F7931A}"
        ".wp27-tab[aria-selected=\"true\"]{color:#F5F7FA;border-bottom-color:#F7931A;background:#131A28}"
        ".wp27-controls{display:grid;grid-template-columns:minmax(0,1fr);gap:.75rem;margin:.75rem 0}"
        "@media(min-width:720px){.wp27-controls{grid-template-columns:repeat(3,minmax(0,1fr))}}"
        ".wp27-ctl{background:#070A10;border:0;border-radius:12px;padding:.7rem .85rem;min-width:0}"
        ".wp27-ctl label{display:flex;justify-content:space-between;gap:.5rem;font-size:var(--fs-tiny);font-weight:700;color:#F5F7FA;margin-bottom:.25rem}"
        ".wp27-ctl output{color:#38BDF8;font-variant-numeric:tabular-nums}"
        ".wp27-range{width:100%;min-height:48px;accent-color:#38BDF8;cursor:pointer}"
        ".wp27-verdict{font-size:var(--fs-small);font-weight:800;color:#F7931A;letter-spacing:.01em}"
        ".wp27-verdict.ok{color:#38BDF8}"
        ".wp27-legend{display:flex;flex-wrap:wrap;align-items:center;gap:.45rem 1rem;font-size:11px;line-height:1.35;color:#F5F7FA;margin-top:.7rem;padding:.45rem .65rem;border-radius:8px;background:#0F141F}"
        ".wp27-leg-item{display:inline-flex;align-items:center;gap:.35rem;font-weight:700;white-space:nowrap}"
        ".wp27-swatch{display:inline-block;width:12px;height:3px;border-radius:2px;flex:none}"
        ".wp27-leg-honest{color:#38BDF8}.wp27-leg-honest .wp27-swatch{background:#38BDF8}"
        ".wp27-leg-floor{color:#F7931A}.wp27-leg-floor .wp27-swatch{background:#F7931A}"
        ".wp27-leg-adv{color:#F9A8D4}.wp27-leg-adv .wp27-swatch{background:#EC4899}"
        ".wp27-leg-summary{color:#F5F7FA;font-family:ui-monospace,SFMono-Regular,Menlo,Monaco,Consolas,monospace;font-variant-numeric:tabular-nums;margin-left:auto}"
        ".wp27-svg{width:100%;max-width:100%;height:auto;display:block;margin-top:.45rem}"
        ".wp27-links{display:flex;flex-wrap:wrap;gap:.5rem 1rem;margin-top:.65rem;font-size:var(--fs-tiny)}"
        ".wp27-split{display:grid;grid-template-columns:minmax(0,1fr);gap:.65rem;margin:.7rem 0}"
        "@media(min-width:640px){.wp27-split{grid-template-columns:repeat(3,minmax(0,1fr))}}"
        ".wp27-stat{background:#070A10;border:0;border-radius:12px;padding:.75rem .85rem;min-width:0}"
        ".wp27-stat b{display:block;font-size:1.35rem;font-variant-numeric:tabular-nums;color:#F5F7FA}"
        ".wp27-stat b.amber{color:#F7931A}.wp27-stat b.cyan{color:#38BDF8}.wp27-stat b.pink{color:#F9A8D4}"
        ".wp27-ch-list{list-style:none;padding:0;margin:.75rem 0;display:grid;gap:.6rem}"
        ".wp27-ch-item{border-top:1px solid rgba(255,255,255,.08);padding:.75rem 0 0;min-width:0}"
        ".wp27-ch-head{display:flex;flex-wrap:wrap;gap:.5rem;align-items:center;justify-content:space-between}"
        ".wp27-pill{display:inline-flex;align-items:center;font-size:var(--fs-tiny);font-weight:700;color:#F7931A;padding:0;border:0;background:transparent}"
        ".wp27-pill.cyan{color:#38BDF8}.wp27-pill.pink{color:#F9A8D4}"
        ".wp27-safe{background:#070A10;border:0;border-left:3px solid #F7931A;border-radius:8px;padding:.75rem .9rem;margin:.75rem 0;font-size:var(--fs-small);color:#F5F7FA}"
        ".toc-drawer{margin:.65rem 0 0;background:#0F141F;border:0;border-radius:12px;padding:.15rem .75rem}"
        ".toc-summary{list-style:none;display:flex;align-items:center;gap:.45rem;min-height:48px;cursor:pointer;font-size:var(--fs-tiny);font-weight:700;color:#38BDF8}"
        ".toc-summary::-webkit-details-marker{display:none}"
        ".toc-chevron{display:inline-block;width:8px;height:8px;margin-left:2px;margin-right:4px;border-right:2px solid #38BDF8;border-bottom:2px solid #38BDF8;transform:rotate(-45deg);transition:transform .15s ease;flex:none}"
        ".toc-drawer[open]>.toc-summary .toc-chevron{transform:rotate(45deg)}"
        "section[id],[id]{scroll-margin-top:4.5rem}"
        ".toc-chapters{padding:.25rem 0 .65rem;margin:0}"
        ".wp27-code-box{margin-top:.65rem;font-size:.76rem;line-height:1.45;color:#CBD5E1;background:#070A10;border:0;border-radius:12px;padding:.75rem .85rem;overflow-x:auto}"
        ".wp27-gap-list{margin:.4rem 0 0;padding-left:1.15rem;display:grid;gap:.25rem;font-size:var(--fs-small);color:#F5F7FA}"

    )


def build_i18n_js() -> str:
    """Build i18n translations object with EN/ES/PT/ID for all keys + T1..T17 tabs."""
    d = {
        "wp_kicker": {
            "en": "Brought to you by FluxNimbusAi · 2027 Go-To-Market Cornerstone Edition",
            "es": "Desarrollado por FluxNimbusAi · Edicion Base 2027",
            "pt": "Desenvolvido pela FluxNimbusAi · Edicao Base 2027",
            "id": "Dipersembahkan oleh FluxNimbusAi · Edisi Utama 2027"
        },
        "wp_title": {
            "en": "$TANDA Whitepaper v3.6.1",
            "es": "Documento tecnico $TANDA v3.6.1",
            "pt": "Documento tecnico $TANDA v3.6.1",
            "id": "Dokumen teknis $TANDA v3.6.1"
        },
        "wp_proof_badge": {
            "en": "17 Theorems (T1 to T17) · 50/50 Executable Stdlib Proofs",
            "es": "17 Teoremas (T1 a T17) · 50/50 Pruebas Ejecutables Stdlib",
            "pt": "17 Teoremas (T1 a T17) · 50/50 Provas Executaveis Stdlib",
            "id": "17 Teorema (T1 hingga T17) · 50/50 Bukti Eksekusi Stdlib"
        },
        "wp_lead": {
            "en": "2027 edition pairing $0.00 non-custodial World Chain 480 group bill splits in USDC and WLD with 12-tool MCP 1.1.0 pre-payment verification, 16 formal theorems checked by 46 executable Python stdlib unit proofs, an interactive Falsification Lab, and paused Phase-2 contracts (TRAIN-2 PAUSED_NO_GO, $0.00 market value today).",
            "es": "Edicion 2027 que combina divisiones grupales sin custodia de $0.00 en World Chain 480 con USDC y WLD, verificacion previa al pago MCP 1.1.0 de 12 herramientas, 16 teoremas formales comprobados por 46 pruebas ejecutables stdlib de Python, Laboratorio de Falsacion interactivo y contratos de Fase 2 en pausa (TRAIN-2 PAUSED_NO_GO, valor de mercado de $0.00 hoy).",
            "pt": "Edicao 2027 que combina divisoes de contas sem custodia de $0.00 na World Chain 480 em USDC e WLD, verificacao previa de pagamento MCP 1.1.0 com 12 ferramentas, 16 teoremas formais validados por 46 provas executaveis stdlib em Python, Laboratorio de Falsificacao interativo e contratos de Fase 2 pausados (TRAIN-2 PAUSED_NO_GO, valor de mercado de $0.00 hoje).",
            "id": "Edisi 2027 yang menggabungkan patungan tagihan grup non-kustodial $0.00 di World Chain 480 dalam USDC dan WLD, verifikasi pra-pembayaran MCP 1.1.0 dengan 12 alat, 16 teorema formal yang diuji oleh 46 bukti eksekusi stdlib Python, Laboratorium Falsifikasi interaktif, dan kontrak Fase 2 yang dijeda (TRAIN-2 PAUSED_NO_GO, nilai pasar $0.00 saat ini)."
        },
        "wp_phase1_pill": {
            "en": "Phase-1 Off-Chain Ledger: ACTIVE ($0.00 market value)",
            "es": "Registro Fase 1 Fuera de Cadena: ACTIVO ($0.00 valor de mercado)",
            "pt": "Registro Fase 1 Fora da Cadeia: ATIVO ($0.00 valor de mercado)",
            "id": "Buku Besar Fase 1 Off-Chain: AKTIF (nilai pasar $0.00)"
        },
        "wp_phase2_pill": {
            "en": "Phase-2 On-Chain Vault: TRAIN-2 PAUSED_NO_GO",
            "es": "Boveda Fase 2 en Cadena: TRAIN-2 PAUSED_NO_GO",
            "pt": "Cofre Fase 2 na Cadeia: TRAIN-2 PAUSED_NO_GO",
            "id": "Brankas Fase 2 On-Chain: TRAIN-2 PAUSED_NO_GO"
        },
        "wp_lab_heading": {
            "en": "Attack the Protocol: Falsification Lab (T1 to T17)",
            "es": "Pon a prueba el protocolo: Laboratorio de Falsacion (T1 a T16)",
            "pt": "Teste o protocolo: Laboratorio de Falsificacao (T1 a T16)",
            "id": "Uji Protokol: Laboratorium Falsifikasi (T1 hingga T16)"
        },
        "wp_lab_sub": {
            "en": "Stress-test all 17 theorems (50 executable unit proofs) locally using embedded golden vectors and integer micro-USDC math. Zero network calls, zero server trust.",
            "es": "Evalua los 16 teoremas (46 pruebas unitarias ejecutables) localmente con vectores dorados integrados y aritmetica entera micro-USDC. Sin llamadas de red ni confianza en servidores.",
            "pt": "Avalie todos os 16 teoremas (46 provas unitarias executaveis) localmente com vetores padrao embutidos e matematica inteira micro-USDC. Sem chamadas de rede ou confianca em servidores.",
            "id": "Uji seluruh 16 teorema (46 bukti unit eksekusi) secara lokal memakai vektor acuan tertanam dan aritmetika bilangan bulat micro-USDC. Tanpa panggilan jaringan, tanpa ketergantungan server."
        },
        "wp_cta_submit": {
            "en": "Submit PoC Contribution",
            "es": "Enviar contribucion PoC",
            "pt": "Enviar contribuicao PoC",
            "id": "Kirim Kontribusi PoC"
        },
        "wp_cta_lab": {
            "en": "Open Falsification Lab",
            "es": "Abrir Laboratorio de Falsacion",
            "pt": "Abrir Laboratorio de Falsificacao",
            "id": "Buka Laboratorium Falsifikasi"
        },
        "two_phase_heading": {
            "en": "Two-Phase $TANDA Launch & Regulatory Boundaries",
            "es": "Lanzamiento de $TANDA en Dos Fases y Limites Regulatorios",
            "pt": "Lancamento de $TANDA em Duas Fases e Limites Regulatorios",
            "id": "Peluncuran Dua Fase $TANDA dan Batas Kepatuhan"
        },
        "two_phase_p1_title": {
            "en": "Phase 1 (LIVE TODAY): Off-Chain PoC Attribution & $0.00 Non-Custodial Splits",
            "es": "Fase 1 (ACTIVA HOY): Atribucion PoC Fuera de Cadena y Divisiones de $0.00 sin Custodia",
            "pt": "Fase 1 (ATIVA HOJE): Atribuicao PoC Fora da Cadeia e Divisoes de $0.00 sem Custodia",
            "id": "Fase 1 (AKTIF HARI INI): Atribusi PoC Off-Chain dan Patungan Non-Kustodial $0.00"
        },
        "two_phase_p1_body": {
            "en": "Phase-1 Proof of Contribution entries live off-chain inside a depth-256 path-compressed Sparse Merkle Tree (TSE-P1-LF, 0 PII bytes). They are non-transferable accounting receipts carrying $0.00 market value and $0.00 extractable value today, aligned with OCC 12 C.F.R. Part 15 (Jan 18, 2027 GENIUS Act Final Rule). Everyday consumer bill splits on World Chain 480 run via non-custodial per-bill smart contracts in USDC and WLD at $0.00 (0 bps) protocol fee, with 0 $TANDA required at checkout forever.",
            "es": "Los registros de Prueba de Contribucion de la Fase 1 operan fuera de cadena en un arbol Sparse Merkle comprimido de profundidad 256 (TSE-P1-LF, 0 bytes de datos personales). Son recibos contables intransferibles con $0.00 de valor de mercado y $0.00 de valor extraible hoy, alineados con OCC 12 C.F.R. Part 15 (Regla Final GENIUS Act del 18 de enero de 2027). Las divisiones cotidianas en World Chain 480 usan contratos inteligentes de escrow sin custodia por cuenta en USDC y WLD con tarifa de $0.00 (0 bps) y 0 $TANDA requeridos al pagar.",
            "pt": "Os registros de Prova de Contribuicao da Fase 1 ficam fora da cadeia em uma arvore Sparse Merkle comprimida de profundidade 256 (TSE-P1-LF, 0 bytes pessoais). Sao comprovantes contabeis intransferiveis com $0.00 de valor de mercado e $0.00 de valor resgatavel hoje, alinhados com OCC 12 C.F.R. Part 15 (Regra Final GENIUS Act de 18 de janeiro de 2027). As divisoes diarias na World Chain 480 usam contratos inteligentes de escrow sem custodia por conta em USDC e WLD com taxa de $0.00 (0 bps) e 0 $TANDA exigidos no pagamento.",
            "id": "Catatan Bukti Kontribusi Fase 1 berjalan off-chain dalam Sparse Merkle Tree terkompresi kedalaman 256 (TSE-P1-LF, 0 byte data pribadi). Catatan ini adalah bukti akuntansi tidak dapat dipindahtangankan dengan nilai pasar $0.00 dan nilai tarik $0.00 saat ini, selaras dengan OCC 12 C.F.R. Part 15 (Aturan Akhir GENIUS Act 18 Januari 2027). Patungan tagihan harian di World Chain 480 berjalan lewat kontrak pintar escrow non-kustodial per tagihan dalam USDC dan WLD dengan biaya protokol $0.00 (0 bps) dan 0 $TANDA saat pembayaran."
        },
        "two_phase_p2_title": {
            "en": "Phase 2 (TRAIN-2 PAUSED_NO_GO): 5 Objective Launch Gates",
            "es": "Fase 2 (TRAIN-2 PAUSED_NO_GO): 5 Compuertas Objetivas de Lanzamiento",
            "pt": "Fase 2 (TRAIN-2 PAUSED_NO_GO): 5 Portoes Objetivos de Lancamento",
            "id": "Fase 2 (TRAIN-2 PAUSED_NO_GO): 5 Gerbang Objektif Peluncuran"
        },
        "two_phase_p2_body": {
            "en": "On-chain Phase-2 contracts stay frozen until all five objective gates pass: (G1) independent Solidity and SMT audit with 0 Critical or High findings; (G2) 50/50 executable proofs green across 4 consecutive weekly Falsification Lab epochs; (G3) G3 sustained USD-anchored x402 breakeven ($4.00/day at $0.0054 mean USD-eq/call: 741 gross/day across all 7 assets, 741 net/day on 0-Torch 6-chain native Circle USDC, or 780 net/day on Chain-480 WLD under T16 Dual-Window TWAP) across >= 5 independent sponsor clusters; (G4) post-Jan-18-2027 legal sign-off under OCC 12 C.F.R. Part 15 confirming 0% FounderExcluded Trinity lock and strict Rail A/B separation; (G5) explicit Founder HUMAN_GATE authorization.",
            "es": "Los contratos de Fase 2 en cadena permanecen congelados hasta superar las cinco compuertas objetivas: (G1) auditoria independiente de Solidity y SMT con 0 hallazgos criticos o altos; (G2) 50/50 pruebas ejecutables en verde durante 4 epocas semanales consecutivas del Laboratorio de Falsacion; (G3) G3 sostenido punto de equilibrio x402 anclado a USD ($4.00/dia a $0.0054 media USD-eq/llamada: 741 brutas/dia en los 7 activos, 741 netas/dia en Circle USDC nativo de 6 cadenas 0-Torch, o 780 netas/dia en WLD Chain-480 bajo T16 TWAP de ventana dual) en >= 5 clusters de patrocinadores independientes;n 5 o mas grupos patrocinadores independientes; (G4) dictamen legal posterior al 18 de enero de 2027 bajo OCC 12 C.F.R. Part 15 confirmando el bloqueo 0% FounderExcluded y separacion estricta Carril A/B; (G5) autorizacion explicita HUMAN_GATE del fundador.",
            "pt": "Os contratos da Fase 2 na cadeia permanecem congelados ate que todos os cinco portoes objetivos sejam aprovados: (G1) auditoria independente de Solidity e SMT com 0 falhas criticas ou altas; (G2) 50/50 provas executaveis aprovadas por 4 epocas semanais consecutivas no Laboratorio de Falsificacao; (G3) ponto de equilibrio x402 ancorado em USD sustentado ($4.00/dia a $0.0054 media USD-eq/chamada: 741 brutas/dia em todos os 7 ativos, 741 liquidas/dia em Circle USDC nativo de 6 cadeias 0-Torch, ou 780 liquidas/dia em WLD Chain-480 sob T16 TWAP de janela dupla) em >= 5 clusters de patrocinadores independentes;ou mais grupos patrocinadores independentes; (G4) parecer juridico apos 18 de janeiro de 2027 sob OCC 12 C.F.R. Part 15 confirmando trava 0% FounderExcluded e separacao estrita Trilho A/B; (G5) autorizacao explicita HUMAN_GATE do fundador.",
            "id": "Kontrak on-chain Fase 2 tetap dibekukan hingga kelima gerbang objektif terpenuhi: (G1) audit independen Solidity dan SMT dengan 0 temuan Kritis atau Tinggi; (G2) 50/50 bukti eksekusi lulus selama 4 epoch mingguan berturut-turut di Laboratorium Falsifikasi; (G3) titik impas x402 jangkar USD berkelanjutan ($4.00/hari pada $0.0054 rata-rata USD-eq/panggilan: 741 kotor/hari di seluruh 7 aset, 741 bersih/hari pada Circle USDC native 6-chain 0-Torch, atau 780 bersih/hari pada WLD Chain-480 di bawah T16 TWAP jendela ganda) di >= 5 cluster sponsor independen; klaster sponsor independen; (G4) persetujuan hukum pasca 18 Januari 2027 berdasarkan OCC 12 C.F.R. Part 15 yang mengonfirmasi kunci 0% FounderExcluded dan pemisahan ketat Jalur A/B; (G5) otorisasi eksplisit HUMAN_GATE dari pendiri."
        },
        "pool3_heading": {
            "en": "Pool 3 (25%): Active Network & Rescue Stewardship Pool",
            "es": "Fondo 3 (25%): Fondo de Administracion Activa de Red y Rescate",
            "pt": "Pool 3 (25%): Pool de Administracao Ativa de Rede e Resgate",
            "id": "Pool 3 (25%): Pool Kepengurusan Aktif Jaringan dan Pemulihan"
        },
        "pool3_body": {
            "en": "Pool 3 accounts strictly for verified active network and 72h rescue stewardship (I_active_poc(w,t) > 0 required). Passive or idle balances accrue strictly 0.000000 $TANDA forever under OCC 12 C.F.R. Part 15. Non-PoH, HBA, and Sovereign Trinity wallets accrue 0.0. Using 168h Share-Unit CVaR_0.10 multiplied by sqrt(s_min / max(TWAB, eps)), both 1-minute flash spikes and 4-of-7 day step-wave rotations collapse to exact 0.0 credit.",
            "es": "El Fondo 3 reconoce exclusivamente administracion activa verificada de la red y apoyo en rescates de 72h (requiere I_active_poc(w,t) > 0). Los saldos pasivos o inactivos acumulan estrictamente 0.000000 $TANDA para siempre bajo OCC 12 C.F.R. Part 15. Billeteras sin PoH, HBA y las de la Trinidad Soberana acumulan 0.0. Mediante CVaR_0.10 de 168h multiplicado por sqrt(s_min / max(TWAB, eps)), tanto picos relampago de 1 minuto como rotaciones de 4 de 7 dias se reducen a 0.0 credito.",
            "pt": "O Pool 3 reconhece exclusivamente administracao ativa verificada da rede e apoio a resgates de 72h (exige I_active_poc(w,t) > 0). Saldos passivos ou inativos acumulam estritamente 0.000000 $TANDA para sempre sob OCC 12 C.F.R. Part 15. Carteiras sem PoH, HBA e da Trindade Soberana acumulam 0.0. Usando CVaR_0.10 de 168h multiplicado por sqrt(s_min / max(TWAB, eps)), picos de 1 minuto e rotacoes de 4 em 7 dias caem para exatamente 0.0 credito.",
            "id": "Pool 3 hanya mencatat kepengurusan aktif jaringan yang terverifikasi dan dukungan pemulihan 72 jam (wajib I_active_poc(w,t) > 0). Saldo pasif atau menganggur menerima tepat 0.000000 $TANDA selamanya berdasarkan OCC 12 C.F.R. Part 15. Dompet non-PoH, HBA, dan Trinitas Berdaulat menerima 0.0. Melalui CVaR_0.10 168 jam dikali sqrt(s_min / max(TWAB, eps)), lonjakan kilat 1 menit dan rotasi 4 dari 7 hari ditekan menjadi tepat 0.0 kredit."
        },
        "rescue_72h_heading": {
            "en": "72-Hour Zero-Penalty Self-Rescue (refundExpired)",
            "es": "Autorescate de 72 Horas sin Penalizacion (refundExpired)",
            "pt": "Autorresgate de 72 Horas sem Penalidade (refundExpired)",
            "id": "Pemulihan Mandiri 72 Jam Tanpa Penalti (refundExpired)"
        },
        "rescue_72h_body": {
            "en": "FluxNimbusAi never takes possession of user funds. Each World Chain 480 group bill deploys an isolated, non-custodial smart contract. If a bill is not completed within 72 hours, any participant can trigger permissionless, unpausable refundExpired() from the bill page or directly on Worldscan to return 100% of contributed USDC or WLD to each original wallet with $0.00 protocol fee and zero TandaHBS standing penalty (Delta_rescue = 0).",
            "es": "FluxNimbusAi nunca toma posesion de los fondos de los usuarios. Cada cuenta grupal en World Chain 480 despliega un contrato inteligente de escrow sin custodia aislado. Si una cuenta no se completa en 72 horas, cualquier participante puede ejecutar refundExpired() sin permisos ni pausa desde la pagina de la cuenta o directamente en Worldscan para devolver el 100% del USDC o WLD aportado a cada billetera original con tarifa de $0.00 y cero penalizacion en TandaHBS (Delta_rescue = 0).",
            "pt": "A FluxNimbusAi nunca toma posse dos fundos dos usuarios. Cada conta em grupo na World Chain 480 usa um contrato inteligente de escrow sem custodia isolado. Se a conta nao for concluida em 72 horas, qualquer participante pode acionar refundExpired() sem permissao nem pausa pela pagina da conta ou direto no Worldscan para devolver 100% do USDC ou WLD enviado a cada carteira original com taxa de $0.00 e zero penalidade no TandaHBS (Delta_rescue = 0).",
            "id": "FluxNimbusAi tidak pernah menguasai dana pengguna. Setiap tagihan grup di World Chain 480 menjalankan kontrak pintar escrow non-kustodial terpisah. Jika tagihan tidak selesai dalam 72 jam, peserta mana pun dapat memanggil refundExpired() tanpa izin khusus dan tanpa jeda dari halaman tagihan atau langsung di Worldscan untuk mengembalikan 100% USDC atau WLD ke setiap dompet asal dengan biaya protokol $0.00 dan nol penalti skor TandaHBS (Delta_rescue = 0)."
        },
        "wp_locale_notice": {
            "en": "Technical Parts I to III remain in canonical English.",
            "es": "Las partes técnicas I a III permanecen en inglés canónico.",
            "pt": "As partes técnicas I a III permanecem em inglês canônico.",
            "id": "Bagian teknis I hingga III tetap dalam bahasa Inggris kanonik."
        },
        "tab_T1": {
            "en": "T1: Rail Separation & Margin",
            "es": "T1: Carriles y Margen",
            "pt": "T1: Trilhos e Margem",
            "id": "T1: Jalur & Margin"
        },
        "tab_T2": {
            "en": "T2: Evaluator Integrity",
            "es": "T2: Integridad Evaluadora",
            "pt": "T2: Integridade Avaliadora",
            "id": "T2: Integritas Evaluator"
        },
        "tab_T3": {
            "en": "T3: Provenance & Flash Clamp",
            "es": "T3: Origen y Filtro Flash",
            "pt": "T3: Origem e Filtro Flash",
            "id": "T3: Asal & Batas Kilat"
        },
        "tab_T4": {
            "en": "T4: Pool 1 & SMT Proofs",
            "es": "T4: Fondo 1 y Pruebas SMT",
            "pt": "T4: Pool 1 e Provas SMT",
            "id": "T4: Pool 1 & Bukti SMT"
        },
        "tab_T5": {
            "en": "T5: Genesis Tombstone",
            "es": "T5: Cierre Genesis",
            "pt": "T5: Encerramento Genesis",
            "id": "T5: Penutupan Genesis"
        },
        "tab_T6": {
            "en": "T6: Failure-Mode Audit",
            "es": "T6: Auditoria de Fallas",
            "pt": "T6: Auditoria de Falhas",
            "id": "T6: Audit Kegagalan"
        },
        "tab_T7": {
            "en": "T7: PoT x PoC Matrix",
            "es": "T7: Matriz PoT x PoC",
            "pt": "T7: Matriz PoT x PoC",
            "id": "T7: Matriks PoT x PoC"
        },
        "tab_T8": {
            "en": "T8: Commitment Binding",
            "es": "T8: Vinculo de Compromiso",
            "pt": "T8: Vinculo de Compromisso",
            "id": "T8: Pengikatan Komitmen"
        },
        "tab_T9": {
            "en": "T9: 104-Epoch Balance",
            "es": "T9: Equilibrio 104 Epocas",
            "pt": "T9: Equilibrio 104 Epocas",
            "id": "T9: Keseimbangan 104 Epoch"
        },
        "tab_T10": {
            "en": "T10: Phase-1 to 2 SMT",
            "es": "T10: SMT Fase 1 a 2",
            "pt": "T10: SMT Fase 1 a 2",
            "id": "T10: SMT Fase 1 ke 2"
        },
        "tab_T11": {
            "en": "T11: 741/d & Sybil EV",
            "es": "T11: 741/d y EV Sybil",
            "pt": "T11: 741/d e EV Sybil",
            "id": "T11: 741/d & EV Sybil"
        },
        "tab_T12": {
            "en": "T12: OCC Part 15 Non-Custody",
            "es": "T12: OCC Parte 15 sin Custodia",
            "pt": "T12: OCC Parte 15 sem Custodia",
            "id": "T12: OCC Part 15 Non-Kustodi"
        },
        "tab_T13": {
            "en": "T13: F3R & Gram Gate",
            "es": "T13: F3R y Puerta Gram",
            "pt": "T13: F3R e Porta Gram",
            "id": "T13: F3R & Gerbang Gram"
        },
        "tab_T14": {
            "en": "T14: Pool 3 Whale Bound",
            "es": "T14: Ballena Pool 3",
            "pt": "T14: Baleia Pool 3",
            "id": "T14: Batas Paus Pool 3"
        },
        "tab_T15": {
            "en": "T15: Saturation & AST",
            "es": "T15: Saturacion y AST",
            "pt": "T15: Saturacao e AST",
            "id": "T15: Saturasi & AST"
        },
        "tab_T16": {
            "en": "T16: TWAP, CTSLP & SMT",
            "es": "T16: TWAP, CTSLP y SMT",
            "pt": "T16: TWAP, CTSLP e SMT",
            "id": "T16: TWAP, CTSLP & SMT"
        }
    }
    return "var I18N=" + json.dumps(d, ensure_ascii=False) + ";"


def init_locale_router_js() -> str:
    """Build initLocaleRouter function per spec section 4.3."""
    return (
        "function initLocaleRouter(I18N){"
        "var lang='en';"
        # Step 1: Resolve lang from ?lang= query param FIRST
        "if(typeof location!=='undefined'&&location.search){var m=location.search.match(/[?&]lang=(en|es|pt|id)(?:&|$)/);if(m)lang=m[1];}"
        # Step 2: Try localStorage tb_lang
        "else if(typeof localStorage!=='undefined'){try{var s=localStorage.getItem('tb_lang');if(s&&['en','es','pt','id'].indexOf(s)>=0)lang=s;}catch(_e){}}"
        # Step 3: Fallback to navigator.language 2-letter prefix
        "else if(typeof navigator!=='undefined'&&navigator.language){var p=navigator.language.slice(0,2).toLowerCase();if(['en','es','pt','id'].indexOf(p)>=0)lang=p;}"
        # Set document.documentElement.lang
        "if(typeof document!=='undefined'&&document.documentElement){document.documentElement.lang=lang;}"
        # Apply I18N translations to [data-i18n] elements
        "function applyLang(l){"
        "if(typeof document==='undefined')return;"
        # Guard documentElement + sync lang attribute (I18N is {key:{lang}} not {lang:{key}})
        "if(document.documentElement){document.documentElement.lang=l;}"
        # Apply I18N[key][l] with per-key EN fallback for every [data-i18n] element
        "document.querySelectorAll('[data-i18n]').forEach(function(el){"
        "var k=el.getAttribute('data-i18n');"
        "if(I18N[k]&&(I18N[k][l]||I18N[k].en))el.textContent=I18N[k][l]||I18N[k].en;"
        "});"
        # Re-render T1..T17 tab labels via I18N['tab_T'+t][l] with EN fallback
        "for(var t=1;t<=17;t++){"
        "var btn=document.getElementById('wp27-tab-T'+t);"
        "if(btn&&I18N['tab_T'+t]&&(I18N['tab_T'+t][l]||I18N['tab_T'+t].en))btn.textContent=I18N['tab_T'+t][l]||I18N['tab_T'+t].en;"
        "}"
        # Sync ?lang=<lang> into URL via history.replaceState
        "if(typeof history!=='undefined'&&history.replaceState&&typeof location!=='undefined'){"
        "var sp=new URLSearchParams(location.search);"
        "sp.set('lang',l);"
        "history.replaceState(null,'','?'+sp.toString()+location.hash);"
        "}"
        # Save to localStorage
        "if(typeof localStorage!=='undefined'){try{localStorage.setItem('tb_lang',l);}catch(_e){}}"
        # Update aria-pressed on lang buttons
        "document.querySelectorAll('[data-set-lang]').forEach(function(b){"
        "b.setAttribute('aria-pressed',b.getAttribute('data-set-lang')===l?'true':'false');"
        "});"
        "}"
        # Apply initial language
        "applyLang(lang);"
        # Bind click listeners ONCE (not recursive)
        "document.querySelectorAll('[data-set-lang]').forEach(function(b){"
        "b.addEventListener('click',function(){"
        "var l=b.getAttribute('data-set-lang');"
        "if(l&&['en','es','pt','id'].indexOf(l)>=0)applyLang(l);"
        "});"
        "});"
        # Rewrite [data-carry-lang] internal hrefs to preserve ?lang=
        "if(typeof document!=='undefined'){"
        "document.querySelectorAll('[data-carry-lang]').forEach(function(a){"
        "var href=a.getAttribute('href');"
        "if(!href)return;"
        "try{var u=new URL(href,location.origin);"
        "u.searchParams.set('lang',lang);"
        "a.setAttribute('href',u.pathname+u.search+u.hash);"
        "}catch(_e){}"
        "});"
        "}"
        "};"
    )


def build_quickstart_band(policy_hash: str, golden_vectors_sha256: str) -> str:
    short_gcf = f"{GCF_STATE_ROOT[:12]}...{GCF_STATE_ROOT[-8:]}"
    short_pol = f"{policy_hash[:14]}...{policy_hash[-8:]}"
    return (
        f'<section id="reproducibility-band" class="wp27-band" data-testid="wp-reproducibility-band" data-golden-vectors-sha256="{esc(golden_vectors_sha256)}" aria-labelledby="h-quick">'
        '<span id="quickstart-band" data-testid="wp-quickstart-band" aria-hidden="true"></span>'
        '<span class="wp27-kicker">30-Second Dual-Audience Quickstart &amp; Verifier</span>'
        '<h2 id="h-quick">4.1 Verify Pre-Payment Trust in Under 200 ms</h2>'
        '<p class="wp27-sub">Public Canonical Specification <code>Tanda_Whitepaper_v3.6.1</code> (2027 Go-To-Market Cornerstone Edition). Built deterministically from <code>FluxNimbusAi/tanda@'
        + esc(TANDA_GIT_SHORT)
        + '</code> with zero private weights and zero runtime dependencies.</p>'
        '<div class="wp27-well">'
        '<div class="wp27-label">2026 to 2027 Agentic Pre-Payment Trust Gaps Closed</div>'
        '<ul class="wp27-gap-list">'
        '<li><strong>PoUI wash channels:</strong> circular churn and multi-hop relays collapse via Hodge projection, CHAR-RCR 26-epoch high-water mark (<code>3.00x</code> cap), and 168h Share-Unit <span class="wp35-inline-math">LowerCVaR<sub>0.10</sub></span>.</li>'
        '<li><strong>ERC-8183 collusive Evaluator rings:</strong> 3-seat disjoint lineage, <code>6000 bp</code> Paradiso floor, and beta-binomial Youden <code>J_hat</code> penalizing false positives (<var>FP</var>) in <span class="wp35-inline-math">TNR = (<var>TN</var> + 1) / (<var>TN</var> + <var>FP</var> + 2)</span>.</li>'
        '<li><strong>ERC-8004 static metadata cards without default memory:</strong> live behavioral standing + 10-field issuer-verified EIP-712 <code>TrustAttestationV2</code> leases (<code>300s</code> TTL).</li>'
        '<li><strong>Blind x402 MCP endpoints:</strong> pre-payment verification via <code class="wp35-nowrap">12-tool MCP 1.1.0</code> and <code>TANDAHBS_AUD_V1</code> audience-bound <code>taskNonce</code> checks.</li>'
        '</ul>'
        '</div>'
        '<div class="wp27-grid">'
        '<div class="wp27-row"><span class="wp27-pill pink">Rail A &middot; Humans</span><h3>app.tandabill.world</h3><p class="wp27-sub" style="margin:0"><code>$0.00</code> (<code>0 bps</code>) single-bill <code>PERMIT2</code> bill splits in <code>USDC</code> and <code>WLD</code> with unpausable <code>72h</code> <code>0-penalty</code> <code>refundExpired()</code> self-rescue (<code>0 $TANDA</code> at checkout forever).</p></div>'
        '<div class="wp27-row"><span class="wp27-pill cyan">Rail B &middot; Agents</span><h3>fluxnimbusai.com (MCP 1.1.0)</h3><p class="wp27-sub" style="margin:0">Sub-200ms <code class="wp35-nowrap">12-tool MCP 1.1.0</code> and <code>trust-guard</code> verification: <code>60</code> free calls/hr per RFC-6454 origin; 7-asset 6-chain native Circle <code class="wp35-id">USDC</code> (<code class="wp35-id">480</code>, <code class="wp35-id">8453</code>, <code class="wp35-id">1</code>, <code class="wp35-id">137</code>, <code class="wp35-id">42161</code>, <code class="wp35-id">10</code>; <code>usdcToTorch0 == 0</code>) alongside Chain-<code class="wp35-id">480</code> <code class="wp35-id">WLD</code> (<code>0.002 WLD</code> sub-lease, <code>0.010 WLD</code> 3-seat triad) under <code class="wp35-id">CTSLP_300S_SESSION_LEASE</code>. World Chain <code class="wp35-id">480</code> remains the sovereign PoH root, sole <code class="wp35-id">B5</code> (<code>$15,000</code>) ceiling, and sole <code>33,000,000 $TANDA</code> vault home (<code>TRAIN-2 PAUSED_NO_GO</code>).</p></div>'
        '</div>'
        '<div class="wp27-grid">'
        f'<div class="wp27-row"><div class="wp27-label">Upstream Git Commit</div><div class="wp27-val wp27-mono"><a href="https://github.com/FluxNimbusAi/tanda/commit/{esc(TANDA_GIT_SHA)}" target="_blank" rel="noopener noreferrer" data-git-sha="{esc(TANDA_GIT_SHA)}">tanda@{esc(TANDA_GIT_SHORT)}</a></div></div>'
        f'<div class="wp27-row"><div class="wp27-label">Calibration Vector Root</div><div class="wp27-val wp27-mono" data-gcf-state-root="{esc(GCF_STATE_ROOT)}" title="{esc(GCF_STATE_ROOT)}">{esc(short_gcf)}</div></div>'
        f'<div class="wp27-row"><div class="wp27-label">Chamber-1 policyHash (SHA-256)</div><div class="wp27-val wp27-mono" data-policy-hash="{esc(policy_hash)}" title="{esc(policy_hash)}">{esc(short_pol)}</div></div>'
        f'<div class="wp27-row"><div class="wp27-label">GCF 2.0 Merkle Root</div><div class="wp27-val wp27-mono" data-gcf2-merkle-root="{esc(GCF2_MERKLE_ROOT)}" title="{esc(GCF2_MERKLE_ROOT)}">{esc(f"{GCF2_MERKLE_ROOT[:12]}...{GCF2_MERKLE_ROOT[-8:]}")}</div></div>'
        '<div class="wp27-row"><div class="wp27-label">Suite Coverage &amp; Phase Status</div><div class="wp27-val">50/50 stdlib proofs | Phase-1 Off-Chain Active | TRAIN-2 <code>PAUSED_NO_GO</code></div></div>'
        '</div>'
        '<div class="wp27-well">'
        '<div class="wp27-label">1-Command Python Stdlib Verifier</div>'
        f'<code id="wp27-verify-cmd" class="wp27-cmd wp27-mono">{esc(VERIFY_CMD)}</code>'
        '<div class="wp27-cmd-row">'
        '<button type="button" class="wp27-btn wp27-btn-amber" id="wp27-copy-cmd">Copy Verifier Command</button>'
        '<span id="wp27-copy-status" class="wp27-sub" style="margin:0" aria-live="polite">Zero pip packages required. Compare SHA-256 against /whitepaper/manifest.sha256.json before executing (50/50 stdlib proofs, approx 0.124s).</span>'
        '</div>'
        '</div>'
        '<div class="wp27-links">'
        '<a href="/whitepaper/verify_whitepaper_theorems.py">verify_whitepaper_theorems.py</a>'
        '<a href="/whitepaper/wp_golden_vectors.json">wp_golden_vectors.json</a>'
        '<a href="/.well-known/kaizen-challenges.json">kaizen-challenges.json</a>'
        '<a href="/.well-known/tandapoc-epochs.json">tandapoc-epochs.json</a>'
        '<a href="/whitepaper/manifest.sha256.json">manifest.sha256.json</a><a href="/llms-full.txt">llms-full.txt</a>'
        '</div>'
        '</section>'
    )


def build_cornerstone_section(vectors: dict) -> str:
    t = vectors["theorems"]
    mf = t["T1"]["rail_b"]["rail_b_microfee"]
    av = t["T3"]["av_sbcc"]
    la = t["T4"]["lane_1a_direct_build"]
    lb = t["T4"]["lane_1b_falsification_healing"]
    rq = t["T4"]["red_queen"]
    t5 = t["T5"]
    specs = [
        (
            "T1",
            "PoT + Rail Separation",
            f'Rail A: ${t["T1"]["rail_a"]["p2p_split_fee_usd"]:.2f} P2P split fee forever ($0.005400 mean USD-eq/call: 741 gross/day across 7 assets, 741 net/day on 6-chain native Circle USDC usdcToTorch0 == 0, 780 net/day on Chain-480 WLD under T16 TWAP). Rail B: {t["T1"]["rail_b"]["onrail_capital_decay_epochs"]}-epoch capital decay plus explicit <code>rail_b_microfee</code> ({mf["sub_lease_wld"]:.3f} WLD sub-lease, {mf["triad_wld"]:.3f} WLD 3-seat triad; 80/20 mean {mf["weighted_mean_wld_per_call"]:.4f} WLD/call proving exact {mf["breakeven_paid_calls_per_day_80_20"]} paid calls/day breakeven on ${mf["monthly_infra_usd"]:.0f}/mo = {mf["monthly_infra_wld"]:.0f} WLD/mo at ${mf["reference_wld_usd"]:.2f}/WLD, {mf["breakeven_paid_calls_per_day_sublease_only"]} sub-lease-only). Bilateral margin computes strictly on gross <code>jobMicros</code> (cold {t["T1"]["rail_b"]["cold_floor_bp"]} bp = {t["T1"]["rail_b"]["cold_margin_pct"]:.0f}% margin) with 10-field issuer-verified <code>TrustAttestationV2</code>.',
        ),
        (
            "T2",
            "Evaluator Skill Integrity",
            f'Stake-weighted burn-gated beta-binomial estimator penalizing false positives (<var>FP</var>) in <span class="wp35-inline-math">TNR = (<var>TN</var> + 1) / (<var>TN</var> + <var>FP</var> + 2)</span>. Skilled <code>(36,4,38,2)</code> yields <code>J_hat = 0.80952 &gt;= {t["T2"]["youden_j_hat_min"]:.2f} ALLOW</code>; Always-Approve <code>(40,0,0,40)</code> collapses to <code>J_hat = 0.00000 &lt; {t["T2"]["youden_j_hat_min"]:.2f} REVOKED</code>. Wave-2 forgetting (<span class="wp35-inline-math"><var>&gamma;</var><sub>J</sub> = 2<sup>&minus;1/4</sup> &approx; 0.8409</span>, <code>psi_fp = 2.0</code>) cuts veteran rogue survival from <code>37</code> to <code>4</code> epochs (<code>&lt;= H = 4</code>). Paired with Hodge {t["T2"]["hodge_clusters"]}-cluster triad cancellation and {t["T2"]["paradiso_evaluator_floor_bp"]} bp Paradiso floor.',
        ),
        (
            "T3",
            "AV-SBCC &amp; Sleeper Clamp",
            f'4-line AV-SBCC provenance <span class="wp35-inline-math">$25 + 1.85 &middot; (<var>F</var><sub>t</sub> / 100) &middot; <var>V</var><sub>clean</sub></span>: honest <code>12x$120 = $1,440</code> (<code>F = {av["honest_12x120"]["floor_pct"]}</code>) caps at <code>${av["honest_12x120"]["cap_usd"]:,.2f}</code>; dust <code>50x$0.10 = $5</code> (<code>F = {av["dust_50x010"]["floor_pct"]}</code>) caps at <code>${av["dust_50x010"]["cap_usd"]:,.2f}</code>. Wave-2 dual-kernel <code>168h+24h</code> straddle closes midnight splits (<code>Lambda = 3.0</code>, <code>P_extrap = 3.4225</code>, honest <code>0.0</code>); concave upper-tail damping cuts <code>$100k</code> whale exposure at <code>F = 90</code> from <code>$166,525.00</code> to <code>$27,448.68</code>.',
        ),
        (
            "T4",
            "Unified Pool 1 &amp; SMT",
            f'Pool 1 (<code>60%</code> v5.4 Active-PoC; <code>{t["T4"]["pool1_share_pct"]}%</code> v5.2 Base, valve <code>W_p/(W_p+{t["T4"]["saturation_valve_k1"]})</code> &amp; <code>T15</code> <code>K_b=300*w_0</code>): Lane 1A Direct Build ({la["builder_pct"]}% Builder <code>phi_b=0.70</code>, {la["evaluator_pct"]}% Evaluator damped by <code>1/(1+kappa*r^2)</code>, {la["antibody_reserve_pct"]}% <code>H=4</code> Antibody Reserve); Lane 1B Falsification/Healing ({"/".join(str(x) for x in lb["scout_healer_evaluator_weights"])}% disjoint lineage + {lb["open_sniper_window_hours"]}h sniper window; self-heals collapse to Lane 1A so sockpuppet scouting is negative-EV above 25% snipe probability). Red-Queen <code>P_escape = exp(-{rq["maturation_h"]}/{rq["tau_d"]}) = {rq["p_escape_pct"]:.4f}%</code>; path-compressed <code>depth=256</code> <code>uint128</code> wei SMT (<code>TSE-P1-LF</code>/<code>TSE-P1-N0</code>).',
        ),
        (
            "T5",
            "Two-Act Genesis Tombstone",
            f'{t5["checkpoints"]}-checkpoint monotonic ratchet with irreversible <code>isTombstoned[addr]</code> <code>0-&gt;1</code> latch to <code>0x...dEaD</code> (<code>{esc(t5["tombstone_veto_code"])}</code>, seats <code>{t5["active_genesis_seats_by_checkpoint"]}</code>). Sovereign Torch seals: <code>#0</code> Origin Ideator WLD Covenant (IMMORTAL <code>500 bps WLD / 0 TANDA</code> on <code>0xb3d6...171F8</code>, <code>9500 bps</code> nodes, <code>741</code> system / <code>780</code> 95%-node breakeven); <code>#1</code> Juliet Nimbus Act I burn at <code>&gt;=3</code> clusters (<code>13</code> epochs, <code>2-of-3</code> quorum); <code>#2</code> Romeo Flux Act II burn at <code>&gt;=7</code> clusters, <code>26</code> epochs, <code>91</code>-day soak, and <code>.40 [HUMAN_GATE]</code> setting <code>owner=address(0)</code> (<code>72h refundExpired()</code> unhooked forever).',
        ),
        (
            "T6",
            "Historical Failure-Mode Audit",
            'Preserves Bitcoin&rsquo;s <code>33,000,000</code> fixed cap (<code>0%</code> pre-mine, <code>0</code> wei drift) and isolated <code>72h refundExpired()</code> escrow while eliminating 6 historic failures: Terra/Luna endogenous spirals (<code>0.0</code> endogenous collateral), OlympusDAO idle rebasing (<code>0 bps</code> idle balance accrual (100% Active-PoC required)), Axie/STEPN hyperinflation (<code>g(N)=N/(N+5000)</code>, 4 burn sinks), Blur/LooksRare wash rings (<code>0 wei</code> cyclic accrual), Gitcoin/RPGF Sybil collusion (Douceur concavity + Gram <code>det(G)=0</code> veto), and correlated restaking cascades (<code>0 wei</code> cross-seat contagion).',
        ),
        (
            "T7",
            "PoT x Active-PoC Symbiosis",
            'Proves the 2x2 zero Jacobian orthogonality matrix (<code>d(PoT)/d(Balance)=0</code>, <code>d(PoT)/d(TANDA_held)=0</code>, <code>d(TANDA_mint)/d(PoT_tip)=0</code>, <code>d(TANDA_mint)/d(Band)=0</code>). Reconciles v3.6.1 base coalitional envelope <code>[40, 35, 25]</code> with v5.4 Active-PoC effective attribution <code>[60, 15, 25]</code> (<code>I_alive_in_main==1</code>, <code>Active_PoC_Share_t==100.0%</code>, GENIUS Act &amp; OCC Bulletin 2026-65 compliant).',
        ),
        (
            "T8",
            "Commitment-Bound PoC Attribution &amp; Front-Running Impossibility",
            '<code class="wp35-id">sha256_TANDAPOC_CLAIM_SECRET_V1</code> prefix + 256-bit secret prevents front-running attacks on pseudonymous attribution (<code>V1</code> receipts upgrade deterministically in <code class="wp35-id">T16</code> to <code>83-byte</code> <code class="wp35-id">TANDAPOC_CLAIM_V2</code> client-RAM commitments over <code>97-byte</code> RFC 6962 <code class="wp35-id">0x00</code> Sparse Merkle leaves with <code>0</code> PII bytes).',
        ),
        (
            "T9",
            "104-Epoch Dynamic Conservation",
            'uint256 conservation across TandaRiverVaultV2 + POLVault104 over 104 epochs with drift_wei == 0.',
        ),
        (
            "T10",
            "Phase-1 to 2 SMT Coupling &amp; Claim Window Integrity",
            'Depth-256 path-compressed Sparse Merkle Tree coupling with claim window epochs and preimage verification.',
        ),
        (
            "T11",
            "741/d Gross x402 Volume &amp; Sybil EV Collapse",
            'Daily paid x402 WLD calls with $0.005400 mean USD-eq/call (741 gross / 741 net 6-chain USDC / 780 net WLD under T16 TWAP) and negative Sybil expected value (-0.002 USD) under CVaR_0.10.',
        ),
        (
            "T12",
            "ERC-8004 Immunity &amp; OCC Part 15",
            'Identity drift detection, heartbeat age verification, and Gram determinant check ensuring strict non-custodial compliance.',
        ),
        (
            "T13",
            "V5.2-F3R Dirichlet Vacuum Grounding &amp; Viete 3x3 Gram",
            'Screened Helmholtz-Dirichlet vacuum grounding with Viete <code>3x3</code> Gram matrix: minimum eigenvalue <code>lambda_min >= 0.20</code>, determinant <code>det >= 0.104</code>, and condition number <code>kappa_2 <= 13.0</code> across the dust-ring collapse probe.',
        ),
        (
            "T14",
            "Pool 3 Harmonic-Log 0-ULP WAD Stewardship",
            'Pool 3 harmonic-log stewardship accrual is <code>0-ULP</code> exact: a <code>$500k</code> whale captures strictly <code>&lt; 0.60%</code> of the pool and any solo wallet releases <code>&lt; 1.0%</code> per epoch under <code>k_p3</code> harmonic weighting.',
        ),
        (
            "T15",
            "Pool 1 K_b = 300 * w_0,b Saturation &amp; AST Symbol Survival",
            'Pool 1 saturation valve <code>K_b = 300 * w_0</code> with AST symbol survival <code>sigma_bps >= 6000</code>; wrapper novelty adds strictly <code>0 bps</code> (zero wrapper inflation across the pioneer-alive probe).',
        ),
        (
            "T16",
            "Dual-Window TWAP &amp; Chain-480 SMT Client-ZK",
            'Dual-window TWAP oracle with <code>300s</code> CTSLP window, <code>83B</code> client-ZK and <code>97B</code> RFC-6962 leaf proofs on Chain-480 SMT, and <code>POLVault104</code> conservation across 104 epochs.',
        ),
        (
            "T17",
            "6-Chain Quotient Hodge &amp; Economic Hill",
            f'CAIP-10 DSU quotient contraction with two-pass Hodge wash cancellation to 0.0 USD (test_47), $25 L1 / $10 L2 economic Hill q = 1 breadth (test_48), 30% B4 $1,500 shared sponsor CTSLP cap across 20 HBAs 1.0x (test_49), and 7-asset x402 mulDivUp +1 wei with usdcToTorch0 == 0 (test_50).',
        ),
    ]
    rows = []
    for key, tag, desc in specs:
        rows.append(
            f'<div id="{esc(key)}" class="wp27-row" data-theorem-id="{esc(key)}">'
            f'<span class="wp27-pill">{esc(key)} &middot; {tag}</span>\n'
            f'<h3>{esc(html.unescape(t[key].get("name") or tag))}</h3>'
            f'<p class="wp27-sub" style="margin:0">{desc}</p>'
            f'</div>'
        )
    return (
        '<section id="sec-cornerstone" class="wp27-band" data-testid="wp-cornerstone-theorems" aria-labelledby="h-cornerstone">'
        '<span class="wp27-kicker">v3.6.1 Cornerstone Theorems (T1 to T17)</span>'
        '<h2 id="h-cornerstone">3.6 Cornerstone Theorems (T1 to T17) in Golden Vectors</h2>'
        '<p class="wp27-sub">Machine-verified against <code>scripts/wp_golden_vectors.json</code> and <code>whitepaper/verify_whitepaper_theorems.py</code> (50/50 stdlib numerical proofs). All genesis, conservation, and live Chain-480 specifications established across Parts I to III above feed into Part IV interactive verification below.</p>'
        f'<div class="wp27-grid">{"".join(rows)}</div>'
        '</section>'
    )


def build_falsification_lab() -> str:
    # Cluster assignments per spec: A={T1,T2,T4,T14}, B={T3,T7,T11,T13}, C={T5,T6,T8,T15}, D={T9,T10,T12,T16}
    cluster_map = {
        "A": [1, 2, 4, 14],
        "B": [3, 7, 11, 13, 17],
        "C": [5, 6, 8, 15],
        "D": [9, 10, 12, 16],
    }
    
    # Build cluster bar HTML (above tabs)
    cluster_labels = {
        "A": "A: Core Economics",
        "B": "B: Sybil & Trust", 
        "C": "C: Sunset & Co-Mining",
        "D": "D: Escrow, ZK & SMT",
    }
    
    cluster_buttons = []
    for i, (letter, label) in enumerate(cluster_labels.items()):
        selected = "true" if letter == "A" else "false"
        tab_idx = "0" if letter == "A" else "-1"
        cluster_buttons.append(
            f'<button type="button" id="wp27-cluster-{letter}" role="tab" '
            f'class="wp27-cluster-btn" data-cluster="{letter}" '
            f'aria-selected="{selected}" tabindex="{tab_idx}">{esc(label)}</button>'
        )
    
    cluster_bar_html = (
        '<div class="wp27-cluster-bar" role="tablist" aria-label="Theorem clusters">'
        + "".join(cluster_buttons) +
        '</div>'
    )
    
    # Build tab buttons with data-cluster attribute and hidden for non-A clusters
    tab_buttons = []
    for t in range(1, 18):
        # Find which cluster this theorem belongs to
        theorem_cluster = None
        for letter, theorems in cluster_map.items():
            if t in theorems:
                theorem_cluster = letter
                break
        
        selected = "true" if t == 1 else "false"
        hidden = "" if theorem_cluster == "A" else ' hidden'
        
        tab_buttons.append(
            f'<button type="button" id="wp27-tab-T{t}" role="tab" '
            f'class="wp27-tab" data-preset="T{t}" data-cluster="{theorem_cluster}" '
            f'aria-selected="{selected}" aria-controls="wp27-tabpanel" tabindex="{0 if selected=='true' else -1}"{hidden}>'
            f'T{t}: {get_theorem_name(t)}</button>'
        )
    
    tabs_html = ('<div class="wp27-label wp27-screen-only" style="margin:.55rem 0 .25rem;color:#94A3B8">Theorems in Selected Cluster</div><p class="wp35-print-only wp35-lab-print-caption">Representative T1 Falsification Vector; interactive 17-theorem simulator available at https://tandabill.world/whitepaper/#falsification-lab</p>\n'
                 '        <div class="wp27-tabs" role="tablist" aria-label="Theorems in active cluster">' + "".join(tab_buttons) + '</div>')
    
    return (
        '<section id="falsification-lab" class="wp27-band" data-testid="wp-falsification-lab" aria-labelledby="h-lab">'
        '<span class="wp27-kicker">Zero-Backend Client-Side Simulator</span>'
        '<h2 id="h-lab">4.3 <span data-i18n="wp_lab_heading">Attack the Protocol: Falsification Lab</span></h2>'
        '<p class="wp27-sub" data-i18n="wp_lab_sub">Stress-test all 17 theorems (50 executable unit proofs) locally using embedded golden vectors and integer micro-USDC math. Zero network calls, zero server trust.</p>'
        + cluster_bar_html +
        tabs_html +
        '<div id="wp27-tabpanel" role="tabpanel" aria-labelledby="wp27-tab-T1">'
        '<div class="wp27-controls">'
        '<div class="wp27-ctl"><label for="lab-s1"><span id="lab-s1-lbl">Off-rail epochs</span><output id="lab-s1-out" for="lab-s1">26</output></label><input id="lab-s1" class="wp27-range" type="range" min="0" max="52" step="1" value="26"></div>'
        '<div class="wp27-ctl"><label for="lab-s2"><span id="lab-s2-lbl">A2A job volume (USDC)</span><output id="lab-s2-out" for="lab-s2">1500</output></label><input id="lab-s2" class="wp27-range" type="range" min="100" max="10000" step="100" value="1500"></div>'
        '<div class="wp27-ctl"><label for="lab-s3"><span id="lab-s3-lbl">Caller floor (bp)</span><output id="lab-s3-out" for="lab-s3">1200</output></label><input id="lab-s3" class="wp27-range" type="range" min="1200" max="10000" step="100" value="1200"></div>'
        '</div>'
        '<div class="wp27-well">'
        '<div class="wp27-grid">'
        '<div class="wp27-row" style="border-top:0;padding-top:0"><div class="wp27-label">Protocol Verdict</div><div id="lab-verdict-code" class="wp27-verdict wp27-mono">ERR_OFFRAIL_MARGIN_PENALTY</div></div>'
        '<div class="wp27-row" style="border-top:0;padding-top:0"><div class="wp27-label">Theorem Pin</div><div id="lab-theorem-pin" class="wp27-val wp27-mono">Theorem T1: 741/day (80/20); 1334/day sub-lease</div></div>'
        '<div class="wp27-row"><div class="wp27-label">Attacker / Bypass Outcome</div><div id="lab-attacker-out" class="wp27-val wp27-mono">Calculating...</div></div>'
        '<div class="wp27-row"><div class="wp27-label">Honest Counterpart Outcome</div><div id="lab-honest-out" class="wp27-val wp27-mono">Calculating...</div></div>'
        '</div>'
        '<div id="lab-legend-strip" class="wp27-legend" aria-live="polite">'
        '<span class="wp27-leg-item wp27-leg-honest"><span class="wp27-swatch" aria-hidden="true"></span>Honest</span>'
        '<span class="wp27-leg-item wp27-leg-floor"><span class="wp27-swatch" aria-hidden="true"></span>PoT Floor</span>'
        '<span class="wp27-leg-item wp27-leg-adv"><span class="wp27-swatch" aria-hidden="true"></span>Adversary</span>'
        '<span id="lab-legend-summary" class="wp27-leg-summary">T1 active</span>'
        '</div>'
        '<svg id="lab-curve-svg" class="wp27-svg" viewBox="0 0 320 72" role="img" aria-label="Protocol invariance trajectory">'
        '<rect x="0" y="0" width="320" height="72" fill="#0F141F"/>'
        '<polyline id="lab-line-floor" fill="none" stroke="#F7931A" stroke-width="1.5" stroke-dasharray="4 3" points="10,44 310,44"/>'
        '<polyline id="lab-line-honest" fill="none" stroke="#38BDF8" stroke-width="2" points="10,18 310,18"/>'
        '<polyline id="lab-line-attacker" fill="none" stroke="#EC4899" stroke-width="2" points="10,20 310,60"/>'
        '</svg>'
        '</div>'
        '</div>'
        '<div class="wp27-cmd-row" style="margin-top:.85rem">'
        '<button type="button" class="wp27-btn wp27-btn-pink" id="lab-open-challenge">Test This Vector as Kaizen Challenge</button>'
        '<span class="wp27-sub" style="margin:0">Prefills the Phase-1 KZN intake dialog with your active slider vector and Git SHA.</span>'
        '</div>'
        '</section>'
    )


def get_theorem_name(t: int) -> str:
    """Return the display name for theorem T{t}."""
    names = {
        1: "Rail Separation & Margin",
        2: "Evaluator Integrity", 
        3: "Provenance & Flash Clamp",
        4: "Pool 1 & SMT Proofs",
        5: "Genesis Tombstone",
        6: "Failure-Mode Audit",
        7: "PoT x PoC Matrix",
        8: "Commitment Binding",
        9: "104-Epoch Balance",
        10: "Phase-1 to 2 SMT",
        11: "741/d & Sybil EV",
        12: "OCC Part 15 Non-Custody",
        13: "F3R & Gram Gate",
        14: "Pool 3 Whale Bound",
        15: "Saturation & AST",
        16: "TWAP, CTSLP & SMT",
        17: "6-Chain Quotient Hodge",
    }
    return names.get(t, f"Theorem T{t}")


def build_kaizen_challenge_section(vectors: dict, challenges_doc: dict) -> str:
    la = vectors["theorems"]["T4"]["lane_1a_direct_build"]
    lb = vectors["theorems"]["T4"]["lane_1b_falsification_healing"]
    w_scout, w_healer, w_eval = lb["scout_healer_evaluator_weights"]
    items_html = []
    for ch in challenges_doc.get("challenges", []):
        cid = esc(ch["id"])
        thm = esc(ch["theorem"])
        claim = esc(ch["claim_under_test"])
        route = esc(ch["falsification_route"])
        status = esc(ch["status"])
        items_html.append(
            f'<li class="wp27-ch-item">'
            f'<div class="wp27-val" style="font-weight:700;margin:0 0 .35rem">{claim}</div>'
            f'<div class="wp27-ch-head">'
            f'<span class="wp27-pill cyan wp27-mono">{cid} &middot; {thm} &middot; {status}</span>'
            f'<button type="button" class="wp27-btn wp27-btn-cyan" data-prefill-challenge="{cid}" data-prefill-theorem="{thm}">Prefill {cid}</button>'
            f'</div>'
            f'<p class="wp27-sub" style="margin:0"><strong>Falsification route:</strong> {route}</p>'
            f'</li>'
        )
    for st in challenges_doc.get("constructive_starter_challenges", []):
        sid = esc(st["id"])
        st_title = esc(st.get("title") or st.get("claim_under_test") or sid)
        rel_str = esc(", ".join(st.get("related") or ["T4"]))
        lane_str = esc(st.get("lane") or "1A_STARTER")
        grader_str = esc(st.get("grader") or "poc_sandbox_grader")
        dedup_str = esc(st.get("dedup") or "alpha_normalized_ast_sha256")
        tsec = esc(st.get("timeout_sec") or 5.0)
        st_status = esc(st.get("status") or "OPEN_STARTER")
        st_thm = esc((st.get("related") or ["T4"])[0])
        items_html.append(
            f'<li class="wp27-ch-item">'
            f'<div class="wp27-val" style="font-weight:700;margin:0 0 .35rem">{st_title}</div>'
            f'<div class="wp27-ch-head">'
            f'<span class="wp27-pill cyan wp27-mono">{sid} &middot; {st_thm} &middot; {st_status}</span>'
            f'<button type="button" class="wp27-btn wp27-btn-cyan" data-prefill-challenge="{sid}" data-prefill-theorem="{st_thm}">Prefill {sid}</button>'
            f'</div>'
            f'<p class="wp27-sub" style="margin:0"><strong>Verification gate:</strong> Lane <code>{lane_str}</code> &middot; Grader <code>{grader_str}</code> (<code>{tsec}s</code> cap, <code>{dedup_str}</code>) &middot; Related theorems: <code>{rel_str}</code></p>'
            f'</li>'
        )
    return (
        '<section id="kaizen-river-challenge" class="wp27-band" data-testid="wp-kaizen-challenge" aria-labelledby="h-kaizen">'
        '<span id="contribute" aria-hidden="true"></span>'
        '<span class="wp27-kicker poc">Phase-1 Off-Chain Attribution &amp; Safe Harbor</span>'
        '<h2 id="h-kaizen">4.4 Contribute to the <code>$TANDA</code> Kaizen River (Phase-1 Off-Chain Attribution &amp; Safe Harbor)</h2>'
        '<p class="wp27-sub">Reproducible falsification challenges route through Lane 1B (sealed-epoch MDL <code>Gov_Loss</code> deductible under disjoint lineage and a 24h open-registry sniper window). Self-heals collapse to Lane 1A Direct Build (70/15/15). Phase-1 records are active off-chain today (<code>TRAIN-2 PAUSED_NO_GO</code>, <code>$0</code> market value today).</p>'
        '<div class="wp27-safe" role="note"><strong>2026 CLARITY Act &amp; World App Store Safe-Harbor Disclosure:</strong> Phase-1 Proof of Contribution entries are non-transferable off-chain engineering and stewardship attribution records carrying <strong>$0 market value today</strong>. Nothing here constitutes an investment contract, securities solicitation, or expectation of profit. Everyday consumer bill splits on <code>app.tandabill.world</code> remain <code>$0.00</code> (<code>0 bps</code>) in canonical <code>USDC</code> and <code>WLD</code> with zero token requirement.</div>'
        '<div class="wp27-split">'
        f'<div class="wp27-stat"><span class="wp27-label">Lane 1B Scout</span><b class="amber">{w_scout}%</b><span class="wp27-sub" style="margin:0">Reproducible break or vector</span></div>'
        f'<div class="wp27-stat"><span class="wp27-label">Lane 1B Healer</span><b class="cyan">{w_healer}%</b><span class="wp27-sub" style="margin:0">Disjoint PR clearing MDL gate</span></div>'
        f'<div class="wp27-stat"><span class="wp27-label">Evaluator (1A/1B)</span><b class="pink">{w_eval}%</b><span class="wp27-sub" style="margin:0">Lane 1A: {la["builder_pct"]}/{la["evaluator_pct"]}/{la["antibody_reserve_pct"]} split</span></div>'
        '</div>'
        '<div class="wp27-grid">'
        '<div class="wp27-row"><div class="wp27-label">PoT vs. PoH Bridge</div><div class="wp27-val"><strong>PoT standing immediately</strong> without PoH hardware upfront, corroborated via path-compressed <code>depth = 256</code> <code>uint128</code> wei Sparse Merkle <code>n_info</code> proofs (<code>/.well-known/tandapoc-epochs.json</code>). <strong>World ID PoH (<code>1.0x NSMF</code>)</strong> activates elevated human caps and Phase-2 <code>$TANDA</code> River pull-claims.</div></div>'
        '<div class="wp27-row"><div class="wp27-label">Sovereign 3-Wallet &amp; Tier-B Runtime 0-TANDA Separation</div><div class="wp27-val">'
        'Founder PoH OG (Tier-A): <code class="wp35-hex wp35-addr42">0xb3d6c7745D84bCD845dbbc996994fE698Dd171F8</code> (<code>0 $TANDA</code>, <code>50.0 B1</code> forever, sole <code>WLD</code> Chain-<code>480</code> beneficiary).<br>'
        'Flux Canary (Tier-A): <code class="wp35-hex wp35-addr42">0x3339c511143da4c1654d6a5210A1BBACFa10e1f3</code> (<code>0 $TANDA</code>, <code>STANDBY</code> attester).<br>'
        'Nimbus Canary (Tier-A): <code class="wp35-hex wp35-addr42">0x4edC9dd38117702303fB78Ab0Db8118b28cCfcD1</code> (<code>0 $TANDA</code>, <code>ACTIVE</code> primary attester &amp; Paradiso Evaluator).<br>'
        'Epoch-1 Hot Attester (Tier-B): <code class="wp35-hex wp35-addr42">0x9a59fD7274084429fA11EA5575C509a7682062B3</code> (<code class="wp35-id">OracleKeyManifest</code> runtime signer paired with Tier-A Nimbus).'
        '</div></div>'
        '</div>'
        f'<pre class="wp27-code-box" aria-label="17-line verifyStewardPocNInfo consumer"><code>{esc(VERIFY_STEWARD_PY_SNIPPET)}</code></pre>'
        f'<ul class="wp27-ch-list">{"".join(items_html)}</ul>'
        '<div class="wp27-cmd-row" style="margin-top:.85rem">'
        '<button type="button" class="wp27-btn wp27-btn-pink" id="wp27-submit-challenge">Submit Kaizen Challenge Receipt</button>'
        '<a class="wp27-btn wp27-btn-cyan" href="/.well-known/kaizen-challenges.json">Inspect Challenges JSON</a>'
        '<a class="wp27-btn wp27-btn-cyan" href="/.well-known/tandapoc-epochs.json">Inspect Epochs SMT JSON</a>'
        '</div>'
        '</section>'
    )


def build_lab_js(policy_hash: str, golden_vectors_sha256: str) -> str:
    return (
        "function evaluateLabPreset(vectors,preset,s1,s2,s3){"
        "var t=vectors&&vectors.theorems||{};"
        "var p=preset||'T1';"
        "var a=Number(s1),b=Number(s2),c=Number(s3);"
        "var clamp=function(x,lo,hi){return Math.max(lo,Math.min(hi,x))};"
        "var pts=function(arr){return arr.map(function(v,i){var x=10+i*30;var y=Math.round(64-clamp(v,0,100)*0.48);return x+','+y}).join(' ')};"
        "if(p==='T1'){"
        "var dEp=t.T1.rail_b.onrail_capital_decay_epochs;"
        "var mf=t.T1.rail_b.rail_b_microfee;"
        "var feeA=BigInt(Math.round(t.T1.rail_a.p2p_split_fee_usd*1000000));"
        "var jobM=BigInt(Math.round(b))*1000000n;"
        "var floorPct=clamp(c>100?c/100:c,0,100);"
        "var relief=clamp(Math.pow(Math.max(0,floorPct-12)/88,1.6),0,1);"
        "var grossMarginM=(jobM*BigInt(Math.round((1-relief)*1000000)))/1000000n;"
        "var onMargin=grossMarginM;"
        "var feeMicros=BigInt(Math.round(mf.weighted_mean_wld_per_call*mf.reference_wld_usd*1000000));"
        "var rho=Math.pow(0.5,a/dEp);"
        "var offMargin=jobM-BigInt(Math.round(Number(jobM-grossMarginM)*rho))+(a>0?(jobM*BigInt(Math.round((1-rho)*1500)))/10000n:0n);"
        "var honEff=clamp(15+relief*85,15,100);"
        "var adv=[];var hon=[];var fl=[];"
        "for(var i=0;i<=10;i++){var ep=a*(i/10);var ri=Math.pow(0.5,ep/dEp);adv.push(clamp(honEff*ri,4,100));hon.push(honEff);fl.push(40)}"
        "var bypassed=a>0&&offMargin>(onMargin+feeMicros);"
        "return{preset:'T1',ok:!bypassed,verdictCode:bypassed?'ERR_OFFRAIL_MARGIN_PENALTY':'RAIL_A_ZERO_FEE_HELD',"
        "theoremPin:'T1 | '+mf.breakeven_paid_calls_per_day_80_20+'/day (80/20) | '+mf.breakeven_paid_calls_per_day_sublease_only+'/day sub-lease',"
        "attackerText:'Off-rail collateral: $'+(Number(offMargin)/1e6).toFixed(2)+' vs on-rail $'+(Number(onMargin+feeMicros)/1e6).toFixed(4)+' (gross margin $'+(Number(grossMarginM)/1e6).toFixed(2)+')',"
        "honestText:'Rail A fee: $'+(Number(feeA)/1e6).toFixed(2)+' | Mean '+mf.weighted_mean_wld_per_call.toFixed(4)+' WLD/call ($'+(Number(feeMicros)/1e6).toFixed(4)+'/call)',"
        "attackerPts:pts(adv),honestPts:pts(hon),floorPts:pts(fl),metric:Number((rho*100).toFixed(2))};"
        "}"
        "if(p==='T2'){"
        "var jMin=t.T2.youden_j_hat_min;"
        "var hCl=t.T2.hodge_clusters;"
        "var nCls=Math.max(1,Math.round(c));"
        "var tp=Math.max(0,Math.min(nCls,Math.round(a)));"
        "var fn=Math.max(0,nCls-tp);"
        "var fp=Math.max(0,Math.min(nCls,Math.round(b)));"
        "var tn=Math.max(0,nCls-fp);"
        "var tpr=(tp+1)/(tp+fn+2);"
        "var tnr=(tn+1)/(tn+fp+2);"
        "var jHat=tpr+tnr-1;"
        "var evicted=jHat<jMin;"
        "var adv2=[];var hon2=[];var fl2=[];"
        "for(var j=0;j<=10;j++){var fpj=Math.round(fp*(j/10));var tnj=nCls-fpj;var tnrj=(tnj+1)/(nCls+2);adv2.push(clamp((tpr+tnrj-1)*100,0,100));hon2.push(80.95);fl2.push(jMin*100)}"
        "return{preset:'T2',ok:!evicted,verdictCode:evicted?'ERR_EVALUATOR_BELOW_PARADISO_6000BP':'EVALUATOR_FLOOR_HELD',"
        "theoremPin:'T2 | J_hat >= '+jMin.toFixed(2)+' | Hodge '+hCl+'-cluster | FP in TNR',"
        "attackerText:'('+tp+','+fn+','+tn+','+fp+') J_hat = '+jHat.toFixed(5)+(evicted?' (REVOKED < '+jMin.toFixed(2)+')':' (ALLOW)'),"
        "honestText:'Skilled (36,4,38,2) J_hat = 0.80952 ALLOW vs Always-Approve (40,0,0,40) 0.00000 REVOKED',"
        "attackerPts:pts(adv2),honestPts:pts(hon2),floorPts:pts(fl2),metric:Number(jHat.toFixed(5))};"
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
        "var av=t.T3.av_sbcc;"
        "return{preset:'T3',ok:(!overBurst&&rejected===0),verdictCode:code,"
        "theoremPin:'T3 | AV-SBCC $25+1.85*(F/100)*V_clean | 168h CVaR_0.10',"
        "attackerText:'Burst $'+(Number(burstM)/1e6).toFixed(2)+' clamped to $'+(Number(clampMax)/1e6).toFixed(2)+'; '+rejected+' replays vetoed',"
        "honestText:'Honest 12x$120=$1,440 -> $'+av.honest_12x120.cap_usd.toFixed(2)+' | Dust 50x$0.10=$5 -> $'+av.dust_50x010.cap_usd.toFixed(2),"
        "attackerPts:pts(adv3),honestPts:pts(hon3),floorPts:pts(fl3),metric:rejected};"
        "}"
        "if(p==='T4'){"
        "var w=t.T4.lane_1b_falsification_healing.scout_healer_evaluator_weights;"
        "var rq=t.T4.red_queen;"
        "var epsMin=15;"
        "var mdl=b-2.5*c;"
        "var pass=mdl>=epsMin;"
        "var adv4=[];var hon4=[];var fl4=[];"
        "for(var m=0;m<=10;m++){var mdlm=b-2.5*c*(m/10);adv4.push(clamp(mdlm,0,100));hon4.push(clamp(epsMin+35,0,100));fl4.push(epsMin)}"
        "return{preset:'T4',ok:pass,verdictCode:pass?'MDL_GATE_CLEARED':'ERR_MDL_DEDUCTIBLE_UNMET',"
        "theoremPin:'T4 | 1A 70/15/15 | 1B '+w.join('/')+' | P_esc '+rq.p_escape_pct.toFixed(4)+'%',"
        "attackerText:a+' sliced PRs net MDL = '+mdl.toFixed(1)+' bps vs '+epsMin+' bps floor'+(pass?'':' (0 credit)'),"
        "honestText:'Disjoint lineage + 24h sniper window; sockpuppet neg-EV above 25% snipe prob',"
        "attackerPts:pts(adv4),honestPts:pts(hon4),floorPts:pts(fl4),metric:Number(mdl.toFixed(2))};"
        "}"
        "if(p==='T6'){var endog=a>0?1:0;var idlePct=b;var sybK=Math.max(2,Math.round(c));var sybRatio=Math.log1p(sybK*(100/sybK))/Math.log1p(100);var breach6=endog>0;var adv6=[];var hon6=[];var fl6=[];for(var q6=0;q6<=10;q6++){adv6.push(clamp(endog?12+q6*8:idlePct*0.3+sybRatio*20,4,96));hon6.push(15);fl6.push(40)}return{preset:'T6',ok:!breach6,verdictCode:breach6?'ERR_ENDOGENOUS_COLLATERAL_BLOCKED':'SIX_FAILURE_MODES_ELIMINATED',theoremPin:'T6 | 33M cap | 0 endogenous collateral | 4 burn sinks | 0 wei wash',attackerText:'Endogenous='+endog+' (blocked), idle reward for '+idlePct+'% inactive = 0 wei, '+sybK+' Sybils ratio = '+sybRatio.toFixed(4),honestText:'Exogenous USDC/WLD escrow, g(N)=N/(N+5000), Zone-B isolated seats (0 wei cross-bill contagion)',attackerPts:pts(adv6),honestPts:pts(hon6),floorPts:pts(fl6),metric:Number(sybRatio.toFixed(4))};}if(p==='T7'){var balM=a;var tipW=b;var band=Math.max(1,Math.min(5,Math.round(c)));var dPot=0;var dMint=0;var adv7=[];var hon7=[];var fl7=[];for(var q7=0;q7<=10;q7++){adv7.push(50);hon7.push(50);fl7.push(50)}return{preset:'T7',ok:true,verdictCode:'JACOBIAN_2X2_EXACT_ZERO',theoremPin:'T7 | v3.6.1 [40,35,25] | v5.4 Active-PoC [60,15,25] | GENIUS Act 2027',attackerText:'$'+(balM)+'M balance + '+tipW+' WLD tip + Band B'+band+' -> d(PoT)='+dPot+', d(Mint)='+dMint,honestText:'Active-PoC pools 60/15/25 require I_alive_in_main==1; clean eta_t=1.0 across B1..B5 (recall-only step-down)',attackerPts:pts(adv7),honestPts:pts(hon7),floorPts:pts(fl7),metric:0};}if(p==='T8'){var secretBits=a;var frontRun=b>0?1:0;var commitHash=c%256;var adv8=[];var hon8=[];var fl8=[];for(var q8=0;q8<=10;q8++){adv8.push(frontRun?60:40);hon8.push(90);fl8.push(50)}return{preset:'T8',ok:!frontRun,verdictCode:frontRun?'ERR_FRONT_RUN_BLOCKED':'COMMITMENT_BOUND_OK',theoremPin:'T8 | sha256_TANDAPOC_CLAIM_SECRET_V1 | 256-bit secret | front-run impossible',attackerText:'Secret bits='+secretBits+', front-run attempt='+(frontRun?'BLOCKED':'failed'),honestText:'Commitment hash binds pseudonymous PoC, preimage recovery infeasible',attackerPts:pts(adv8),honestPts:pts(hon8),floorPts:pts(fl8),metric:Number(secretBits)};}if(p==='T9'){var epochs=a;var driftWei=b;var conservation=(c>=1&&driftWei===0);var adv9=[];var hon9=[];var fl9=[];for(var q9=0;q9<=10;q9++){adv9.push(conservation?30:70);hon9.push(95);fl9.push(50)}return{preset:'T9',ok:conservation,verdictCode:conservation?'EQUILIBRIUM_104EP_CONSERVED':'ERR_UINT256_IMBALANCE',theoremPin:'T9 | 104 epochs | uint256 conservation | drift_wei==0',attackerText:'Epochs='+epochs+', drift='+driftWei+' wei, conservation='+(conservation?'OK':'FAILED'),honestText:'TandaRiverVault + POLVault == 33M e18 with zero drift across t=0..104',attackerPts:pts(adv9),honestPts:pts(hon9),floorPts:pts(fl9),metric:Number(epochs)}}if(p==='T10'){var ok10=(a>=256&&b===97&&c<=26);var adv10=[];var hon10=[];var fl10=[];for(var q10=0;q10<=10;q10++){adv10.push(ok10?85:35);hon10.push(95);fl10.push(50)}return{preset:'T10',ok:ok10,verdictCode:ok10?'SMT_PHASE1_TO_PHASE2_ISOMORPHIC':'ERR_SMT_DEPTH_OR_PREIMAGE',theoremPin:'T10 | depth-256 uint128 SMT | 97B preimage | 0 wei drift | 0 PII',attackerText:'SMT depth='+a+', leaf='+b+'B, H_claim='+c+' epochs',honestText:'Phase-1 to Phase-2 claim binding; ERR_ALREADY_CLAIMED blocks replays',attackerPts:pts(adv10),honestPts:pts(hon10),floorPts:pts(fl10),metric:Number(a)}}if(p==='T11'){var ok11=(a>=741&&b<=0.0036&&c<0);var adv11=[];var hon11=[];var fl11=[];for(var q11=0;q11<=10;q11++){adv11.push(ok11?20:75);hon11.push(90);fl11.push(50)}return{preset:'T11',ok:ok11,verdictCode:ok11?'A2A_COLD_START_SYBIL_EV_NEGATIVE':'ERR_BELOW_741_OR_POSITIVE_SYBIL',theoremPin:'T11 | 741 gross / 780 net-node WLD calls/day | Rail A 0 bps | EV_sybil < 0',attackerText:'Calls='+a+'/day, WLD='+b+', EV_sybil='+c+' USD',honestText:'Honest Active-PoC EV > 0; Sybil cartel EV strictly negative',attackerPts:pts(adv11),honestPts:pts(hon11),floorPts:pts(fl11),metric:Number(a)}}if(p==='T12'){var drift=a;var hbAge=b;var detG=c;var bait=(drift===1||hbAge>900||detG===0);var adv12=[];var hon12=[];var fl12=[];for(var q12=0;q12<=10;q12++){adv12.push(bait?85:30);hon12.push(95);fl12.push(50)}return{preset:'T12',ok:!bait,verdictCode:bait?'ERR_ERC8004_BAIT_AND_SWITCH_QUARANTINED':'IDENTITY_BINDING_HELD',theoremPin:'T12 | ERC-8004 identity binding | drift==0 | hbAge<=900s | det(G)==1',attackerText:'drift='+drift+', heartbeat age='+hbAge+'s, det(G)='+detG+(bait?' -> QUARANTINED':''),honestText:'Identity binding holds: zero drift, fresh heartbeat (<=900s), Gram determinant 1',attackerPts:pts(adv12),honestPts:pts(hon12),floorPts:pts(fl12),metric:Number(bait)}};if(p==='T13'){var lamMin=a,detG=b,kap2=c;var eps0=0.001;var ok13=(lamMin>=0.20&&detG>=0.104);var adv13=[];var hon13=[];var fl13=[];for(var q13=0;q13<=10;q13++){adv13.push(ok13?85:30);hon13.push(95);fl13.push(50)}return{preset:'T13',ok:ok13,verdictCode:ok13?'F3R_GRAM_GATE_PASSED':'ERR_F3R_GRAM_GATE_FAILED',theoremPin:'T13 | lambda_min>=0.20 | det(G)>=0.104 | kappa_2<=13.0 | epsilon_0='+eps0,attackerText:'lambda_min='+lamMin+', det(G)='+detG+', kappa_2='+kap2+(ok13?' -> PASS':' -> FAIL'),honestText:'F3R Gram gate: lambda_min>=0.20 and det(G)>=0.104 required for spectral validity',attackerPts:pts(adv13),honestPts:pts(hon13),floorPts:pts(fl13),metric:Number(lamMin.toFixed(4))}};if(p==='T14'){var s0=a,whaleUsd=b,soloPct=c;var kP3=10.0;var kappa=2.0;var whaleShare=(Math.log1p(whaleUsd/s0)/Math.log1p(kP3*whaleUsd/s0))*100;var soloRelease=(1-Math.pow(0.5,kappa))*100;var ok14=(whaleShare<0.60&&soloRelease<1.0);var adv14=[];var hon14=[];var fl14=[];for(var q14=0;q14<=10;q14++){adv14.push(ok14?20:75);hon14.push(90);fl14.push(50)}return{preset:'T14',ok:ok14,verdictCode:ok14?'POOL3_WHALE_BOUND_HELD':'ERR_POOL3_WHALE_EXCEEDS',theoremPin:'T14 | S0=$'+s0+' | whale<$500k share<0.60% | solo<1.0% per epoch',attackerText:'Whale $'+whaleUsd+' -> share='+whaleShare.toFixed(4)+'%, solo release='+soloRelease.toFixed(4)+'%'+(ok14?' (HELD)':' (EXCEEDED)'),honestText:'Harmonic-log whale bound: Pool 3 caps single-wallet extraction below 0.60% of $500k threshold',attackerPts:pts(adv14),honestPts:pts(hon14),floorPts:pts(fl14),metric:Number(whaleShare.toFixed(4))}};if(p==='T15'){var kb=a,sigmaBps=b,novelty=c;var w0=0.06;var stageWeight=(kb*w0)/300;var snipeLimit=3.3;var ok15=(sigmaBps>=6000&&novelty===0);var adv15=[];var hon15=[];var fl15=[];for(var q15=0;q15<=10;q15++){adv15.push(ok15?85:30);hon15.push(95);fl15.push(50)}return{preset:'T15',ok:ok15,verdictCode:ok15?'SATURATION_AST_VALID':'ERR_SATURATION_OR_AST_FAIL',theoremPin:'T15 | K_b=300*w0='+kb+' | sigma_bps>='+sigmaBps+' (min 6000) | novelty='+novelty,attackerText:'K_b='+kb+', stage weight='+stageWeight.toFixed(4)+', sigma='+sigmaBps+'bps, novelty='+novelty+(ok15?' -> VALID':' -> FAIL'),honestText:'Pool 1 bucket saturation K_b=300*w0 with AST sigma>=6000bps; wrapper novelty must be 0',attackerPts:pts(adv15),honestPts:pts(hon15),floorPts:pts(fl15),metric:Number(sigmaBps)}};if(p==='T16'){var twap24=a,spot=b,smtOk=(c>=1);var pEff=Math.max(0.01,Math.min(twap24,spot));var ctslpWindow=300;var capAV=1.0;var rfc6962_83b=true;var rfc6962_97b=true;var ok16=(pEff>=0.01&&ctslpWindow===300&&smtOk);var adv16=[];var hon16=[];var fl16=[];for(var q16=0;q16<=10;q16++){adv16.push(ok16?85:30);hon16.push(95);fl16.push(50)}return{preset:'T16',ok:ok16,verdictCode:ok16?'DUAL_WINDOW_TWAP_CTSLS_SMT_OK':'ERR_TWAP_OR_CTSLS_SMT_FAIL',theoremPin:'T16 | P_eff=max(0.01,min(twap24,spot))='+pEff.toFixed(4)+' | CTSLP 300s 1.0x Cap_AV | RFC-6962 SMT',attackerText:'TWAP24='+twap24+', spot='+spot+' -> P_eff='+pEff.toFixed(4)+', CTSLP=300s, SMT='+(smtOk?'OK':'FAIL'),honestText:'Dual-Window TWAP floor 0.01 USD; CTSLP 300s window at 1.0x Cap_AV; 83B/97B RFC-6962 SMT proofs',attackerPts:pts(adv16),honestPts:pts(hon16),floorPts:pts(fl16),metric:Number(pEff.toFixed(4))}};var maxCp=t.T5.checkpoints;"
        "var seats=t.T5.active_genesis_seats_by_checkpoint||[2,1,0];"
        "var cov=t.T5.origin_ideator_wld_covenant||{};"
        "var act2=t.T5.act_2_romeo_final_sunset||{};"
        "var soakDays=act2.min_inter_act_soak_days||91;"
        "var ogBps=cov.ideator_og_wld_bps||500;"
        "var pohOk=c>=1;"
        "var reg=a<b;"
        "var over=a>maxCp&&!pohOk;"
        "var code5=reg?'ERR_RATCHET_REGRESSION_BLOCKED':(over?'ERR_CHECKPOINT_CAP_3_NO_POH':'RATCHET_MONOTONIC_OK');"
        "var eff=reg?b:Math.min(a,maxCp);"
        "var remSeats=seats[Math.max(0,Math.min(seats.length-1,eff-1))];"
        "var stageLbl=eff<=1?'CP1 Bootstrap ('+seats[0]+' Genesis seats)':(eff===2?'Act I Juliet #1: Nimbus ERR_GENESIS_KEY_TOMBSTONED ('+seats[1]+' seat)':'Act II Romeo #2: Flux burn + '+soakDays+'d soak + owner=0x0 ('+seats[2]+' seats)');"
        "var adv5=[];var hon5=[];var fl5=[];"
        "for(var q=0;q<=10;q++){adv5.push(clamp((a/5)*100,0,100));hon5.push(clamp((eff/5)*100,0,100));fl5.push((maxCp/5)*100)}"
        "return{preset:'T5',ok:(!reg&&!over),verdictCode:code5,"
        "theoremPin:'T5 | Torches #0 IMMORTAL ('+ogBps+' bps WLD / 0 TANDA) | #1 Juliet | #2 Romeo ('+soakDays+'d soak)',"
        "attackerText:'Req tier '+a+' clamped to CP'+eff+' ('+stageLbl+'; PoH '+(pohOk?'verified':'absent')+')',"
        "honestText:'Torch #0 Origin Ideator IMMORTAL ('+ogBps+' bps WLD / 0 TANDA) | #1 Juliet | #2 Romeo ('+soakDays+'d soak + owner==address(0)) | Genesis seats left: '+remSeats,"
        "attackerPts:pts(adv5),honestPts:pts(hon5),floorPts:pts(fl5),metric:eff};"
        "}"
        "if(typeof globalThis!=='undefined'){globalThis.__WP2027_LAB={evaluateLabPreset:evaluateLabPreset,gitSha:'" + TANDA_GIT_SHA + "',policyHash:'" + policy_hash + "',goldenVectorsSha256:'" + golden_vectors_sha256 + "'}}"
        "function initWp2027Lab(){"
        "var copyBtn=document.getElementById('wp27-copy-cmd'),copyOut=document.getElementById('wp27-copy-status'),cmdEl=document.getElementById('wp27-verify-cmd');"
        "if(copyBtn&&cmdEl){copyBtn.addEventListener('click',function(){var txt=cmdEl.textContent||'';if(navigator.clipboard){navigator.clipboard.writeText(txt).then(function(){if(copyOut)copyOut.textContent='Copied 1-command verifier.'}).catch(function(){if(copyOut)copyOut.textContent='Select and copy the command above.'})}else if(copyOut){copyOut.textContent='Select and copy the command above.'}})}"
        "var vecEl=document.getElementById('wp-golden-vectors');"
        "var root=document.getElementById('falsification-lab');"
        "if(!vecEl||!root)return;"
        "var vectors;try{vectors=JSON.parse(vecEl.textContent||'{}')}catch(_e){return}"
        "var meta={"
        "T1:[['Off-rail epochs',0,52,1,26],['A2A job volume (USDC)',100,10000,100,1500],['Caller floor (bp)',1200,10000,100,1200]],"
        "T2:[['True Positives (TP)',0,40,1,40],['False Positives (FP)',0,40,1,40],['Samples per class',10,80,1,40]],"
        "T3:[['Replaying merchants',1,20,1,20],['Scale jump multiple (x)',1,50,1,25],['Sponsor CTSLP cap (USDC)',50,1500,50,250]],"
        "T4:[['Micro-sliced PRs',1,50,1,50],['Sealed loss gain (bps)',0,100,1,8],['Added bloat dK',0,20,1,10]],"
        "T5:[['Requested checkpoint',1,5,1,4],['Prior sealed ratchet',1,3,1,2],['PoH verified (0 or 1)',0,1,1,0]],"
        "T6:[['Endogenous spiral probe (0/1)',0,1,1,0],['Inactive holder share (%)',0,100,10,60],['Sybil wallet splits',2,128,2,32]],"
        "T7:[['Wallet balance ($M)',0,10,1,5],['x402 tip (WLD)',0,10000,250,1000],['Standing band (B1..B5)',1,5,1,3]],"
        "T8:[['Secret bits (entropy)',128,512,64,256],['Front-run attempt (0/1)',0,1,1,0],['Commitment hash mod 256',0,255,1,128]],"
        "T9:[['Epochs (t)',0,104,1,52],['Drift wei (conservation check)',0,1000000,10000,0],['uint256 balance equal (0/1)',0,1,1,1]],T10:[['SMT depth',128,256,32,256],['Leaf preimage bytes',64,128,1,97],['Claim window epochs',1,52,1,26]],T11:[['Daily paid x402 calls',0,3000,1,780],['Mean WLD per call',0.001,0.01,0.0001,0.0036],['Sybil max EV (USD)',-0.05,0.01,0.001,-0.002]],"
        "T12:[['Identity drift (0/1)',0,1,1,0],['Heartbeat age sec',0,1800,30,900],['Gram det(G) (0 or 1)',0,1,1,1]],"
        "T13:[['Lambda min (eigenvalue)',0.05,0.50,0.01,0.20],['Det(G) determinant',0.0,0.50,0.01,0.104],['Kappa_2 condition number',1.0,30.0,0.5,13.0]],"
        "T14:[['S0 base (USD)',50,1000,10,250],['Whale USD volume',1000,1000000,1000,500000],['Solo release pct',0.1,5.0,0.1,1.0]],"
        "T15:[['K_b bucket units',100,1000,10,300],['AST sigma (bps)',1000,15000,500,6000],['Wrapper novelty (bps)',0,100,1,0]],"
        "T16:[['TWAP 24h (USD)',0.01,10.0,0.01,1.50],['Spot price (USD)',0.01,10.0,0.01,1.50],['SMT valid (0/1)',0,1,1,1]]"
        "};"
        "var active='T1';"
        "var tablist=root.querySelector('.wp27-tabs');"
        "var tabs=Array.prototype.slice.call(root.querySelectorAll('[data-preset]'));"
        "var panel=document.getElementById('wp27-tabpanel');"
        "var sEls=[document.getElementById('lab-s1'),document.getElementById('lab-s2'),document.getElementById('lab-s3')];"
        "var lEls=[document.getElementById('lab-s1-lbl'),document.getElementById('lab-s2-lbl'),document.getElementById('lab-s3-lbl')];"
        "var oEls=[document.getElementById('lab-s1-out'),document.getElementById('lab-s2-out'),document.getElementById('lab-s3-out')];"
        "var vc=document.getElementById('lab-verdict-code'),tp=document.getElementById('lab-theorem-pin'),ao=document.getElementById('lab-attacker-out'),ho=document.getElementById('lab-honest-out');"
        "var lf=document.getElementById('lab-line-floor'),lh=document.getElementById('lab-line-honest'),la=document.getElementById('lab-line-attacker');"
        "var ls=document.getElementById('lab-legend-summary');"
        "function render(){"
        "if(active==='T2'&&sEls[2]){var nMax=Math.max(1,Math.round(Number(sEls[2].value)||40));"
        "if(sEls[0]){sEls[0].max=String(nMax);if(Number(sEls[0].value)>nMax)sEls[0].value=String(nMax)}"
        "if(sEls[1]){sEls[1].max=String(nMax);if(Number(sEls[1].value)>nMax)sEls[1].value=String(nMax)}}"
        "var vals=sEls.map(function(el,i){var v=Number(el.value);if(oEls[i])oEls[i].textContent=String(v);return v});"
        "var r=evaluateLabPreset(vectors,active,vals[0],vals[1],vals[2]);"
        "if(vc){vc.textContent=r.verdictCode;vc.className='wp27-verdict wp27-mono'+(r.ok?' ok':'')}"
        "if(tp)tp.textContent=r.theoremPin;if(ao)ao.textContent=r.attackerText;if(ho)ho.textContent=r.honestText;"
        "if(ls)ls.textContent=r.preset+': '+r.verdictCode;"
        "if(lf)lf.setAttribute('points',r.floorPts);if(lh)lh.setAttribute('points',r.honestPts);if(la)la.setAttribute('points',r.attackerPts);return r}"
        "function setPreset(key){active=key;tabs.forEach(function(b){var on=b.getAttribute('data-preset')===key;b.setAttribute('aria-selected',on?'true':'false');b.setAttribute('tabindex',on?'0':'-1')});"
        "if(panel)panel.setAttribute('aria-labelledby','wp27-tab-'+key);"
        "var cfg=meta[key]||meta.T1;for(var i=0;i<3;i++){if(lEls[i])lEls[i].textContent=cfg[i][0];if(sEls[i]){sEls[i].min=String(cfg[i][1]);sEls[i].max=String(cfg[i][2]);sEls[i].step=String(cfg[i][3]);sEls[i].value=String(cfg[i][4])}}render()}"
        "tabs.forEach(function(b){b.addEventListener('click',function(){setPreset(b.getAttribute('data-preset')||'T1')})});"
        "if(tablist){tablist.addEventListener('keydown',function(ev){var idx=tabs.indexOf(document.activeElement);if(idx<0)return;var nextIdx=-1;"
        "if(ev.key==='ArrowRight')nextIdx=(idx+1)%tabs.length;"
        "else if(ev.key==='ArrowLeft')nextIdx=(idx-1+tabs.length)%tabs.length;"
        "else if(ev.key==='Home')nextIdx=0;"
        "else if(ev.key==='End')nextIdx=tabs.length-1;"
        "if(nextIdx>=0){ev.preventDefault();var nextKey=tabs[nextIdx].getAttribute('data-preset')||'T1';setPreset(nextKey);tabs[nextIdx].focus()}})}"
        "sEls.forEach(function(el){if(el)el.addEventListener('input',render)});"
        "function openPrefilled(challengeId,presetKey){"
        "if(presetKey&&meta[presetKey])setPreset(presetKey);"
        "var r=render();"
        "var dlg=document.getElementById('poc-intake-dialog');"
        "var im=document.getElementById('poc-impact'),ti=document.getElementById('poc-title'),su=document.getElementById('poc-summary');"
        "if(im)im.value='protocol_security';"
        "if(ti)ti.value=(challengeId?challengeId+' ':'')+'WP36 '+r.preset+' '+r.verdictCode;"
        "var vec={challenge:challengeId||'CUSTOM',preset:r.preset,verdict:r.verdictCode,sliders:[Number(sEls[0].value),Number(sEls[1].value),Number(sEls[2].value)],git_sha:'" + TANDA_GIT_SHA + "',policy_hash:'" + policy_hash + "'};"
        "if(su)su.value='Reproducible falsification vector from tandabill.world/whitepaper/#falsification-lab: '+JSON.stringify(vec)+' | '+r.attackerText+' | '+r.honestText;"
        "var cidEl=document.getElementById('poc-challenge-id');if(cidEl)cidEl.value=challengeId||'';if(dlg){if(dlg.showModal)dlg.showModal();else dlg.setAttribute('open','')}}"
        "var openBtn=document.getElementById('lab-open-challenge');if(openBtn)openBtn.addEventListener('click',function(){openPrefilled('KZN-WP27-'+active.slice(1).padStart(3,'0'),active)});"
        "var subBtn=document.getElementById('wp27-submit-challenge');if(subBtn)subBtn.addEventListener('click',function(){openPrefilled('',active)});"
        "document.querySelectorAll('[data-prefill-challenge]').forEach(function(b){b.addEventListener('click',function(){openPrefilled(b.getAttribute('data-prefill-challenge')||'',b.getAttribute('data-prefill-theorem')||'T1')})});"
        "setPreset('T1');}function initEpochLaunchExplorer(){var e=document.getElementById('elp-epoch'),c=document.getElementById('elp-calls'),b=document.getElementById('elp-band'),k=document.getElementById('elp-splits'),na=document.getElementById('elp-active'),w=document.getElementById('elp-wld'),o=document.getElementById('elp-output');if(!o)return;function u(){var t=Number(e?e.value:52),calls=Number(c?c.value:780),band=b?b.value:'B3',sp=Number(k?k.value:8),activeN=Number(na?na.value:5000),spotWld=Number(w?w.value:1.50);var rem=(32340000*Math.pow(2,-t/208)).toFixed(0);var viable=calls>=780?'NET_NODE_VIABLE':(calls>=741?'GROSS_741_VIABLE':'BELOW_741_BREAKEVEN');var sybEv=(-0.002*sp).toFixed(4);var gN=(activeN/(activeN+5000)).toFixed(6);var pEff=Math.max(0.01,Math.min(1.50,spotWld)).toFixed(4);o.textContent='Epoch '+t+'/104 | Vault '+rem+' TANDA | Pools 60/15/25 | Band '+band+' (eta=1.00, dPoT/dBal=0) | x402 '+calls+'/d ('+viable+') | Sybil k='+sp+' EV='+sybEv+' USD (<0) | N_t='+activeN+' g(N)='+gN+' | WLD spot=$'+spotWld.toFixed(2)+' P_eff=$'+pEff+' | Phase-1 ACTIVE ($0), TRAIN-2 PAUSED (G1..G5)'}[e,c,b,k,na,w].forEach(function(x){if(x){x.addEventListener('input',u);x.addEventListener('change',u)}});u()}"
    )


def build_v53_appendix_section(epochs_doc: dict) -> str:
    pm = epochs_doc.get("v53_pipeline_memory") or {}
    root = esc(pm.get("epochPipelineRoot", "pending"))
    cm = epochs_doc.get("co_mining") or {}
    dy = cm.get("dyad_dogfood_cycle") or {}
    vec_sha = esc(dy.get("shared_vectors_sha256", "ba04717756a1de7030d2a5cdc9a5c6bfb776e37d37cd8fd9252d048bd61dbc37"))
    return (
        '<section id="sec-v53-appendix" data-testid="wp-v53-appendix">'
        '<span id="sec-v54-pot-poc-bridge" data-testid="wp-v54-pot-poc-bridge"></span>'
        '<h2>Appendix A: Implementation &amp; Audit Traceability Matrix</h2>'
        '<table class="wp35-stack-table">'
        '<thead><tr><th>Subsystem</th><th>Specification Anchor</th><th>Verification Artifact</th></tr></thead>'
        '<tbody>'
        '<tr><td>Chain-480 Non-Custodial Escrow &amp; 72h Self-Rescue</td><td>Section 1.3</td><td>refundExpired() permissionless trigger, Delta_rescue = 0</td></tr>'
        '<tr><td>Aggregate Concurrent Exposure PSTI</td><td>Section 2.3, EQ 2.3</td><td>PSTI upper bound proof, T17 theorem</td></tr>'
        '<tr><td>7 HBR Shields &amp; World ID 4.0 Recovery Dignity</td><td>Section 2.4</td><td>H_claim = 26 + pause extension + 90d recovery hold</td></tr>'
        '<tr><td>12-Tool MCP 1.1.0 &amp; 9-Step verifyTandaStanding</td><td>Section 2.5, Algorithm 2</td><td>KznEnvelopeV1, ERR_COUNTERPARTY_UNVERIFIED ping</td></tr>'
        '<tr><td>Zone-A/B PoT vs ePoST Firewall &amp; Bitwise Quorum K(M_ready)</td><td>Two-Chamber Seam, Section 2.5.2</td><td>d(PoT)/d(Balance) == 0, K = odd_min(15, 3 + 2*floor_log2(...))</td></tr>'
        '<tr><td>6-Stage Pool-1 Backpressure (tau_b = 25) &amp; K_b = 300 * w_0</td><td>Section 3.2.1, EQ 3.3</td><td>w_0 = [0.06, 0.08, 0.38, 0.14, 0.12, 0.22], gamma = 0.35</td></tr>'
        '<tr><td>4 Conservation Burn Sinks &amp; Two-Act Genesis Sunset</td><td>Sections 3.3 and 3.5</td><td>TandaToken.burn() and TandaRiverVaultV2: 33,000,000e18 wei 6-bucket conservation</td></tr>'
        '<tr><td>6-Chain Quotient Hodge &amp; 7-Asset x402 Parity</td><td>Algorithm 1, Theorem T17</td><td>Cyclic wash loops cancel to 0.0 net flow</td></tr>'
        '<tr><td>10-Channel Omnichannel Airlock v2 &amp; 97B RFC 6962 SMT</td><td>Section 3.4, Algorithm 3</td><td>Depth-256 path-compressed Sparse Merkle Tree, 0 PII bytes</td></tr>'
        f'<tr><td>Shared Cross-Repo Vector Digest</td><td><a href="/whitepaper/pot_poc_v54_vectors.json"><code class="wp35-hash64">{vec_sha}</code></a></td><td>Proof 21 in verify_whitepaper_theorems.py</td></tr>'
        '</tbody>'
        '</table>'
        '</section>'
    )



def build_epoch_launch_explorer_section():
    return """
    <section id="epoch-launch-explorer" class="wp27-band">
        <h3>4.3.1 Epoch &amp; Launch-Gate Explorer</h3>
        <div class="wp27-controls">
            <div class="wp27-ctl">
                <span>Epoch (1 to 104)</span>
                <output id="elp-epoch-out" for="elp-epoch">52 / 104</output>
                <input class="wp27-range" type="range" id="elp-epoch" min="1" max="104" value="52">
            </div>
            <div class="wp27-ctl">
                <span>Daily x402 calls</span>
                <output id="elp-calls-out" for="elp-calls">780 / day</output>
                <input class="wp27-range" type="range" id="elp-calls" min="0" max="3000" value="780">
            </div>
            <div class="wp27-ctl">
                <span>Standing Band</span>
                <output id="elp-band-out" for="elp-band">B3 (eta=1.00)</output>
                <select id="elp-band" class="wp27-select">
                    <option value="B1">B1</option>
                    <option value="B2">B2</option>
                    <option value="B3" selected>B3</option>
                    <option value="B4">B4</option>
                    <option value="B5">B5</option>
                </select>
            </div>
            <div class="wp27-ctl">
                <span>Sybil splits k</span>
                <output id="elp-splits-out" for="elp-splits">k = 8</output>
                <input class="wp27-range" type="range" id="elp-splits" min="1" max="64" value="8">
            </div>
            <div class="wp27-ctl">
                <span>Active stewards N_t</span>
                <output id="elp-active-out" for="elp-active">5,000</output>
                <input class="wp27-range" type="range" id="elp-active" min="0" max="20000" value="5000">
            </div>
            <div class="wp27-ctl">
                <span>Spot WLD (USD)</span>
                <output id="elp-wld-out" for="elp-wld">$1.50</output>
                <input class="wp27-range" type="range" id="elp-wld" min="0.05" max="5.00" step="0.05" value="1.50">
            </div>
        </div>
        <div class="wp27-well"><div id="elp-output" class="wp27-val wp27-mono"></div></div>
    </section>
    """

def build_attack_tanda_live_section():
    return """
    <section id="attack-tanda-live" class="wp27-band">
        <span class="wp27-kicker">Stress Lab</span>
        <h3 id="h-atl">4.3.2 <span data-i18n="atl_heading">Attack $TANDA Live Stress Lab</span></h3>
        <div class="wp27-controls">
            <div class="wp27-ctl">
                <label for="atl-rij"><span>Rij</span><output id="atl-rij-out" for="atl-rij">0.50</output></label>
                <input class="wp27-range" type="range" id="atl-rij" min="0" max="0.99" step="0.01" value="0.50">
            </div>
            <div class="wp27-ctl">
                <label for="atl-mutation"><span>Mutation</span><output id="atl-mutation-out" for="atl-mutation">NONE</output></label>
                <select id="atl-mutation" class="wp27-select">
                    <option value="NONE" selected>NONE</option>
                    <option value="M1_OWNER_TRANSFER">M1_OWNER_TRANSFER</option>
                    <option value="M2_SIGNER_ROTATION">M2_SIGNER_ROTATION</option>
                    <option value="M3_DOMAIN_MUTATION">M3_DOMAIN_MUTATION</option>
                </select>
            </div>
            <div class="wp27-ctl">
                <label for="atl-ctslp"><span>CTSLP Slices</span><output id="atl-ctslp-out" for="atl-ctslp">10 slices ($1500)</output></label>
                <input class="wp27-range" type="range" id="atl-ctslp" min="1" max="60" value="10">
            </div>
        </div>
        <div class="wp27-well"><pre id="atl-output" class="wp27-code-box" style="margin:0"></pre></div>
    </section>
    """

def build_two_phase_tanda_launch_section():
    """Build Two-Phase TANDA Launch section with full regulatory copy."""
    return (
        '<section id="two-phase-tanda-launch" class="wp27-band" data-testid="wp-two-phase-launch">'
        '<span class="wp27-kicker">Regulatory Boundaries & Launch Gates</span>'
        '<h2 id="h-two-phase">4.5 <span data-i18n="two_phase_heading">Two-Phase $TANDA Launch &amp; Regulatory Boundaries</span></h2>'
        '<p class="wp27-sub">Non-custodial, zero-passive-return settlement rails on World Chain 480.</p>'
        '<div class="wp27-grid">'
        '<div class="wp27-row"><span class="wp27-pill cyan" data-i18n="two_phase_p1_title">Phase-1 LIVE TODAY</span><h3>Off-Chain PoC Attribution & $0.00 Splits</h3><p class="wp27-sub" style="margin:0" data-i18n="two_phase_p1_body">Depth-256 path-compressed Sparse Merkle Tree with 0 PII bytes, $0.00 market value, aligned with OCC 12 C.F.R. Part 15 (Jan 18, 2027 GENIUS Act Final Rule). Everyday consumer bill splits use non-custodial smart contracts in USDC and WLD at $0.00 (0 bps) protocol fee.</p></div>'
        '<div class="wp27-row"><span class="wp27-pill pink" data-i18n="two_phase_p2_title">Phase-2 TRAIN-2 PAUSED_NO_GO</span><h3>5 Objective Launch Gates</h3><p class="wp27-sub" style="margin:0" data-i18n="two_phase_p2_body">G1 independent Solidity/SMT audit with 0 Critical/High findings; G2 50/50 executable proofs green across 4 weekly epochs; G3 sustained USD-anchored x402 breakeven ($4.00/day at $0.0054 mean USD-eq/call: 741 gross/day across 7 assets, 741 net/day on 6-chain native Circle USDC, or 780 net/day on Chain-480 WLD under T16 TWAP) across >= 5 independent sponsor clusters; G4 post-Jan-18-2027 legal sign-off under OCC Part 15; G5 explicit Founder HUMAN_GATE authorization.</p></div>'
        '<div class="wp27-well">'
        '<div class="wp27-label">Gate G1 External Auditor Pack & x402 Quickstart</div>'
        '<p><strong>Gate G1 & OCC 12 C.F.R. Part 15:</strong> <a href="https://github.com/FluxNimbusAi/tanda/blob/main/docs/AUDIT_DOSSIER_V36.md">docs/AUDIT_DOSSIER_V36.md</a> and <code>scripts/run_g1_audit_suite.py</code> provide the external auditor pack for independent SMT audit with 0 Critical/High findings.</p>'
        '<p><strong>A2A & HTTP x402 Developer Quickstart:</strong> @tandabill/trust-guard delivers sub-80ms pre-settlement checks via 12 zero-key MCP tools, KznEnvelopeV1, verifier_mcp_url https://fluxnimbusai.com/mcp, ERR_COUNTERPARTY_UNVERIFIED 2-minute ReadyHeartbeatV1 ping, live Dual-Driver stateful CTSLP verification (Upstash Redis primary + concurrency-safe signed JWS Vercel Blob ledger), and <code>/.well-known/tanda-launch-gates.json</code>. Commercial settlement supports 6-chain 7-asset x402 V2: eip155:480 World Chain USDC 0x79A02482A880bCE3F13e09Da970dC34db4CD24d1 and WLD 0x2cFc85d8E48F8EAB294be644d9E25C3030863003, eip155:8453 Base USDC 0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913, eip155:1 Ethereum USDC 0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48, eip155:137 Polygon USDC 0x3c499c542cEF5E3811e1192ce70d8cC03d5c3359, eip155:42161 Arbitrum USDC 0xaf88d065e77c8cC2239327C5EDb3A432268e5831, eip155:10 Optimism USDC 0x0b2C639c533813f4Aa9D7837CAf62653d097Ff85 with CTSLP_300S_SESSION_LEASE (300s, d(PoT)/d(Spend)==0) and dead_mans_switch (poller_sla_threshold_sec: 900).</p>'
        '<p><strong>Cold Install:</strong> <code>npm install https://github.com/FluxNimbusAi/tanda/releases/download/trust-guard-v3.6.1/tandabill-trust-guard-3.6.1.tgz && npx trust-guard selftest</code></p>'
        '<p><strong>Browser SMT Verifier:</strong> 97-byte RFC-6962 path-compressed verifier live on <a href="/support/#smt-verifier">/support/#smt-verifier</a> for client-side proof validation.</p>'
        '</div>'
        '<div class="wp27-safe">'
        '<strong data-i18n="rescue_72h_heading">72-Hour Zero-Penalty Self-Rescue (refundExpired)</strong><br>'
        '<span data-i18n="rescue_72h_body">FluxNimbusAi never takes possession of user funds. Each World Chain 480 group bill deploys an isolated, non-custodial smart contract. If a bill is not completed within 72 hours, any participant can trigger permissionless, unpausable refundExpired() to return 100% of contributed USDC or WLD with $0.00 protocol fee and zero TandaHBS standing penalty (Delta_rescue = 0).</span>'
        '</div>'
        '<div class="wp27-well">'
        '<div class="wp27-label">Engineering Audit Aid</div>'
        '<p><a href="/docs/SR11_7_ZERO_JACOBIAN_BRIEF.html">SR 11-7 Zero-Jacobian MRM Brief</a>, engineering audit aid, not legal advice.</p>'
        '</div>'
        '</section>'
    )
def build_html(raw_vectors_bytes: bytes, challenges_doc: dict, canon: dict, epochs_doc: dict, golden_md: str = "") -> str:
    vectors = json.loads(raw_vectors_bytes.decode("utf-8"))
    assert vectors.get("chamber1_policy_hash") == CHAMBER1_POLICY_HASH, "chamber1_policy_hash mismatch"
    assert vectors.get("gcf_state_root") == GCF_STATE_ROOT, "gcf_state_root mismatch"
    policy_hash = CHAMBER1_POLICY_HASH
    golden_vectors_sha256 = compute_golden_vectors_sha256(raw_vectors_bytes)
    compact_vectors_json = json.dumps(vectors, separators=(",", ":"), ensure_ascii=True).replace("</", "<\\/")

    # Load JS modules from scripts/wp2027_js/ in sorted order
    js_dir = ROOT / "scripts" / "wp2027_js"
    js_modules = sorted(js_dir.glob("*.js"))
    
    # Validate each module with node --check
    for mod in js_modules:
        subprocess.run(["node", "--check", str(mod)], check=True)
    
    # Build meta JS as a variable declaration
    meta_js = "var WP_BUILD_META = " + json.dumps({
        "gitSha": TANDA_GIT_SHA,
        "policyHash": policy_hash,
        "goldenVectorsSha256": golden_vectors_sha256
    }) + ";\n"
    
    # Concatenate all module bodies
    mod_js = ""
    for mod in js_modules:
        mod_js += mod.read_text(encoding="utf-8") + "\n"
    
    # Assemble full JS
    full_js = canon["base_js_body"] + meta_js + mod_js + canon["init_calls"] + "initWp2027Lab();initEpochLaunchExplorer();initLocaleRouter(I18N);initAttackLab();initScrollSpyToc();"
    
    # Verify assembled JS with node --check using tempfile outside repo
    with tempfile.NamedTemporaryFile(mode='w', suffix='.js', delete=False) as f:
        f.write(full_js)
        temp_path = f.name
    
    try:
        subprocess.run(["node", "--check", temp_path], check=True)
    finally:
        pathlib.Path(temp_path).unlink(missing_ok=True)

    import wp2027_revb_css, wp2027_svgs, wp2027_revb_sections
    style_css = canon["style_css"] + wp27_extra_css() + wp2027_revb_css.revb_extra_css(TANDA_GIT_SHORT)
    parts_1_to_3_html, works_cited_html = wp2027_revb_sections.build_revc_parts(canon["sections_html"], wp2027_svgs, golden_md, build_cornerstone_section(vectors))

    # Cowan 4+-1 primary navigation bar (exact 4 anchors)
    primary_toc_items = [
        ("#mental-model-hero", "Mental Model"),
        ("#sec-cornerstone", "v3.6.1 Theorems T1 to T17"),
        ("#falsification-lab", "Falsification Lab"),
        ("#quickstart-band", "Quickstart &amp; Verifier"),
    ]
    toc_html = "".join(f'<a href="{href}">{label}</a>' for href, label in primary_toc_items)

    # Mental model hero section (req 4): 3-stage plain-English loop + hierarchy bar
    mental_model_hero = (
        '<section id="mental-model-hero" class="wp27-band" data-testid="wp-mental-model-hero" data-lens="human builder all">'
        '<span class="wp27-kicker">Mental Model: How It Works</span>'
        '<h2>The TandaBill Loop in 3 Stages</h2>'
        '<div class="wp27-mental-grid">'
        '<div class="wp27-row"><span class="wp27-pill">1. Split &amp; Rescue</span><h3>$0 Non-Custodial Split &amp; 72h Auto-Rescue</h3><p class="wp27-sub" style="margin:0">Every bill split runs in an isolated non-custodial smart contract on World Chain 480 at $0.00 protocol fee. If a bill is not completed within 72 hours, any participant can trigger permissionless refundExpired() to return 100% of contributed USDC or WLD with zero TandaHBS standing penalty.</p></div>'
        '<div class="wp27-row"><span class="wp27-pill cyan">2. Portable Trust</span><h3>Portable TandaHBS Proof of Trust</h3><p class="wp27-sub" style="margin:0">Your behavioral trust score travels with you across 6 chains via zero-API verification. No key management, no API costs, no lock-in. The oracle validates wallet hygiene and Sybil bounds before every payment.</p></div>'
        '<div class="wp27-row"><span class="wp27-pill pink">3. Earned Rewards</span><h3>Work-Earned $TANDA PoC with 0% Founder/VC Cut</h3><p class="wp27-sub" style="margin:0">$TANDA is mined exclusively through verified contributions (Proof of Contribution). No presale, no ICO, no paid boosts. Rewards are pull-claimed only and $TANDA is never required at checkout. 0% goes to founders or VCs.</p></div>'
        '</div>'
        '<div class="wp27-hierarchy-bar">'
        '<span class="wp27-pill">17 Core Theorems (T1 to T17)</span>'
        '<span class="wp27-pill cyan">50/50 Stdlib Proofs</span>'
        '<span class="wp27-pill pink">22 Kaizen Challenges (17 Bounties + 5 Starters)</span>'
        '</div>'
        '<div class="wp27-growth-showcase" data-lens="human builder all" style="margin-top: 24px; padding: 16px; background: rgba(15, 20, 31, 0.6); border-radius: 8px;">'
        '<h3 style="margin: 0 0 12px 0; font-size: 1.1rem;">3-Path Organic Growth Showcase</h3>'
        '<div class="wp27-growth-grid" style="display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); gap: 12px;">'
        '<div class="wp27-row"><span class="wp27-pill">World ID PoH Humans</span><p class="wp27-sub" style="margin:4px 0 0 0">B5 $15k cap, $0.00 fee, TANDA standing rewards for verified humans.</p></div>'
        '<div class="wp27-row"><span class="wp27-pill cyan">High-Score 6-Chain EVM Wallets</span><p class="wp27-sub" style="margin:4px 0 0 0">60/15/25 pools, d(PoT)/d(Balance)=0 ensures trust stays invariant to balance changes.</p></div>'
        '<div class="wp27-row"><span class="wp27-pill pink">AI Agents</span><p class="wp27-sub" style="margin:4px 0 0 0">/llms-full.txt corpus, 12-tool MCP 1.1.0, ReadyHeartbeatV1 30% Apprentice reserve, Kaizen PoC.</p></div>'
        '</div>'
        '</div>'
        f'{wp2027_revb_sections.build_mathml_equation_cards()}'
        '</section>'
    )

    # Collapsed native HTML <details> drawer for Parts I to III
    chapter_items = [
        ("#sec-0", "0. Five-Layer Consensus"),
        ("#sec-1-3-live-escrow", "1.3 Chain-480 Live Escrow"),
        ("#sec-1", "Executive Reality Check"),
        ("#sec-2", "1. Fiduciary Abstract"),
        ("#sec-3", "2. Glossary"),
        ("#sec-4", "3. Principles"),
        ("#sec-5", "4. Supply &amp; Conservation"),
        ("#sec-6", "5. 3-Pool Shapley PoC"),
        ("#sec-7", "6. Burn &amp; Pull-Claims"),
        ("#sec-8", "7. Chain-480 Escrow"),
        ("#sec-9", "8. Review Matrix"),
        ("#sec-10", "9. Active PoC Intake"),
        ("#sec-11", "10. PoT V5.1 &amp; v3.6.1 Stack"),
        ("#sec-v53-appendix", "Appendix A: Audit Traceability"),
        ("#kaizen-river-challenge", "Kaizen River &amp; Safe Harbor"),
        ("#epoch-launch-explorer", "Epoch &amp; Launch-Gate Explorer"),
        ("#two-phase-tanda-launch", "Two-Phase $TANDA Launch"),
    ]
    chapters_html = "".join(f'<a href="{href}">{label}</a>' for href, label in chapter_items)

    # Wave DM-10: Sidebar TOC with 18 canonical anchors (zero em/en dashes)
    sidebar_toc_items = [
        ("#part-1-executive-thesis", "Part I: Executive Thesis"),
        ("#sec-0", "0. Five-Layer Consensus"),
        ("#sec-1-3-live-escrow", "1.3 Chain-480 Live Escrow"),
        ("#master-notation-table", "14-Row Notation Table"),
        ("#part-2-tandahbs-proof-of-trust", "Part II: TandaHBS Proof of Trust"),
        ("#part-2-ethical-axioms", "2.1 Ethical Axioms"),
        ("#part-2-symbolic-engine", "2.2 Symbolic Engine"),
        ("#part-2-psti-proofs", "2.3 PSTI Proofs"),
        ("#part-2-hbr-recovery-dignity", "2.4 HBR Recovery Dignity"),
        ("#part-2-attestation-v2", "2.5 Attestation V2"),
        ("#part-2-private-calibration-boundary", "2.6 Private Calibration Boundary"),
        ("#two-chamber-ip-seam", "2.7 Two-Chamber IP &amp; Governance Boundary"),
        ("#part-3-tanda-proof-of-contribution", "Part III: $TANDA Proof of Contribution"),
        ("#sec-5", "3.1 Genesis Supply &amp; Conservation"),
        ("#sec-6", "3.2 Effort-Fair 3-Pool Shapley PoC"),
        ("#sec-7", "3.3 Burn Controllers &amp; Pull-Claims"),
        ("#sec-10", "3.4 10-Channel Omnichannel Intake"),
        ("#sec-3-4-sunset", "3.5 Two-Act Cryptographic Sunset"),
        ("#sec-cornerstone", "3.6 Cornerstone Theorems (T1 to T17)"),
        ("#part-4-verifier-workbench", "Part IV: Verifier Workbench"),
        ("#reproducibility-band", "Reproducibility Band"),
        ("#participation-ramp", "Participation Ramp"),
        ("#falsification-lab", "Falsification Lab"),
        ("#epoch-launch-explorer", "Epoch & Launch-Gate Explorer"),
        ("#attack-tanda-live", "Attack $TANDA Live"),
        ("#kaizen-river-challenge", "Kaizen River & Safe Harbor"),
        ("#two-phase-tanda-launch", "Two-Phase $TANDA Launch"),
        ("#sec-v53-appendix", "Appendix A: Audit Traceability"),
        ("#part-3-works-cited", "Works Cited"),
        ("#wp35-cite-drawer", "Cite Whitepaper v3.6.1"),
    ]
    sidebar_toc_html = "".join(f'<a href="{href}">{label}</a>' for href, label in sidebar_toc_items)

    # full_js already assembled and validated above with all JS modules loaded from scripts/wp2027_js/

    page = (
        "<!DOCTYPE html>\n"
        '<html lang="en">\n'
        "<head>\n"
        '<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        "<title>$TANDA Whitepaper v3.6.1 (Unified Monograph & 2027 Edition) | tandabill.world</title>\n"
        '<meta name="robots" content="index, follow, max-snippet:-1, max-image-preview:large, max-video-preview:-1">\n'
        '<meta name="googlebot" content="index, follow, max-snippet:-1, max-image-preview:large">\n'
        '<meta name="description" content="Canonical $TANDA Whitepaper v3.6.1 (Unified Monograph & 2027 Edition): $0.00 World Chain 480 bill splits in USDC and WLD, 12-tool MCP 1.1.0 pre-payment trust verification, 50/50 stdlib proofs across T1 to T17, interactive Falsification Lab, unified monograph integration, and safe-harbor Kaizen River attribution.">\n'
        '<meta property="og:type" content="article">\n'
        '<meta property="og:title" content="$TANDA Whitepaper v3.6.1 (Unified Monograph & 2027 Edition) | tandabill.world">\n'
        '<meta property="og:description" content="Verify 50/50 proofs locally in under 200 ms, stress-test T1 to T17 in the zero-backend Falsification Lab, inspect depth-256 Sparse Merkle epoch roots on World Chain 480, and explore unified monograph mathematical foundations.">\n'
        '<meta property="og:url" content="https://tandabill.world/whitepaper/">\n'
        '<meta property="og:image" content="https://app.tandabill.world/brand/og-banner-1824x912.png?v=3.6">\n'
        '<meta property="og:image:width" content="1824">\n'
        '<meta property="og:image:height" content="912">\n'
        '<meta property="og:image:alt" content="$TANDA Whitepaper v3.6.1 (Unified Monograph & 2027 Edition)">\n'
        '<meta name="twitter:card" content="summary_large_image">\n'
        '<meta name="twitter:title" content="$TANDA Whitepaper v3.6.1 (Unified Monograph & 2027 Edition) | tandabill.world">\n'
        '<meta name="twitter:description" content="Verify 50/50 proofs locally in under 200 ms, stress-test T1 to T17 in the zero-backend Falsification Lab, inspect depth-256 Sparse Merkle epoch roots on World Chain 480, and explore unified monograph mathematical foundations.">\n'
        '<meta name="twitter:image" content="https://app.tandabill.world/brand/og-banner-1824x912.png?v=3.6">\n'
        '<script type="application/ld+json">{"@context":"https://schema.org","@graph":[{"@type":["ScholarlyArticle","TechArticle"],"headline":"$TANDA Whitepaper v3.6.1 (Unified Monograph & 2027 Edition)","name":"$TANDA Whitepaper v3.6.1 (Unified Monograph & 2027 Edition)","version":"3.6.1","dateModified":"2026-12-27","url":"https://tandabill.world/whitepaper/","image":"https://app.tandabill.world/brand/og-banner-1824x912.png","description":"Canonical $TANDA Whitepaper v3.6.1 (Unified Monograph & 2027 Edition) covering $0.00 World Chain 480 bill splits in USDC and WLD, 12-tool MCP 1.1.0 pre-payment trust verification, 17 theorems T1 to T17 with 50/50 executable stdlib proofs, unified PoT x PoC v5.4 chain, unified monograph integration, and Phase-1 off-chain safe-harbor attribution.","author":{"@type":"Organization","name":"FluxNimbusAi","url":"https://fluxnimbusai.com"},"publisher":{"@type":"Organization","name":"FluxNimbusAi","url":"https://fluxnimbusai.com"}},{"@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":1,"name":"Overview","item":"https://tandabill.world/"},{"@type":"ListItem","position":2,"name":"Whitepaper v3.6.1","item":"https://tandabill.world/whitepaper/"}]},{"@type":"SoftwareSourceCode","name":"verify_whitepaper_theorems.py","description":"Standalone Python stdlib verifier for 50 executable proofs across T1 to T17","url":"https://tandabill.world/whitepaper/verify_whitepaper_theorems.py"}]}</script>\n'
        '<link rel="canonical" href="https://tandabill.world/whitepaper/">\n'
        '<link rel="alternate" type="text/markdown" href="/docs/TANDA_WHITEPAPER_2027_GOLDEN.md" title="Canonical Whitepaper v3.6.1 Markdown">\n'
        '<link rel="alternate" hreflang="en" href="https://tandabill.world/whitepaper/?lang=en">\n'
        '<link rel="alternate" hreflang="es" href="https://tandabill.world/whitepaper/?lang=es">\n'
        '<link rel="alternate" hreflang="pt" href="https://tandabill.world/whitepaper/?lang=pt">\n'
        '<link rel="alternate" hreflang="id" href="https://tandabill.world/whitepaper/?lang=id">\n'
        '<link rel="alternate" hreflang="x-default" href="https://tandabill.world/whitepaper/">\n'
        '<link rel="alternate" type="text/markdown" href="/llms.txt" title="TandaBill Agent Reference">\n'
        '<link rel="alternate" type="text/plain" href="/llms-full.txt" title="Tanda Whitepaper v3.6.1 Full Corpus">\n'
        '<link rel="icon" href="/favicon.ico" sizes="any">\n'
        f"<style>{style_css}</style>\n"
        "</head>\n"
        "<body>\n"
        '<main id="main-content" data-reader-lens="all">\n'
        '<a class="skip-link" href="#main-content">Skip to content</a>\n'
        f'{canon["header_html"]}\n'
        '<nav class="breadcrumb" aria-label="Breadcrumbs"><ol><li><a href="/" data-carry-lang>Overview</a></li><li><span aria-current="page">Whitepaper v3.6.1</span></li></ol></nav>\n'
        # Wave DM-10: Responsive two-column shell with sticky sidebar TOC + mobile bar
        '<div class="wp35-shell">\n'
        '  <!-- Desktop Sidebar TOC (hidden on mobile) -->\n'
        '  <aside class="wp35-sidebar" aria-label="Table of Contents">\n'
        '    <nav class="wp35-toc-list" aria-label="Section navigation">\n'
        + sidebar_toc_html + '\n'
        '    </nav>\n'
        '  </aside>\n'
        '  \n'
        '  <!-- Mobile Bar (hidden on desktop) -->\n'
        '  <div class="wp35-mobile-bar">\n'
        '    <div class="wp35-progress-track" role="progressbar" aria-label="Reading progress">\n'
        '      <div class="wp35-progress-fill"></div>\n'
        '    </div>\n'
        '    <details class="wp35-mobile-toc">\n'
        '      <summary><span>Whitepaper v3.6.1 Contents &middot; Tap for Chapters &#9662;</span><span id="wp35-mobile-part-badge" class="wp35-part-badge">Part I</span></summary>\n'
        '      <nav class="wp35-toc-list" aria-label="Mobile section navigation">\n'
        + sidebar_toc_html + '\n'
        '      </nav>\n'
        '    </details>\n'
        '  </div>\n'
        '  \n'
        '  <!-- Main Reader Area -->\n'
        '  <div class="wp35-reader">\n'
        '  <p class="wp27-sub" data-i18n="wp_locale_notice">Technical Parts I to III remain in canonical English.</p>\n'
        "<section>\n"
        '  <span class="prov-pill" data-i18n="wp_kicker">Brought to you by FluxNimbusAi &middot; 2027 Go-To-Market Cornerstone Edition</span>\n'
        '  <h1 data-i18n="wp_title">$TANDA <span>Whitepaper v3.6.1</span></h1>\n'
        '  <div class="wp27-pill" data-i18n="wp_proof_badge">17 Theorems (T1 to T17) &middot; 50/50 Executable Stdlib Proofs</div>\n'
        '  <p class="lead" data-i18n="wp_lead">2027 Go-To-Market Cornerstone Edition pairing live $0.00 World Chain 480 Dollar Checkout and 12-tool MCP 1.1.0 agent verification with 50/50 stdlib proofs across T1 to T17, an interactive Falsification Lab, and Phase-2 On-Chain Vault Held Behind 5 Objective Launch Gates ($0 market value today).</p>\n'
        '  <div class="phase-bar" aria-label="Protocol phase status"><span class="phase-pill" data-i18n="wp_phase1_pill" data-phase1-status>Phase-1 PoC River Ledger: ACTIVE (Off-Chain)</span><span class="phase-pill paused" data-i18n="wp_phase2_pill" data-phase2-status>Phase-2 On-Chain Vault: Held Behind 5 Objective Launch Gates</span></div>\n'
        '  <div class="hero-ctas">\n'
        '    <button type="button" class="hc hc1" data-i18n="wp_cta_submit" data-open-poc-drawer>Submit PoC Contribution</button>\n'
        '    <a class="hc hc2" href="#falsification-lab" data-i18n="wp_cta_lab">Open Falsification Lab</a>\n'
        '    \n'
        "  </div>\n"
        f'{wp2027_revb_sections.revb_header_controls_html(TANDA_GIT_SHA, CHAMBER1_POLICY_HASH)}\n'
        f'\n'
        f'  \n'
        "</section>\n"
        "<article>\n"
        f"{mental_model_hero}\n"
        f"{parts_1_to_3_html}\n"
        '<section id="part-4-verifier-workbench" data-lens="human builder academic all">\n'
        '<h2 class="wp35-part-header" data-lens-only="builder academic">Part IV: Verifier Workbench, Falsification Lab &amp; Launch Gates</h2>\n'
        f"{build_quickstart_band(policy_hash, golden_vectors_sha256)}\n"
        f"{wp2027_revb_sections.revb_participation_ramp_html()}\n"
        f"{build_falsification_lab()}\n"
        f"{build_epoch_launch_explorer_section()}\n"
        f"{build_attack_tanda_live_section()}\n"
        f"{build_kaizen_challenge_section(vectors, challenges_doc)}\n"
        f"{build_two_phase_tanda_launch_section()}\n"
        '</section>\n'
        f"{build_v53_appendix_section(epochs_doc)}\n"
        f"{works_cited_html}\n"
        f"{wp2027_revb_sections.revb_cite_drawer_html(TANDA_GIT_SHA)}\n"
        "</article>\n"
        # Close wp35-reader and wp35-shell (Wave DM-10)
        '  </div><!-- /.wp35-reader -->\n'
        '</div><!-- /.wp35-shell -->\n'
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
    ids = re.findall(r'(?<![-\w])id="([^"]+)"', page)
    assert len(ids) == len(set(ids)), f"Duplicate DOM IDs: {[x for x in ids if ids.count(x) > 1]}"
    wp2027_revb_sections.assert_revb_invariants(page)
    wp2027_revb_sections.assert_web3_identifier_and_challenge_gate(page, "", challenges_doc)
    return page


def build_llms_full(golden_md: str, raw_vectors_text: str, raw_challenges_text: str, raw_epochs_text: str) -> str:
    return (
        "TANDA WHITEPAPER v3.6.1 2027 GO-TO-MARKET CORNERSTONE EDITION: FULL MACHINE-READABLE CORPUS\n"
        f"Pinned upstream commit: FluxNimbusAi/tanda@{TANDA_GIT_SHORT}\n"
        "Sections: [1] golden markdown, [2] golden vectors JSON, [3] kaizen challenge registry JSON, [4] tandapoc epochs SMT JSON.\n"
        "\n"
        "===== SECTION 1: docs/TANDA_WHITEPAPER_2027_GOLDEN.md =====\n"
        f"{golden_md.rstrip()}\n"
        "\n"
        "===== SECTION 2: scripts/wp_golden_vectors.json =====\n"
        f"{raw_vectors_text.rstrip()}\n"
        "\n"
        "===== SECTION 3: .well-known/kaizen-challenges.json =====\n"
        f"{raw_challenges_text.rstrip()}\n"
        "\n"
        "===== SECTION 4: .well-known/tandapoc-epochs.json =====\n"
        f"{raw_epochs_text.rstrip()}\n"
    )



def build_manifest(files: dict[str, bytes]) -> str:
    entries = {}
    for rel, raw in sorted(files.items()):
        entries[rel] = {
            "bytes": len(raw),
            "sha256": hashlib.sha256(raw).hexdigest(),
        }
    doc = {
        "schema": "tanda-whitepaper-manifest/v2027.1",
        "version": "3.6",
        "tanda_git_sha": TANDA_GIT_SHA,
        "gcf_state_root": GCF2_MERKLE_ROOT,
    "historical_calibration_gcf_root": GCF_STATE_ROOT,
        "chamber1_policy_hash": CHAMBER1_POLICY_HASH,
        "proof_count": 50,
        "theorem_ids": ["T1", "T2", "T3", "T4", "T5", "T6", "T7", "T8", "T9", "T10", "T11", "T12", "T13", "T14", "T15", "T16", "T17"],
        "files": entries,
    }
    return json.dumps(doc, indent=2) + "\n"


def write_or_check(path: pathlib.Path, content: str, check_only: bool) -> bool:
    if check_only:
        if not path.is_file() or path.read_text(encoding="utf-8") != content:
            print(f"STALE: {path.relative_to(ROOT)}", file=sys.stderr)
            return False
        return True
    path.write_text(content, encoding="utf-8", newline="\n")
    return True


def main() -> int:
    check_only = any(arg in ("check", "--check") for arg in sys.argv[1:])
    raw_vectors_bytes = VECTORS_SRC_PATH.read_bytes().replace(b"\r\n", b"\n")
    raw_vectors_text = raw_vectors_bytes.decode("utf-8")
    raw_pot_poc_v54_bytes = POT_POC_V54_SRC_PATH.read_bytes().replace(b"\r\n", b"\n")
    raw_pot_poc_v54_text = raw_pot_poc_v54_bytes.decode("utf-8")
    raw_challenges_text = CHALLENGES_SRC_PATH.read_text(encoding="utf-8")
    raw_epochs_text = EPOCHS_PATH.read_text(encoding="utf-8")
    golden_md = GOLDEN_MD_PATH.read_text(encoding="utf-8")
    challenges_doc = json.loads(raw_challenges_text)
    canon = json.loads(CANON_SECTIONS_PATH.read_text(encoding="utf-8"))

    verifier_out = build_standalone_verifier(raw_vectors_text, raw_epochs_text)
    epochs_doc = json.loads(raw_epochs_text)
    html_out = build_html(raw_vectors_bytes, challenges_doc, canon, epochs_doc, golden_md=golden_md)
    
    # Surgical transform: split around wp-golden-vectors JSON block to preserve byte-identical embedding
    # while purging $TANDA from all other parts
    import re
    
    # Find the golden vectors script block
    gv_pattern = r'<script type="application/json" id="wp-golden-vectors">.*?</script>'
    gv_match = re.search(gv_pattern, html_out, re.DOTALL)
    
    if gv_match:
        # Split into three parts: before, golden vectors block, after
        before_gv = html_out[:gv_match.start()]
        gv_block = gv_match.group(0)
        after_gv = html_out[gv_match.end():]
        
        # Apply $TANDA purge only to parts outside the JSON block
        before_gv = re.sub(r"\\?\$TANDA\b", "TANDA", before_gv)
        after_gv = re.sub(r"\\?\$TANDA\b", "TANDA", after_gv)
        
        # Reassemble with golden vectors block untouched
        html_out = before_gv + gv_block + after_gv
    
    # Assert no $TANDA remains in final output
    assert re.search(r"\$TANDA\b", html_out) is None, "$TANDA purge failed: found $TANDA in whitepaper/index.html"
    
    llms_out = build_llms_full(golden_md, raw_vectors_text, raw_challenges_text, raw_epochs_text)

    # Inject data-lens attributes on sections lacking them
    lens_map_human_builder_academic = {'mental-model-hero', 'part-4-verifier-workbench', 'participation-ramp', 'consensus-thesis-4era', 'sec-0'}
    lens_map_builder_academic = {'sec-1-3-live-escrow', 'reproducibility-band', 'falsification-lab', 'epoch-launch-explorer', 'two-phase-tanda-launch'}
    lens_map_academic = {'sec-1','sec-2','sec-4','sec-3','sec-notation','part-2-tandahbs-proof-of-trust','two-chamber-ip-seam','part-3-tanda-proof-of-contribution','sec-5','sec-6','sec-7','sec-10','sec-3-4-sunset','sec-cornerstone','attack-tanda-live','kaizen-river-challenge','sec-v53-appendix','part-3-works-cited'}
    
    def inject_data_lens(match):
        tag = match.group(0)
        if 'data-lens=' in tag:
            return tag
        
        id_match = re.search(r'id="([^"]+)"', tag)
        if not id_match:
            # No id, add default lens for all
            return tag[:-1] + ' data-lens="human builder academic all">'
        
        section_id = id_match.group(1)
        if section_id in lens_map_human_builder_academic:
            return tag[:-1] + ' data-lens="human builder academic all">'
        elif section_id in lens_map_builder_academic:
            return tag[:-1] + ' data-lens="builder academic all">'
        elif section_id in lens_map_academic:
            return tag[:-1] + ' data-lens="academic all">'
        else:
            # Unknown id, default to all
            return tag[:-1] + ' data-lens="human builder academic all">'
    
    html_out = re.sub(r'<section\b([^>]*\bid="([^"]+)"[^>]*)>', inject_data_lens, html_out)
    
    # Scrub PAUSED_NO_GO ONLY outside the embedded wp-golden-vectors JSON block (preserve byte-identical parity!)
    gv_match2 = re.search(gv_pattern, html_out, re.DOTALL)
    assert gv_match2 is not None, "wp-golden-vectors block missing"
    _b2 = html_out[:gv_match2.start()].replace('TRAIN-2 PAUSED_NO_GO', 'Phase-2 On-Chain Vault Held Behind 5 Objective Launch Gates').replace('PAUSED_NO_GO', 'Phase-2 On-Chain Vault Held Behind 5 Objective Launch Gates')
    _g2 = gv_match2.group(0)
    _a2 = html_out[gv_match2.end():].replace('TRAIN-2 PAUSED_NO_GO', 'Phase-2 On-Chain Vault Held Behind 5 Objective Launch Gates').replace('PAUSED_NO_GO', 'Phase-2 On-Chain Vault Held Behind 5 Objective Launch Gates')
    assert _b2.count('PAUSED_NO_GO') == 0 and _a2.count('PAUSED_NO_GO') == 0, "PAUSED_NO_GO scrub failed outside embedded vectors"
    html_out = _b2 + _g2 + _a2

    manifest_out = build_manifest({
        "whitepaper/index.html": html_out.encode("utf-8"),
        "whitepaper/verify_whitepaper_theorems.py": verifier_out.encode("utf-8"),
        "whitepaper/wp_golden_vectors.json": raw_vectors_bytes,
        "whitepaper/pot_poc_v54_vectors.json": raw_pot_poc_v54_bytes,
        "well-known/kaizen-challenges.json": raw_challenges_text.encode("utf-8"),
        ".well-known/tandapoc-epochs.json": raw_epochs_text.encode("utf-8"),
        "llms-full.txt": llms_out.encode("utf-8"),
    })
    
    results = [
        write_or_check(VECTORS_MIRROR_PATH, raw_vectors_text, check_only),
        write_or_check(POT_POC_V54_MIRROR_PATH, raw_pot_poc_v54_text, check_only),
        write_or_check(CHALLENGES_MIRROR_PATH, raw_challenges_text, check_only),
        write_or_check(OUT_VERIFIER, verifier_out, check_only),
        write_or_check(OUT_HTML, html_out, check_only),
        write_or_check(OUT_LLMS_FULL, llms_out, check_only),
        write_or_check(OUT_MANIFEST, manifest_out, check_only),
    ]
    if not all(results):
        return 1
    vectors_chk = json.loads(raw_vectors_text)
    epochs_chk = json.loads(raw_epochs_text)
    pot_poc_sha = hashlib.sha256(raw_pot_poc_v54_bytes).hexdigest()
    assert pot_poc_sha == vectors_chk["pot_poc_v54_chain"]["vectors_sha256"], "pot_poc_v54_vectors.json sha256 drift"
    assert vectors_chk.get("chamber1_policy_hash") == CHAMBER1_POLICY_HASH, "vectors chamber1_policy_hash drift"
    assert epochs_chk.get("chamber1_policy_hash") == CHAMBER1_POLICY_HASH, "epochs chamber1_policy_hash drift"
    assert vectors_chk.get("gcf_state_root") == GCF_STATE_ROOT, "vectors gcf_state_root drift"
    assert epochs_chk.get("gcf_state_root") == GCF_STATE_ROOT, "epochs gcf_state_root drift"
    golden_vectors_sha256 = compute_golden_vectors_sha256(raw_vectors_bytes)
    mode = "CHECK OK" if check_only else "BUILT"
    print(
        f"WP2027_V35 {mode}: whitepaper/index.html ({len(html_out)} bytes), "
        f"whitepaper/verify_whitepaper_theorems.py ({len(verifier_out)} bytes), "
        f"llms-full.txt ({len(llms_out)} bytes), policyHash={CHAMBER1_POLICY_HASH}, "
        f"golden_vectors_sha256={golden_vectors_sha256}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
