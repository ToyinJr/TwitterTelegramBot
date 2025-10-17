# import os
# import json
# import asyncio
# import re
# from twikit import Client
# import requests
# from dotenv import load_dotenv

# load_dotenv()

# # --- CONFIG ---
# USERNAME = "oku_yungx"  # Twitter username to monitor
# BOT_TOKEN = os.getenv("BOT_TOKEN")  # Telegram Bot Token
# CHAT_ID = os.getenv("CHAT_ID")      # Telegram Chat ID
# SESSION_FILE = "twitter_session.json"  # File containing cookies
# CHECK_INTERVAL = 60  # seconds between checks

# # --- HELPERS ---

# def is_code_tweet(text: str) -> bool:
#     """Detect 6-character alphanumeric SportyBet codes."""
#     return bool(re.fullmatch(r"[A-Za-z0-9]{6}", text.strip()))

# def send_to_telegram(message: str):
#     """Send alert message to Telegram."""
#     if not BOT_TOKEN or not CHAT_ID:
#         print("⚠️ Telegram not configured. Skipping send.")
#         return
#     url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
#     payload = {"chat_id": CHAT_ID, "text": message}
#     try:
#         r = requests.post(url, data=payload, timeout=10)
#         if r.status_code != 200:
#             print(f"⚠️ Telegram error: {r.text}")
#     except Exception as e:
#         print("⚠️ Failed to send to Telegram:", e)

# def load_twitter_client() -> Client:
#     """Load Twitter client using saved cookies."""
#     client = Client(language='en-US')

#     if not os.path.exists(SESSION_FILE):
#         raise RuntimeError("❌ twitter_session.json not found. Please export cookies manually.")

#     with open(SESSION_FILE, "r") as f:
#         cookies = json.load(f)

#     try:
#         client.set_cookies(cookies)
#         print("✅ Loaded Twitter cookies from session file.")
#     except Exception as e:
#         print("⚠️ Could not load cookies:", e)

#     return client

# # --- MAIN LOOP ---

# async def main():
#     print(f"👀 Monitoring @{USERNAME} using Twikit (cookie mode)...")
#     client = load_twitter_client()

#     try:
#         user = await client.get_user_by_screen_name(USERNAME)
#         print(f"✅ Got user ID: {user.id}")
#     except Exception as e:
#         print("❌ Failed to fetch user:", e)
#         return

#     seen = set()

#     while True:
#         try:
#             tweets = await client.get_user_tweets(user.id, tweet_type="Tweets", count=10)
#             print(f"Fetched {len(tweets)} tweets")

#             for tweet in tweets:
#                 text = tweet.full_text.strip()
#                 if is_code_tweet(text) and text not in seen:
#                     send_to_telegram(f"📢 New SportyBet code: {text}")
#                     print(f"✅ Sent code: {text}")
#                 seen.add(text)

#         except Exception as e:
#             print("Error fetching tweets:", e)

#         await asyncio.sleep(CHECK_INTERVAL)

# if __name__ == "__main__":
#     asyncio.run(main())


import os
import json
import asyncio
import re
import requests
from twikit import Client
from dotenv import load_dotenv

load_dotenv()

# --- CONFIG ---
USERNAME = "oku_yungx"               # Twitter username to monitor
BOT_TOKEN = os.getenv("BOT_TOKEN")   # Telegram bot token
CHAT_ID = os.getenv("CHAT_ID")       # Telegram chat ID
SESSION_FILE = "twitter_session.json"  # Cookies for Twikit
SEEN_FILE = "sent_tweets.json"         # File to remember sent tweets
CHECK_INTERVAL = 60  # seconds between checks

# --- HELPERS ---

def is_code_tweet(text: str) -> bool:
    """Return True if tweet is exactly 6 alphanumeric chars."""
    return bool(re.fullmatch(r"[A-Za-z0-9]{6}", text.strip()))

def send_to_telegram(message: str):
    """Send message to Telegram chat."""
    if not BOT_TOKEN or not CHAT_ID:
        print("⚠️ Telegram not configured. Skipping send.")
        return
    try:
        url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
        r = requests.post(url, data={"chat_id": CHAT_ID, "text": message}, timeout=10)
        if r.status_code != 200:
            print(f"⚠️ Telegram error: {r.text}")
    except Exception as e:
        print("⚠️ Failed to send to Telegram:", e)

def load_seen():
    """Load list of seen tweet IDs from disk."""
    if os.path.exists(SEEN_FILE):
        try:
            with open(SEEN_FILE, "r") as f:
                return set(json.load(f))
        except Exception:
            pass
    return set()

def save_seen(seen):
    """Persist seen tweet IDs to file."""
    with open(SEEN_FILE, "w") as f:
        json.dump(list(seen), f)

def load_twitter_client() -> Client:
    """Initialize Twikit client with stored cookies."""
    client = Client(language="en-US")
    if not os.path.exists(SESSION_FILE):
        raise RuntimeError("❌ twitter_session.json not found.")
    with open(SESSION_FILE, "r") as f:
        cookies = json.load(f)
    client.set_cookies(cookies)
    print("✅ Loaded Twitter cookies from session file.")
    return client

# --- MAIN LOOP ---

async def main():
    print(f"👀 Monitoring @{USERNAME} using Twikit (cookie mode)...")
    client = load_twitter_client()

    try:
        user = await client.get_user_by_screen_name(USERNAME)
        print(f"✅ Got user ID: {user.id}")
    except Exception as e:
        print("❌ Failed to fetch user:", e)
        return

    seen = load_seen()

    while True:
        try:
            tweets = await client.get_user_tweets(user.id, tweet_type="Tweets", count=10)
            print(f"Fetched {len(tweets)} tweets")

            for tweet in tweets:
                tweet_id = str(tweet.id)  # ✅ Fix: use .id instead of .id_str
                text = tweet.full_text.strip()

                if is_code_tweet(text) and tweet_id not in seen:
                    send_to_telegram(f"📢 New SportyBet code: {text}")
                    print(f"✅ Sent code: {text} (ID: {tweet_id})")
                    seen.add(tweet_id)
                    save_seen(seen)

        except Exception as e:
            print("⚠️ Error fetching tweets:", e)

        await asyncio.sleep(CHECK_INTERVAL)

if __name__ == "__main__":
    asyncio.run(main())
