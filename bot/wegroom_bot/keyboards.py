"""Инлайн-клавиатуры. Запись всегда ведёт в их YClients, своей записи у бота нет."""
from __future__ import annotations

from aiogram.types import InlineKeyboardButton as Btn
from aiogram.types import InlineKeyboardMarkup as Kb
from aiogram.types import KeyboardButton, ReplyKeyboardMarkup

from .config import Config
from .db import Pet

BOOK = "🗓 Записаться в YClients"
PRICE = "💰 Сколько стоит"


def book_btn(cfg: Config, text: str = BOOK) -> Btn:
    return Btn(text=text, url=cfg.booking_url)


def main_menu(cfg: Config) -> Kb:
    return Kb(inline_keyboard=[
        [Btn(text="🐾 Карта питомца", callback_data="pc")],
        [Btn(text=PRICE, url=cfg.calculator_url), book_btn(cfg, "🗓 Записаться")],
        [Btn(text="📍 Адрес и контакты", callback_data="ad")],
    ])


def contacts_kb(cfg: Config) -> Kb:
    b = cfg.business
    return Kb(inline_keyboard=[
        [Btn(text="🗺 Яндекс.Карты", url=b["maps"]["yandex"])],
        [Btn(text="WhatsApp", url=b["whatsapp"]), Btn(text="Telegram", url=b["telegram"])],
        [book_btn(cfg)],
        [Btn(text="← Меню", callback_data="m")],
    ])


def my_pets(pets: list[Pet]) -> Kb:
    rows = [[Btn(text=f"🐶 {p.name} · {p.breed_name}", callback_data=f"pv:{p.id}")] for p in pets]
    rows.append([Btn(text="➕ Добавить питомца", callback_data="pn")])
    rows.append([Btn(text="← Меню", callback_data="m")])
    return Kb(inline_keyboard=rows)


def breeds_kb(cfg: Config, ids: list[str]) -> Kb:
    br = cfg.breeds
    rows, row = [], []
    for bid in ids:
        row.append(Btn(text=br[bid]["name"], callback_data=f"br:{bid}"))
        if len(row) == 2:
            rows.append(row)
            row = []
    if row:
        rows.append(row)
    if "other" not in ids:
        rows.append([Btn(text=br["other"]["name"], callback_data="br:other")])
    return Kb(inline_keyboard=rows)


def sizes_kb(cfg: Config) -> Kb:
    return Kb(inline_keyboard=[[Btn(text=f"{s['name']} · {s['hint']}", callback_data=f"sz:{s['id']}")] for s in cfg.raw["sizes"]])


def ages_kb(cfg: Config) -> Kb:
    a = cfg.raw["pet"]["ages"]
    return Kb(inline_keyboard=[[Btn(text=x["name"], callback_data=f"ag:{x['id']}") for x in a[:2]],
                               [Btn(text=x["name"], callback_data=f"ag:{x['id']}") for x in a[2:]]])


def flags_kb(cfg: Config, chosen: list[str]) -> Kb:
    rows = [[Btn(text=("✅ " if f["id"] in chosen else "▫️ ") + f["name"], callback_data=f"fl:{f['id']}")]
            for f in cfg.raw["pet"]["flags"]]
    rows.append([Btn(text="Готово →" if chosen else "Ничего из этого →", callback_data="fl:done")])
    return Kb(inline_keyboard=rows)


def skip_kb(data: str) -> Kb:
    return Kb(inline_keyboard=[[Btn(text="Пропустить", callback_data=data)]])


def phone_reply_kb() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(keyboard=[[KeyboardButton(text="📱 Отправить номер", request_contact=True)],
                                         [KeyboardButton(text="Пропустить")]],
                               resize_keyboard=True, one_time_keyboard=True)


def card_kb(cfg: Config, pet_id: int) -> Kb:
    return Kb(inline_keyboard=[
        [book_btn(cfg)],
        [Btn(text="📤 Я записан(а) - отправить карту в салон", callback_data=f"sv:{pet_id}")],
        [Btn(text="← Меню", callback_data="m")],
    ])


def after_visit_kb(cfg: Config) -> Kb:
    return Kb(inline_keyboard=[
        [book_btn(cfg, "🗓 Записаться снова")],
        [Btn(text="⭐ Отзыв на Яндекс.Картах", url=cfg.business["maps"]["yandex"])],
    ])


def reminder_kb(cfg: Config, vid: int) -> Kb:
    return Kb(inline_keyboard=[
        [book_btn(cfg)],
        [Btn(text="⏰ Напомнить через неделю", callback_data=f"sn:{vid}")],
    ])


# --- салон ---
def salon_card_kb(vid: int) -> Kb:
    return Kb(inline_keyboard=[
        [Btn(text="📸 Визит прошёл: фото до/после", callback_data=f"ph:{vid}")],
        [Btn(text="✅ Визит прошёл, без фото", callback_data=f"vd:{vid}")],
    ])


def admin_pets_kb(pets: list[Pet]) -> Kb:
    return Kb(inline_keyboard=[[Btn(text=f"{p.name} · {p.breed_name}", callback_data=f"pt:{p.id}")] for p in pets])


def admin_pet_kb(pet_id: int) -> Kb:
    return Kb(inline_keyboard=[
        [Btn(text="📸 Визит прошёл: фото до/после", callback_data=f"pp:{pet_id}")],
        [Btn(text="✅ Визит прошёл, без фото", callback_data=f"pd:{pet_id}")],
    ])
