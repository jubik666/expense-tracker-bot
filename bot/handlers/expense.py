from datetime import datetime

from aiogram import F, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from bot.constants.categories import CATEGORIES
from bot.constants.texts import HELP_TEXT, WELCOME_TEXT
from bot.database.expenses import (
    add_expense,
    delete_last_expense,
    get_user_all_expenses,
    get_user_expenses,
    get_user_periods,
)
from bot.keyboards.categories import get_categories_keyboard
from bot.keyboards.main_menu import get_main_menu
from bot.keyboards.periods import get_periods_keyboard
from bot.services.history import build_history_text
from bot.services.stats import build_stats_text
from bot.states.expense import ExpenseState
from bot.utils.formatters import format_money

router = Router()


@router.message(Command("start"))
async def send_welcome(message: Message):
    username = message.from_user.username or "друг"

    await message.answer(
        WELCOME_TEXT.format(username=username),
        reply_markup=get_main_menu(),
    )


@router.message(Command("help"))
async def send_help(message: Message):
    await message.answer(
        HELP_TEXT,
        reply_markup=get_main_menu(),
    )


@router.message(F.text == "Помощь")
async def help_button(message: Message):
    await send_help(message)


@router.message(F.text == "Статистика")
async def stats(message: Message):
    now = datetime.now()
    user_expenses = get_user_expenses(message.from_user.id)

    text = build_stats_text(user_expenses, now.year, now.month)

    await message.answer(
        text,
        reply_markup=get_main_menu(),
    )


@router.message(F.text == "Периоды")
async def periods(message: Message):
    periods_list = get_user_periods(message.from_user.id)

    if not periods_list:
        await message.answer(
            "У вас пока нет сохранённых периодов",
            reply_markup=get_main_menu(),
        )
        return

    await message.answer(
        "Выберите период:",
        reply_markup=get_periods_keyboard(periods_list),
    )


@router.callback_query(F.data.startswith("stats:"))
async def stats_by_period(callback: CallbackQuery):
    _, year, month = callback.data.split(":")
    year = int(year)
    month = int(month)

    user_expenses = get_user_expenses(callback.from_user.id, year=year, month=month)
    text = build_stats_text(user_expenses, year, month)

    await callback.message.answer(
        text,
        reply_markup=get_main_menu(),
    )
    await callback.answer()


@router.message(F.text == "История")
async def history(message: Message):
    expenses = get_user_all_expenses(message.from_user.id, limit=10)
    periods = get_user_periods(message.from_user.id)

    text = build_history_text(expenses, periods)

    await message.answer(
        text,
        reply_markup=get_main_menu(),
    )


@router.message(F.text == "Отменить последний расход")
async def undo_last_expense(message: Message):
    deleted = delete_last_expense(message.from_user.id)

    if deleted is None:
        await message.answer(
            "У вас нет расходов для удаления в текущем месяце",
            reply_markup=get_main_menu(),
        )
        return

    await message.answer(
        f"Удалён последний расход: "
        f"{format_money(deleted['amount'])} руб. — {deleted['category']}",
        reply_markup=get_main_menu(),
    )


@router.message(F.text == "Отмена")
async def cancel_action(message: Message, state: FSMContext):
    current_state = await state.get_state()

    if current_state is None:
        await message.answer(
            "Сейчас нечего отменять",
            reply_markup=get_main_menu(),
        )
        return

    await state.clear()
    await message.answer(
        "Действие отменено",
        reply_markup=get_main_menu(),
    )


@router.message(F.text == "Добавить расход")
async def add_expense_handler(message: Message, state: FSMContext):
    await message.answer("Введите сумму расхода:")
    await state.set_state(ExpenseState.waiting_for_amount)


@router.message(ExpenseState.waiting_for_amount)
async def process_amount(message: Message, state: FSMContext):
    try:
        amount = float(message.text)
    except ValueError:
        await message.answer("Введите корректное число")
        return

    if amount.is_integer():
        amount = int(amount)

    await state.update_data(amount=amount)
    await message.answer(
        "Выберите категорию:",
        reply_markup=get_categories_keyboard(),
    )
    await state.set_state(ExpenseState.waiting_for_category)


@router.message(ExpenseState.waiting_for_category)
async def process_category(message: Message, state: FSMContext):
    if message.text not in CATEGORIES:
        await message.answer("Выберите категорию с помощью кнопок")
        return

    category = message.text
    data = await state.get_data()
    amount = data.get("amount")

    add_expense(message.from_user.id, amount, category)

    await message.answer(
        f"Расход сохранён: {format_money(amount)} руб. — {category}",
        reply_markup=get_main_menu(),
    )
    await state.clear()