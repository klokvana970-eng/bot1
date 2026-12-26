import asyncio
import logging

from aiogram import Bot, Dispatcher, F
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.filters import CommandStart
from aiogram.types import (
    CallbackQuery,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    Message,
)

# ==================== НАСТРОЙКИ ====================
# Токен бота (получить у @BotFather)
BOT_TOKEN = "8672235645:AAFKDi8xNW8nRq2MEzDkGX9nqAv4L77BbcA"

# Ссылка на канал (используется для кнопки-ссылки)
CHANNEL_LINK = "https://t.me/DDDDDDDDDDDDDDDDDK"

# ID канала (для проверки подписки через get_chat_member).
# Должен быть в формате -100XXXXXXXXXX (можно узнать через @userinfobot или @getidsbot)
CHANNEL_ID = -1005864442719

# Ссылка на материал, который выдаётся после подписки
MATERIAL_LINK = "https://ya.ru"
# ===================================================


# Включаем логирование, чтобы видеть ошибки в консоли
logging.basicConfig(level=logging.INFO)

# Создаём бота и диспетчер
bot = Bot(token=BOT_TOKEN, session=session, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
dp = Dispatcher()


def get_start_keyboard() -> InlineKeyboardMarkup:
    """
    Создаёт inline-клавиатуру для команды /start:
    1. Кнопка-ссылка на канал
    2. Кнопка "Проверить подписку" с callback-данными
    """
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="📢 Перейти в канал", url=CHANNEL_LINK)],
            [
                InlineKeyboardButton(
                    text="✅ Проверить подписку",
                    callback_data="check_subscription",
                )
            ],
        ]
    )
    return keyboard


@dp.message(CommandStart())
async def cmd_start(message: Message) -> None:
    """
    Обработчик команды /start.
    Приветствует пользователя и показывает inline-кнопки.
    """
    await message.answer(
        text=(
            "👋 <b>Привет!</b>\n\n"
            "Чтобы получить полезный материал, подпишись на наш канал "
            "и нажми кнопку «Проверить подписку»."
        ),
        reply_markup=get_start_keyboard(),
    )


@dp.callback_query(F.data == "check_subscription")
async def check_subscription(callback: CallbackQuery) -> None:
    """
    Обработчик нажатия кнопки «Проверить подписку».
    Проверяет через get_chat_member, подписан ли пользователь на канал.
    """
    user_id = callback.from_user.id

    try:
        # Запрашиваем информацию о пользователе в канале
        member = await bot.get_chat_member(chat_id=CHANNEL_ID, user_id=user_id)
        status = member.status

        # Статусы, которые считаются "подписан"
        # (member, administrator, creator) — а также restricted,
        # если пользователь не заблокирован в канале
        if status in ("member", "administrator", "creator"):
            # Пользователь подписан — отправляем материал
            await callback.message.answer(
                text=(
                    "🎉 <b>Спасибо за подписку!</b>\n\n"
                    f"Вот ваш материал: {MATERIAL_LINK}"
                )
            )
            # Убираем "часики" с кнопки
            await callback.answer()
        else:
            # Пользователь не подписан — показываем всплывающее уведомление
            await callback.answer(
                text="❗ Вы ещё не подписались на канал!",
                show_alert=True,
            )

    except Exception as e:
        # Если бот не является администратором канала или ID канала указан неверно
        logging.error(f"Ошибка при проверке подписки: {e}")
        await callback.answer(
            text="⚠️ Не удалось проверить подписку. Попробуйте позже.",
            show_alert=True,
        )


async def main() -> None:
    """Точка входа: запуск polling."""
    await dp.start_polling(bot)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        logging.info("Бот остановлен")