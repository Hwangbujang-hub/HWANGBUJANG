with open("choohab.html", "r", encoding="utf-8") as f:
    c = f.read()

ascii_chars = sum(1 for ch in c if ord(ch) < 128)
non_ascii = len(c) - ascii_chars
est_tokens = ascii_chars / 3.2 + non_ascii * 1.1
print(f"ASCII: {ascii_chars}, Non-ASCII: {non_ascii}, Est tokens: {est_tokens:.0f}")