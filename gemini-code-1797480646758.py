with open("choohab.html", "r", encoding="utf-8") as f:
    c = f.read()
print("Chars:", len(c), "Lines:", len(c.splitlines()))