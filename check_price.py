import json, time, urllib.request

# ---- settings ----
APP_ID = "530711"          # Steam app ID for DBD - The Halloween Chapter
THRESHOLD = 40.0           # USD - ping when lowest price is below this
# ------------------

API_KEY = "AtYnJwx7YXLjYnobCcNoiM3-jmD22ipm"
WEBHOOK = "https://discord.com/api/webhooks/1583883051698757642/28TVlF9Z6KS4HHvPoQ2UxuowaTW5i1fTFa8B3EMsVej2JPYZS7h_j7TKuSaUebT72aqm"
USER_ID = "353766957507543041"
NTFY_TOPIC = ""   # optional: put your ntfy topic name here for phone pushes

HEADERS = {"User-Agent": "price-watch/1.0"}

def check():
    url = f"https://api.gg.deals/v1/prices/by-steam-app-id/?ids={APP_ID}&key={API_KEY}&region=us"
    data = json.load(urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS)))

    game = data["data"][APP_ID]
    p = game["prices"]

    candidates = []
    for label, key in (("Official store", "currentRetail"), ("Keyshop", "currentKeyshops")):
        if p.get(key) not in (None, ""):
            candidates.append((float(p[key]), label))

    if not candidates:
        print("No prices listed right now."); return False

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
        return True
    return False


# Each run keeps checking every 30 s for almost 6 hours (GitHub's job limit).
# The workflow starts a new run every hour, which waits in line, so there's
# always one running even when GitHub skips or delays scheduled runs.
RUN_SECONDS = 5 * 3600 + 50 * 60   # 5 h 50 min
start = time.time()
while time.time() - start < RUN_SECONDS:
    try:
        check()         # pings every 30 s for as long as the price stays under THRESHOLD
    except Exception as e:
        print("Check failed:", e)
    time.sleep(30)
