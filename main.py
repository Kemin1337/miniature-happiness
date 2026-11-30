import telebot
from telebot.types import LabeledPrice, WebAppInfo, InlineKeyboardMarkup, InlineKeyboardButton
from flask import Flask, request, jsonify
from flask_cors import CORS
import threading
import os

# ВАШ ТОКЕН
TOKEN = '9125431122:AAFWyVm6O6MAQlha-jQkND6ebqjBcltOWy'
GAME_URL = 'https://kemin1337.github.io/miniature-happiness/'

bot = telebot.TeleBot(TOKEN)

# Создаем веб-сервер для API
app = Flask(__name__)
CORS(app) # Разрешаем запросы с вашего сайта

@app.route('/create-invoice', methods=['POST', 'OPTIONS'])
def create_invoice():
    if request.method == 'OPTIONS':
        return '', 200
    
    try:
        # Создаем ссылку на оплату 149 Stars
        invoice_link = bot.create_invoice_link(
            title='Доступ к режиму «Хардкор»',
            description='Самые жесткие вопросы про измены, деньги и доверие.',
            payload='hardcore_access_149',
            provider_token='',
            currency='XTR',
            prices=[LabeledPrice(label='Хардкор', amount=149)]
        )
        return jsonify({'ok': True, 'link': invoice_link})
    except Exception as e:
        print(f"Ошибка создания счета: {e}")
        return jsonify({'ok': False, 'error': str(e)}), 500

# Команда /start в боте
@bot.message_handler(commands=['start'])
def start_message(message):
    markup = InlineKeyboardMarkup()
    web_app = WebAppInfo(url=GAME_URL)
    btn_play = InlineKeyboardButton(text='🚀 ИГРАТЬ (Треш-тест)', web_app=web_app)
    btn_share = InlineKeyboardButton(text='📢 Поделиться с другом', url='https://t.me/share/url?url=https://t.me/TreshCheckBot&text=Го проверить наши отношения!')
    
    markup.add(btn_play)
    markup.add(btn_share)

    bot.send_message(
        message.chat.id,
        text="Привет! Это *Треш-тест для пар* 🔥\n\n"
             "Готовы проверить ваши границы, доверие и чувство юмора?\n\n"
             "👇 *Жмите на кнопку ниже, чтобы начать!*",
        reply_markup=markup,
        parse_mode='Markdown'
    )

# Подтверждение оплаты (обязательно для Stars)
@bot.pre_checkout_query_handler(func=lambda query: True)
def checkout(pre_checkout_query):
    bot.answer_pre_checkout_query(pre_checkout_query.id, ok=True)

# Успешная оплата (бот пришлет сообщение в чат)
@bot.message_handler(content_types=['successful_payment'])
def got_payment(message):
    bot.send_message(
        message.chat.id,
        '✅ Оплата прошла! Режим «Хардкор» разблокирован.\n\n'
        'Возвращайтесь в игру через кнопку «Играть»! 🔥'
    )

# Запускаем бота и сервер
def run_bot():
    bot.infinity_polling()

if __name__ == '__main__':
    # Запускаем бота в отдельном потоке
    threading.Thread(target=run_bot, daemon=True).start()
    # Запускаем веб-сервер (Render требует порт из переменной окружения)
    port = int(os.environ.get('PORT', 8080))
    app.run(host='0.0.0.0', port=port)
