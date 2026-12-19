#!/usr/bin/env python3
"""PostToolUse: o'zgargan faylni darhol tekshiradi (egasi 2026-12-19).
.ts/.tsx — loyihaning `npm run typecheck` buyrug'i; .py — sintaksis; navbat JSON'i — tuzilishi.
Xato bo'lsa, matnini Claude'ga qaytaradi (exit 2), u darhol tuzatadi."""
import json, os, subprocess, sys

try:
    data = json.load(sys.stdin)
except Exception:
    sys.exit(0)
path = (data.get('tool_input') or {}).get('file_path') or ''
if not path or not os.path.isfile(path):
    sys.exit(0)

def fail(msg: str):
    print(msg[-3000:], file=sys.stderr)
    sys.exit(2)

def project_dir(p: str):
    d = os.path.dirname(os.path.abspath(p))
    while d != '/':
        pj = os.path.join(d, 'package.json')
        if os.path.isfile(pj):
            try:
                if 'typecheck' in json.load(open(pj)).get('scripts', {}):
                    return d
            except Exception:
                pass
        d = os.path.dirname(d)
    return None

if path.endswith(('.ts', '.tsx')) and '/node_modules/' not in path:
    d = project_dir(path)
    if d:
        r = subprocess.run(['npm', 'run', '-s', 'typecheck'], cwd=d, capture_output=True, text=True, timeout=240)
        if r.returncode != 0:
            fail(f"Typecheck xatosi ({os.path.relpath(path, d)} o'zgargandan keyin):\n{r.stdout}{r.stderr}")
elif path.endswith('.py'):
    r = subprocess.run([sys.executable, '-m', 'py_compile', path], capture_output=True, text=True)
    if r.returncode != 0:
        fail(f"Python sintaksis xatosi:\n{r.stderr}")
elif path.endswith('.json') and ('/queue/' in path or '/queue_apex/' in path):
    try:
        story = json.load(open(path, encoding='utf-8'))
    except Exception as e:
        fail(f"Navbat JSON'i buzilgan ({path}): {e}")
    need = [k for k in os.environ.get('QUEUE_REQUIRED_KEYS', '').split(',') if k]
    if isinstance(story, dict):
        miss = [k for k in need if k not in story]
        if miss:
            fail(f"Navbat hikoyasida maydon yetishmaydi: {', '.join(miss)} ({path})")
sys.exit(0)
