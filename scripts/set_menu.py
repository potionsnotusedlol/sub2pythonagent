"""Configure the default Telegram bot menu using a token supplied on stdin."""
import json
import re
import sys
from urllib.error import URLError
from urllib.parse import urlsplit
from urllib.request import Request, urlopen


def set_menu(url, token):
    target = urlsplit(url)
    if (target.scheme != "https" or not target.hostname or target.username is not None
            or target.fragment or any(char.isspace() for char in url)):
        raise ValueError("Provide the public HTTPS address of the Mini App")
    if not re.fullmatch(r"[0-9]+:[a-zA-Z0-9_-]+", token):
        raise ValueError("Invalid bot token format")
    payload = {"menu_button": {"type": "web_app", "text": "Задачи", "web_app": {"url": url}}}
    request = Request(f"https://api.telegram.org/bot{token}/setChatMenuButton",
                      data=json.dumps(payload).encode(),
                      headers={"Content-Type": "application/json"})
    try:
        with urlopen(request, timeout=15) as response:
            result = json.load(response)
    except (URLError, OSError, ValueError):
        raise RuntimeError("Could not configure the Telegram menu") from None
    if not result.get("ok") or result.get("result") is not True:
        raise RuntimeError("Telegram rejected the menu configuration")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: set_menu.py https://your-domain/")
    try:
        set_menu(sys.argv[1], sys.stdin.readline().strip())
    except (ValueError, RuntimeError) as error:
        sys.exit(str(error))
    print("Menu updated")
