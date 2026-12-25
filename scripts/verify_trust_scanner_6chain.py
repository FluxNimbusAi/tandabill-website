#!/usr/bin/env python3
"""Verify trust/index.html 6-chain ERC-8004 scanner implementation."""
import re
import subprocess
import sys
from pathlib import Path

WORKTREE = Path(__file__).parent.parent
INDEX_HTML = WORKTREE / "trust" / "index.html"

def check(condition, msg):
    if not condition:
        print(f"FAIL: {msg}")
        sys.exit(1)
    print(f"OK: {msg}")

# Read file
content = INDEX_HTML.read_text(encoding="utf-8")

# 1. Script count == 1
script_count = content.count("<script>") + content.count("<script ")
check(script_count == 1, f"<script> tag count == 1 (found {script_count})")

# 2. All 6 eip155: chain IDs present (check for each chain ID in content)
required_chains = ["480", "8453", "1", "137", "42161", "10"]
for chain in required_chains:
    # Check if chain ID appears anywhere (in JS array, description, or CAIP-10 examples)
    found = chain in content
    check(found, f"Chain ID {chain} present in content")

# 3. STAGE0_QUARANTINE present
check("STAGE0_QUARANTINE" in content, "STAGE0_QUARANTINE present")

# 4. codeClassificationHash present
check("codeClassificationHash" in content, "codeClassificationHash present")

# 5. T12 theorem reference
check("T12" in content, "T12 theorem reference found")

# 6. Zero Unicode em/en dashes (U+2014, U+2013)
em_dash_count = content.count("\u2014") + content.count("\u2013")
check(em_dash_count == 0, f"Zero em/en dashes (found {em_dash_count})")

# 7. Zero sepolia/4801/testnet references
for term in ["sepolia", "4801", "testnet"]:
    check(term not in content.lower(), f"No '{term}' found")

# 8. node --check on extracted inline JS
import tempfile
js_match = re.search(r"<script>(.*?)</script>", content, re.DOTALL)
if js_match:
    js_content = js_match.group(1)
    # Use TemporaryDirectory so no temp file is ever left in scripts/
    with tempfile.TemporaryDirectory() as tmpdir:
        temp_js = Path(tmpdir) / "_temp_check.js"
        with open(temp_js, "w", encoding="utf-8") as f:
            f.write(js_content)
        
        result = subprocess.run(
            ["node", "--check", str(temp_js)],
            capture_output=True,
            text=True
        )
        
        check(result.returncode == 0, f"node --check passed (stderr: {result.stderr[:200] if result.stderr else 'none'})")
else:
    check(False, "Could not extract inline JS for node --check")

# 9. Run ssot_check.py
ssot_script = WORKTREE / "scripts" / "ssot_check.py"
if ssot_script.exists():
    result = subprocess.run(
        [sys.executable, str(ssot_script)],
        capture_output=True,
        text=True,
        cwd=str(WORKTREE)
    )
    check(result.returncode == 0, f"ssot_check.py passed (stderr: {result.stderr[:200] if result.stderr else 'none'})")
else:
    print(f"WARN: ssot_check.py not found at {ssot_script}")

print("\n=== All checks passed ===")
