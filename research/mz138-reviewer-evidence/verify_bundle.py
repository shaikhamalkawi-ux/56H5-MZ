"""Verify the copied public payloads; optionally replay the published synthetic test."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--synthetic", action="store_true")
    args = parser.parse_args()
    manifest = json.loads((ROOT / "PUBLIC_PAYLOAD_MANIFEST.json").read_text())
    failures = []
    for name, item in sorted(manifest.items()):
        path = ROOT / name
        if not path.is_file():
            failures.append(name + ": missing")
            continue
        data = path.read_bytes()
        if len(data) != item["bytes"] or hashlib.sha256(data).hexdigest() != item["sha256"]:
            failures.append(name + ": size or SHA-256 mismatch")
    if failures:
        raise SystemExit("\n".join(failures))
    print(f"Public payload verification: {len(manifest)}/{len(manifest)} PASS")
    if args.synthetic:
        with tempfile.TemporaryDirectory() as directory:
            stage = Path(directory)
            for name in ("replay_margin_radial.py", "synthetic_check.py"):
                shutil.copy2(ROOT / "margin_radial" / name, stage / name)
            subprocess.run([sys.executable, str(stage / "synthetic_check.py")], check=True)
            actual = json.loads((stage / "synthetic_QA.json").read_text())
            expected = json.loads((ROOT / "margin_radial" / "synthetic_QA.json").read_text())
            if actual != expected:
                raise SystemExit("Synthetic result differs from published receipt")
            print("Synthetic receipt matches: PASS")
    print("No raw acquisition or independent measurement validation is implied.")

if __name__ == "__main__":
    main()
