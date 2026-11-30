import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton, WebAppInfo, LabeledPrice

# ВАШ ТОКЕН
TOKEN = '9125431122:AAFWyVm6O6MAQlha-jQkND6ebqjBcltOWyg'
bot = telebot.TeleBot(TOKEN)
GAME_URL = 'https://kemin1337.github.io/miniature-happiness/'

@bot.message_handler(commands=['start'])
def start_message(message):
    markup = InlineKeyboardMarkup()
    web_app = WebAppInfo(url=GAME_URL)
    
    # Кнопки
    btn_play = InlineKeyboardButton(text='🚀 ИГРАТЬ (Треш-тест)', web_app=web_app)
    btn_buy = InlineKeyboardButton(text='⭐ Купить Хардкор за 149 Stars', callback_data='buy_hardcore')
    btn_share = InlineKeyboardButton(text='📢 Поделиться с другом', url='https://t.me/share/url?url=https://t.me/TreshCheckBot&text=Го проверить наши отношения!')
    
    markup.add(btn_play)
    markup.add(btn_buy)
    markup.add(btn_share)

    bot.send_message(
        message.chat.id,
        text="Привет! Это *Треш-тест для пар* 🔥\n\n"
             "Готовы проверить ваши границы, доверие и чувство юмора?\n"
             "Вас ждут 3 уровня сложности — от легкого флирта до настоящего треша! 😈\n\n"
             "👇 *Жмите на кнопку ниже, чтобы начать!*",
        reply_markup=markup,
        parse_mode='Markdown'
    )

# Обработчик кнопки покупки
@bot.callback_query_handler(func=lambda call: call.data == 'buy_hardcore')
def buy_hardcore(call):
    bot.send_invoice(
        chat_id=call.message.chat.id,
        title='Доступ к режиму «Хардкор»',
        description='Самые жесткие вопросы про измены, деньги и доверие. 149 Stars — и вы готовы к проверке!',
        invoice_payload='hardcore_access_149',
        provider_token='',  # Пустая строка для Telegram Stars
        currency='XTR',     # XTR = Telegram Stars
        prices=[LabeledPrice(label='Хардкор', amount=149)]
    )
    bot.answer_callback_query(call.id)

# Подтверждение оплаты (обязательно для Stars)
@bot.pre_checkout_query_handler(func=lambda query: True)
def checkout(pre_checkout_query):
    bot.answer_pre_checkout_query(pre_checkout_query.id, ok=True)

# Успешная оплата
@bot.message_handler(content_types=['successful_payment'])
def got_payment(message):
    bot.send_message(
        message.chat.id,
        '✅ Оплата прошла! Режим «Хардкор» разблокирован.\n\n'
        'Заходите в игру через кнопку «Играть» — и выбирайте Хардкор! 🔥'
    )

print("Бот запущен...")
bot.infinity_polling()
