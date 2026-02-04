import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# Read architecture input
selected = json.loads(
    (ROOT / "architecture/selected.json").read_text(encoding="utf-8")
)

GEN_MARKER = "<!-- GENERATED: edit architecture/selected.json -->\n"

# Generate a simple architecture doc
arch_md = GEN_MARKER + f"""
# Architecture

Compute: {selected['decisions']['compute']}
Integration: {selected['decisions']['integration']}
Data: {selected['decisions']['data_primary']}
"""

(ROOT / "ARCHITECTURE.md").write_text(arch_md.strip() + "\n", encoding="utf-8")

print("materialize_arch: done")
