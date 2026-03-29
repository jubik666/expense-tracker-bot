def format_money(amount) -> str:
    if isinstance(amount, float) and amount.is_integer():
        return str(int(amount))

    if isinstance(amount, float):
        return f"{amount:.2f}".rstrip("0").rstrip(".")

    return str(amount)