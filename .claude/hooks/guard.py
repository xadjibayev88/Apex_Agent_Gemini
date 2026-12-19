#!/usr/bin/env python3
"""PreToolUse: himoyalangan fayllarni o'zgartirishni to'xtatadi (egasi 2026-12-19).
.env (namunadan tashqari), lock fayllar, shifrlangan miya (*.enc). Kerak bo'lsa egasidan so'raladi."""
import json, os, sys

try:
    data = json.load(sys.stdin)
except Exception:
    sys.exit(0)
path = (data.get('tool_input') or {}).get('file_path') or ''
name = os.path.basename(path)
reason = None
if name.startswith('.env') and not name.endswith(('.example', '.sample', '.template')):
    reason = ".env faylida kalitlar turadi: uni o'zgartirmang, kalitlar Railway yoki GitHub Secrets'da saqlanadi."
elif name in ('package-lock.json', 'pnpm-lock.yaml', 'yarn.lock', 'poetry.lock'):
    reason = f"{name} qo'lda o'zgartirilmaydi: kutubxonani `npm install <nom>` bilan qo'shing."
elif name.endswith('.enc'):
    reason = "Shifrlangan miya fayli (*.enc) qo'lda o'zgartirilmaydi: avtomat BRAIN_KEY bilan yozadi."
if reason:
    print(f"To'xtatildi: {path}\n{reason}", file=sys.stderr)
    sys.exit(2)
sys.exit(0)
