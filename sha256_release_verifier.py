"""sha256-release-verifier: verify local files against SHA-256 digests and checksum files."""
from __future__ import annotations

import argparse
import hashlib
import hmac
import json
import os
import re
import sys

__version__ = "0.1.0"

_LINE = re.compile(r"^([0-9a-fA-F]{64}) [ *](.+)$")
_BSD = re.compile(r"^SHA256 \((.+)\) = ([0-9a-fA-F]{64})$")


def sha256_file(path: str, chunk: int = 1 << 16) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(chunk), b""):
            h.update(block)
    return h.hexdigest()


def parse_checksums(text: str) -> list[tuple[str, str]]:
    """Parse GNU (`<hex>  file`) or BSD (`SHA256 (file) = <hex>`) lines."""
    entries = []
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        m = _LINE.match(line)
        if m:
            entries.append((m.group(2), m.group(1).lower()))
            continue
        m = _BSD.match(line)
        if m:
            entries.append((m.group(1), m.group(2).lower()))
            continue
        raise ValueError(f"unrecognised checksum line: {raw!r}")
    return entries


def check_file(path: str, expected: str) -> dict:
    if not os.path.isfile(path):
        return {"file": path, "status": "MISSING", "expected": expected, "actual": None}
    actual = sha256_file(path)
    ok = hmac.compare_digest(actual, expected.lower())
    return {"file": path, "status": "OK" if ok else "MISMATCH", "expected": expected.lower(), "actual": actual}


def check_sumsfile(sums_path: str) -> list[dict]:
    base = os.path.dirname(os.path.abspath(sums_path))
    with open(sums_path, encoding="utf-8") as fh:
        entries = parse_checksums(fh.read())
    results = []
    for name, digest in entries:
        target = name if os.path.isabs(name) else os.path.join(base, name)
        res = check_file(target, digest)
        res["file"] = name
        results.append(res)
    return results


def _print(results: list[dict], as_json: bool) -> None:
    if as_json:
        print(json.dumps(results, indent=2))
        return
    for r in results:
        print(f"{r['status']:<9} {r['file']}")
    bad = sum(r["status"] != "OK" for r in results)
    print(f"\n{len(results) - bad}/{len(results)} files verified")


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="sha256-release-verifier", description=__doc__)
    p.add_argument("--version", action="version", version=__version__)
    sub = p.add_subparsers(dest="cmd", required=True)
    h = sub.add_parser("hash", help="print SHA-256 digests in sha256sum format")
    h.add_argument("files", nargs="+")
    v = sub.add_parser("verify", help="verify one file against an expected digest")
    v.add_argument("file")
    v.add_argument("--sha256", required=True, metavar="HEX")
    v.add_argument("--json", action="store_true")
    c = sub.add_parser("check", help="verify every entry in a checksum file")
    c.add_argument("sumsfile")
    c.add_argument("--json", action="store_true")
    a = p.parse_args(argv)

    if a.cmd == "hash":
        for f in a.files:
            print(f"{sha256_file(f)}  {f}")
        return 0
    if a.cmd == "verify":
        if not re.fullmatch(r"[0-9a-fA-F]{64}", a.sha256):
            p.error("--sha256 must be 64 hex characters")
        results = [check_file(a.file, a.sha256)]
    else:
        try:
            results = check_sumsfile(a.sumsfile)
        except (OSError, ValueError) as exc:
            print(f"sha256-release-verifier: {exc}", file=sys.stderr)
            return 2
    _print(results, a.json)
    return 0 if all(r["status"] == "OK" for r in results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
