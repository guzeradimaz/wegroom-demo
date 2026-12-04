from aiogram.fsm.state import State, StatesGroup


class Card(StatesGroup):
    name = State()
    breed = State()
    size = State()
    age = State()
    flags = State()
    note = State()
    phone = State()


class Admin(StatesGroup):
    photo = State()
    find = State()
