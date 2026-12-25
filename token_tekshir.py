"""Ish boshlanishidan oldin kalitlarni tekshiradi: o'lik kalit bilan video yasab, repoga yuklab, keyin yiqilmaslik uchun.

  python token_tekshir.py ig      -> GITHUB_OUTPUT ga ig=ok|olik|nomalum
  python token_tekshir.py tg      -> GITHUB_OUTPUT ga tg=ok|olik|nomalum

"nomalum" — tarmoq xatosi: ish odatdagidek davom etadi. Kalitning o'zi hech qachon chop etilmaydi.
"""
import os
import sys

import requests

YOL = {
    "ig": "Instagram kaliti ishlamayapti (parol almashganda o'chadi). Yangilash: developers.facebook.com → ilova → Instagram → "
          "API setup → Generate token; keyin shu repo → Settings → Secrets and variables → Actions → IG_ACCESS_TOKEN.",
    "tg": "Telegram bot kaliti ishlamayapti (bot almashgan). Yangi kalit: @BotFather → /mybots → bot → API Token; keyin shu repo → "
          "Settings → Secrets and variables → Actions → TELEGRAM_BOT_TOKEN. Bot kanalda admin bo'lishi kerak.",
}


def holat(tur: str) -> str:
    kalit = os.environ.get("IG_ACCESS_TOKEN" if tur == "ig" else "TELEGRAM_BOT_TOKEN", "").strip()
    if not kalit:
        return "olik"
    try:
        if tur == "ig":
            r = requests.get("https://graph.instagram.com/me", params={"fields": "username", "access_token": kalit}, timeout=30)
            if r.ok:
                return "ok"
            e = r.json().get("error", {})
            return "olik" if e.get("code") == 190 or e.get("type") == "OAuthException" else "nomalum"
        r = requests.get(f"https://api.telegram.org/bot{kalit}/getMe", timeout=30)
        return "ok" if r.ok else "olik" if r.status_code in (401, 404) else "nomalum"
    except (requests.RequestException, ValueError):
        return "nomalum"


def main() -> int:
    for tur in sys.argv[1:] or ["ig", "tg"]:
        h = holat(tur)
        print(f"{tur}: {h}")
        if h == "olik":
            print(f"::error title=Kalit eskirgan::{YOL[tur]}")
        if os.environ.get("GITHUB_OUTPUT"):
            with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as f:
                f.write(f"{tur}={h}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
