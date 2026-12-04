"""Сценарии через dispatcher с фейковой сессией: ни одного запроса в Telegram."""
import datetime as dt

from aiogram.methods import SendPhoto

from wegroom_bot import scheduler
from wegroom_bot.keyboards import BOOK

from .conftest import ADMIN, GROOMER, NOW, OTHER, OWNER, cb, contact, msg, photo

YC = "https://n1169472.yclients.ru/"


def urls(s, uid):
    return [b.url for b in s.buttons(uid) if b.url]


async def fill_card(dp, bot, s, flags=("dryer",), note=None, breed_text="шпиц"):
    await dp.feed_update(bot, msg(OWNER, "/start"))
    await dp.feed_update(bot, cb(OWNER, "pc"))
    assert "Как зовут" in s.last_text(OWNER)
    await dp.feed_update(bot, msg(OWNER, "Буся"))
    assert "Порода" in s.last_text(OWNER)
    await dp.feed_update(bot, msg(OWNER, breed_text))
    assert "Сколько лет" in s.last_text(OWNER)
    await dp.feed_update(bot, cb(OWNER, "ag:young"))
    for f in flags:
        await dp.feed_update(bot, cb(OWNER, f"fl:{f}"))
    await dp.feed_update(bot, cb(OWNER, "fl:done"))
    if note is not None:
        assert "Уточните" in s.last_text(OWNER)
        await dp.feed_update(bot, msg(OWNER, note))
    assert "Телефон" in s.last_text(OWNER)
    await dp.feed_update(bot, contact(OWNER, "+375290000001"))


async def test_start_menu_links(env):
    dp, bot, s = env
    await dp.feed_update(bot, msg(OWNER, "/start"))
    assert "Wegroom" in s.last_text(OWNER)
    u = urls(s, OWNER)
    assert YC in u and any("#calc" in x for x in u)


async def test_card_flow_and_salon_gets_card(env, repo):
    dp, bot, s = env
    await fill_card(dp, bot, s, flags=("dryer", "allergy"), note="на курицу")
    t = s.last_text(OWNER)
    assert "Буся" in t and "Шпиц" in t and "Боится фена" in t and "на курицу" in t
    assert YC in urls(s, OWNER)
    pet = repo.pets_of(OWNER)[0]
    assert pet.flags == ["dryer", "allergy"] and repo.owner(OWNER)["phone"] == "+375290000001"
    await dp.feed_update(bot, cb(OWNER, f"sv:{pet.id}"))
    assert "администратор и грумер" in s.last_text(OWNER)
    for uid in (ADMIN, GROOMER):
        card = s.last_text(uid)
        assert "перед визитом" in card and "⚠️ Боится фена" in card and "+375290000001" in card
    assert [b.callback_data for b in s.buttons(ADMIN)] == ["ph:1", "vd:1"]
    assert s.buttons(GROOMER) == []  # грумеру - только карточка


async def test_flags_toggle_edits_keyboard(env):
    dp, bot, s = env
    await dp.feed_update(bot, cb(OWNER, "pc"))
    await dp.feed_update(bot, msg(OWNER, "Рекс"))
    await dp.feed_update(bot, cb(OWNER, "br:corgi"))
    await dp.feed_update(bot, cb(OWNER, "ag:adult"))
    await dp.feed_update(bot, cb(OWNER, "fl:bites"))
    await dp.feed_update(bot, cb(OWNER, "fl:bites"))
    kb = s.edits()[-1].reply_markup.inline_keyboard
    assert all(not row[0].text.startswith("✅") for row in kb[:-1])


async def test_ambiguous_and_unknown_breed(env):
    dp, bot, s = env
    await dp.feed_update(bot, cb(OWNER, "pc"))
    await dp.feed_update(bot, msg(OWNER, "Тоша"))
    await dp.feed_update(bot, msg(OWNER, "кракозябра"))
    assert "Не нашёл" in s.last_text(OWNER)
    await dp.feed_update(bot, cb(OWNER, "br:other"))
    assert "размера" in s.last_text(OWNER)
    await dp.feed_update(bot, cb(OWNER, "sz:m"))
    assert "Сколько лет" in s.last_text(OWNER)


async def test_after_visit_photo_then_reminder_after_breed_weeks(env, cfg, repo):
    dp, bot, s = env
    await fill_card(dp, bot, s)
    pet = repo.pets_of(OWNER)[0]
    await dp.feed_update(bot, cb(OWNER, f"sv:{pet.id}"))
    await dp.feed_update(bot, cb(ADMIN, "ph:1"))
    assert "фото до и после" in s.last_text(ADMIN)
    await dp.feed_update(bot, photo(ADMIN, "before"))
    p = s.last(OWNER)
    assert isinstance(p, SendPhoto) and p.photo == "before" and "Буся после груминга" in p.caption
    assert YC in urls(s, OWNER)
    assert "16.01" in s.last_text(ADMIN) and "6 нед" in s.last_text(ADMIN)  # 05.12 + 6 недель шпица
    await dp.feed_update(bot, photo(ADMIN, "after"))  # второе фото альбома тоже уходит хозяину
    assert s.last(OWNER).photo == "after"
    n = len(s.sent(OWNER))
    cfg.now = lambda: NOW + dt.timedelta(weeks=6) - dt.timedelta(hours=1)
    assert await scheduler.tick(bot, cfg, repo) == 0
    cfg.now = lambda: NOW + dt.timedelta(weeks=6)
    assert await scheduler.tick(bot, cfg, repo) == 1
    assert len(s.sent(OWNER)) == n + 1
    assert "Пора на стрижку: <b>Буся</b>" in s.last_text(OWNER) and YC in urls(s, OWNER)
    assert await scheduler.tick(bot, cfg, repo) == 0  # повторно не шлём
    await dp.feed_update(bot, cb(OWNER, "sn:1"))
    assert "напомню 23.01" in s.last_text(OWNER).lower()
    cfg.now = lambda: NOW + dt.timedelta(weeks=7)
    assert await scheduler.tick(bot, cfg, repo) == 1


async def test_visit_without_photo(env, repo):
    dp, bot, s = env
    await fill_card(dp, bot, s, flags=())
    await dp.feed_update(bot, cb(OWNER, f"sv:{repo.pets_of(OWNER)[0].id}"))
    await dp.feed_update(bot, cb(ADMIN, "vd:1"))
    assert "Спасибо" in s.last_text(OWNER) and "Визит отмечен" in s.last_text(ADMIN)


async def test_admin_list_and_search(env, repo):
    dp, bot, s = env
    await fill_card(dp, bot, s)
    await dp.feed_update(bot, msg(ADMIN, "/pets"))
    assert [b.callback_data for b in s.buttons(ADMIN)] == ["pt:1"]
    await dp.feed_update(bot, msg(ADMIN, "буся"))
    assert "Найдено" in s.last_text(ADMIN)
    await dp.feed_update(bot, msg(ADMIN, "/find 0001"))
    assert [b.callback_data for b in s.buttons(ADMIN)] == ["pt:1"]
    await dp.feed_update(bot, msg(ADMIN, "/find рекс"))
    assert "ничего не нашлось" in s.last_text(ADMIN)
    await dp.feed_update(bot, cb(ADMIN, "pt:1"))
    assert "Буся" in s.last_text(ADMIN) and "pp:1" in [b.callback_data for b in s.buttons(ADMIN)]


async def test_non_admin_cannot_finish_visit(env, repo):
    dp, bot, s = env
    await fill_card(dp, bot, s)
    await dp.feed_update(bot, cb(OWNER, f"sv:{repo.pets_of(OWNER)[0].id}"))
    await dp.feed_update(bot, cb(OTHER, "vd:1"))
    assert repo.visit(1).status == "planned"


async def test_foreign_pet_is_hidden(env, repo):
    dp, bot, s = env
    await fill_card(dp, bot, s)
    await dp.feed_update(bot, cb(OTHER, "sv:1"))
    assert repo.planned_count() == 0


async def test_free_text_price_hint(env):
    dp, bot, s = env
    await dp.feed_update(bot, msg(OWNER, "Сколько стоит стрижка моего шпица?"))
    t = s.last_text(OWNER)
    assert "Шпиц" in t and "65-80 BYN" in t and "калькулятор" in t


async def test_demo_commands(env, cfg, repo):
    dp, bot, s = env
    await dp.feed_update(bot, msg(OTHER, "/demo_admin"))
    assert OTHER in cfg.admin_ids
    await fill_card(dp, bot, s)
    pet = repo.pets_of(OWNER)[0]
    v = repo.plan_visit(pet.id)
    repo.finish_visit(v.id, 6)
    await dp.feed_update(bot, msg(OWNER, "/demo_remind"))
    assert "Пора на стрижку" in s.last_text(OWNER)
    await dp.feed_update(bot, msg(OWNER, "/demo_reset"))
    assert repo.owner(OWNER) is None and repo.pets_of(OWNER) == []
    await dp.feed_update(bot, msg(OTHER, "/demo_admin"))
    assert OTHER not in cfg.admin_ids


async def test_demo_commands_off_without_demo_mode(env, cfg):
    dp, bot, s = env
    cfg.demo_mode = False
    await dp.feed_update(bot, msg(OTHER, "/demo_admin"))
    assert OTHER not in cfg.admin_ids
