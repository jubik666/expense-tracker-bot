from bot.utils.formatters import format_money


def build_stats_text(user_expenses: list[dict], year: int, month: int) -> str:
    if not user_expenses:
        return f"У вас пока нет расходов за {month:02d}.{year}"

    total = 0
    categories: dict[str, float] = {}

    for expense in user_expenses:
        amount = expense["amount"]
        category = expense["category"]

        total += amount

        if category not in categories:
            categories[category] = 0

        categories[category] += amount

    average = round(total / len(user_expenses), 2)

    max_expense = max(user_expenses, key=lambda x: x["amount"])
    max_amount = max_expense["amount"]
    max_category = max_expense["category"]

    top_category, top_amount = max(categories.items(), key=lambda x: x[1])

    sorted_categories = sorted(
        categories.items(),
        key=lambda x: x[1],
        reverse=True,
    )

    categories_text = "По категориям:\n\n"
    for category, amount in sorted_categories:
        categories_text += f"{category} — {format_money(amount)} руб.\n"

    return (
        f"Статистика за {month:02d}.{year}\n\n"
        f"Всего расходов: {len(user_expenses)}\n"
        f"Общая сумма: {format_money(total)} руб.\n"
        f"Средний расход: {format_money(average)} руб.\n"
        f"Самая большая трата: {format_money(max_amount)} руб. — {max_category}\n\n"
        f"Топ категория: {top_category} — {format_money(top_amount)} руб.\n\n"
        f"{categories_text}"
    )