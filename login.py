"""One-time YouTube login. Run on your own computer: python3 login.py charts   (or: paradox)
Prints a refresh token to paste into a GitHub secret. Nothing is saved to disk or sent anywhere but Google."""
import json, sys, time, urllib.parse, urllib.request, getpass

def post(url, data):
    req = urllib.request.Request(url, urllib.parse.urlencode(data).encode())
    try:
        return json.load(urllib.request.urlopen(req))
    except urllib.error.HTTPError as e:
        return json.load(e)

brand = (sys.argv[1] if len(sys.argv) > 1 else "").lower()
if brand not in ("charts", "paradox"):
    sys.exit("usage: python3 login.py charts|paradox")
cid = input("Google client ID: ").strip()
secret = getpass.getpass("Google client secret (hidden): ").strip()
r = post("https://oauth2.googleapis.com/device/code",
         {"client_id": cid, "scope": "https://www.googleapis.com/auth/youtube"})
if "user_code" not in r:
    sys.exit(f"Google refused: {r}")
chan = "Suspiciously Similar" if brand == "charts" else "This Breaks Logic"
print(f"\nOpen {r['verification_url']} and enter {r['user_code']}.")
print(f"Sign in and choose the channel: {chan}\n")
interval = r.get("interval", 5)
end = time.time() + r.get("expires_in", 1800)
while time.time() < end:
    time.sleep(interval)
    t = post("https://oauth2.googleapis.com/token", {
        "client_id": cid, "client_secret": secret, "device_code": r["device_code"],
        "grant_type": "urn:ietf:params:oauth:grant-type:device_code"})
    if "refresh_token" in t:
        print(f"Paste this into GitHub secret YOUTUBE_REFRESH_TOKEN_{brand.upper()}:\n\n{t['refresh_token']}\n")
        sys.exit(0)
    if t.get("error") == "slow_down":
        interval += 5
    elif t.get("error") != "authorization_pending":
        sys.exit(f"Login failed: {t}")
sys.exit("Timed out, run it again.")
