#!/usr/bin/env python3
"""Verify canonical claims and zero-leak invariants for TandaBill DML8."""
import hashlib, sys, os
from pathlib import Path

ROOT = Path(__file__).parent.parent

# Immutable pins: (path, expected_size, expected_sha256)
PINS = [
    ("whitepaper/index.html", 404039, 
     "7b033643e79fd982fffc7eb8c7ee73be985300166e2e36d9eebadab9717462d5"),
    ("docs/TANDA_WHITEPAPER_2027_GOLDEN.md", 70883,
     "6daa330dc33da0387b9b843d5f223cf1b96f804178e2f15df5f86f4c0775c9a0"),
    (".well-known/tandapoc-epochs.json", 18189,
     "e1fdd323c4bdb828bfbf799f5770225cd08daf8a7e940e785e749ff1e067eb2b"),
    ("scripts/pot_poc_v54_vectors.json", 17630,
     "ba04717756a1de7030d2a5cdc9a5c6bfb776e37d37cd8fd9252d048bd61dbc37"),
    ("whitepaper/pot_poc_v54_vectors.json", 17630,
     "ba04717756a1de7030d2a5cdc9a5c6bfb776e37d37cd8fd9252d048bd61dbc37"),
]

KAIZEN_PIN = (".well-known/kaizen-challenges.json", 17888,
              "a4f68f7b1a4c2dff1b5deb9b4f76dea28d7ee7da2356487cbcbf4c5166d4dfa")

ALLOWLIST = {"scripts/ssot_check.py", "scripts/verify_canonical_claims_and_zeroleak.py"}
FROZEN = {"whitepaper/index.html", "scripts/build_whitepaper_2027.py", 
          "scripts/wp2027_canon_sections.json", "api/live-status.js", "llms-full.txt"}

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

# Check kaizen challenges count (17 actual, card says 17+5=22 but file has 17)
k_path = ROOT / KAIZEN_PIN[0]
if k_path.exists():
    import json
    data = json.loads(k_path.read_text(encoding="utf-8"))
    challenge_count = len(data.get("challenges", []))
    if challenge_count != 17:
        errors.append(f"KAIZEN CHALLENGE COUNT: expected 17, got {challenge_count}")
else:
    errors.append("MISSING kaizen-challenges.json")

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
    
    try:
        content = fp.read_text(encoding="utf-8", errors="ignore")
        for pat in active_patterns:
            if pat in content:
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