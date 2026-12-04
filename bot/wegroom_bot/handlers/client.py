"""Хозяин: меню, анкета «Карта питомца», отправка карты в салон, отложить напоминание."""
from __future__ import annotations

from aiogram import Bot, F, Router
from aiogram.filters import Command, CommandStart, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message, ReplyKeyboardRemove

from .. import keyboards as kb
from .. import ops, pricing, texts
from ..config import Config
from ..db import Repo
from ..states import Card

router = Router(name="client")


def _seen(repo: Repo, u) -> None:
    repo.touch_owner(u.id, ops.user_name(u), u.username)


@router.message(CommandStart())
async def start(m: Message, cfg: Config, repo: Repo, state: FSMContext):
    await state.clear()
    _seen(repo, m.from_user)
    await m.answer(texts.greeting(cfg), reply_markup=kb.main_menu(cfg))


@router.message(Command("menu"))
async def menu_cmd(m: Message, cfg: Config, state: FSMContext):
    await state.clear()
    await m.answer(texts.menu(), reply_markup=kb.main_menu(cfg))


@router.callback_query(F.data == "m")
async def menu_cb(c: CallbackQuery, cfg: Config, state: FSMContext):
    await state.clear()
    await c.answer()
    await c.message.answer(texts.menu(), reply_markup=kb.main_menu(cfg))


@router.callback_query(F.data == "ad")
async def contacts(c: CallbackQuery, cfg: Config):
    await c.answer()
    b = cfg.business
    await c.message.answer(f"📍 {b['city']}, {b['address']}\n📞 {b['phone']} ({b['phone_note']})",
                           reply_markup=kb.contacts_kb(cfg))


# --- карта питомца ---
@router.message(Command("pet"))
@router.callback_query(F.data == "pc")
async def pets_entry(event, cfg: Config, repo: Repo, state: FSMContext):
    u = event.from_user
    _seen(repo, u)
    msg = event.message if isinstance(event, CallbackQuery) else event
    if isinstance(event, CallbackQuery):
        await event.answer()
    pets = repo.pets_of(u.id)
    if pets:
        await msg.answer("Ваши питомцы:", reply_markup=kb.my_pets(pets))
        return
    await state.clear()
    await state.set_state(Card.name)
    await msg.answer(texts.ASK_NAME)


@router.callback_query(F.data == "pn")
async def new_pet(c: CallbackQuery, state: FSMContext):
    await c.answer()
    await state.clear()
    await state.set_state(Card.name)
    await c.message.answer(texts.ASK_NAME)


@router.callback_query(F.data.startswith("pv:"))
async def view_pet(c: CallbackQuery, cfg: Config, repo: Repo):
    pet = repo.pet(int(c.data[3:]))
    await c.answer()
    if not pet or pet.owner_id != c.from_user.id:
        return
    await c.message.answer(texts.pet_card(cfg, pet), reply_markup=kb.card_kb(cfg, pet.id))


@router.message(StateFilter(Card.name), F.text & ~F.text.startswith("/"))
async def got_name(m: Message, cfg: Config, state: FSMContext):
    await state.update_data(name=m.text.strip()[:40])
    await state.set_state(Card.breed)
    await m.answer(texts.ASK_BREED, reply_markup=kb.breeds_kb(cfg, cfg.raw["popular"]))


@router.message(StateFilter(Card.breed), F.text & ~F.text.startswith("/"))
async def got_breed_text(m: Message, cfg: Config, state: FSMContext):
    ids = pricing.find_breeds(cfg.raw, m.text)
    if len(ids) == 1:
        await _set_breed(m, cfg, state, ids[0])
    elif ids:
        await m.answer(texts.BREED_MANY, reply_markup=kb.breeds_kb(cfg, ids))
    else:
        await m.answer(texts.BREED_NONE, reply_markup=kb.breeds_kb(cfg, cfg.raw["popular"]))


@router.callback_query(StateFilter(Card.breed), F.data.startswith("br:"))
async def got_breed_btn(c: CallbackQuery, cfg: Config, state: FSMContext):
    await c.answer()
    if c.data[3:] in cfg.breeds:
        await _set_breed(c.message, cfg, state, c.data[3:])


async def _set_breed(msg: Message, cfg: Config, state: FSMContext, bid: str):
    b = cfg.breeds[bid]
    await state.update_data(breed_id=bid, breed_name=b["name"], size=b["size"])
    if b["size"] is None:
        await state.set_state(Card.size)
        await msg.answer(texts.ASK_SIZE, reply_markup=kb.sizes_kb(cfg))
        return
    await state.set_state(Card.age)
    await msg.answer(texts.ASK_AGE, reply_markup=kb.ages_kb(cfg))


@router.callback_query(StateFilter(Card.size), F.data.startswith("sz:"))
async def got_size(c: CallbackQuery, cfg: Config, state: FSMContext):
    await c.answer()
    await state.update_data(size=c.data[3:])
    await state.set_state(Card.age)
    await c.message.answer(texts.ASK_AGE, reply_markup=kb.ages_kb(cfg))


@router.callback_query(StateFilter(Card.age), F.data.startswith("ag:"))
async def got_age(c: CallbackQuery, cfg: Config, state: FSMContext):
    await c.answer()
    await state.update_data(age=c.data[3:], flags=[])
    await state.set_state(Card.flags)
    await c.message.answer(texts.ASK_FLAGS, reply_markup=kb.flags_kb(cfg, []))


@router.callback_query(StateFilter(Card.flags), F.data.startswith("fl:"))
async def toggle_flag(c: CallbackQuery, bot: Bot, cfg: Config, repo: Repo, state: FSMContext):
    fid = c.data[3:]
    flags = list((await state.get_data()).get("flags", []))
    if fid != "done":
        if fid in cfg.flags:
            flags.remove(fid) if fid in flags else flags.append(fid)
        await state.update_data(flags=flags)
        await c.answer()
        await c.message.edit_reply_markup(reply_markup=kb.flags_kb(cfg, flags))
        return
    await c.answer()
    if any(cfg.flags[f].get("ask") for f in flags):
        await state.set_state(Card.note)
        await c.message.answer(texts.ASK_NOTE, reply_markup=kb.skip_kb("nt:skip"))
        return
    await _ask_phone(c.message, bot, cfg, repo, state, c.from_user.id)


@router.message(StateFilter(Card.note), F.text & ~F.text.startswith("/"))
async def got_note(m: Message, bot: Bot, cfg: Config, repo: Repo, state: FSMContext):
    await state.update_data(note=m.text.strip()[:200])
    await _ask_phone(m, bot, cfg, repo, state, m.from_user.id)


@router.callback_query(StateFilter(Card.note), F.data == "nt:skip")
async def skip_note(c: CallbackQuery, bot: Bot, cfg: Config, repo: Repo, state: FSMContext):
    await c.answer()
    await _ask_phone(c.message, bot, cfg, repo, state, c.from_user.id)


async def _ask_phone(msg: Message, bot: Bot, cfg: Config, repo: Repo, state: FSMContext, uid: int):
    o = repo.owner(uid)
    if o is not None and o["phone"]:  # номер уже знаем по прошлой карте
        await _save(msg, bot, cfg, repo, state, uid)
        return
    await state.set_state(Card.phone)
    await msg.answer(texts.ASK_PHONE, reply_markup=kb.phone_reply_kb())


@router.message(StateFilter(Card.phone), F.contact)
async def got_contact(m: Message, bot: Bot, cfg: Config, repo: Repo, state: FSMContext):
    repo.set_phone(m.from_user.id, m.contact.phone_number)
    await _save(m, bot, cfg, repo, state, m.from_user.id)


@router.message(StateFilter(Card.phone), F.text & ~F.text.startswith("/"))
async def got_phone_text(m: Message, bot: Bot, cfg: Config, repo: Repo, state: FSMContext):
    if m.text.strip().lower() != "пропустить":
        repo.set_phone(m.from_user.id, m.text.strip()[:30])
    await _save(m, bot, cfg, repo, state, m.from_user.id)


async def _save(msg: Message, bot: Bot, cfg: Config, repo: Repo, state: FSMContext, uid: int):
    d = await state.get_data()
    await state.clear()
    pet = repo.add_pet(uid, d["name"], d.get("breed_id"), d.get("breed_name", ""), d.get("size"),
                       d.get("age", ""), d.get("flags", []), d.get("note", ""))
    await bot.send_message(uid, "Карта сохранена 🐾", reply_markup=ReplyKeyboardRemove())
    await bot.send_message(uid, texts.card_saved(cfg, pet), reply_markup=kb.card_kb(cfg, pet.id))


@router.callback_query(F.data.startswith("sv:"))
async def send_to_salon(c: CallbackQuery, bot: Bot, cfg: Config, repo: Repo):
    pet = repo.pet(int(c.data[3:]))
    if not pet or pet.owner_id != c.from_user.id:
        await c.answer()
        return
    await ops.send_card_to_salon(bot, cfg, repo, pet)
    await c.answer("Отправлено")
    await c.message.answer(texts.SENT_OWNER, reply_markup=kb.main_menu(cfg))


@router.callback_query(F.data.startswith("sn:"))
async def snooze(c: CallbackQuery, cfg: Config, repo: Repo):
    v = repo.visit(int(c.data[3:]))
    pet = repo.pet(v.pet_id) if v else None
    if not pet or pet.owner_id != c.from_user.id:
        await c.answer()
        return
    v = repo.snooze(v.id, int(cfg.raw["reminder"]["snooze_days"]))
    await c.answer("Ок")
    await c.message.answer(texts.snoozed(v.remind_at))


@router.message(F.text & ~F.text.startswith("/"))
async def free_text(m: Message, cfg: Config, repo: Repo):
    """Вне анкеты: «сколько стоит шпиц» -> ссылка на калькулятор, остальное -> меню."""
    _seen(repo, m.from_user)
    ids = pricing.find_breeds(cfg.raw, m.text, 1)
    if ids:
        q = pricing.quote(cfg.raw, "complex", ids[0])
        name = cfg.breeds[ids[0]]["name"]
        await m.answer(f"{name}, комплекс: <b>{pricing.fmt_range(q['min'], q['max'], cfg.raw['currency'])}</b> (примерно).\n"
                       "Точнее - в калькуляторе: размер, шерсть, колтуны.", reply_markup=kb.main_menu(cfg))
        return
    await m.answer(texts.menu(), reply_markup=kb.main_menu(cfg))
