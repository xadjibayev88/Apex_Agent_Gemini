"""Tayyor promo videoni (promo/queue/*.mp4) @apextrader_uz Instagram'iga Reels qilib joylaydi.

Har bir video yonida bir xil nomli .txt fayl bo'ladi: Reels matni (caption).
Joylangandan keyin video va matn promo/done/ ga ko'chiriladi (o'chirilmaydi).
DRY_RUN=1 bo'lsa hech narsa joylanmaydi, faqat tekshiriladi.
"""
from __future__ import annotations

import glob
import os
import shutil
import sys
from datetime import datetime

for k in ("GEMINI_API_KEY", "TELEGRAM_BOT_TOKEN", "TELEGRAM_CHANNEL"):
    os.environ.setdefault(k, "x")  # rss_ig_agent import paytida talab qiladi, bu yerda ishlatilmaydi

import rss_ig_agent as base  # noqa: E402

DRY_RUN = os.environ.get("DRY_RUN", "") == "1"
MAX_SIZE_MB = 95


def publish(url: str, caption: str) -> str | None:
    uid = base.ig_user_id()
    cid = base.ig_call("POST", f"{uid}/media", data={"media_type": "REELS", "video_url": url, "thumb_offset": "1500",
                                                    "caption": caption, "share_to_feed": "true"})["id"]
    base.ig_wait(cid, tries=40, delay=6)
    return base.ig_call("POST", f"{uid}/media_publish", data={"creation_id": cid}).get("id")


def main() -> int:
    queue = sorted(glob.glob("promo/queue/*.mp4"))
    if not queue:
        print("Navbatda promo video yo'q")
        return 0
    src = queue[0]
    cap_file = src[:-4] + ".txt"
    if not os.path.exists(cap_file):
        print("Matn fayli yo'q:", cap_file)
        return 1
    caption = open(cap_file, encoding="utf-8").read().strip()
    size = os.path.getsize(src) / 1e6
    print(f"Video: {src} ({size:.1f} MB), matn {len(caption)} belgi")
    if size > MAX_SIZE_MB or len(caption) > 2200:
        print("Video juda katta yoki matn juda uzun")
        return 1
    if DRY_RUN:
        print("DRY_RUN: joylanmadi")
        return 0
    os.makedirs("images", exist_ok=True)
    stamp = datetime.now(base.TZ).strftime("%Y%m%d_%H%M%S")
    path = f"images/reel_promo_{stamp}.mp4"
    shutil.copyfile(src, path)
    url = base.publish_to_repo(path, "images/reel_promo_*.mp4", 3)
    media_id = publish(url, caption)
    print("Instagram Reels joylandi:", media_id)
    os.makedirs("promo/done", exist_ok=True)
    for f in (src, cap_file):
        base.git("mv", f, "promo/done/" + os.path.basename(f))
    base.git("commit", "-m", "promo reel joylandi")
    base.git("push")
    return 0


if __name__ == "__main__":
    sys.exit(main())
