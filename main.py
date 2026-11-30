import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton, WebAppInfo

TOKEN = '9125431122:AAFWyVm6O6MAQlha-jQkND6ebqjBcltOWyg'
bot = telebot.TeleBot(TOKEN)
GAME_URL = 'https://kemin1337.github.io/miniature-happiness/'

@bot.message_handler(commands=['start'])
def start_message(message):
    markup = InlineKeyboardMarkup()
    web_app = WebAppInfo(url=GAME_URL)
    btn = InlineKeyboardButton(text='🚀 ИГРАТЬ (Треш-тест)', web_app=web_app)
    markup.add(btn)
    bot.send_message(
        message.chat.id,
        text="Привет! Это *Треш-тест для пар* 🔥\n\n"
             "Готовы проверить ваши границы, доверие и чувство юмора?\n"
             "Вас ждут 3 уровня сложности — от легкого флирта до настоящего треша! 😈\n\n"
             "👇 *Жмите на кнопку ниже, чтобы начать!*",
        reply_markup=markup,
        parse_mode='Markdown'
    )

bot.infinity_polling()
