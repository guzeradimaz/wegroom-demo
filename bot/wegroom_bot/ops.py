"""Действия, общие для обработчиков: карточка в салон, завершение визита, напоминания."""
from __future__ import annotations

import logging

from aiogram import Bot
from aiogram.types import User

from . import keyboards as kb
from . import texts
from .config import Config
from .db import Pet, Repo

log = logging.getLogger(__name__)


def user_name(u: User) -> str:
    return " ".join(x for x in (u.first_name, u.last_name) if x) or str(u.id)


async def send_card_to_salon(bot: Bot, cfg: Config, repo: Repo, pet: Pet) -> int:
    """Администраторам и грумерам - карточка перед визитом. Кнопки «визит прошёл» - только администраторам."""
    visit = repo.plan_visit(pet.id)
    card = texts.pet_card(cfg, pet, repo.owner(pet.owner_id), salon=True)
    if not cfg.salon_ids:
        log.warning("visit #%s: ADMIN_IDS и GROOMER_IDS пусты, карточку некому отправить", visit.id)
    for uid in sorted(cfg.salon_ids):
        try:
            await bot.send_message(uid, card, reply_markup=kb.salon_card_kb(visit.id) if cfg.is_admin(uid) else None)
        except Exception:  # noqa: BLE001 - один недоступный получатель не должен ронять остальных
            log.exception("cannot send card to %s", uid)
    return visit.id


async def finish_visit(bot: Bot, cfg: Config, repo: Repo, vid: int, photo_id: str | None) -> tuple[Pet, object]:
    """Визит прошёл: хозяину - фото «после» (или спасибо), в БД - дата напоминания через N недель породы."""
    v = repo.visit(vid)
    pet = repo.pet(v.pet_id)
    weeks = cfg.weeks_for(pet.breed_id)
    v = repo.finish_visit(vid, weeks, photos=1 if photo_id else 0)
    try:
        if photo_id:
            await bot.send_photo(pet.owner_id, photo_id, caption=texts.photo_caption(cfg, pet, weeks),
                                 reply_markup=kb.after_visit_kb(cfg))
        else:
            await bot.send_message(pet.owner_id, texts.visit_thanks(cfg, pet, weeks), reply_markup=kb.after_visit_kb(cfg))
    except Exception:  # noqa: BLE001 - хозяин заблокировал бота
        log.exception("cannot notify owner %s", pet.owner_id)
    return pet, v


async def send_reminders(bot: Bot, cfg: Config, repo: Repo, owner_id: int | None = None, force: bool = False) -> int:
    """«Пора на стрижку» по визитам, у которых подошёл срок (или все - force, для демо)."""
    n = 0
    for v in repo.due(cfg.now(), owner_id, force):
        pet = repo.pet(v.pet_id)
        if pet is None:
            repo.mark_reminded(v.id)
            continue
        try:
            await bot.send_message(pet.owner_id, texts.reminder(cfg, pet, cfg.weeks_for(pet.breed_id)),
                                   reply_markup=kb.reminder_kb(cfg, v.id))
        except Exception:  # noqa: BLE001
            log.exception("reminder %s failed", v.id)
        repo.mark_reminded(v.id)
        n += 1
    return n
