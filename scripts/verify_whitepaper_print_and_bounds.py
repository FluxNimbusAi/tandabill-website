#!/usr/bin/env python3
"""Playwright DOM bounding-box & Letter PDF verification gate for Whitepaper v3.5."""
import asyncio, re, sys
from pathlib import Path
from playwright.async_api import async_playwright
from pypdf import PdfReader

BOUNDS_JS = """
() => {
  const cw = document.documentElement.clientWidth;
  const sw = document.documentElement.scrollWidth;
  const issues = [];
  if (sw > cw + 1) issues.push(`DOC_OVERFLOW scrollWidth=${sw} clientWidth=${cw}`);
  const els = document.querySelectorAll('th, td, pre, table');
  for (const el of els) {
    const cs = getComputedStyle(el);
    if (cs.display === 'none' || cs.visibility === 'hidden') continue;
    const r = el.getBoundingClientRect();
    if (r.width === 0 || r.height === 0) continue;
    if (Math.ceil(r.right) > cw + 1) {
      issues.push(`CLIP_RIGHT ${el.tagName}.${el.className} right=${r.right.toFixed(1)} > cw=${cw} text=${(el.textContent||'').trim().slice(0,40)}`);
    }
    if (el.tagName !== 'TABLE' && el.scrollWidth > Math.ceil(r.width) + 2) {
      issues.push(`INNER_OVERFLOW ${el.tagName}.${el.className} sw=${el.scrollWidth} w=${r.width.toFixed(1)} text=${(el.textContent||'').trim().slice(0,40)}`);
    }
  }
  return { cw, sw, issues };
}
"""

async def run_gate(html_path: str, out_pdf: str) -> None:
    uri = Path(html_path).resolve().as_uri() if not html_path.startswith("http") else html_path
    failures = []
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        # 1. Screen viewports
        for vw, vh in [(360, 800), (390, 844), (1280, 900)]:
            page = await browser.new_page(viewport={"width": vw, "height": vh})
            await page.goto(uri, wait_until="load")
            await page.emulate_media(media="screen")
            res = await page.evaluate(BOUNDS_JS)
            if res["issues"]:
                failures.append(f"SCREEN {vw}x{vh}: " + "; ".join(res["issues"][:5]))
            await page.close()

        # 2. Print emulation at exact Letter printable CSS width (695x900)
        page = await browser.new_page(viewport={"width": 695, "height": 900})
        await page.goto(uri, wait_until="load")
        await page.emulate_media(media="print")
        await page.evaluate("window.dispatchEvent(new Event('beforeprint'))")
        pres = await page.evaluate(BOUNDS_JS)
        if pres["issues"]:
            failures.append("PRINT 695x900: " + "; ".join(pres["issues"][:8]))

        # Visual Fix 1: >=6px right clearance on 9-col regime table
        clearance = await page.evaluate("""() => {
            const t = document.querySelector('table.wp35-regime-table');
            if (!t) return -1;
            return document.documentElement.clientWidth-t.getBoundingClientRect().right;
        }""")
        if clearance < 6:
            failures.append(f"REGIME_CLEARANCE {clearance:.1f}px < 6px")

        # Visual Fix 2: single-line 42-char addresses inside contracts table
        bad_addrs = await page.evaluate("""() => {
            const out = [];
            for (const c of document.querySelectorAll('table.wp35-contracts-table code.wp35-addr42')) {
                if (c.getClientRects().length !== 1) out.push(c.textContent.trim());
            }
            return out;
        }""")
        if bad_addrs:
            failures.append(f"WRAPPED_ADDR42: {bad_addrs}")

        # Visual Fix 4: Lab orphaned header hidden & caption visible
        lab_state = await page.evaluate("""() => {
            const lbl = document.querySelector('#falsification-lab .wp27-screen-only');
            const cap = document.querySelector('#falsification-lab .wp35-lab-print-caption');
            return {
                lblDisp: lbl ? getComputedStyle(lbl).display : 'missing',
                capDisp: cap ? getComputedStyle(cap).display : 'missing',
            };
        }""")
        if lab_state["lblDisp"] != "none" or lab_state["capDisp"] != "block":
            failures.append(f"LAB_PRINT_STATE: {lab_state}")

        await page.pdf(
            path=out_pdf,
            format="Letter",
            print_background=True,
            prefer_css_page_size=True,
            display_header_footer=False,
        )
        await browser.close()

    # 3. Exported PDF text assertions
    reader = PdfReader(out_pdf)
    n = len(reader.pages)
    texts = [pg.extract_text() or "" for pg in reader.pages]
    full = "\n".join(texts)
    if n > 36:
        failures.append(f"PDF_PAGES {n} > 36")
    cite_pages = [i + 1 for i, t in enumerate(texts) if "Cite Whitepaper v3.5" in t]
    if cite_pages != [n]:
        failures.append(f"CITE_PAGES {cite_pages} != [{n}]")
    
    # Case-insensitive checks as requested
    full_lower = re.sub(r"\s+", " ", full).lower()
    must_have_ci = [
        "yr 50 fp buffer ($tanda)",
        "max conservation error",
        "Chamber A (Proprietary Oracle): FluxNimbusAi TandaHBS Engine",
        "Chamber B (Community Protocol): 0%-Insider Active-PoC $TANDA",
        "Representative T1 Falsification Vector",
        "FluxNimbusAi Research Collective. (2026).",
        "https://tandabill.world/whitepaper/",
    ]
    for mh in must_have_ci:
        if mh.lower() not in full_lower:
            failures.append(f"PDF_MISSING: {mh}")
            
    must_not = [
        "STANDA", "FP_APPEAL_REMEDIATI", "THEOREMS IN SELECTED CLUSTER", 
        "Part II: FluxNimbusAi Trust Engine", "never write", 
        "reputation-weighted invitations", "draft-only", "TandaBil1V2", 
        "ValueErrorfrom", "19,426,000~"
    ]
    for mn in must_not:
        if (re.search(r"\bSTANDA\b", full) if mn == "STANDA" else mn in full): # Exact match for forbidden strings usually safer, but prompt implies checking presence
            failures.append(f"PDF_FORBIDDEN: {mn}")

    if failures:
        print("REVD_GATE_FAIL:")
        for f in failures:
            print("  " + f)
        sys.exit(1)
    print(f"REVD_GATE_PASS pages={n} regime_clearance_px={clearance:.1f}")

if __name__ == "__main__":
    # CLI argument handling
    target = sys.argv[1] if len(sys.argv) > 1 else "whitepaper/index.html"
    out_pdf = sys.argv[2] if len(sys.argv) > 2 else "/tmp/whitepaper_v35_revd.pdf"
    
    asyncio.run(run_gate(target, out_pdf))
