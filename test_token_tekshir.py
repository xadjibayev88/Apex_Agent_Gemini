from unittest import mock

import pytest
import requests

import token_tekshir as t


def javob(status, j):
    return mock.Mock(ok=status == 200, status_code=status, json=lambda: j)


@pytest.mark.parametrize("tur,r,kut", [
    ("ig", javob(200, {"username": "x"}), "ok"),
    ("ig", javob(400, {"error": {"code": 190, "type": "OAuthException"}}), "olik"),
    ("ig", javob(500, {"error": {"code": 2}}), "nomalum"),
    ("tg", javob(200, {"ok": True}), "ok"),
    ("tg", javob(401, {"ok": False}), "olik"),
    ("tg", javob(502, {}), "nomalum"),
])
def test_holat(monkeypatch, tur, r, kut):
    monkeypatch.setenv("IG_ACCESS_TOKEN", "a")
    monkeypatch.setenv("TELEGRAM_BOT_TOKEN", "b")
    with mock.patch("requests.get", return_value=r):
        assert t.holat(tur) == kut


def test_tarmoq_va_bosh_kalit(monkeypatch):
    monkeypatch.setenv("IG_ACCESS_TOKEN", "a")
    with mock.patch("requests.get", side_effect=requests.ConnectionError()):
        assert t.holat("ig") == "nomalum"
    monkeypatch.delenv("IG_ACCESS_TOKEN")
    assert t.holat("ig") == "olik"


def test_kalit_chop_etilmaydi(monkeypatch, capsys):
    monkeypatch.setenv("TELEGRAM_BOT_TOKEN", "maxfiy-kalit")
    monkeypatch.setattr("sys.argv", ["x", "tg"])
    with mock.patch("requests.get", return_value=javob(401, {})):
        assert t.main() == 0
    chiq = capsys.readouterr().out
    assert "maxfiy-kalit" not in chiq and "::error" in chiq
