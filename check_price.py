import sys, json, urllib.request

# ---- settings ----
APP_ID = "530711"          # Steam app ID for DBD - The Halloween Chapter
THRESHOLD = 999.0           # USD - ping when lowest price is below this
# ------------------

API_KEY = "AtYnJwx7YXLjYnobCcNoiM3-jmD22ipm"
WEBHOOK = "https://discord.com/api/webhooks/1583883051698757642/28TVlF9Z6KS4HHvPoQ2UxuowaTW5i1fTFa8B3EMsVej2JPYZS7h_j7TKuSaUebT72aqm"
USER_ID = "353766957507543041"
NTFY_TOPIC = ""   # optional: put your ntfy topic name here for phone pushes

HEADERS = {"User-Agent": "price-watch/1.0"}

url = f"https://api.gg.deals/v1/prices/by-steam-app-id/?ids={APP_ID}&key={API_KEY}&region=us"
data = json.load(urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS)))

game = data["data"][APP_ID]
p = game["prices"]

candidates = []
for label, key in (("Official store", "currentRetail"), ("Keyshop", "currentKeyshops")):
    if p.get(key) not in (None, ""):
        candidates.append((float(p[key]), label))

if not candidates:
    print("No prices listed right now."); sys.exit(0)

price, where = min(candidates)
print(f"Lowest: ${price:.2f} ({where})")

if price < THRESHOLD:
    msg = {
        "content": f"<@{USER_ID}> **{game['title']}** is ${price:.2f} ({where}) - under ${THRESHOLD:.0f}!\n{game['url']}",
        "allowed_mentions": {"users": [USER_ID]},
    }
    urllib.request.urlopen(urllib.request.Request(
        WEBHOOK, data=json.dumps(msg).encode(),
        headers={**HEADERS, "Content-Type": "application/json"}))
    print("Pinged Discord.")

    if NTFY_TOPIC:
        urllib.request.urlopen(urllib.request.Request(
            f"https://ntfy.sh/{NTFY_TOPIC}",
            data=f"{game['title']} is ${price:.2f} ({where})".encode(), headers=HEADERS))
        print("Sent ntfy push.")
