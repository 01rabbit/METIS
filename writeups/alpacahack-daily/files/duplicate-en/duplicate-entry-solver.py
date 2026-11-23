import re, sys, zipfile

# Usage: python3 -I duplicate-entry.py <path-to-flag.zip>
# Extraction keeps only one of the duplicate "flag.txt" entries, so read every
# entry directly and print the one that is not the decoy text.
path = sys.argv[1] if len(sys.argv) > 1 else "flag.zip"
z = zipfile.ZipFile(path)
for info in z.infolist():
    if info.filename != "flag.txt":
        continue
    data = z.read(info).decode("utf-8", "replace")
    if "No flag here" in data:
        continue
    m = re.search(r"Alpaca\{[^}\n]*\}", data)
    if m:
        print(m.group(0))
        break
