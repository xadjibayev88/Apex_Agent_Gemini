# Apex_Agent_Gemini — Claude uchun

Egasi o'zbekcha yozadi; javoblar o'zbekcha (lotin). Bu repo **@Apexory_AI (Telegram) va @apextrader_uz (Instagram)** savdo kanallarining avtomatlari. Ofis qoidalari va umumiy miya: `xadjibayev88/status-videos` (CLAUDE.md, `brain/memory.jsonl`).

- `main.yml` → `rss_agent.py`, `rss_ig_agent.py`, `gemini_agent.py`: savdo yangiliklari postlari.
- `signals.yml` → signal, natija va promo Reels: `signal_reels.py`. **Video usuli — 3D studiya (egasi 2026-12-25)**: ssenariylar `kino_reels.py` da, dvigatel `inbox-agent/office/kino` dan (ish vaqtida `studiya/` ga olinadi); `signal_fx.py` faqat zaxira.
- `school.yml` → `forex_school.py`: Forex maktabi darslari (`school_state.json` holati).
- `posted_history.json`, `last_reel_style.json` — avtomatlar o'zi yozadi, qo'lda tahrirlamang.

Qoidalar: faktlar (Bilarmidingiz) kontenti bu kanallarga joylanmaydi. Savdo bo'yicha shaxsiy maslahat va «kafolatlangan foyda» yozilmaydi; har signal/promo ostida xavf ogohlantirishi turadi. Kalitlar faqat GitHub Secrets'da. Pul sarflanmaydi, fayllar o'chirilmaydi (ko'chiriladi).
Tekshiruv: `.py` o'zgarganda hook sintaksisni o'zi tekshiradi; o'zgarishdan keyin tegishli workflow'ni `gh api .../actions/workflows/<fayl>/dispatches` bilan sinab ko'ring.
