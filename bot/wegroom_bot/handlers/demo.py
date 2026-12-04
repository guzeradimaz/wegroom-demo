"""Демо-команды (только DEMO_MODE=1): стать администратором, сбросить свои данные, получить напоминание сейчас."""
from __future__ import annotations

from aiogram import Bot, Router
from aiogram.filters import BaseFilter, Command
from aiogram.fsm.context import FSMContext
from aiogram.types import Message, ReplyKeyboardRemove, TelegramObject

from .. import ops
from ..config import Config
from ..db import Repo

router = Router(name="demo")


class DemoOnly(BaseFilter):
    async def __call__(self, event: TelegramObject, cfg: Config) -> bool:
        return cfg.demo_mode


router.message.filter(DemoOnly())


@router.message(Command("demo_admin"))
async def demo_admin(m: Message, cfg: Config, state: FSMContext):
    await state.clear()
    uid = m.from_user.id
    if uid in cfg.admin_ids:
        cfg.admin_ids.discard(uid)
        await m.answer("Демо: админ-режим выключен. Вы снова хозяин питомца. /start")
    else:
        cfg.admin_ids.add(uid)
        await m.answer("Демо: вы администратор и грумер. Карты питомцев придут сюда.\n"
                       "/admin - сводка, /pets - карты, /find - поиск. Повторите /demo_admin, чтобы выйти.")


@router.message(Command("demo_reset"))
async def demo_reset(m: Message, repo: Repo, state: FSMContext):
    await state.clear()
    repo.reset_owner(m.from_user.id)
    await m.answer("Демо: ваши питомцы, визиты и напоминания удалены. /start - начать заново.",
                   reply_markup=ReplyKeyboardRemove())


@router.message(Command("demo_remind"))
async def demo_remind(m: Message, bot: Bot, cfg: Config, repo: Repo):
    n = await ops.send_reminders(bot, cfg, repo, m.from_user.id, force=True)
    if not n:
        await m.answer("Демо: напоминаний нет. Сначала администратор отмечает «Визит прошёл».")
