import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton, WebAppInfo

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
    btn_share = InlineKeyboardButton(text='📢 Поделиться с другом', url='https://t.me/share/url?url=https://t.me/TreshCheckBot&text=Го проверим наши отношения!')
    markup.add(btn_play)
    markup.add(btn_share)

    # Если у вас есть картинка на GitHub, вставьте ссылку сюда (вместо пустых кавычек)
    # Если картинки нет, оставьте кавычки пустыми: PHOTO_URL = ''
    PHOTO_URL = '' 

    if PHOTO_URL:
        try:
            bot.send_photo(
                message.chat.id,
                photo=PHOTO_URL,
                caption="Привет! Это *Треш-тест для пар* 🔥\n\n"
                        "Готовы проверить ваши границы, доверие и чувство юмора?\n"
                        "Вас вопросы разного уровня сложности — от легкого флирта до настоящего треша! 😈\n\n"
                        "👇 *Жмите на кнопку ниже, чтобы начать!*",
                reply_markup=markup,
                parse_mode='Markdown'
            )
        except Exception as e:
            # Если картинка не загрузилась, просто шлем текст, чтобы бот не падал
            bot.send_message(
                message.chat.id,
                text="Привет! Это *Треш-тест для пар* 🔥\n\n"
                     "Готовы проверить ваши границы, доверие и чувство юмора?\n\n"
                     "👇 *Жмите на кнопку ниже, чтобы начать!*",
                reply_markup=markup,
                parse_mode='Markdown'
            )
    else:
        # Если ссылки на картинку нет, шлем просто текст
        bot.send_message(
            message.chat.id,
            text="Привет! Это *Треш-тест для пар* 🔥\n\n"
                 "Готовы проверить ваши границы, доверие и чувство юмора?\n"
                 "Вас ждут 3 уровня сложности — от легкого флирта до настоящего треша! 😈\n\n"
                 "👇 *Жмите на кнопку ниже, чтобы начать!*",
            reply_markup=markup,
            parse_mode='Markdown'
        )

print("Бот запущен...")
bot.infinity_polling()
