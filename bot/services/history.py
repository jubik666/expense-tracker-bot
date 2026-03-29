from bot.utils.formatters import format_money


def build_history_text(expenses: list[dict], periods: list[tuple[int, int]]) -> str:
    if not expenses:
        return "История расходов пуста"

    text = "Последние 10 расходов:\n\n"

    for expense in expenses:
        text += (
            f"{expense['created_at']} | "
            f"{expense['category']} | "
            f"{format_money(expense['amount'])} руб.\n"
        )

    if periods:
        text += "\nМесяцы в истории:\n"
        for year, month in periods:
            text += f"• {month:02d}.{year}\n"

    return text