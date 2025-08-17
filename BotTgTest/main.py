import os
import hmac
import hashlib
import requests
from flask import Flask, request, jsonify
from telegram import Bot, Update
from telegram.ext import Application, CommandHandler, ContextTypes

app = Flask(__name__)

TOKEN = os.getenv("7813017302:AAG7812iOhEwbGiC_HAzTwXFfM34MocEeTo")  # Токен бота
SECRET_KEY = os.getenv("SekretKey")  # Секретный ключ
REF_LINK = "https://1wilib.life/casino/list?open=register&p=7c8f&subid={tg_id}"

# Инициализация бота
bot = Bot(token=TOKEN)
application = Application.builder().token(TOKEN).build()

@app.route('/')
def home():
    return "Бот работает! Используйте /start в Telegram"

@app.route('/webhook', methods=['POST'])
def webhook():
    try:
        data = request.json
        # Проверка подписи
        if not verify_signature(data):
            return jsonify({"status": "invalid signature"}), 403
        
        tg_id = data['tg_id']
        win_id = data['win_id']
        
        # Отправляем уведомление пользователю
        bot.send_message(
            chat_id=tg_id,
            text=f"🎉 *Регистрация подтверждена!*\n\nID в 1win: `{win_id}`\nДоступ открыт!",
            parse_mode="Markdown"
        )
        
        return jsonify({"status": "success"}), 200
    
    except Exception as e:
        return jsonify({"status": "error", "error": str(e)}), 500

def verify_signature(data):
    """Проверка HMAC подписи"""
    received_sign = data.get('signature', '')
    payload = f"{data['tg_id']}{data['win_id']}"
    computed_sign = hmac.new(
        SECRET_KEY.encode(),
        payload.encode(),
        hashlib.sha256
    ).hexdigest()
    return computed_sign == received_sign

# Команда /start
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    tg_id = update.effective_user.id
    ref_link = REF_LINK.format(tg_id=tg_id)
    await update.message.reply_text(
        f"🔥 Ваша персональная ссылка для регистрации:\n\n{ref_link}\n\n"
        "После регистрации доступ откроется автоматически!",
        disable_web_page_preview=True
    )

if __name__ == '__main__':
    # Регистрируем обработчики
    application.add_handler(CommandHandler("start", start))
    
    # Запускаем бот в фоновом режиме
    import threading
    threading.Thread(target=application.run_polling).start()
    
    # Запускаем Flask сервер
    app.run(host='0.0.0.0', port=3000)