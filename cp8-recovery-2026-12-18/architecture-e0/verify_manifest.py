"""Verify package files against MANIFEST.sha256."""

from pathlib import Path
import hashlib
import sys


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main() -> int:
    root = Path(__file__).resolve().parent
    manifest = root / "MANIFEST.sha256"
    failures = []

    for line in manifest.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        expected, relative = line.split("  ", 1)
        path = root / relative
        if not path.exists():
            failures.append(f"MISSING: {relative}")
            continue
        actual = sha256_file(path)
        if actual != expected:
            failures.append(f"HASH MISMATCH: {relative}")

    if failures:
        print("\n".join(failures))
        return 1

    print("PASS: all package hashes match MANIFEST.sha256")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
