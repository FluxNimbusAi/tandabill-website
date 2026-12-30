# -*- coding: utf-8 -*-
"""TBW-10R Rev-B extra CSS (Matte Obsidian). Pure stdlib, UTF-8 LF."""


def revb_extra_css(git_short: str = "892eda6e43bd") -> str:
    return """
/* === TBW-10R Rev-B Matte Obsidian Extra CSS === */

html, body {
  max-width: 100%;
  overflow-x: clip;
}

:root {
  --wp35-bg-deep: #070A10;
  --wp35-surface: #0F141F;
  --wp35-elevated: #131A28;
  --wp35-accent-blue: #38BDF8;
  --wp35-accent-pink: #FF2E93;
  --wp35-accent-amber: #F7931A;
}

/* Lens bar (2x2 mobile / 1x4 desktop) */
.wp35-lens-bar {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 8px;
  padding: 8px;
}
@media (min-width: 640px) {
  .wp35-lens-bar {
    grid-template-columns: repeat(4, 1fr);
  }
}

.wp35-lens-btn {
  min-height: 48px;
  background: var(--wp35-elevated);
  color: #E2E8F0;
  border: 1px solid rgba(56, 189, 248, 0.2);
  border-radius: 8px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.2s ease;
}
@media (min-width: 640px) {
  .wp35-lens-btn { min-height: 44px; }
}

.wp35-lens-btn[aria-pressed="true"] {
  background: var(--wp35-accent-blue);
  color: var(--wp35-bg-deep);
  border-color: var(--wp35-accent-blue);
}

.wp35-lens-note {
  display: block;
  font-size: 0.875rem;
  color: #94A3B8;
  padding: 8px 12px;
  background: rgba(15, 20, 31, 0.6);
  border-left: 3px solid var(--wp35-accent-blue);
  border-radius: 8px;
  margin: 12px 0;
}

/* Reader lens visibility toggles */
@media screen {
main[data-reader-lens="human"] [data-lens-only="builder"],
main[data-reader-lens="human"] [data-lens-only="academic"] {
  display: none;
}
main[data-reader-lens="builder"] [data-lens-hide="builder"] {
  display: none;
}
}

/* Utility strip / pills */
.wp35-utility-strip {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  padding: 12px;
  background: var(--wp35-surface);
  border-radius: 12px;
}
.wp35-util-pill {
  min-height: 48px;
  padding: 8px 16px;
  background: var(--wp35-elevated);
  color: #CBD5E1;
  border: 1px solid rgba(203, 213, 225, 0.1);
  border-radius: 999px;
  font-size: 0.875rem;
  cursor: pointer;
  transition: all 0.2s ease;
}
@media (min-width: 640px) {
  .wp35-util-pill { min-height: 44px; }
}
.wp35-util-pill:hover {
  border-color: var(--wp35-accent-blue);
  color: var(--wp35-accent-blue);
}

/* Citation drawer (hash-safe, close controls) */
.wp35-cite-drawer {
  position: fixed;
  bottom: 0;
  left: 0;
  right: 0;
  max-height: 72vh;
  overflow-y: auto;
  background: #0F141F;
  border-top: 1px solid rgba(56, 189, 248, 0.42);
  box-shadow: 0 -16px 40px rgba(0, 0, 0, 0.72);
  padding: 16px;
  visibility: hidden;
  pointer-events: none;
  transform: translateY(105%);
  transition: transform 0.3s ease, visibility 0.3s ease;
  z-index: 1000;
}
.wp35-cite-drawer[open] {
  visibility: visible;
  pointer-events: auto;
  transform: translateY(0);
}
@media (min-width: 768px) {
  .wp35-cite-drawer { padding: 18px 24px; }
}
.wp35-cite-summary {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  max-width: 960px;
  margin: 0 auto;
  cursor: pointer;
  font-weight: 700;
  color: #38BDF8;
}
.wp35-cite-content {
  max-width: 960px;
  margin: 0 auto;
}
.wp35-cite-close-x {
  min-height: 44px;
  min-width: 44px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  background: #131A28;
  padding: 0 12px;
  color: #E2E8F0;
  border: 1px solid rgba(148, 163, 184, 0.28);
  border-radius: 6px;
  font-weight: 600;
  cursor: pointer;
}
.wp35-cite-close-x:hover {
  border-color: #38BDF8;
  color: #38BDF8;
}
.wp35-cite-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  max-width: 960px;
  margin: 0 auto;
}
.wp35-cite-btn {
  min-height: 42px;
  padding: 8px 16px;
  border-radius: 6px;
  background: #131A28;
  color: #E2E8F0;
  border: 1px solid rgba(148, 163, 184, 0.28);
  font-weight: 600;
  cursor: pointer;
}
.wp35-cite-btn:hover {
  border-color: #38BDF8;
  color: #38BDF8;
}
.wp35-cite-btn[data-copied="true"] {
  border-color: #38BDF8;
  color: #38BDF8;
}

/* Chamber grid */
.wp35-chamber-grid {
  display: grid;
  grid-template-columns: 1fr;
  gap: 16px;
  padding: 16px 0;
}
@media (min-width: 768px) {
  .wp35-chamber-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}

/* SVG cards */
.wp35-svg-card {
  width: 100%;
  margin: 24px 0;
  background: var(--wp35-surface);
  border-radius: 12px;
  overflow: hidden;
}
.wp35-svg-card figcaption {
  padding: 12px 16px;
  font-size: 0.875rem;
  color: #94A3B8;
  border-top: 1px solid rgba(148, 163, 184, 0.1);
}

/* SVG screen-media fills (inline attributes win on screen; print overrides below) */
.wp35-svg-bg { fill: #0B101B; }
.wp35-svg-box { fill: #162236; stroke: #38BDF8; stroke-width: 1.75; }
.wp35-svg-ink { fill: #F1F5F9; }
.wp35-svg-muted { fill: #94A3B8; }

/* Responsive table scroll wrapper */
.wp35-table-scroll {
  width: 100%;
  max-width: 100%;
  overflow-x: auto;
  -webkit-overflow-scrolling: touch;
  padding: 0 12px 8px;
  box-sizing: border-box;
  border: 1px solid rgba(148, 163, 184, 0.16);
  border-radius: 12px;
  background: #0F141F;
  margin: 1rem 0;
}
.wp35-swipe-cue {
  display: block;
  font-size: 0.75rem;
  color: #94A3B8;
  padding: 6px 12px 0;
}
@media (min-width: 768px) {
  .wp35-swipe-cue {
    display: none;
  }
}

/* Identifier cells: wrap at spaces, keep single tokens intact (390px overflow fix) */
.wp35-nowrap { white-space:nowrap !important; }

code.wp35-id { font-family:"JetBrains Mono","SFMono-Regular",Menlo,Consolas,"Liberation Mono",ui-monospace,monospace; font-variant-numeric:tabular-nums normal; padding:0 0.08em; white-space:nowrap !important; word-break:keep-all !important; overflow-wrap:normal !important; hyphens:none !important; }
td code.wp35-id, th code.wp35-id { font-size:0.76rem; }
@media screen and (max-width:767px) { td code.wp35-id, th code.wp35-id { font-size:0.66rem !important; } }
@media print { code.wp35-id, td code.wp35-id, th code.wp35-id { font-family:"Segoe UI","Inter",Arial,Helvetica,sans-serif !important; font-weight:600 !important; font-size:8.2pt !important; letter-spacing:0.015em !important; font-variant-numeric:tabular-nums normal !important; } }
strong > code { font-weight:600 !important; }

/* Stacked mobile card tables */
@media screen and (max-width: 767px) {
  table.wp35-stack-table { display:block !important; box-sizing:border-box !important; max-width:100% !important; min-width:0 !important; width:100% !important; }
  
  table.wp35-stack-table tbody {
    display:block !important;
    box-sizing:border-box !important;
    max-width:100% !important;
  }
  table.wp35-stack-table thead {
    display: none;
  }
  table.wp35-stack-table tr {
    display: block;
    padding: 10px 12px;
    margin-bottom: 10px;
    border: 1px solid rgba(148, 163, 184, 0.18);
    border-radius: 10px;
    background: #131A28;
  }
  table.wp35-stack-table tr,
  table.wp35-stack-table td {
    box-sizing: border-box !important;
    max-width: 100% !important;
  }
  table.wp35-stack-table td {
    display: block;
  }
  table.wp35-stack-table td[data-label]::before {
    content: attr(data-label);
    display: block;
    font-size: 0.72rem;
    font-weight: 700;
    text-transform: uppercase;
    color: #38BDF8;
    margin-bottom: 2px;
  }
  table.wp35-stack-table td code {
    white-space: normal;
    word-break: keep-all;
    overflow-wrap: break-word;
  }
  table.wp35-stack-table td a {
    overflow-wrap: anywhere !important;
    word-break: break-all !important;
  }
  
}

/* Top-level code.wp35-addr42 base rule */
code.wp35-addr42 { font-family:Consolas,"JetBrains Mono",Menlo,"Liberation Mono",monospace !important; font-variant-numeric:tabular-nums normal !important; white-space:nowrap !important; word-break:normal !important; overflow-wrap:normal !important; font-size:0.72rem; }

@media screen and (max-width:767px) { code.wp35-addr42 { font-size:0.64rem !important; letter-spacing:-0.015em !important; white-space:nowrap !important; } }
@media print { code.wp35-addr42 { font-size:7.5pt !important; letter-spacing:0 !important; white-space:nowrap !important; font-variant-numeric:tabular-nums normal !important; } }

/* Top-level code block wrapping applies to all screens and print */
pre, pre > code, pre.wp27-code-box, pre.wp27-code-box code, #wp35-bibtex-code, #wp35-bibtex-code code {
  white-space: pre-wrap !important;
  overflow-wrap: anywhere !important;
  word-break: break-all !important;
  max-width: 100% !important;
}

/* Falsification Lab dark tabs, select, tools drawer */
.wp27-tab {
  background: #131A28;
  color: #F1F5F9;
  border: 1px solid rgba(148, 163, 184, 0.28);
  border-radius: 10px;
}
.wp27-tab[aria-selected="true"] {
  background: #17253B;
  color: #38BDF8;
  border: 2px solid #38BDF8;
}
.wp27-select {
  width: 100%;
  min-height: 44px;
  padding: 8px 12px;
  border-radius: 10px;
  background: #131A28;
  color: #F1F5F9;
  border: 1px solid rgba(148, 163, 184, 0.28);
  font: inherit;
}
.wp35-tools-drawer {
  background: #0F141F;
  border: 1px solid rgba(148, 163, 184, 0.18);
  border-radius: 12px;
  padding: 4px 12px;
  margin: 10px 0;
}
.wp35-tools-drawer summary {
  min-height: 44px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  cursor: pointer;
  font-size: 0.85rem;
  font-weight: 700;
  color: #CBD5E1;
}

/* Tri-Layer formula card */
.wp35-formula-card {
  background: var(--wp35-elevated);
  border-radius: 12px;
  overflow: hidden;
  margin: 16px 0;
}
.wp35-eq-head {
  padding: 12px 16px;
  background: rgba(56, 189, 248, 0.08);
  border-bottom: 1px solid rgba(56, 189, 248, 0.15);
  font-weight: 600;
  color: var(--wp35-accent-blue);
}
.wp35-eq-body {
  padding: 16px;
  overflow-x: auto;
  font-family: 'Cambria Math', 'STIX Two Math', Georgia, serif;
  font-size: 1.06rem;
  color: #F1F5F9;
  line-height: 1.65;
}
.wp35-eq-body var {
  font-style: normal;
  font-weight: 600;
}
.wp35-sqrt {
  display: inline-flex;
  align-items: baseline;
  white-space: nowrap;
}
.wp35-radicand {
  border-top: 1.5px solid currentColor;
  padding: 0 3px;
}
.wp35-eq-foot {
  padding: 12px 16px;
  background: rgba(15, 20, 31, 0.4);
  border-top: 1px solid rgba(148, 163, 184, 0.1);
  font-size: 0.875rem;
}
.wp35-verify-chip {
  display: inline-flex;
  align-items: center;
  min-height: 34px;
  padding: 6px 14px;
  border-radius: 999px;
  background: #131A28;
  border: 1px solid rgba(56, 189, 248, 0.35);
  color: #38BDF8;
  font-size: 0.75rem;
  font-weight: 700;
  text-decoration: none;
}
.wp35-kzn-chip {
  display: inline-block;
  padding: 4px 12px;
  background: rgba(255, 46, 147, 0.15);
  color: var(--wp35-accent-pink);
  border-radius: 999px;
  font-size: 0.75rem;
  font-weight: 600;
}

/* Ramp section */
.wp35-ramp { display:block; padding:24px 0; }
.ramp-cards { display:grid; grid-template-columns:1fr; gap:16px; margin-top:12px; }
@media (min-width:900px) { .ramp-cards { grid-template-columns:repeat(3,minmax(0,1fr)); } }
.ramp-card { background:#0F141F; border:1px solid rgba(56,189,248,0.2); border-radius:12px; padding:16px; display:flex; flex-direction:column; justify-content:space-between; gap:12px; }
.ramp-links { display:flex; flex-wrap:wrap; gap:8px; }

.wp35-cta-pink {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-height: 48px;
  padding: 12px 24px;
  background: var(--wp35-accent-pink);
  color: var(--wp35-bg-deep);
  border: none;
  border-radius: 8px;
  font-weight: 700;
  text-decoration: none;
  cursor: pointer;
  transition: all 0.2s ease;
}
.wp35-cta-pink:hover {
  background: #E02682;
  transform: translateY(-2px);
}

.wp35-cta-blue {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-height: 48px;
  padding: 12px 24px;
  background: transparent;
  color: var(--wp35-accent-blue);
  border: 2px solid var(--wp35-accent-blue);
  border-radius: 8px;
  font-weight: 700;
  text-decoration: none;
  cursor: pointer;
  transition: all 0.2s ease;
}
.wp35-cta-blue:hover {
  background: rgba(56, 189, 248, 0.1);
  transform: translateY(-2px);
}

/* T-anchor scroll margin */
section, h2, h3, [id^="T"] {
  scroll-margin-top: 112px;
}

.wp35-t-anchors {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  padding: 16px 0;
}
.wp35-t-anchors a {
  padding: 6px 12px;
  background: var(--wp35-elevated);
  color: #CBD5E1;
  border-radius: 6px;
  font-size: 0.875rem;
  text-decoration: none;
  transition: all 0.2s ease;
}
.wp35-t-anchors a:hover {
  background: var(--wp35-accent-blue);
  color: var(--wp35-bg-deep);
}

/* Print stamp (hidden by default, shown in print) */
.wp35-print-stamp {
  display: none;
}

/* Typography and Code Styles */
:not(pre) > code:not(.wp35-id):not(.wp35-addr42):not(.wp35-hash64):not(.wp35-hex64):not(.wp27-cmd) { font-family:"JetBrains Mono","SFMono-Regular",Menlo,Consolas,"Liberation Mono",ui-monospace,monospace; font-variant-numeric:tabular-nums normal; white-space:normal !important; word-break:normal !important; overflow-wrap:break-word !important; }

code.wp35-hash64, code.wp35-hex64 { white-space:pre-wrap !important; word-break:break-all !important; overflow-wrap:anywhere !important; font-variant-numeric:tabular-nums normal; }
@media print { code.wp35-hash64, code.wp35-hex64 { font-size:6.8pt !important; } }

/* === W3C PRINT STYLES === */
@page {
  size: letter;
  margin: 14mm 16mm 15mm 16mm;
  @top-left {
    content: "TANDA Protocol Whitepaper v3.6.1";
    font-family: Arial, Helvetica, sans-serif;
    font-size: 7.5pt;
    color: #475569;
  }
  @top-right {
    content: "__GIT_SHORT__ · Unified Monograph Edition";
    font-size: 7.5pt;
    color: #475569;
    font-family: ui-monospace, Menlo, monospace;
  }
  @bottom-left {
    content: "FluxNimbusAi Research · Non-Custodial Engineering Specification";
    font-family: Arial, Helvetica, sans-serif;
    font-size: 7.5pt;
    color: #475569;
  }
  @bottom-right {
    content: "Page " counter(page) " of " counter(pages);
    font-family: Arial, Helvetica, sans-serif;
    font-size: 7.5pt;
    font-weight: 600;
    color: #0f172a;
  }
}

@page :first {
  margin-top: 16mm;
  @top-left { content: none; }
  @top-right { content: none; }
}

@media print {
  :root { background: #ffffff !important; }
  [data-i18n="wp_locale_notice"] { display: none !important; }
  .wp27-cmd, #wp27-verify-cmd { white-space: pre-wrap !important; overflow-wrap: anywhere !important; word-break: break-all !important; }
  #wp35-bibtex-code, #wp35-bibtex-code code { background: #f8fafc !important; color: #0f172a !important; border: 1px solid #cbd5e1 !important; }

  th { font-size:inherit !important; letter-spacing:0.01em !important; }
  
  table.wp35-contracts-table { table-layout:fixed !important; width:100% !important; min-width:0 !important; }
  table.wp35-contracts-table th:nth-child(1), table.wp35-contracts-table td:nth-child(1) { width:20%; }
  table.wp35-contracts-table th:nth-child(2), table.wp35-contracts-table td:nth-child(2) { width:48%; }
  table.wp35-contracts-table th:nth-child(3), table.wp35-contracts-table td:nth-child(3) { width:32%; }
  table.wp35-contracts-table td:nth-child(2) { white-space:nowrap !important; }
  table.wp35-contracts-table td:first-child code.wp35-id { font-size:7.0pt !important; white-space:normal !important; overflow-wrap:anywhere !important; word-break:break-word !important; }
  
  table.wp35-regime-table { table-layout:fixed !important; width:98.5% !important; min-width:0 !important; font-size:6.4pt !important; line-height:1.24 !important; }
  table.wp35-regime-table th, table.wp35-regime-table td { padding:2px 3px !important; word-break:normal !important; overflow-wrap:anywhere !important; }
  table.wp35-regime-table th code, table.wp35-regime-table td code { font-size:6.0pt !important; white-space:normal !important; word-break:normal !important; overflow-wrap:anywhere !important; }
  table.wp35-regime-table th:nth-child(1), table.wp35-regime-table td:nth-child(1) { width:19.5%; }
  table.wp35-regime-table th:nth-child(2), table.wp35-regime-table td:nth-child(2) { width:7.5%; }
  table.wp35-regime-table th:nth-child(3), table.wp35-regime-table td:nth-child(3) { width:7.5%; }
  table.wp35-regime-table th:nth-child(4), table.wp35-regime-table td:nth-child(4) { width:7.5%; }
  table.wp35-regime-table th:nth-child(5), table.wp35-regime-table td:nth-child(5) { width:7.5%; }
  table.wp35-regime-table th:nth-child(6), table.wp35-regime-table td:nth-child(6) { width:12.5%; }
  table.wp35-regime-table th:nth-child(7), table.wp35-regime-table td:nth-child(7) { width:13.5%; }
  table.wp35-regime-table th:nth-child(8), table.wp35-regime-table td:nth-child(8) { width:11%; }
  table.wp35-regime-table th:nth-child(9), table.wp35-regime-table td:nth-child(9) { width:13.5%; }
  table.wp35-regime-table th { overflow-wrap:normal !important; word-break:normal !important; font-size:6.0pt !important; }
  
  html, body {
    background: #ffffff !important;
    color: #0f172a !important;
    font-size: 8.6pt !important;
    line-height: 1.32 !important;
    margin: 0 !important;
    padding: 0 !important;
  }

  section { padding: 0.42rem 0 !important; }
  .wp27-band { padding: 8px 10px !important; margin: 7px 0 !important; }
  .wp35-formula-card { margin: 8px 0 !important; }
  .wp35-eq-head, .wp35-eq-foot { padding: 6px 10px !important; }
  .wp35-eq-body { padding: 8px 10px !important; }
  h2 { margin: 9px 0 4px !important; }
  h3 { margin: 6px 0 3px !important; }
  p { margin: 3px 0 !important; }

  header, footer, nav, aside, dialog, button, .skip-link, .breadcrumb, .toc, .toc-drawer, .hero-ctas, .phase-bar, .wp35-sidebar, .wp35-mobile-bar, .wp35-mobile-toc, #wp35-lens-bar, .wp35-lens-bar, #wp35-lens-status, .wp35-lens-note, .wp35-tools-drawer, #wp35-utility-strip, .wp35-utility-strip, .wp35-swipe-cue, .wp35-verify-chip, .wp35-kzn-chip, .wp35-t-anchors, .wp27-tabs, .wp27-cluster-bar, .wp27-controls, .wp27-cmd-row, .wp27-btn, .wp27-links, input[type="range"], select, .visually-hidden {
    display: none !important;
  }

  #wp35-cite-drawer, .wp35-cite-drawer {
    position: static !important;
    inset: auto !important;
    transform: none !important;
    max-height: none !important;
    overflow: visible !important;
    display: block !important;
    visibility: visible !important;
    pointer-events: auto !important;
    background: #f8fafc !important;
    border: 1px solid #94a3b8 !important;
    border-top: 2px solid #0f172a !important;
    padding: 10px 12px !important;
    margin-top: 14px !important;
    break-inside: avoid !important;
  }

  #wp35-cite-drawer > summary, #wp35-cite-drawer > .wp35-cite-content {
    display: block !important;
    color: #0f172a !important;
  }

  .wp35-cite-close-x, .wp35-cite-actions, .wp35-cite-btn {
    display: none !important;
  }

  .wp35-shell, .wp35-reader, main, article, section {
    display: block !important;
    width: 100% !important;
    max-width: 100% !important;
    background: #ffffff !important;
    color: #0f172a !important;
  }

  .wp35-ramp {
    display: block !important;
  }

  table, table.wp35-stack-table, table.wp35-notation-table {
    display: table !important;
    width: 100% !important;
    border-collapse: collapse !important;
    font-size: 7.6pt !important;
  }

  thead { display: table-header-group !important; }
  tbody { display: table-row-group !important; }
  tr { display: table-row !important; break-inside: avoid !important; }
  th, td { display: table-cell !important; border: 1px solid #94a3b8 !important; padding: 3px 5px !important; color: #0f172a !important; }

  table.wp35-stack-table td[data-label]::before {
    content: none !important;
    display: none !important;
  }

  .wp35-eq-body, .wp35-eq-body var, h1, h2, h3, h4, a { color: #0f172a !important; }
  .wp35-svg-bg { fill: #ffffff !important; }
  .wp35-svg-box { fill: #f8fafc !important; stroke: #475569 !important; }
  .wp35-svg-ink { fill: #0f172a !important; }
  .wp35-svg-muted { fill: #334155 !important; }

  :not(pre) > code:not(.wp35-id):not(.wp35-addr42):not(.wp35-hash64):not(.wp35-hex64):not(.wp27-cmd) {
    white-space: normal !important;
    word-break: normal !important;
    overflow-wrap: break-word !important;
    font-variant-numeric:tabular-nums normal !important;
  }

  pre, pre > code, pre.wp27-code-box, pre.wp27-code-box > code, #wp35-bibtex-code, #wp35-bibtex-code > code {
    white-space: pre-wrap !important;
    overflow-wrap: anywhere !important;
    word-break: break-word !important;
    max-width: 100% !important;
  }

  .wp35-formula-card, .wp35-svg-card, .wp35-table-scroll, .wp35-callout-evo,
  .chamber-panel, .ramp-card, .wp27-band, .wp27-card, .wp27-well, .wp27-stat, .wp27-safe {
    background: #ffffff !important;
    color: #0f172a !important;
    border: 1px solid #cbd5e1 !important;
    box-shadow: none !important;
  }

  /* Print light-paper table & Era card fix */
  .tbl-wrap, table, tbody, tr, td, .thesis-4era, .thesis-era, .wp27-hierarchy-bar .wp27-pill {
    background: #ffffff !important;
    color: #0f172a !important;
    border-color: #cbd5e1 !important;
    box-shadow: none !important;
  }

  thead, th {
    background: #f1f5f9 !important;
    color: #0f172a !important;
    border: 1px solid #94a3b8 !important;
  }

  #lab-curve-svg rect {
    fill: #f8fafc !important;
    stroke: #cbd5e1 !important;
  }

  .wp35-formula-card, .wp35-svg-card {
    break-inside: avoid !important;
  }

  .wp35-eq-head, .wp35-eq-foot, .wp35-eq-takeaway, .wp35-svg-card figcaption,
  .card-header, .math-display, .plain-english {
    background: #f8fafc !important;
    color: #0f172a !important;
    border-color: #cbd5e1 !important;
  }

  p, li, span, div, figcaption, small, strong, em, math, mrow, msub, msup,
  mfrac, mi, mn, mo, mtext, .wp27-sub, .wp27-val, .wp27-label, .wp27-kicker,
  .wp27-pill, .wp35-eq-id, .wp35-eq-title {
    color: #0f172a !important;
  }
}

/* Screen min-width:768px table rules */
@media screen and (min-width:768px) {
  table.wp35-contracts-table { width:100% !important; min-width:0 !important; table-layout:fixed !important; }
  table.wp35-contracts-table th:nth-child(1), table.wp35-contracts-table td:nth-child(1) { width:20%; }
  table.wp35-contracts-table th:nth-child(2), table.wp35-contracts-table td:nth-child(2) { width:48%; }
  table.wp35-contracts-table th:nth-child(3), table.wp35-contracts-table td:nth-child(3) { width:32%; }
  table.wp35-contracts-table td:first-child code.wp35-id { font-size:7.0pt !important; white-space:normal !important; overflow-wrap:anywhere !important; word-break:break-word !important; }
  
  table.wp35-regime-table { width:100% !important; min-width:0 !important; table-layout:fixed !important; font-size:0.68rem !important; }
  table.wp35-regime-table th, table.wp35-regime-table td { padding:3px 3px !important; overflow-wrap:anywhere !important; word-break:normal !important; }
  table.wp35-regime-table th code, table.wp35-regime-table td code { font-size:0.64rem !important; white-space:normal !important; overflow-wrap:anywhere !important; word-break:normal !important; }
  table.wp35-regime-table th:nth-child(1), table.wp35-regime-table td:nth-child(1) { width:19.5%; }
  table.wp35-regime-table th:nth-child(2), table.wp35-regime-table td:nth-child(2) { width:7.5%; }
  table.wp35-regime-table th:nth-child(3), table.wp35-regime-table td:nth-child(3) { width:7.5%; }
  table.wp35-regime-table th:nth-child(4), table.wp35-regime-table td:nth-child(4) { width:7.5%; }
  table.wp35-regime-table th:nth-child(5), table.wp35-regime-table td:nth-child(5) { width:7.5%; }
  table.wp35-regime-table th:nth-child(6), table.wp35-regime-table td:nth-child(6) { width:12.5%; }
  table.wp35-regime-table th:nth-child(7), table.wp35-regime-table td:nth-child(7) { width:13.5%; }
  table.wp35-regime-table th:nth-child(8), table.wp35-regime-table td:nth-child(8) { width:11%; }
  table.wp35-regime-table th:nth-child(9), table.wp35-regime-table td:nth-child(9) { width:13.5%; }
  table.wp35-regime-table th { font-size:0.62rem !important; overflow-wrap:normal !important; }
}



/* === TBW WP35-REV-D Additional Styles === */
.wp27-row > .wp27-pill { display:block; margin-bottom:0.22rem; }
.wp35-print-only { display:none; }
@media print { 
  .wp27-screen-only { display:none !important; }
  .wp35-print-only { display:block !important; }
  .wp35-lab-print-caption { font-size:8.0pt !important; font-style:italic !important; color:#334155 !important; margin:4px 0 8px !important; padding:4px 8px !important; border-left:2px solid #475569 !important; background:#f8fafc !important; }
}
.wp35-dollar { font-style:normal !important; font-family:Arial,Helvetica,sans-serif !important; font-weight:700; padding-right:0.03em; }

@media print { html,body,h1,h2,h3,h4,.wp35-apa-cite { font-family:Arial,Helvetica,"Liberation Sans",sans-serif !important; } }

/* === TBW WP36 v3.6 Print & Math Typography (Newton Section 2.1 + Card WP36-3A) === */
.wp35-inline-math { font-family:'Cambria Math','STIX Two Math',Georgia,serif; font-style:normal; padding:0 0.04em; white-space:nowrap; }
.wp35-inline-math var { font-style:italic; font-weight:600; }
.wp35-sum { display:inline-flex; align-items:baseline; gap:1px; white-space:nowrap; }
.wp35-sum-sym { font-size:1.18em; font-weight:700; }
.wp35-alg, .wp36-algo-card { background:#0F141F; border:1px solid rgba(56,189,248,0.28); border-top:2.5px solid #38BDF8; border-bottom:1.5px solid rgba(56,189,248,0.45); border-radius:10px; padding:10px 14px; margin:12px 0; font-size:0.84rem; line-height:1.42; color:#E2E8F0; }
.wp35-alg-cap { font-weight:700; color:#F8FAFC; border-bottom:1px solid rgba(148,163,184,0.22); padding-bottom:5px; margin-bottom:6px; font-size:0.86rem; }
.wp35-alg-cap span { color:#38BDF8; font-family:ui-monospace,Consolas,monospace; margin-right:6px; }
.wp35-alg-io { font-size:0.79rem; color:#CBD5E1; margin:2px 0 6px; }
.wp35-alg ol { margin:0; padding-left:1.45rem; display:grid; gap:2px; }
.wp35-alg li { color:#E2E8F0; }
.wp35-proof-box { margin-top:8px; padding:8px 11px; background:rgba(7,10,16,0.65); border-left:2.5px solid #38BDF8; border-radius:6px; font-size:0.80rem; line-height:1.38; color:#CBD5E1; }
.wp36-ticker { white-space:nowrap; font-variant-ligatures:none; }
@media print {
  section { padding:0.65rem 0 !important; }
  .wp35-svg-card { margin:9px 0 !important; }
  .wp35-svg-card svg { max-height:210px !important; }
  .wp35-alg, .wp36-algo-card { background:#f8fafc !important; color:#0f172a !important; border:1px solid #94a3b8 !important; border-top:2px solid #0f172a !important; border-bottom:1.5px solid #0f172a !important; font-size:7.7pt !important; line-height:1.28 !important; padding:6px 10px !important; margin:7px 0 !important; break-inside:avoid !important; }
  .wp35-alg-cap { color:#0f172a !important; border-bottom:1px solid #94a3b8 !important; font-size:8.0pt !important; padding-bottom:3px !important; margin-bottom:4px !important; }
  .wp35-alg-io, .wp35-alg li { color:#0f172a !important; }
  .wp35-proof-box { background:#f1f5f9 !important; color:#0f172a !important; border-left:2px solid #334155 !important; font-size:7.5pt !important; line-height:1.26 !important; padding:5px 8px !important; margin-top:5px !important; }
  .wp27-label, .wp27-kicker { text-transform:none !important; }
  h2, h3, h4 { break-after:avoid !important; page-break-after:avoid !important; break-inside:avoid !important; }
  .wp27-legend, pre.wp27-code-box, #atl-output { background:#f8fafc !important; color:#0f172a !important; border:1px solid #cbd5e1 !important; }
}
/* Mobile list gutter alignment */
main ol:not(.breadcrumb ol), .wp35-reader ol, #part-3-works-cited ol, .wp27-gap-list { padding-left: 2.5rem !important; box-sizing: border-box !important; }
main ul:not(.wp27-ch-list) { padding-left: 1.75rem !important; box-sizing: border-box !important; }

/* Sticky mobile bar full-container occlusion */
@media screen and (max-width: 1023px) {
  header.site { position: relative !important; top: auto !important; }
  .wp35-mobile-bar { position: sticky !important; top: 0 !important; z-index: 60 !important; width: 100vw !important; max-width: 100vw !important; margin-left: calc(50% - 50vw) !important; margin-right: calc(50% - 50vw) !important; padding: 0 1.25rem !important; box-sizing: border-box !important; min-height: 48px !important; height: auto !important; background: #131A28 !important; border-bottom: 1px solid rgba(56, 189, 248, 0.28) !important; box-shadow: 0 -6px 0 #131A28, 0 8px 18px rgba(7, 10, 16, 0.98) !important; }
  .wp35-mobile-toc[open] .wp35-toc-list { max-height: 70vh; overflow-y: auto; background: #0F141F; padding-bottom: 12px; border-bottom: 1px solid rgba(56, 189, 248, 0.28); }
}
[id], section[id], h2[id], h3[id], li[id] { scroll-margin-top: 84px !important; }

/* Unified responsive footer grid */
.tb-site-footer { margin-top: 3rem; padding: 2rem 0 2.25rem; background: transparent !important; border: 0; border-top: 1px solid rgba(148, 163, 184, 0.14); border-radius: 0; box-shadow: none; color: #94A3B8; font-size: 0.85rem; width: 100%; box-sizing: border-box; }
.tb-foot-brand { display: flex; flex-wrap: wrap; align-items: center; gap: 6px; margin-bottom: 0.75rem; color: #94A3B8; font-size: 0.85rem; line-height: 1.4; text-align: left; }
.tb-foot-brand a { display: inline-flex; align-items: center; min-height: 44px; padding: 0 2px; border: 0; background: transparent; border-radius: 0; box-shadow: none; color: #94A3B8; font-weight: 600; text-decoration: none; }
.tb-foot-grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 2px 18px; width: 100%; max-width: none; margin: 0; }
@media screen and (min-width: 768px) { .tb-foot-grid { display: flex; flex-wrap: wrap; align-items: center; gap: 4px 24px; } }
.tb-foot-grid a { display: inline-flex; align-items: center; justify-content: flex-start; min-height: 44px; padding: 0; border: 0 !important; border-radius: 0 !important; background: transparent !important; box-shadow: none !important; color: #94A3B8; font-size: 0.85rem; font-weight: 500; text-decoration: none; text-align: left; line-height: 1.25; }
.tb-foot-grid a:hover { border: 0 !important; background: transparent !important; color: #F8FAFC; text-decoration: underline; text-underline-offset: 4px; }

/* Print card-break and narrow-card wrap fixes */
@media print {
  .wp35-theorem-card, .wp27-row, .wp27-stat, .wp27-safe, .wp27-well, .thesis-4era, .thesis-era, .ramp-card, .chamber-panel, pre, pre.wp27-code-box { break-inside: avoid !important; page-break-inside: avoid !important; }
  #two-phase-tanda-launch .wp27-well, #two-phase-tanda-launch .wp27-safe { grid-column: 1 / -1 !important; break-inside: avoid !important; page-break-inside: avoid !important; }
  .wp27-grid code.wp35-addr42, .wp27-row code.wp35-addr42, .ramp-card code.wp35-addr42, .chamber-panel code.wp35-addr42 { white-space: normal !important; overflow-wrap: anywhere !important; word-break: break-all !important; }
}

/* 4-Lens section visibility */
@media screen {
main[data-reader-lens="human"] [data-lens]:not([data-lens~="human"]),
main[data-reader-lens="builder"] [data-lens]:not([data-lens~="builder"]),
main[data-reader-lens="academic"] [data-lens]:not([data-lens~="academic"]) {
  display: none !important;
}
main[data-reader-lens="human"] [data-lens-only="builder"],
main[data-reader-lens="human"] [data-lens-only="academic"],
main[data-reader-lens="builder"] [data-lens-only="academic"],
main[data-reader-lens="academic"] [data-lens-only="human"],
main[data-reader-lens="academic"] [data-lens-only="builder"] {
  display: none !important;
}
}

/* Agent toolbar pills >=44px */
.wp35-agent-toolbar {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin: 12px 0;
}
.wp35-agent-toolbar .wp35-util-pill {
  display: inline-flex;
  align-items: center;
  min-height: 44px;
  padding: 0 16px;
  font-size: 0.9rem;
}

/* Hex overflow fix for code blocks */
@media screen {
  .wp35-card code, .wp27-row code, .wp27-row code.wp35-addr42, .ramp-card code.wp35-addr42 {
    overflow-wrap: anywhere;
    word-break: break-word;
    max-width: 100%;
  }
}


""".replace("__GIT_SHORT__", git_short)