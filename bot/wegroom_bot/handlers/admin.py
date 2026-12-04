"""Администратор: карты питомцев, поиск по кличке/телефону, «визит прошёл» + фото до/после хозяину."""
from __future__ import annotations

from aiogram import Bot, F, Router
from aiogram.filters import BaseFilter, Command, CommandObject, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message, TelegramObject

from .. import keyboards as kb
from .. import ops, texts
from ..config import Config
from ..db import Repo
from ..states import Admin

router = Router(name="admin")


class IsAdmin(BaseFilter):
    async def __call__(self, event: TelegramObject, cfg: Config) -> bool:
        u = getattr(event, "from_user", None)
        return bool(u and cfg.is_admin(u.id))


router.message.filter(IsAdmin())
router.callback_query.filter(IsAdmin())


@router.message(Command("admin"))
async def admin_home(m: Message, repo: Repo, state: FSMContext):
    await state.clear()
    await m.answer(texts.admin_home(repo.count_pets(), repo.planned_count()))


@router.message(Command("pets"))
async def pets(m: Message, repo: Repo, state: FSMContext):
    await state.clear()
    rows = repo.recent_pets()
    if not rows:
        await m.answer("Карт питомцев пока нет.")
        return
    await m.answer(texts.pets_list_title(), reply_markup=kb.admin_pets_kb(rows))


async def _search(m: Message, repo: Repo, q: str):
    rows = repo.search(q)
    if not rows:
        await m.answer(f"По «{q}» ничего не нашлось.")
        return
    await m.answer(texts.pets_list_title(q), reply_markup=kb.admin_pets_kb(rows))


@router.message(Command("find"))
async def find(m: Message, repo: Repo, state: FSMContext, command: CommandObject):
    await state.clear()
    if command.args:
        await _search(m, repo, command.args)
        return
    await state.set_state(Admin.find)
    await m.answer("Кличка, порода, имя хозяина или 4+ цифры телефона:")


@router.message(StateFilter(Admin.find), F.text & ~F.text.startswith("/"))
async def find_text(m: Message, repo: Repo, state: FSMContext):
    await state.clear()
    await _search(m, repo, m.text)


@router.callback_query(F.data.startswith("pt:"))
async def pet_card(c: CallbackQuery, cfg: Config, repo: Repo):
    pet = repo.pet(int(c.data[3:]))
    await c.answer()
    if pet:
        await c.message.answer(texts.pet_card(cfg, pet, repo.owner(pet.owner_id), salon=True),
                               reply_markup=kb.admin_pet_kb(pet.id))


# --- визит прошёл ---
async def _photo_start(c: CallbackQuery, state: FSMContext, vid: int):
    await c.answer()
    await state.set_state(Admin.photo)
    await state.update_data(vid=vid, sent=False)
    await c.message.answer(texts.PHOTO_ASK)


@router.callback_query(F.data.startswith("ph:"))
async def photo_by_visit(c: CallbackQuery, repo: Repo, state: FSMContext):
    vid = int(c.data[3:])
    if repo.visit(vid) is None:
        await c.answer("Визит не найден", show_alert=True)
        return
    await _photo_start(c, state, vid)


@router.callback_query(F.data.startswith("pp:"))
async def photo_by_pet(c: CallbackQuery, repo: Repo, state: FSMContext):
    pet = repo.pet(int(c.data[3:]))
    if pet is None:
        await c.answer()
        return
    await _photo_start(c, state, repo.plan_visit(pet.id).id)


@router.message(StateFilter(Admin.photo), F.photo)
async def got_photo(m: Message, bot: Bot, cfg: Config, repo: Repo, state: FSMContext):
    d = await state.get_data()
    file_id = m.photo[-1].file_id
    if d.get("sent"):  # второе фото (альбом «до/после») - просто дослать хозяину
        pet = repo.pet(repo.visit(d["vid"]).pet_id)
        repo.add_photo(d["vid"])
        await bot.send_photo(pet.owner_id, file_id)
        return
    await state.update_data(sent=True)
    pet, v = await ops.finish_visit(bot, cfg, repo, d["vid"], file_id)
    await m.answer(texts.admin_done(pet, v.remind_at, cfg.weeks_for(pet.breed_id), photo=True))


@router.message(StateFilter(Admin.photo), F.text & ~F.text.startswith("/"))
async def photo_expected(m: Message, state: FSMContext):
    d = await state.get_data()
    if d.get("sent"):
        await state.clear()
        return
    await m.answer("Жду фото 📸 /cancel - отмена.")


@router.message(Command("cancel"))
async def cancel(m: Message, state: FSMContext):
    await state.clear()
    await m.answer("Отменено.")


async def _done_no_photo(c: CallbackQuery, bot: Bot, cfg: Config, repo: Repo, vid: int):
    pet, v = await ops.finish_visit(bot, cfg, repo, vid, None)
    await c.answer("Отмечено")
    await c.message.answer(texts.admin_done(pet, v.remind_at, cfg.weeks_for(pet.breed_id), photo=False))


@router.callback_query(F.data.startswith("vd:"))
async def done_by_visit(c: CallbackQuery, bot: Bot, cfg: Config, repo: Repo):
    vid = int(c.data[3:])
    if repo.visit(vid) is None:
        await c.answer("Визит не найден", show_alert=True)
        return
    await _done_no_photo(c, bot, cfg, repo, vid)


@router.callback_query(F.data.startswith("pd:"))
async def done_by_pet(c: CallbackQuery, bot: Bot, cfg: Config, repo: Repo):
    pet = repo.pet(int(c.data[3:]))
    if pet is None:
        await c.answer()
        return
    await _done_no_photo(c, bot, cfg, repo, repo.plan_visit(pet.id).id)


@router.message(StateFilter(None), F.text & ~F.text.startswith("/"))
async def quick_search(m: Message, repo: Repo):
    """В админ-режиме любой текст - поиск по базе."""
    await _search(m, repo, m.text)
