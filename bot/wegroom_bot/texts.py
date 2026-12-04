"""Тексты бота (HTML). Короткие: не больше 3 строк там, где это возможно.
Те же формулировки - в эмуляторе public/bot/index.html."""
from __future__ import annotations

from datetime import datetime
from html import escape

from .config import Config
from .db import Pet


def greeting(cfg: Config) -> str:
    return (f"Здравствуйте! Это <b>{escape(cfg.business['name'])}</b> · карта питомца 🐾\n"
            "Заполните карту за минуту - грумер заранее узнает особенности.\n"
            "Цена - в калькуляторе, запись - в YClients.")


def menu() -> str:
    return "Чем помочь?"


ASK_NAME = "Как зовут питомца?"
ASK_BREED = "Порода? Напишите, например, «шпиц», или выберите:"
ASK_SIZE = "Какого размера питомец?"
ASK_AGE = "Сколько лет?"
ASK_FLAGS = "Что важно знать грумеру? Отметьте всё, что подходит:"
ASK_NOTE = "Уточните одной строкой: на что аллергия, какие болезни или операции?"
ASK_PHONE = "Телефон для связи? Кнопка ниже отправит номер из Telegram."
BREED_MANY = "Нашёл несколько пород - уточните:"
BREED_NONE = "Не нашёл такую породу 🙈 Выберите из списка или «Другая»:"
SENT_OWNER = "Готово ✅ Карту увидят администратор и грумер до визита."
PHOTO_ASK = "Пришлите фото до и после (1-2 фото) - отправлю хозяину."


def flags_line(cfg: Config, pet: Pet, salon: bool) -> list[str]:
    out = []
    for fid in pet.flags:
        f = cfg.flags.get(fid)
        if not f:
            continue
        mark = "⚠️ " if salon and f["warn"] else f["icon"] + " "
        line = mark + escape(f["name"])
        if f.get("ask") and pet.note:
            line += f": {escape(pet.note)}"
        out.append(line)
    return out


def pet_card(cfg: Config, pet: Pet, owner=None, salon: bool = False) -> str:
    age = cfg.ages.get(pet.age, {}).get("name", "")
    head = "🐾 <b>Карта питомца</b>" + (" · перед визитом" if salon else "")
    lines = [head, f"<b>{escape(pet.name)}</b> · {escape(pet.breed_name)}" + (f" · {escape(age)}" if age else "")]
    fl = flags_line(cfg, pet, salon)
    lines += fl or ["Особенностей нет"]
    if salon and owner is not None:
        who = escape(owner["name"] or str(owner["id"])) + (f" (@{escape(owner['username'])})" if owner["username"] else "")
        lines.append(f"Хозяин: {who}" + (f" · {escape(owner['phone'])}" if owner["phone"] else ""))
    return "\n".join(lines)


def card_saved(cfg: Config, pet: Pet) -> str:
    return pet_card(cfg, pet) + "\n\nЗапишитесь в YClients и отправьте карту в салон 👇"


def photo_caption(cfg: Config, pet: Pet, weeks: int) -> str:
    return (f"{escape(pet.name)} после груминга в {escape(cfg.business['name'])} ✨\n"
            f"Напомним о следующей стрижке примерно через {weeks} нед.")


def visit_thanks(cfg: Config, pet: Pet, weeks: int) -> str:
    return (f"Спасибо за визит в {escape(cfg.business['name'])} ✨\n"
            f"Напомним о следующей стрижке примерно через {weeks} нед.")


def admin_done(pet: Pet, remind_at: datetime, weeks: int, photo: bool) -> str:
    head = "✅ Фото отправлено хозяину." if photo else "✅ Визит отмечен."
    return f"{head}\n«Пора на стрижку» ({escape(pet.name)}) уйдёт <b>{remind_at:%d.%m}</b>, через {weeks} нед."


def reminder(cfg: Config, pet: Pet, weeks: int) -> str:
    return (f"Пора на стрижку: <b>{escape(pet.name)}</b> ✂️\n"
            f"Прошло {weeks} нед. с прошлого визита в {escape(cfg.business['name'])}.\n"
            "Выберите удобное время:")


def snoozed(at: datetime) -> str:
    return f"Хорошо, напомню {at:%d.%m} ⏰"


def admin_home(pets: int, planned: int) -> str:
    return (f"🧑‍💼 <b>Админ-режим</b>\nПитомцев в базе: <b>{pets}</b> · ждут визита: <b>{planned}</b>\n"
            "/pets - последние карты · /find - поиск по кличке или телефону.\nМожно просто написать кличку или номер.")


def pets_list_title(q: str | None = None) -> str:
    return f"Найдено по «{escape(q)}»:" if q else "<b>Последние карты питомцев</b>"
