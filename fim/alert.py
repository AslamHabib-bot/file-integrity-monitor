import os
import urllib.parse
import urllib.request


def send_telegram(message):
    token, chat = os.getenv("TELEGRAM_TOKEN"), os.getenv("TELEGRAM_CHAT_ID")
    if not (token and chat):
        return
    body = urllib.parse.urlencode({"chat_id": chat, "text": message[:4000]}).encode()
    try:
        url = f"https://api.telegram.org/bot{token}/sendMessage"
        urllib.request.urlopen(url, body, timeout=10)
    except OSError:
        print("Warning: Telegram alert failed")
