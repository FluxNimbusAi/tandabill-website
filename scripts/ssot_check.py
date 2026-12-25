#!/usr/bin/env python3
"""SSOT parity check — single source scripts/ssot.json, fail-closed.
Checks: banned terms (allowlist-aware incl. present-tense fee strings), retired miniapp ids, user-visible band-cap drift (enforced, was docstring-only).
Runs in CI (ssot-parity.yml) and the live-copy cron. No network, no deps."""
import json, os, re, sys, pathlib, unicodedata

ROOT = pathlib.Path(os.environ.get("SSOT_ROOT") or pathlib.Path(__file__).resolve().parent.parent)
SSOT = json.loads((ROOT / "scripts" / "ssot.json").read_text(encoding="utf-8"))
TEXT_GLOBS = (".html", ".js", ".ts", ".tsx", ".json", ".md", ".yml", ".mjs", ".txt")  # suffixes, not fnmatch patterns (Windows-suffix compare bug class)
SKIP_DIRS = {".git", "node_modules", ".next", "build", "scripts"}  # dist/ deliberately NOT skipped (Harley P1: shipped tree must be scanned)

def is_allowed(text: str, pos: int, end: int, sents: list[re.Pattern]) -> bool:
    for lo in range(max(0, pos - 160), pos):
        if text[lo] in '.!?"<>':
            start = lo
            break
    else:
        start = max(0, pos - 160)
    window = text[start:min(len(text), end + 160)].lower()
    return any(p.search(window) for p in sents)

def match_term(text: str, term: str):
    """Literal case-insensitive match (ASCII): CJK/accented terms like 12¢ and uppercase
    $WLD must both hit without casefold breaking non-ASCII — ASCII-only fold."""
    ascii_fold = text.lower()  # Python str.lower is ASCII-only for A-Z, preserves CJK/¢
    t = term.lower()
    start = 0
    while True:
        i = ascii_fold.find(t, start)
        if i < 0:
            return
        yield i
        start = i + 1


def check_truncation_and_byte_floors(root: pathlib.Path):
    """Enforce truncation markers and byte floors."""
    violations = []
    
    # 1. Truncation token scan (dynamically constructed to avoid self-scan)
    # We look for the literal string "[t]runcated" but construct it so we don't match this line
    trunc_token = "[" + "trunc" + "ated]"
    
    # Define files to check based on SSOT min_asset_bytes
    ssot_data = json.loads((root / "scripts" / "ssot.json").read_text(encoding="utf-8"))
    min_bytes_map = ssot_data.get("min_asset_bytes", {})
    allowlist = ssot_data.get("size_shrink_allowlist", [])
    
    for rel_path, min_size in min_bytes_map.items():
        fpath = root / rel_path
        if not fpath.is_file():
            continue
            
        try:
            text = fpath.read_text(encoding="utf-8", errors="ignore")
            
            # Check truncation token (excluding this script itself)
            if rel_path != "scripts/ssot_check.py" and trunc_token in text:
                violations.append(f"{rel_path}: contains forbidden truncation marker '{trunc_token}'")
                
            # Check byte floor
            actual_size = fpath.stat().st_size
            if actual_size < min_size:
                violations.append(f"{rel_path}: size {actual_size} below minimum {min_size}")
                
        except Exception as e:
            violations.append(f"{rel_path}: error checking floors ({e})")
            
    # 2. Shrink detection (>15% single-commit shrink vs HEAD~1)
    # This requires git access; we'll implement a simplified check here or rely on CI for full history.
    # For local script execution, we can only warn if files are missing or too small.
    
    return violations


def main() -> int:
    banned = SSOT["banned_terms"]
    sents = [re.compile(p, re.I) for p in SSOT["allowlist_patterns"]]
    path_allow = [p for p in SSOT["allowlist_patterns"] if "/" in p and not p.startswith("streak")]
    retired = SSOT.get("retired_miniapp_ids", [])
    live_id = SSOT["miniapp_id"]
    violations = []
    for f in ROOT.rglob("*"):
        if not f.is_file() or f.suffix not in TEXT_GLOBS:
            continue
        rel = f.relative_to(ROOT).as_posix()
        if any(d in f.parts for d in SKIP_DIRS):
            continue
        try:
            text = f.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        if any(a.strip("/") in rel for a in path_allow if "/" in a and "." not in a):
            continue  # archive paths (e.g. bridge/) exempt wholesale
        for term in banned:
            for i in match_term(text, term):
                if not is_allowed(text, i, i + len(term), sents):
                    violations.append(f"{rel}: banned '{term}' @ {i}")
        for rid in retired:
            if rid in text and "retired" not in text[max(0, text.find(rid)-200):text.find(rid)].lower() \
               and "self_correction" not in text[max(0,text.find(rid)-300):text.find(rid)]:
                violations.append(f"{rel}: retired miniapp id {rid[:12]}.. without 'retired' context")
        # band-cap drift: any occurrence of a KNOWN-WRONG cap sequence is a violation
        for wrong in ("25/100/500/1000/3000", "25, 100, 500, 1000, 3000"):
            if wrong in text and "wrong" not in text[max(0,text.find(wrong)-300):text.find(wrong)+len(wrong)+100].lower():
                violations.append(f"{rel}: WRONG BiStander cap sequence '{wrong}' (canonical 25/100/300/500/500)")
        # Private Enclave IP redaction lock: block 3/10/25/60 band progression tuple in public files
        if "3/10/25/60" in text:
            violations.append(f"{rel}: REDACTED progression tuple '3/10/25/60' exposed")
        plain = re.sub(r"<[^>]+>", " ", text)
        plain = re.sub(r"\s+", " ", plain)
        tuple_pairs = (r"\b3\s*/\s*2\b", r"\b10\s*/\s*4\b", r"\b25\s*/\s*8\b", r"\b60\s*/\s*15\b")
        if all(re.search(pat, plain) for pat in tuple_pairs):
            violations.append(f"{rel}: REDACTED numeric band progression tuple (3/2, 10/4, 25/8, 60/15) exposed")
        if live_id in text:
            ids = set(re.findall(r"app_[a-f0-9]{32}", text))
            bad_ids = ids.difference({live_id}, SSOT.get("portal_anchor_ids", []), retired)
            for b in sorted(bad_ids):
                violations.append(f"{rel}: unknown miniapp id {b[:12]}.. (SSOT single-value law)")
    # Fail-closed Law S0 & zero-leak NFKC denylist (WP2027 v3.3 GTM gate)
    zero_leak_targets = [
        "whitepaper/verify_whitepaper_theorems.py",
        "whitepaper/wp_golden_vectors.json",
        "scripts/wp_golden_vectors.json",
        "scripts/wp2027_canon_sections.json",
        ".well-known/kaizen-challenges.json",
        "well-known/kaizen-challenges.json",
        ".well-known/tandapoc-epochs.json",
        "llms-full.txt",
        "docs/TANDA_WHITEPAPER_2027_GOLDEN.md",
    ]
    for hf in ROOT.rglob("*.html"):
        rel = hf.relative_to(ROOT).as_posix()
        if any(d in hf.parts for d in (".git", "node_modules", ".next", "build", "bridge", "v3-flagship")):
            continue
        if rel not in zero_leak_targets:
            zero_leak_targets.append(rel)
    def _scan_json_strings(obj, rx: re.Pattern, skip_keys: set[str]):
        if isinstance(obj, dict):
            for k, v in obj.items():
                if k in skip_keys:
                    continue
                hit = _scan_json_strings(v, rx, skip_keys)
                if hit is not None:
                    return hit
        elif isinstance(obj, list):
            for item in obj:
                hit = _scan_json_strings(item, rx, skip_keys)
                if hit is not None:
                    return hit
        elif isinstance(obj, str):
            m = rx.search(obj)
            if m:
                return m.group(0)
        return None

    denylist_patterns = [
        ("unicode_dash", re.compile(r"[\u2013\u2014]")),
        ("bot_handle", re.compile(r"@\w*Bot\b", re.I)),
        ("personal_or_internal_handle", re.compile(r"(?:(?:@|\b)d3b0m3n|\b0m3n|\bAeye|\bQwen4Max|\bTufai|\bHarley|\bIHITL|\bValorCorp)\b")),
        ("internal_infra_token", re.compile(r"(?:45u5AI|(?<!\w):8096\b|\bt_9d12[0-9a-f]*\b|\bDOC_RELAY_EXCEPTION\b|\bagent_armor_release\b|\bvpg_web3\b|\bVPG_Web3\b|\bcso_security\b|\bVPG_Visual_Design\b|\bVPG_Users\b)", re.I)),
        ("internal_drive_path", re.compile(r"(?:My\s+Drive|\b0[123]_(?:Ledger|Ethos|Comms)\b|MAILBOX\.md)", re.I)),
        ("retired_term", re.compile(r"(?:\bbistander\b|\bQuantile_0\.20\b|\bwld_x402_multiplier\b|\bPoH-unlocked\b|\bunlock(?:ed|s|ing)?\b|\bseamless(?:ly)?\b|\bdollar-WLD\b)", re.I)),
        ("part1_private_noun", re.compile(r"\b(?:enclave|enclaves|spline|splines|knot|knots)\b", re.I)),
        ("prompt_leak", re.compile(r"(?:\bnever write\b|hard-blocked by airgapped draft-only|\breputation-weighted invitations\b|\bextend trust capital\b)", re.I)),

    ]
    prose_spaced_hyphen = re.compile(r" - ")
    double_comma_rx = re.compile(r"(?:,,|,\s*;)")
    leaked_md_emphasis_rx = re.compile(r"(?:\*<em>|</em>\*)")
    for rel in sorted(set(zero_leak_targets)):
        tf = ROOT / rel
        if not tf.is_file():
            continue
        raw_t = tf.read_text(encoding="utf-8", errors="ignore")
        # For Python verifier, strip explicit # ssot-exempt-begin..# ssot-exempt-end blocks
        if rel == "whitepaper/verify_whitepaper_theorems.py":
            if "\u2013" in raw_t or "\u2014" in raw_t:
                violations.append(f"{rel}: Law S0 unicode_dash")
            scrubbed = re.sub(r"# ssot-exempt-begin.*?# ssot-exempt-end", "", raw_t, flags=re.S)
            norm_check = unicodedata.normalize("NFKC", scrubbed)
            for label, rx in denylist_patterns[1:]:
                m = rx.search(norm_check)
                if m:
                    violations.append(f"{rel}: zero-leak {label} '{m.group(0)}'")
            continue
        norm_t = unicodedata.normalize("NFKC", raw_t)
        for label, rx in denylist_patterns:
            m = rx.search(norm_t)
            if m:
                violations.append(f"{rel}: zero-leak {label} '{m.group(0)}'")
        if rel.endswith(".html"):
            stripped = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", norm_t, flags=re.S | re.I)
            if prose_spaced_hyphen.search(stripped):
                violations.append(f"{rel}: Law S0 prose spaced hyphen ' - '")
            if double_comma_rx.search(stripped):
                violations.append(f"{rel}: punctuation artifact (,, or , ;)")
            if leaked_md_emphasis_rx.search(stripped):
                violations.append(f"{rel}: leaked Markdown emphasis (*<em> or </em>*)")
        elif rel.endswith(".json"):
            try:
                parsed = json.loads(norm_t)
                hit = _scan_json_strings(parsed, double_comma_rx, {"base_js_body", "style_css"})
                if hit is not None:
                    violations.append(f"{rel}: JSON prose punctuation artifact '{hit}'")
            except json.JSONDecodeError as exc:
                violations.append(f"{rel}: invalid JSON ({exc})")
        elif rel.endswith((".md", ".txt")):
            if prose_spaced_hyphen.search(norm_t):
                violations.append(f"{rel}: Law S0 prose spaced hyphen ' - '")
            if double_comma_rx.search(norm_t):
                violations.append(f"{rel}: punctuation artifact (,, or , ;)")
    trunc_violations = check_truncation_and_byte_floors(ROOT)
    if trunc_violations:
        violations.extend(trunc_violations)

    if violations:
        print("SSOT PARITY FAIL:")
        [print("  " + v) for v in violations]
        return 1
    print("SSOT parity OK (banned terms allowlist-clean, ids single-valued, zero-leak v3.3 denylist OK)")
    return 0

if __name__ == "__main__":
    sys.exit(main())