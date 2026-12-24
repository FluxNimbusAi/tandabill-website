# -*- coding: utf-8 -*-
"""TBW-10R Rev-B extra CSS (Matte Obsidian). Pure stdlib, UTF-8 LF."""


def revb_extra_css() -> str:
    return """
/* === TBW-10R Rev-B Matte Obsidian Extra CSS === */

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
  font-size: 0.875rem;
  color: #94A3B8;
  padding: 8px 12px;
  background: rgba(15, 20, 31, 0.6);
  border-left: 3px solid var(--wp35-accent-blue);
  margin: 12px 0;
}

/* Reader lens visibility toggles */
main[data-reader-lens="human"] [data-lens-only="builder"],
main[data-reader-lens="human"] [data-lens-only="academic"] {
  display: none;
}
main[data-reader-lens="builder"] [data-lens-hide="builder"] {
  display: none;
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

/* Citation drawer */
.wp35-cite-drawer {
  position: fixed;
  bottom: 0;
  left: 0;
  right: 0;
  max-height: 60vh;
  overflow-y: auto;
  background: var(--wp35-surface);
  border-top: 2px solid var(--wp35-accent-blue);
  padding: 16px;
  transform: translateY(100%);
  transition: transform 0.3s ease;
  z-index: 1000;
}
.wp35-cite-drawer[open] {
  transform: translateY(0);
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
  font-family: 'Courier New', monospace;
  line-height: 1.6;
}
.wp35-eq-foot {
  padding: 12px 16px;
  background: rgba(15, 20, 31, 0.4);
  border-top: 1px solid rgba(148, 163, 184, 0.1);
  font-size: 0.875rem;
}
.wp35-verify-chip {
  display: inline-block;
  padding: 4px 12px;
  background: rgba(247, 147, 26, 0.15);
  color: var(--wp35-accent-amber);
  border-radius: 999px;
  font-size: 0.75rem;
  font-weight: 600;
  margin-right: 8px;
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
.wp35-ramp {
  display: grid;
  grid-template-columns: 1fr;
  gap: 24px;
  padding: 24px 0;
}
@media (min-width: 900px) {
  .wp35-ramp {
    grid-template-columns: repeat(3, 1fr);
  }
}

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

/* === PRINT MEDIA === */
@media print {
  .wp35-print-stamp {
    display: block;
    padding: 16px;
    background: #fff;
    color: #000;
    font-weight: 700;
    text-align: center;
    margin-bottom: 24px;
  }

  .wp35-svg-bg { fill: #fff; }
  .wp35-svg-box { fill: #F8FAFC; stroke: #E2E8F0; }
  .wp35-svg-ink { fill: #090D16; }
  .wp35-svg-muted { fill: #334155; }

  aside,
  .mobile-bar,
  .wp35-lens-bar,
  .wp35-utility-strip,
  .wp35-ramp,
  .wp35-controls {
    display: none !important;
  }

  body {
    background: #fff;
    color: #000;
  }

  a {
    color: #000;
    text-decoration: underline;
  }
}
"""