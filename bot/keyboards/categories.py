from aiogram.types import KeyboardButton, ReplyKeyboardMarkup

from bot.constants.categories import CATEGORIES


def get_categories_keyboard() -> ReplyKeyboardMarkup:
    keyboard = [
        [KeyboardButton(text=CATEGORIES[0]), KeyboardButton(text=CATEGORIES[1])],
        [KeyboardButton(text=CATEGORIES[2]), KeyboardButton(text=CATEGORIES[3])],
        [KeyboardButton(text=CATEGORIES[4]), KeyboardButton(text=CATEGORIES[5])],
        [KeyboardButton(text=CATEGORIES[6])],
        [KeyboardButton(text="Отмена")],
    ]

    return ReplyKeyboardMarkup(
        keyboard=keyboard,
        resize_keyboard=True,
    )