"""Write environment/inputs.sha256 once from the extracted cenalert-paper tarball; refuses to replace an existing file."""
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
from cenrecall import inputs  # noqa: E402

if __name__ == "__main__":
    print(inputs.write_hashes(), "files pinned in", inputs.HASHES)
