with open("choohab.html", "r", encoding="utf-8") as f:
    lines = f.read().splitlines()

for idx, line in enumerate(lines, 1):
    if len(line) > 200:
        print(f"Long line {idx}: length={len(line)}, starts={line[:60]!r}")