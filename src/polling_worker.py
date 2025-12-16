import os
import redis
import time
from dotenv import load_dotenv

from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes, MessageHandler, filters, ConversationHandler

load_dotenv()
TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
if not TOKEN:
    raise ValueError("TELEGRAM_BOT_TOKEN не найден.")

REDIS_HOST = os.getenv("REDIS_HOST", "redis")
REDIS_PORT = 6379

MAX_RETRIES = 5
RETRY_DELAY = 3

for attempt in range(MAX_RETRIES):
    try:
        R = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, decode_responses=True)
        R.ping()
        break
    except redis.exceptions.ConnectionError as e:
        if attempt < MAX_RETRIES - 1:
            time.sleep(RETRY_DELAY)
        else:
            raise RuntimeError(f"Не удалось подключиться к Redis после {MAX_RETRIES} попыток.") from e

GET_USERNAME = 0

async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    await update.message.reply_text(
        'Добро пожаловать в игру Крестики-Нолики! '
        'Для начала, введите ваш игровой никнейм, который указали на сайте'
    )
    return 0

async def get_username(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    game_username = update.message.text.strip() # Оригинальный регистр: Jojo
    chat_id = str(update.effective_chat.id)
    
    # Прямая связка (username в нижнем регистре -> chat_id) для API-сервера
    R.set(f"user:{game_username.lower()}", chat_id)
    # Обратная связка (chat_id -> username в оригинальном регистре) для отображения пользователю
    R.set(f"chat:{chat_id}", game_username) 

    await update.message.reply_text(
        f'Отлично, аккаунт {game_username} привязан к вашему Telegram. '
        'Теперь вы будете получать уведомления.'
    )
    return ConversationHandler.END

async def register_info_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = str(update.effective_chat.id)
    
    # Получаем исходный регистр
    username = R.get(f"chat:{chat_id}")
    
    if username:
        await update.message.reply_text(f"Вы зарегистрированы как: **{username}**.")
    else:
        await update.message.reply_text(
            "Аккаунт не зарегистрирован. "
            "Чтобы зарегистрироваться, нажмите /start и введите свой никнейм."
        )

async def unknown_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text('Неизвестная команда. Используйте /start или /register_info.')
    
async def set_telegram_menu(application: Application):
    await application.bot.set_my_commands([
        ("start", "Начать или перерегистрировать аккаунт"),
        ("register_info", "Проверить статус регистрации"),
    ])

def main():
    application = Application.builder().token(TOKEN).build()

    conv_handler = ConversationHandler(
        entry_points=[CommandHandler("start", start_command)],
        states={
            0: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_username)],
        },
        fallbacks=[CommandHandler("start", start_command)],
    )

    application.add_handler(conv_handler)
    application.add_handler(CommandHandler("register_info", register_info_command))
    application.add_handler(MessageHandler(filters.COMMAND, unknown_command))

    application.post_init = set_telegram_menu
    
    application.run_polling(poll_interval=3)

if __name__ == '__main__':
    main()