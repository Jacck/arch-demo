from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
GEN_MARKER = "<!-- GENERATED: edit architecture/selected.json -->"

def fail(msg):
    print(f"[FAIL] {msg}")
    sys.exit(1)

arch = ROOT / "ARCHITECTURE.md"
if not arch.exists():
    fail("ARCHITECTURE.md missing")

if GEN_MARKER not in arch.read_text(encoding="utf-8"):
    fail("ARCHITECTURE.md was modified manually")

print("[OK] verification passed")
