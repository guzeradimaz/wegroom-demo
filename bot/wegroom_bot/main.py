"""Точка входа: Telegram-бот (long polling) + HTTP API + напоминания «Пора на стрижку» в одном процессе.

  python -m wegroom_bot.main           # запуск
  python -m wegroom_bot.main --check   # сухой прогон без токена: конфиг, цены, БД, диспетчер, API
"""
from __future__ import annotations

import asyncio
import logging
import sys
import tempfile

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import BotCommand

from . import pricing
from .api import create_app
from .config import Config, load_config
from .db import Repo
from .handlers import admin, client, demo

log = logging.getLogger("wegroom")


def build_dispatcher(cfg: Config, repo: Repo) -> Dispatcher:
    dp = Dispatcher(storage=MemoryStorage())
    dp["cfg"] = cfg
    dp["repo"] = repo
    routers = (demo.router, admin.router, client.router)
    for r in routers:  # роутеры модульные: при повторной сборке (--check, тесты) отцепляем от прошлого диспетчера
        r._parent_router = None
    dp.include_routers(*routers)
    return dp


async def set_commands(bot: Bot, cfg: Config) -> None:
    cmds = [BotCommand(command="start", description="Главное меню"),
            BotCommand(command="pet", description="Карта питомца")]
    if cfg.demo_mode:
        cmds += [BotCommand(command="demo_admin", description="Демо: режим администратора"),
                 BotCommand(command="demo_remind", description="Демо: напоминание о стрижке сейчас"),
                 BotCommand(command="demo_reset", description="Демо: сбросить мои данные")]
    await bot.set_my_commands(cmds)


def check() -> int:
    cfg = load_config()
    raw = cfg.raw
    for b in raw["breeds"]:
        assert b["size"] is None or b["size"] in cfg.sizes, b
        assert b["coat"] is None or b["coat"] in cfg.coats, b
    for s in raw["services"]:
        assert set(s["price"]) == set(cfg.sizes), s["id"]
    assert set(raw["popular"]) <= set(cfg.breeds)
    with tempfile.TemporaryDirectory() as tmp:
        repo = Repo(cfg, f"{tmp}/check.db")
        build_dispatcher(cfg, repo)
        create_app(cfg)
        ids = pricing.find_breeds(raw, "сколько стоит стрижка моего шпица")
        assert ids == ["spitz"], ids
        q = pricing.quote(raw, "complex", "spitz", extras=["mats"])
        print(f"OK: breeds={len(raw['breeds'])} services={len(raw['services'])} "
              f"spitz_complex+mats={pricing.fmt_range(q['min'], q['max'])} weeks={q['weeks']} "
              f"booking={cfg.booking_url} demo_mode={cfg.demo_mode} admins={len(cfg.admin_ids)} "
              f"groomers={len(cfg.groomer_ids)} token={'set' if cfg.token else 'missing'} "
              f"http={cfg.http_host}:{cfg.http_port}")
    return 0


async def run() -> None:
    from aiohttp import web

    from .scheduler import reminders_loop

    cfg = load_config()
    if not cfg.token:
        sys.exit("BOT_TOKEN не задан. Скопируйте .env.example в .env и вставьте токен от @BotFather.")
    repo = Repo(cfg)
    bot = Bot(cfg.token, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    dp = build_dispatcher(cfg, repo)
    await set_commands(bot, cfg)
    runner = web.AppRunner(create_app(cfg))
    await runner.setup()
    await web.TCPSite(runner, cfg.http_host, cfg.http_port).start()
    loop = asyncio.create_task(reminders_loop(bot, cfg, repo))
    try:
        await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())
    finally:
        loop.cancel()
        await runner.cleanup()
        await bot.session.close()


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    if "--check" in sys.argv:
        sys.exit(check())
    asyncio.run(run())


if __name__ == "__main__":
    main()
