from aiohttp.test_utils import TestClient, TestServer

from wegroom_bot.api import create_app
from wegroom_bot.sync_public import render


async def test_api(cfg):
    async with TestClient(TestServer(create_app(cfg))) as c:
        r = await c.get("/api/health")
        assert (await r.json())["ok"] is True
        r = await c.get("/api/breeds", params={"q": "сколько стоит шпиц"})
        assert (await r.json())["breeds"][0]["id"] == "spitz"
        r = await c.get("/api/quote", params={"breed": "spitz", "service": "complex", "extras": "mats"})
        d = await r.json()
        assert d["text"] == "75-100 BYN" and d["booking_url"] == "https://n1169472.yclients.ru/"
        r = await c.get("/api/quote", params={"breed": "nope"})
        assert r.status == 400


def test_public_data_in_sync():
    from .conftest import BOT
    assert (BOT.parent / "public" / "data" / "data.js").read_text(encoding="utf-8") == render(), \
        "public/data/data.js устарел: python -m wegroom_bot.sync_public"
