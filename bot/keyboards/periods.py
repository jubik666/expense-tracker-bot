from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup


def get_periods_keyboard(periods: list[tuple[int, int]]) -> InlineKeyboardMarkup:
    buttons = []

    for year, month in periods:
        text = f"{month:02d}.{year}"
        callback_data = f"stats:{year}:{month}"
        buttons.append(
            [InlineKeyboardButton(text=text, callback_data=callback_data)]
        )

    return InlineKeyboardMarkup(inline_keyboard=buttons)