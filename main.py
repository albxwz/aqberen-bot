from dotenv import load_dotenv
load_dotenv()  # must run before gemini_client is imported

import asyncio
import logging
import os

from telegram import Update
from telegram.constants import ChatAction
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)
from telegram.request import HTTPXRequest

import gemini_client

logging.basicConfig(
    format="%(asctime)s | %(levelname)s | %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)

WELCOME_MESSAGE = """👋 Сәлем! / Привет!

Мен «АҚ БЕРЕН» стоматологиялық клиникасының виртуалды ассистентімін. 🦷
Я — виртуальный ассистент стоматологической клиники «АҚ БЕРЕН».

Маған сұрақ қойыңыз — мен жауап беремін!
Задайте мне вопрос — я отвечу!

Мысалдар / Примеры:
• Жұмыс уақыты қандай? / Какой режим работы?
• Имплант бағасы қанша? / Сколько стоит имплант?
• Қалай жазылуға болады? / Как записаться на приём?
• Балаларды қабылдайсыздар ма? / Принимаете ли детей?

/help — барлық мүмкіндіктер / все возможности"""

HELP_MESSAGE = """ℹ️ Мен мыналарға жауап бере аламын / Я могу ответить на:

🕐 Жұмыс уақыты / Режим работы
📍 Мекен-жай / Адрес клиники
📞 Байланыс / Контакты
💰 Бағалар / Цены на услуги
🦷 Қызметтер / Перечень услуг
📅 Жазылу / Запись на приём
👶 Балалар стоматологиясы / Детская стоматология
🚨 Жедел жәрдем / Экстренная помощь
🏥 Дәрігерлер / Врачи
💳 Сақтандыру / Страховка

Кез келген сұрақты жазыңыз! / Просто напишите свой вопрос!"""


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user_id = update.effective_user.id
    gemini_client.reset_session(user_id)
    await update.message.reply_text(WELCOME_MESSAGE)


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(HELP_MESSAGE)


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user_id = update.effective_user.id
    user_text = update.message.text

    await update.message.chat.send_action(ChatAction.TYPING)

    try:
        reply = await asyncio.to_thread(gemini_client.get_response, user_id, user_text)
    except Exception as exc:
        logger.error("Gemini error for user %s: %s", user_id, exc)
        reply = (
            "Кешіріңіз, қазір техникалық ақаулық орын алды. "
            "Өтінеміз, кейінірек қайталаңыз немесе бізге тікелей хабарласыңыз: "
            "+7 (727) 123-45-67\n\n"
            "Извините, произошла техническая ошибка. "
            "Попробуйте позже или свяжитесь с нами напрямую: +7 (727) 123-45-67"
        )

    await update.message.reply_text(reply)


def main() -> None:
    token = os.environ.get("TELEGRAM_TOKEN")
    if not token:
        raise RuntimeError("TELEGRAM_TOKEN environment variable is not set")

    proxy = os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy")
    builder = Application.builder().token(token)
    if proxy:
        logger.info("Прокси қолданылады / Using proxy: %s", proxy)
        builder = builder.request(HTTPXRequest(proxy=proxy))
    app = builder.build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    logger.info("АҚ БЕРЕН бот іске қосылды / Bot started")
    app.run_polling(drop_pending_updates=True)


if __name__ == "__main__":
    main()
