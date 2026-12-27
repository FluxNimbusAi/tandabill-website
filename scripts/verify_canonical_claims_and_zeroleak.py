#!/usr/bin/env python3
"""Verify canonical claims and zero-leak invariants for TandaBill DML8."""
import hashlib, sys, os
from pathlib import Path

ROOT = Path(__file__).parent.parent

# Immutable pins: (path, expected_size, expected_sha256)
PINS = [
    ("whitepaper/index.html", 416843, 
     "09d20114bb30c6bfa8f1ab3984a4eab9aab12f8aebcd761ef402e101d5b4cd16"),
    ("docs/TANDA_WHITEPAPER_2027_GOLDEN.md", 71403,
     "b4001e8d8767ead76b44bbf7e97ab7bbfcc422982ae7a3d1e5fdc49e93d8c660"),
    (".well-known/tandapoc-epochs.json", 18189,
     "e1fdd323c4bdb828bfbf799f5770225cd08daf8a7e940e785e749ff1e067eb2b"),
    ("scripts/pot_poc_v54_vectors.json", 17630,
     "ba04717756a1de7030d2a5cdc9a5c6bfb776e37d37cd8fd9252d048bd61dbc37"),
    ("whitepaper/pot_poc_v54_vectors.json", 17630,
     "ba04717756a1de7030d2a5cdc9a5c6bfb776e37d37cd8fd9252d048bd61dbc37"),
]

KAIZEN_PIN_SHA = "a4f68f7b1a4c2dff1b5deb9b4f76dea28d7ee7da2356487cbcbf74d5166d4dfa"
KAIZEN_PIN_SIZE = 17888
KAIZEN_PATHS = (".well-known/kaizen-challenges.json", "well-known/kaizen-challenges.json")

ALLOWLIST = {"scripts/ssot_check.py", "scripts/verify_canonical_claims_and_zeroleak.py"}
FROZEN = {"api/live-status.js"}

def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()

errors = []

# Check immutable pins
for path, size, expected_sha in PINS:
    p = ROOT / path
    if not p.exists():
        errors.append(f"MISSING PIN: {path}")
        continue
    actual_size = p.stat().st_size
    if actual_size != size:
        errors.append(f"SIZE MISMATCH {path}: expected {size}, got {actual_size}")
    actual_sha = sha256_file(p)
    if actual_sha != expected_sha:
        errors.append(f"SHA MISMATCH {path}: expected {expected_sha[:16]}..., got {actual_sha[:16]}...")

# Kaizen challenges: pinned SHA-256 on BOTH copies, combined count must be 22 (17 + 5)
import json
for k_rel in KAIZEN_PATHS:
    k_path = ROOT / k_rel
    if not k_path.exists():
        errors.append(f"MISSING kaizen challenges file: {k_rel}")
        continue
    k_bytes = k_path.read_bytes()
    if len(k_bytes) != KAIZEN_PIN_SIZE:
        errors.append(f"KAIZEN SIZE MISMATCH {k_rel}: expected {KAIZEN_PIN_SIZE}, got {len(k_bytes)}")
    k_sha = hashlib.sha256(k_bytes).hexdigest()
    if k_sha != KAIZEN_PIN_SHA:
        errors.append(f"KAIZEN SHA MISMATCH {k_rel}: expected {KAIZEN_PIN_SHA[:16]}..., got {k_sha[:16]}...")
    k_data = json.loads(k_bytes.decode("utf-8"))
    total_challenges = len(k_data.get("challenges", [])) + len(k_data.get("constructive_starter_challenges", []))
    if total_challenges != 22:
        errors.append(f"KAIZEN CHALLENGE COUNT {k_rel}: expected 22 (challenges + constructive_starter_challenges), got {total_challenges}")

# Zero-leak scan: no dbvis or 45u5ai in tracked files outside allowlist
import subprocess
try:
    result = subprocess.run(["git", "ls-files"], capture_output=True, text=True, cwd=ROOT)
    tracked = [f.strip() for f in result.stdout.splitlines() if f.strip()]
    
    leak_patterns = ["dbvis", "45u5ai"]
    for f in tracked:
        if f in ALLOWLIST:
            continue
        fp = ROOT / f
        if not fp.is_file():
            continue
        try:
            content = fp.read_text(encoding="utf-8", errors="ignore")
            for pat in leak_patterns:
                if pat.lower() in content.lower():
                    errors.append(f"LEAK DETECTED: '{pat}' found in {f}")
        except Exception as e:
            pass
    
except Exception as e:
    errors.append(f"GIT SCAN ERROR: {e}")

# Zero active 3.6.0.tgz, APY/APR, retired Jubilee strings outside frozen files
active_patterns = ["3.6.0.tgz", "APY", "APR", "175 bps", "365d Jubilee"]
BINARY_EXT = {".png", ".jpg", ".jpeg", ".gif", ".ico", ".webp", ".woff", ".woff2", ".ttf", ".eot"}

for f in tracked:
    if f in FROZEN or f in ALLOWLIST:
        continue
    fp = ROOT / f
    if not fp.is_file():
        continue
    
    # Skip binary files
    if fp.suffix.lower() in BINARY_EXT:
        continue
    
    # Allowlist: historical "175 bps" is permitted in these files only
    ALLOWLIST_175_BPS = {"whitepaper/index.html", "scripts/wp2027_canon_sections.json"}
    
    try:
        content = fp.read_text(encoding="utf-8", errors="ignore")
        for pat in active_patterns:
            if pat in content:
                if pat == "175 bps" and str(f).replace("\\", "/") in ALLOWLIST_175_BPS:
                    continue  # allowlisted historical reference
                errors.append(f"ACTIVE RETIRED STRING: '{pat}' found in {f}")
    except Exception:
        pass

if errors:
    print("VERIFICATION FAILED:")
    for e in errors:
        print(f"  - {e}")
    sys.exit(1)
else:
    print("All canonical claims and zero-leak invariants verified.")
    sys.exit(0)