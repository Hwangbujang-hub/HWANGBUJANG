with open("2027_수시_합격자발표_현황-v8.html", "r", encoding="utf-8") as f:
    html = f.read()

print("Length:", len(html))
# Check the top bar and INITIAL_UNIVS structure
idx = html.find("const INITIAL_UNIVS = [")
print(html[idx:idx+1800])