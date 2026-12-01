"""Copy each claim sentence from claims.json into the matching data-claim element of index.html (run after claims change)."""
import html
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.abspath(os.path.join(HERE, "..", ".."))
INDEX = os.path.join(HERE, "..", "index.html")


def main():
    claims = {c["id"]: c["text"] for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    page = open(INDEX, encoding="utf-8").read()
    used = []

    def fill(m):
        used.append(m.group(1))
        return f'<p data-claim="{m.group(1)}">{html.escape(claims[m.group(1)], quote=False)}</p>'

    page = re.sub(r'<p data-claim="(C\d+)">.*?</p>', fill, page, flags=re.S)
    with open(INDEX, "w", encoding="utf-8") as f:
        f.write(page)
    missing = sorted(set(claims) - set(used), key=lambda c: int(c[1:]))
    print(f"filled {len(used)} claim elements; claims not on the page: {missing or 'none'}")


if __name__ == "__main__":
    main()
