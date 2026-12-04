"""Мини-HTTP API (aiohttp, порт 8820): здоровье, расчёт цены и поиск породы - та же логика, что в калькуляторе.

Задел под Instagram Direct: обработчик вебхука Meta зовёт /api/breeds и /api/quote и отвечает
ценой «от-до» со ссылками на калькулятор и YClients. См. README.
"""
from __future__ import annotations

from aiohttp import web

from . import pricing
from .config import Config


def create_app(cfg: Config) -> web.Application:
    app = web.Application()

    async def health(_req):
        return web.json_response({"ok": True, "breeds": len(cfg.raw["breeds"]), "services": len(cfg.raw["services"])})

    async def breeds(req: web.Request):
        q = req.query.get("q", "")[:100]
        ids = pricing.find_breeds(cfg.raw, q)
        return web.json_response({"q": q, "breeds": [{"id": i, "name": cfg.breeds[i]["name"]} for i in ids]})

    async def quote(req: web.Request):
        q = req.query
        service = q.get("service", "complex")
        if service not in cfg.services:
            return web.json_response({"error": "unknown service"}, status=400)
        breed, size, coat = q.get("breed") or None, q.get("size") or None, q.get("coat") or None
        if breed and breed not in cfg.breeds or size and size not in cfg.sizes or coat and coat not in cfg.coats:
            return web.json_response({"error": "unknown breed/size/coat"}, status=400)
        extras = [e for e in q.get("extras", "").split(",") if e in cfg.extras]
        res = pricing.quote(cfg.raw, service, breed, size, coat, extras)
        res["text"] = pricing.fmt_range(res["min"], res["max"], cfg.raw["currency"])
        res["note"] = cfg.raw["price_note"]
        res["booking_url"] = cfg.booking_url
        res["calculator_url"] = cfg.calculator_url
        return web.json_response(res)

    app.router.add_get("/api/health", health)
    app.router.add_get("/api/breeds", breeds)
    app.router.add_get("/api/quote", quote)
    return app
