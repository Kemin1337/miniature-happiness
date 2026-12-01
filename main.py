import os
import threading

import telebot
from telebot.types import LabeledPrice, WebAppInfo, InlineKeyboardMarkup, InlineKeyboardButton
from flask import Flask, jsonify
from flask_cors import CORS

# Токен бота берём из переменной окружения (на Render: Environment -> BOT_TOKEN)
TOKEN = os.environ['BOT_TOKEN']
GAME_URL = 'https://kemin1337.github.io/miniature-happiness/'
PRICE_STARS = 149

bot = telebot.TeleBot(TOKEN)
app = Flask(__name__)
CORS(app)


@app.route('/create-invoice', methods=['POST'])
def create_invoice():
    try:
        # Оплата Telegram Stars: валюта XTR, provider_token пустой, сумма — в звёздах (без копеек)
        invoice_link = bot.create_invoice_link(
            title='Режим «Хардкор»',
            description='Полный доступ к режиму «Хардкор»: треш, юмор, измена, деньги + босс-вопросы.',
            payload='hardcore_access',
            provider_token='',
            currency='XTR',
            prices=[LabeledPrice(label='Режим «Хардкор»', amount=PRICE_STARS)]
        )
        return jsonify({'ok': True, 'link': invoice_link})
    except Exception as e:
        print(f'Ошибка создания счета: {e}')
        return jsonify({'ok': False, 'error': str(e)}), 500


@bot.message_handler(commands=['start'])
def start_message(message):
    markup = InlineKeyboardMarkup()
    markup.add(
        InlineKeyboardButton(text='🚀 ИГРАТЬ (Треш-тест)', web_app=WebAppInfo(url=GAME_URL)),
        InlineKeyboardButton(
            text='📢 Поделиться с другом',
            url='https://t.me/share/url?url=https://t.me/TreshCheckBot&text=Может проверим наши отношения?'
        ),
    )
    bot.send_message(
        message.chat.id,
        text="Привет! Это *Треш-тест для пар* 🔥\n\n"
             "Готовы проверить ваши границы, доверие и чувство юмора?\n\n"
             "👇 *Жмите на кнопку ниже, чтобы начать!*",
        reply_markup=markup,
        parse_mode='Markdown'
    )


# Обязательный шаг для любых платежей: подтвердить pre-checkout, иначе оплата не пройдёт
@bot.pre_checkout_query_handler(func=lambda query: True)
def checkout(pre_checkout_query):
    bot.answer_pre_checkout_query(pre_checkout_query.id, ok=True)


@bot.message_handler(content_types=['successful_payment'])
def got_payment(message):
    bot.send_message(
        message.chat.id,
        '✅ Оплата прошла! Режим «Хардкор» разблокирован.\n\n'
        'Возвращайтесь в игру через кнопку «Играть»! 🔥'
    )


def run_bot():
    bot.infinity_polling()


if __name__ == '__main__':
    threading.Thread(target=run_bot, daemon=True).start()
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 8080)))
