"""Download the cenalert-paper tarball at the pinned commit, check its sha256, and extract it into private/upstream/.

Use an existing copy with --tarball PATH. Nothing is extracted if the hash differs.
"""
import argparse
import os
import sys
import tarfile
import urllib.request

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
from cenrecall import inputs  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tarball", help="local copy of the tarball; downloaded when absent")
    a = ap.parse_args()
    path = a.tarball or os.path.join(PKG, "private", f"cenalert-paper-{inputs.COMMIT[:8]}.tar.gz")
    if not os.path.exists(path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        urllib.request.urlretrieve(inputs.TARBALL_URL, path)
    digest = inputs.sha256(path)
    if digest != inputs.TARBALL_SHA256:
        sys.exit(f"sha256 mismatch for {path}: {digest}")
    dest = os.path.dirname(inputs.UPSTREAM)
    if os.path.exists(inputs.UPSTREAM):
        sys.exit(f"{inputs.UPSTREAM} exists; leaving it as is")
    os.makedirs(dest, exist_ok=True)
    with tarfile.open(path) as tar:
        tar.extractall(dest, filter="data")
    problems = inputs.verify_inputs()
    print("inputs verified" if not problems else "input problems: " + "; ".join(problems[:5]))


if __name__ == "__main__":
    main()
