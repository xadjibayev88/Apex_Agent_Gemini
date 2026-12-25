"""3D studiya ssenariylari: har signal, natija va chorlov tekshiruvchidan toza o'tishi kerak (dvigatel yo'q bo'lsa o'tkazib yuboriladi)."""
import json
import os
import sys
from pathlib import Path

import pytest

import kino_reels as k

KINO = Path(os.environ.get("KINO_STUDIYA", "studiya")) / "office/kino"
sys.path.insert(0, str(KINO))
tekshir = pytest.importorskip("tekshir")

LONG = {"symbol": "APTUSDT", "side": "LONG", "entry": 0.3823, "stop": 0.3612, "targets": [0.3862, 0.3922, 0.4072]}
SHORT = {"symbol": "1000PEPEUSDT", "side": "SHORT", "entry": 0.23387667, "stop": 0.2359, "targets": [0.2319]}
FOYDA, STOP = {"outcome": "profit", "target": 2, "pct": None}, {"outcome": "loss", "target": None, "pct": None}
SSENARIY = [k.signal(s, w, u) for s in (LONG, SHORT) for w in ("22:40", "") for u in range(3)] + [k.natija(LONG, FOYDA, "22:40", 5), k.natija(SHORT, STOP, "", 6), k.natija(LONG, {**FOYDA, "target": None}, "", 7)] + [k.chorlov(i) for i in range(len(k.CHORLOV))]


@pytest.mark.parametrize("S", SSENARIY, ids=lambda S: f"{S['muhit']}-{S['urug']}-{S['duration']}")
def test_ssenariy_toza(S, tmp_path):
    (tmp_path / "kino.json").write_text(json.dumps(S, ensure_ascii=False), encoding="utf-8")
    assert tekshir.tekshir(tmp_path)[1] == []


def test_foyda_vadasi_yoq():
    matn = json.dumps(SSENARIY, ensure_ascii=False).lower()
    assert not [s for s in ("kafolatlangan", "100% foyda", "boy bo'l", "aniq foyda") if s in matn]


def test_daraja_balandligi():
    d = {q["matn"]: q["y"] for q in k.signal(LONG, "", 0)["sahnalar"][1]["darajalar"]}
    e = {q["matn"]: q["y"] for q in k.signal(SHORT, "", 0)["sahnalar"][1]["darajalar"]}
    assert d["Stop"] < d["Kirish"] < d["TP 3"] and e["Stop"] > e["Kirish"] > e["TP 1"]


def test_narx_ixcham():
    assert [k.narx(x) for x in (0.23387667, 103802.07, 0.3823, 0.00001234, 2.5, 0.05824)] == ["0.23388", "103802.07", "0.3823", "0.00001234", "2.5", "0.05824"]
