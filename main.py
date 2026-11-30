import telebot
from telebot.types import LabeledPrice, WebAppInfo, InlineKeyboardMarkup, InlineKeyboardButton
from flask import Flask, request, jsonify
from flask_cors import CORS
import threading
import os

# ВАШИ ДАННЫЕ
TOKEN = '9125431122:AAFWyVm6O6MAQlha-jQkND6ebqjBcltOWyg'
# Токен, который выдаст BotFather после подключения ЮKassa (Payments -> Connect ЮKassa)
PAYMENT_TOKEN = 'СЮДА_ВСТАВЬТЕ_ПЛАТЕЖНЫЙ_ТОКЕН_ЮKASSA'
GAME_URL = 'https://kemin1337.github.io/miniature-happiness/'

bot = telebot.TeleBot(TOKEN)
app = Flask(__name__)
CORS(app)

@app.route('/create-invoice', methods=['POST', 'OPTIONS'])
def create_invoice():
    if request.method == 'OPTIONS':
        return '', 200
    
    try:
        # ВАЖНО: Формулировка "Услуга", а не "Товар", чтобы не нарушать правила Telegram и 422-ФЗ
        invoice_link = bot.create_invoice_link(
            title='Персональный разбор совместимости пары',
            description='Индивидуальный анализ ваших ответов и рекомендации. (Доступ к режиму Хардкор включен)',
            payload='service_compatibility_analysis',
            provider_token=PAYMENT_TOKEN,  # Токен ЮKassa
            currency='RUB',                 # Рубли
            prices=[LabeledPrice(label='Услуга: разбор совместимости', amount=29900)]  # 299.00 RUB
        )
        return jsonify({'ok': True, 'link': invoice_link})
    except Exception as e:
        print(f"Ошибка создания счета: {e}")
        return jsonify({'ok': False, 'error': str(e)}), 500

@bot.message_handler(commands=['start'])
def start_message(message):
    markup = InlineKeyboardMarkup()
    web_app = WebAppInfo(url=GAME_URL)
    btn_play = InlineKeyboardButton(text='🚀 ИГРАТЬ (Треш-тест)', web_app=web_app)
    btn_share = InlineKeyboardButton(text='📢 Поделиться с другом', url='https://t.me/share/url?url=https://t.me/TreshCheckBot&text=Го проверить наши отношения!')
    markup.add(btn_play, btn_share)

    bot.send_message(
        message.chat.id,
        text="Привет! Это *Треш-тест для пар* 🔥\n\n"
             "Готовы проверить ваши границы, доверие и чувство юмора?\n\n"
             "👇 *Жмите на кнопку ниже, чтобы начать!*",
        reply_markup=markup,
        parse_mode='Markdown'
    )

@bot.pre_checkout_query_handler(func=lambda query: True)
def checkout(pre_checkout_query):
    bot.answer_pre_checkout_query(pre_checkout_query.id, ok=True)

@bot.message_handler(content_types=['successful_payment'])
def got_payment(message):
    bot.send_message(
        message.chat.id,
        '✅ Оплата прошла! Услуга «Персональный разбор» активирована.\n\n'
        'Возвращайтесь в игру через кнопку «Играть»! Режим Хардкор разблокирован. 🔥'
    )

def run_bot():
    bot.infinity_polling()

if __name__ == '__main__':
    threading.Thread(target=run_bot, daemon=True).start()
    port = int(os.environ.get('PORT', 8080))
    app.run(host='0.0.0.0', port=port)
