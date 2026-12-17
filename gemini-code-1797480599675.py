with open("2027_수시_합격자발표_현황-v8.html", "r", encoding="utf-8") as f:
    html = f.read()

print("--- TOP BAR ---")
start_top = html.find('<div class="top-utility-bar">')
print(html[start_top:start_top+1200])

print("--- SCRIPT END ---")
print(html[-1500:])