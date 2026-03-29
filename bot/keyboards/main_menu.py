from aiogram.types import KeyboardButton, ReplyKeyboardMarkup


def get_main_menu() -> ReplyKeyboardMarkup:
    keyboard = [
        [KeyboardButton(text="Добавить расход")],
        [KeyboardButton(text="Статистика"), KeyboardButton(text="Периоды")],
        [KeyboardButton(text="История"), KeyboardButton(text="Отменить последний расход")],
        [KeyboardButton(text="Помощь")],
    ]

    return ReplyKeyboardMarkup(
        keyboard=keyboard,
        resize_keyboard=True,
    )