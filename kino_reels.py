"""Signal, natija va chorlov Reels'lari — 3D studiya usulida (egasi 2026-12-25: «videolar juda oddiy, eng zo'r usulda yasasin»).

Dvigatel inbox-agent reposida (office/kino): bu yerda faqat ssenariy yig'iladi. Ishlamasa signal_reels.py eski usulga (signal_fx.py) qaytadi.
"""
from __future__ import annotations

import json
import math
import os
import random
import subprocess
import sys
import tempfile
from pathlib import Path

STUDIYA = Path(os.environ.get("KINO_STUDIYA", "studiya")).resolve()
SFX = Path(os.environ.get("KINO_SFX", "tovush/media/sfx")).resolve()
EKRAN = "office/kino/ekran/apexory"


def narx(p: float) -> str:
    """Ekranda sig'adigan narx: 100 dan katta — 2 xona, 1 dan katta — 4 xona, kichigi — 5 ta muhim raqam."""
    xona = 2 if p >= 100 else 4 if p >= 1 else 4 - math.floor(math.log10(p))
    return f"{p:.{min(xona, 10)}f}".rstrip("0").rstrip(".")


def shamlar(oxiri: float, urug: int, boshi: float, n: int = 11, tebran: float = 0.11) -> list[list[float]]:
    """`boshi` dan `oxiri` gacha boradigan namunaviy shamlar (0..1 oralig'ida; haqiqiy grafik emas, yo'nalish ko'rsatkichi)."""
    r, v, out = random.Random(urug), boshi, []
    for i in range(n):
        o = v
        v = min(0.94, max(0.06, boshi + (oxiri - boshi) * (i + 1) / n + (0 if i == n - 1 else r.uniform(-1, 1) * tebran)))
        out.append([round(o, 3), round(min(1.0, max(o, v) + r.uniform(0.02, 0.07)), 3), round(max(0.0, min(o, v) - r.uniform(0.02, 0.07)), 3), round(v, 3)])
    return out


def _nisbat(a: float, b: float, chet: float = 0.08):
    """Narxni grafikdagi balandlikka (0..1) o'giradi (a va b — grafikka sig'adigan ikki chekka narx)."""
    lo, hi = min(a, b), max(a, b)
    return lambda p: round(chet + (1 - 2 * chet) * (p - lo) / (hi - lo), 3)


def _tuz(app_sahna: list[dict], davom: list[float], urug: int, muhit: str) -> dict:
    t, q = 0.0, []
    for s, d in zip(app_sahna, davom):
        q.append({**s, "t": round(t, 2)})
        t += d
    return {"app": "apexory", "muhit": muhit, "duration": round(t, 2), "urug": urug, "rang": urug % 5, "sahnalar": q}


def signal(sig: dict, qachon: str, urug: int) -> dict:
    nom, y = sig["symbol"].replace("USDT", ""), _nisbat(sig["stop"], sig["targets"][-1])
    ilmoq = [f"{nom} *{sig['side']}*", f"{nom}: reja *tayyor*", f"{nom} *{sig['side']}* — stop qayerda?"][urug % 3]
    qator = [{"xorij": "Kirish", "mano": narx(sig["entry"])}, *({"xorij": f"TP {i + 1}", "mano": narx(p), "tur": "maqsad"} for i, p in enumerate(sig["targets"][:3])), {"xorij": "Stop", "mano": narx(sig["stop"]), "tur": "stop"}]
    d0, d1 = 3.4, 4.6
    for i, q in enumerate(qator):
        q["t"] = round(d0 + d1 + 0.9 + i * 0.7, 2)
    return _tuz([
        {"tur": "sarlavha", "matn": ilmoq, "ost": f"Yangi signal{' · ' + qachon if qachon else ''}"},
        {"tur": "sham", "matn": "Kirish va *stop*", "chegara": [0, 1], "shamlar": shamlar(y(sig["entry"]), urug, 0.72 if sig["side"] == "SHORT" else 0.24),
         "darajalar": [{"matn": f"TP {len(sig['targets'][:3])}", "y": y(sig["targets"][-1]), "tur": "maqsad"}, {"matn": "Kirish", "y": y(sig["entry"])}, {"matn": "Stop", "y": y(sig["stop"]), "tur": "stop"}]},
        {"tur": "royxat", "qolsin": True, "qatorlar": qator},
        {"tur": "buyum", "nom": "qalqon", "matn": "Stop *majburiy*", "ost": "har bir savdoda"},
        {"tur": "logo", "shior": "Signallar kanalda"}], [d0, d1, 5.6, 2.8, 3.2], urug, "tun")


def natija(sig: dict, res: dict, qachon: str, urug: int) -> dict:
    nom, stop = sig["symbol"].replace("USDT", ""), res.get("outcome") == "loss"
    n = res.get("target") if res.get("target") and res["target"] <= len(sig["targets"]) else None
    chiqish = sig["stop"] if stop else sig["targets"][(n or 1) - 1]
    y = _nisbat(sig["entry"], chiqish, 0.2)
    foiz = round(abs(chiqish - sig["entry"]) / sig["entry"] * 100, 1)
    ost = f"signal {qachon} da berilgan" if qachon else "signal natijasi"
    boshi = {"tur": "sarlavha", "matn": f"{nom}: *stop* ishladi" if stop else (f"{nom}: TP {n} *bajarildi*" if n else f"{nom}: savdo *yopildi*"), "ost": ost}
    grafik = {"tur": "sham", "matn": "Zararni ham *ko'rsatamiz*" if stop else "Reja *bo'yicha*", "chegara": [0, 1], "shamlar": shamlar(y(chiqish), urug, y(sig["entry"])),
              "darajalar": [{"matn": "Kirish", "y": y(sig["entry"])}, {"matn": "Stop" if stop else f"TP {n or 1}", "y": y(chiqish), "tur": "stop" if stop else "maqsad"}]}
    raqam = {"tur": "raqam", "son": foiz, "qosh": "%", "izoh": "zarar, *leveragesiz*" if stop else "narx o'zgarishi, *leveragesiz*"}
    qalqon = {"tur": "buyum", "nom": "qalqon", "matn": "Stop *himoya qildi*" if stop else "Har savdoda *stop*", "ost": "zarar cheklangan" if stop else "foyda kafolatlanmaydi"}
    oxiri = {"tur": "logo", "shior": "Natijalar yashirilmaydi" if stop else "Har signal ham foyda bermaydi"}
    q = [boshi, grafik, raqam, qalqon, oxiri] if n or stop else [boshi, grafik, qalqon, {"tur": "telefon", "rasm": f"{EKRAN}/signal.jpg", "chip": ["Kirish", "Stop"]}, oxiri]
    return _tuz(q, [3.4, 4.4, 3.2, 3.0, 3.4], urug, "studio")


REJA = [{"matn": "TP", "y": 0.86, "tur": "maqsad"}, {"matn": "Kirish", "y": 0.45}, {"matn": "Stop", "y": 0.1, "tur": "stop"}]
TEL = {"tur": "telefon", "matn": "Hammasi *bitta joyda*", "rasm": [{"f": f"{EKRAN}/bozor.jpg", "t": -1}, {"f": f"{EKRAN}/signal.jpg", "t": 0}], "chip": ["Kirish", "3 ta TP"]}
CHORLOV = [  # (muhit, sahnalar, davomiyliklar) — kunma-kun almashadi; hech birida foyda va'dasi yo'q
    ("tun", [{"tur": "sarlavha", "matn": "$100 → *$0*", "ost": "bitta stopsiz savdo"}, {"tur": "sham", "matn": "Reja *oldindan* bor", "darajalar": REJA}, TEL, {"tur": "izoh", "matn": "Izohga *yozing*", "misol": "STOP", "javob": "Kanalda ko'ring"}, {"tur": "logo", "shior": "Avval reja, keyin savdo"}], [2.8, 4.4, 4.6, 4.0, 3.4]),
    ("studio", [{"tur": "savol", "savol": "1:2 *nima degani?*", "javoblar": ["2 kun kutish", "1 xavf, 2 maqsad", "2x yelka"], "togri": 1, "ochil": 3.6}, {"tur": "sham", "matn": "Maqsad *uzoqroq*", "darajalar": REJA}, {"tur": "buyum", "nom": "nishon", "matn": "Avval *hisob*", "ost": "keyin kirish"}, TEL, {"tur": "logo", "shior": "O'zbekcha savdo kanali"}], [5.4, 4.2, 2.8, 4.6, 3.4]),
    ("osmon", [{"tur": "sarlavha", "matn": "Kirishdan oldin *3 savol*", "ost": "javobi yo'q bo'lsa — kirmang"}, {"tur": "royxat", "qolsin": True, "qatorlar": [{"xorij": "Qayerda kiraman?"}, {"xorij": "Qayerda to'xtayman?"}, {"xorij": "Qancha yo'qotaman?"}]}, {"tur": "buyum", "nom": "qalqon", "matn": "Himoya *birinchi*"}, TEL, {"tur": "logo", "shior": "Avval reja, keyin savdo"}], [3.8, 5.0, 2.6, 4.6, 3.4]),
    ("tun", [{"tur": "raqam", "son": 3, "izoh": "ta TP — *har signalda*"}, {"tur": "sham", "matn": "Bo'lib-bo'lib *yopiladi*", "darajalar": REJA}, {"tur": "sarlavha", "matn": "Har TP — *alohida* maqsad", "ost": "hammasi oldindan yozilgan"}, TEL, {"tur": "logo", "shior": "Signallar kanalda"}], [3.0, 4.2, 3.6, 4.6, 3.4]),
    ("studio", [{"tur": "buyum", "nom": "chaqmoq", "matn": "Tez kirdim, *tez kuydim*"}, {"tur": "sham", "matn": "Yangilik *paytida*", "yonalish": "past", "darajalar": REJA[1:]}, {"tur": "savol", "savol": "Avval *nima qilasiz?*", "javoblar": ["Darhol kiraman", "Reja tuzaman"], "togri": 1, "ochil": 10.0}, TEL, {"tur": "logo", "shior": "Shoshilmang, rejalang"}], [2.8, 4.2, 5.0, 4.6, 3.4]),
    ("osmon", [{"tur": "sarlavha", "matn": "Bozor *uxlamaydi*", "ost": "siz uxlashingiz mumkin"}, TEL, {"tur": "buyum", "nom": "belgi", "matn": "Signal *telefonga*", "ost": "Telegram kanalda"}, {"tur": "raqam", "son": 24, "qosh": "/7", "izoh": "kripto bozori *ochiq*"}, {"tur": "logo", "shior": "O'zbekcha savdo kanali"}], [2.8, 4.8, 3.0, 3.0, 3.4]),
]


def chorlov(urug: int) -> dict:
    muhit, q, d = CHORLOV[urug % len(CHORLOV)]
    S = _tuz(json.loads(json.dumps(q)), d, urug, muhit)
    for s in S["sahnalar"]:  # ichki vaqtlar sahna boshiga nisbatan
        if s["tur"] == "telefon" and isinstance(s["rasm"], list):
            s["rasm"][1]["t"] = round(s["t"] + 2.2, 2)
            s["bos"] = [{"x": 0.5, "y": 0.55, "t": round(s["t"] + 1.9, 2)}]
        if s["tur"] == "royxat":
            for i, z in enumerate(s["qatorlar"]):
                z.setdefault("t", round(s["t"] + 0.9 + i * 1.1, 2))
    return S


def chiz(S: dict, chiqish: str, musiqa: str | None = None) -> None:
    """Ssenariydan tayyor MP4 (3D kadrlar + musiqa + tovushlar). Xato bo'lsa istisno ko'taradi."""
    kino = STUDIYA / "office/kino"
    sys.path.insert(0, str(kino))
    import tekshir  # inbox-agent/office/kino/tekshir.py

    if not (kino / "node_modules/three").is_dir() and not os.environ.get("KINO_MODULES"):
        subprocess.run("npm ci --silent --no-audit --no-fund && npx playwright install --with-deps --only-shell chromium && "
                       "{ command -v ffmpeg >/dev/null || { sudo apt-get update -q && sudo apt-get install -y -q ffmpeg; }; }", shell=True, check=True, cwd=kino, timeout=900)
    with tempfile.TemporaryDirectory() as d:
        job = Path(d)
        (job / "kino.json").write_text(json.dumps(S, ensure_ascii=False), encoding="utf-8")
        _, xato = tekshir.tekshir(job)
        if xato:
            raise ValueError("ssenariy: " + "; ".join(xato))
        cues = {**tekshir.ovoz(S, False), **({"music": str(Path(musiqa).resolve()), "music_ss": 0, "music_gain": 0.5} if musiqa else {})}
        (job / "cues.json").write_text(json.dumps(cues), encoding="utf-8")
        subprocess.run(["node", str(kino / "render.mjs"), d, f"{d}/v.mp4"], check=True, timeout=2400)
        subprocess.run([sys.executable, str(STUDIYA / "office/mix.py"), f"{d}/cues.json", str(SFX), f"{d}/a.wav"], check=True, timeout=300)
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", f"{d}/v.mp4", "-i", f"{d}/a.wav", "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", "-r", "30",
                        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", chiqish], check=True, timeout=900)
