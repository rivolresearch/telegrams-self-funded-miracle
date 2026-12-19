#!/usr/bin/env python3
"""
Generate SHA256SUMS.txt covering all immutable Episode 2 repository artifacts
(sha256sum -c compatible format, sorted POSIX relative paths).

Sealed scope:
  - Root docs & metadata: LICENSE, METHODOLOGY.md, README.md, RECEIPTS.md, requirements.txt
  - All CSV datasets under data/onchain/ and data/offchain/
  - All Python scripts under scripts/
  - All final PNG visual exhibits present under figures/ (covers, charts, receipts)

Usage:
    python scripts/build_sha256sums.py
"""
import hashlib
import pathlib
import sys

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent

ROOT_FILES = [
    "LICENSE",
    "METHODOLOGY.md",
    "README.md",
    "RECEIPTS.md",
    "requirements.txt",
]

FIGURE_GLOBS = [
    ("figures/covers", "*.png"),
    ("figures/charts", "chart_*.png"),
    ("figures/receipts", "receipt_*.png"),
]


def sha256_file(path: pathlib.Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def collect_targets() -> list[pathlib.Path]:
    targets: list[pathlib.Path] = []
    for name in ROOT_FILES:
        p = REPO_ROOT / name
        if p.is_file():
            targets.append(p)
    data_dir = REPO_ROOT / "data"
    if data_dir.is_dir():
        targets.extend(sorted(data_dir.rglob("*.csv")))
    scripts_dir = REPO_ROOT / "scripts"
    if scripts_dir.is_dir():
        targets.extend(sorted(scripts_dir.glob("*.py")))
    for sub, pat in FIGURE_GLOBS:
        d = REPO_ROOT / sub
        if d.is_dir():
            targets.extend(sorted(d.glob(pat)))
    unique = {p.relative_to(REPO_ROOT).as_posix(): p for p in targets}
    return [unique[k] for k in sorted(unique.keys())]


def main() -> int:
    targets = collect_targets()
    lines = []
    for p in targets:
        rel = p.relative_to(REPO_ROOT).as_posix()
        lines.append(f"{sha256_file(p)}  {rel}")
    out = REPO_ROOT / "SHA256SUMS.txt"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print(f"Wrote {out.name} with {len(lines)} SHA-256 entries.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
