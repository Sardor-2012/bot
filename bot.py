import asyncio
from aiogram import Bot, Dispatcher
from aiogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery
from aiogram.filters import Command

TOKEN = "8243949383:AAGOcWNc1cC4AJ7zDm1detr63cfw-8Ahlw4"
ADMIN_ID = 7749487405

bot = Bot(token=TOKEN)
dp = Dispatcher()

PRICE_PER_KK = 15

user_step = {}
user_data = {}

# главное меню
menu = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="💰 Купить вирты", callback_data="buy")],
    [InlineKeyboardButton(text="⭐️ Отзывы", url="https://t.me/RelifOtz")],
    [InlineKeyboardButton(text="📞 Поддержка", url="https://t.me/RelifVirts")]
])

# выбор метода
method_kb = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="🔄 Трейд (1)", callback_data="method_trade")],
    [InlineKeyboardButton(text="🏪 Аукцион (2)", callback_data="method_auction")]
])

def admin_kb(user_id):
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="✅ Оплачено", callback_data=f"paid_{user_id}")]
    ])

# 🔥 КРАСИВОЕ ПРИВЕТСТВИЕ
@dp.message(Command("start"))
async def start(message: Message):
    await message.answer(
        "👋 *Добро пожаловать в Relif Shop*\n\n"
        "💎 Мы — надежный магазин виртов\n"
        "📊 Более 100+ довольных клиентов\n"
        "⭐️ Реальные отзывы и быстрая выдача\n"
        "⚡️ Работаем быстро и без обмана\n\n"
        "💸 Цена: 15⭐️ за 1кк\n\n"
        "👇 Выбери действие:",
        reply_markup=menu,
        parse_mode="Markdown"
    )

# купить
@dp.callback_query(lambda c: c.data == "buy")
async def buy(callback: CallbackQuery):
    await callback.message.answer(
        "📍 Введи заказ:\n\n"
        "Пример:\n"
        "Moscow 20кк"
    )

# ввод заказа (ТОЛЬКО если есть кк)
@dp.message(lambda m: m.text and "кк" in m.text.lower())
async def order(message: Message):
    try:
        text = message.text.lower().split()
        server = text[0]
        amount = int(text[1].replace("кк", ""))

        user_step[message.from_user.id] = {
            "server": server,
            "amount": amount
        }

        await message.answer(
            "📦 Выбери способ:\n\n"
            "1 — Трейд\n"
            "2 — Аукцион",
            reply_markup=method_kb
        )
    except:
        await message.answer("❌ Пример: Moscow 20кк")

# кнопки метода
@dp.callback_query(lambda c: c.data.startswith("method_"))
async def method_btn(callback: CallbackQuery):
    data = user_step.get(callback.from_user.id)
    if not data:
        return await callback.message.answer("Сначала введи заказ")

    method = "Трейд" if callback.data == "method_trade" else "Аукцион"
    price = data["amount"] * PRICE_PER_KK

    user_data[callback.from_user.id] = {
        "user": callback.from_user.username,
        "server": data["server"],
        "amount": data["amount"],
        "price": price,
        "method": method
    }

    await callback.message.answer(
        f"📦 Заказ:\n"
        f"{data['server']} | {data['amount']}кк\n"
        f"{method}\n\n"
        f"💸 Цена: {price} ⭐️\n"
        f"💳 Оплата: @RelifVirts\n\n"
        f"📸 Отправь скрин оплаты"
    )

# выбор цифрами
@dp.message(lambda m: m.text in ["1", "2"])
async def method_text(message: Message):
    data = user_step.get(message.from_user.id)
    if not data:
        return await message.answer("Сначала введи заказ")

    method = "Трейд" if message.text == "1" else "Аукцион"
    price = data["amount"] * PRICE_PER_KK

    user_data[message.from_user.id] = {
        "user": message.from_user.username,
        "server": data["server"],
        "amount": data["amount"],
        "price": price,
        "method": method
    }

    await message.answer(
        f"📦 Заказ:\n"
        f"{data['server']} | {data['amount']}кк\n"
        f"{method}\n\n"
        f"💸 Цена: {price} ⭐️\n"
        f"💳 Оплата: @RelifVirts\n\n"
        f"📸 Отправь скрин оплаты"
    )

# фото (фикс бага!)
@dp.message(lambda m: m.photo and m.from_user.id in user_data)
async def photo(message: Message):
    data = user_data.get(message.from_user.id)

    await bot.send_photo(
        ADMIN_ID,
        message.photo[-1].file_id,
        caption=f"""
🆕 Заказ
@{data['user']}
{data['server']}
{data['amount']}кк
{data['method']}
{data['price']}⭐️
""",
        reply_markup=admin_kb(message.from_user.id)
    )

    await message.answer("✅ Скрин отправлен, ожидайте подтверждения")

# подтверждение
@dp.callback_query(lambda c: c.data.startswith("paid_"))
async def paid(callback: CallbackQuery):
    uid = int(callback.data.split("_")[1])
    await bot.send_message(uid, "✅ Оплата подтверждена")

# запуск
async def main():
    print("Бот запущен ✅")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
