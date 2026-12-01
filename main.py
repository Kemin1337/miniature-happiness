import hashlib
import hmac
import html
import json
import os
import threading
import time
from urllib.parse import parse_qsl

import telebot
from telebot.types import (
    LabeledPrice, WebAppInfo, InlineKeyboardMarkup, InlineKeyboardButton,
    ReplyKeyboardMarkup, KeyboardButton,
)
from flask import Flask, request, jsonify
from flask_cors import CORS

import db

# Переменные окружения (на Render: Environment)
TOKEN = os.environ['BOT_TOKEN']              # токен от BotFather
_admin = os.environ.get('ADMIN_ID', '').strip()
ADMIN_ID = int(_admin) if _admin.isdigit() else 0  # ваш Telegram ID (только цифры) — для /refund и /stats
SUPPORT = os.environ.get('SUPPORT_CONTACT', 'напишите администратору бота')

GAME_URL = 'https://kemin1337.github.io/miniature-happiness/'
PRICE_STARS = 149
INIT_DATA_MAX_AGE = 7 * 24 * 3600

# Платные вопросы лучше хранить в переменной HARD_QUESTIONS_JSON на Render, а не в публичном репозитории.
# Если переменной нет — читаем файл hard_questions.json (удобно для локальных тестов).
_hq = os.environ.get('HARD_QUESTIONS_JSON')
if _hq:
    HARD_QUESTIONS = json.loads(_hq)
else:
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'hard_questions.json'), encoding='utf-8') as f:
        HARD_QUESTIONS = json.load(f)

db.init()
bot = telebot.TeleBot(TOKEN)
app = Flask(__name__)
CORS(app)


# ---------- проверка, что запрос действительно от пользователя Telegram ----------
def user_from_init_data(init_data):
    """Проверяет подпись initData мини-приложения и возвращает id пользователя (или None)."""
    try:
        data = dict(parse_qsl(init_data, keep_blank_values=True))
        received_hash = data.pop('hash')
        check = '\n'.join(f'{k}={v}' for k, v in sorted(data.items()))
        secret = hmac.new(b'WebAppData', TOKEN.encode(), hashlib.sha256).digest()
        expected = hmac.new(secret, check.encode(), hashlib.sha256).hexdigest()
        if not hmac.compare_digest(expected, received_hash):
            return None
        if time.time() - int(data.get('auth_date', 0)) > INIT_DATA_MAX_AGE:
            return None
        user = json.loads(data['user'])
        uid = int(user['id'])
        db.touch_user(uid, user.get('username'), user.get('first_name'), user.get('last_name'))
        return uid
    except Exception:
        return None


def auth_user():
    body = request.get_json(silent=True) or {}
    return user_from_init_data(body.get('initData', ''))


def bad_auth():
    return jsonify({'ok': False, 'error': 'Откройте игру через Telegram'}), 401


# ---------- API для игры ----------
@app.route('/status', methods=['POST'])
def status():
    uid = auth_user()
    if not uid:
        return bad_auth()
    return jsonify({'ok': True, 'paid': db.has_purchase(uid)})


@app.route('/game-start', methods=['POST'])
def game_start():
    uid = auth_user()
    if not uid:
        return bad_auth()
    db.track_game(uid, completed=False)
    return jsonify({'ok': True})


@app.route('/game-finish', methods=['POST'])
def game_finish():
    uid = auth_user()
    if not uid:
        return bad_auth()
    db.track_game(uid, completed=True)
    return jsonify({'ok': True})


@app.route('/hard-questions', methods=['POST'])
def hard_questions():
    uid = auth_user()
    if not uid:
        return bad_auth()
    if not db.has_purchase(uid):
        return jsonify({'ok': False, 'error': 'not_paid'}), 402
    return jsonify({'ok': True, 'questions': HARD_QUESTIONS})


@app.route('/create-invoice', methods=['POST'])
def create_invoice():
    uid = auth_user()
    if not uid:
        return bad_auth()
    if db.has_purchase(uid):
        return jsonify({'ok': False, 'error': 'already_paid'}), 409
    try:
        # Telegram Stars: валюта XTR, provider_token пустой, сумма — в звёздах
        link = bot.create_invoice_link(
            title='Режим «Хардкор»',
            description='Полный доступ к режиму «Хардкор»: треш, юмор, измена, деньги + босс-вопросы.',
            payload=f'hardcore:{uid}',
            provider_token='',
            currency='XTR',
            prices=[LabeledPrice(label='Режим «Хардкор»', amount=PRICE_STARS)]
        )
        return jsonify({'ok': True, 'link': link})
    except Exception as e:
        print(f'Ошибка создания счета: {e}')
        return jsonify({'ok': False, 'error': str(e)}), 500


@app.route('/', methods=['GET'])
def health():
    return 'ok'  # для пинга (UptimeRobot), чтобы бесплатный Render не засыпал


# ---------- бот ----------
# ---------- главное меню для обычных пользователей ----------
MENU_PLAY = '🎮 Играть'
MENU_STATS = '📊 Моя статистика'
MENU_TOP = '🏆 Рейтинг'
MENU_QUESTION = '🎲 Вопрос дня'
MENU_MOOD = '😂 Поднять настроение'
MENU_HARD = '⭐ Хардкор'
MENU_HELP = '❓ Помощь'
MENU_SUPPORT = '🆘 Поддержка'
MENU_ID = '🆔 Мой ID'
MENU_IDEA = '💡 Предложить идею'


def main_menu():
    """Постоянная клавиатура под полем ввода в личном чате."""
    markup = ReplyKeyboardMarkup(resize_keyboard=True, is_persistent=True, row_width=2)
    markup.add(KeyboardButton(MENU_PLAY, web_app=WebAppInfo(url=GAME_URL)))
    markup.row(KeyboardButton(MENU_STATS), KeyboardButton(MENU_TOP))
    markup.row(KeyboardButton(MENU_QUESTION), KeyboardButton(MENU_MOOD))
    markup.row(KeyboardButton(MENU_HARD), KeyboardButton(MENU_HELP))
    markup.row(KeyboardButton(MENU_IDEA), KeyboardButton(MENU_SUPPORT))
    markup.row(KeyboardButton(MENU_ID))
    return markup


def send_welcome(message):
    bot.send_message(
        message.chat.id,
        "ЙООО! Добро пожаловать в *Треш-тест для пар* 🔥\n\n"
        "Здесь проверяют отношения, чувство юмора и способность "
        "не начать спор из-за ответа «НЕТ». 💀\n\n"
        "Выбирай кнопку в меню снизу. Кнопка «Играть» сразу откроет тест.\n\n"
        "Если бот долго молчал — он не игнорит, он просто просыпается на своей "
        "цифровой раскладушке. 💤",
        reply_markup=main_menu(),
        parse_mode='Markdown'
    )


@bot.message_handler(commands=['start'])
def start_message(message):
    u = message.from_user
    db.register_user(u.id, u.username, u.first_name, u.last_name)
    send_welcome(message)


@bot.message_handler(commands=['menu'])
def menu_command(message):
    send_welcome(message)


@bot.message_handler(func=lambda message: message.text == MENU_STATS)
def personal_stats(message):
    starts, games, completed, first_seen, last_seen, paid = db.user_stats(message.from_user.id)
    status = 'разблокирован ✅' if paid else f'не куплен (⭐ {PRICE_STARS})'
    bot.send_message(
        message.chat.id,
        "📊 *ТВОЁ ДОСЬЕ ТРЕШЕВОГО ИГРОКА*\n\n"
        f"👋 Запусков бота: *{starts}*\n"
        f"🎮 Начато игр: *{games}*\n"
        f"🏁 Завершено игр: *{completed}*\n"
        f"⭐ Хардкор: *{status}*\n\n"
        "Статистика честная. В отличие от обещания «я только один вопросик». 😏",
        reply_markup=main_menu(), parse_mode='Markdown'
    )


@bot.message_handler(func=lambda message: message.text == MENU_TOP)
def leaderboard(message):
    rows = db.top_users(10)
    if not rows:
        text = "🏆 <b>ЗАЛ СЛАВЫ ПОКА ПУСТ</b>\n\nПока никто не завершил игру. Будь первым, легенда!"
    else:
        medals = ['🥇', '🥈', '🥉']
        lines = ['🏆 <b>ТОП ТРЕШ-ИГРОКОВ</b>\n']
        for i, (uid, username, first_name, games) in enumerate(rows, 1):
            raw_name = ('@' + username) if username else (first_name or f'Игрок {uid}')
            name = html.escape(raw_name)
            mark = medals[i-1] if i <= 3 else f'{i}.'
            lines.append(f'{mark} {name} — <b>{games}</b> игр')
        text = '\n'.join(lines) + '\n\nТут рейтинг по завершённым играм. Не по уровню адекватности — такой рейтинг сломал бы сервер. 🤡'
    bot.send_message(message.chat.id, text, reply_markup=main_menu(), parse_mode='HTML')


DAILY_QUESTIONS = [
    'Если бы партнёр мог читать твои мысли 10 минут, ты бы согласился?',
    'Кто из вас дольше продержится без телефона?',
    'Можно ли считать «я уже выхожу» ложью, если человек ещё в полотенце?',
    'Ты бы доверил партнёру выбрать тебе новую причёску вслепую?',
    'Кто из вас первым начнёт спорить, выбирая фильм, а потом уснёт?',
    'Если бы ваши отношения были сериалом, это была бы комедия или триллер?',
    'Ты бы отдал партнёру последний кусок пиццы без внутреннего сожаления?',
    'Кто из вас лучше выживет неделю без доставки еды?',
    'Считается ли «я не голоден» приглашением доесть чужую картошку?',
    'Вы бы смогли вместе собрать шкаф без ссоры и лишних деталей?'
]

MOOD_LINES = [
    'Ты не обязан быть идеальным. Даже Wi-Fi иногда без настроения. 📶',
    'Если сегодня всё пошло не по плану — поздравляю, ты в режиме «Хардкор». 💀',
    'Главное — не терять лицо. Особенно если оно уже в сторис. 🤳',
    'Ты справишься. А если нет — сделай вид, что так и было задумано. 😎',
    'Помни: даже у таракана есть план. Просто он обычно под холодильник. 🪳',
    'Сегодня твой день. Ну или хотя бы один из дней. Не придираемся. ✨',
    'Отношения — командная игра. Иногда вы оба нажимаете не ту кнопку. 🎮'
]


@bot.message_handler(func=lambda message: message.text == MENU_QUESTION)
def daily_question(message):
    import random
    bot.send_message(message.chat.id,
                     '🎲 *ВОПРОС ДНЯ*\n\n' + random.choice(DAILY_QUESTIONS) +
                     '\n\nОтветьте друг другу честно. Или сначала договоритесь, кто моет посуду. 😁',
                     reply_markup=main_menu(), parse_mode='Markdown')


@bot.message_handler(func=lambda message: message.text == MENU_MOOD)
def mood(message):
    import random
    bot.send_message(message.chat.id, '😂 ' + random.choice(MOOD_LINES), reply_markup=main_menu())


@bot.message_handler(func=lambda message: message.text == MENU_HARD)
def hardcore_info(message):
    if db.has_purchase(message.from_user.id):
        answer = '⭐ *Хардкор уже открыт!*\n\nТы официально выбрал сложность «зачем мне спокойная жизнь». Заходи в игру и включай режим. 💀'
    else:
        answer = (f'⭐ *РЕЖИМ «ХАРДКОР»*\n\nОдин раз покупаешь за *{PRICE_STARS} ⭐* — доступ остаётся за твоим Telegram-аккаунтом.\n'
                  'Внутри — самые острые вопросы и босс-уровень.\n\n'
                  'Покупка доступна в самой игре через кнопку разблокировки.')
    bot.send_message(message.chat.id, answer, reply_markup=main_menu(), parse_mode='Markdown')


@bot.message_handler(func=lambda message: message.text == MENU_HELP)
def help_message(message):
    bot.send_message(
        message.chat.id,
        '❓ *КАК ПОЛЬЗОВАТЬСЯ ТРЕШ-ТЕСТОМ*\n\n'
        '🎮 *Играть* — открыть тест для двоих на одном устройстве.\n'
        '📊 *Моя статистика* — посмотреть свои игры.\n'
        '🏆 *Рейтинг* — попасть в зал славы.\n'
        '🎲 *Вопрос дня* — получить тему для разговора.\n'
        '😂 *Поднять настроение* — порция цифрового бреда.\n'
        '⭐ *Хардкор* — информация о платном режиме.\n'
        '🆔 *Мой ID* — узнать свой Telegram ID.\n'
        '🆘 *Поддержка* — помощь с оплатой.\n'
        '💡 *Предложить идею* — отправить предложение разработчику.\n\n'
        'Команды тоже работают: /start, /menu, /help, /id, /paysupport.',
        reply_markup=main_menu(), parse_mode='Markdown'
    )


@bot.message_handler(func=lambda message: message.text == MENU_SUPPORT)
def support_button(message):
    bot.send_message(
        message.chat.id,
        '🆘 *ПОДДЕРЖКА И ОПЛАТА*\n\n'
        f'Режим «Хардкор» покупается один раз за {PRICE_STARS} ⭐ и привязывается к Telegram-аккаунту.\n'
        f'Если оплата прошла, а доступ не появился, напиши: {SUPPORT}.\n\n'
        'Не отправляй никому код входа или пароль — поддержке они не нужны.',
        reply_markup=main_menu(), parse_mode='Markdown'
    )


@bot.message_handler(func=lambda message: message.text == MENU_ID)
def id_button(message):
    bot.send_message(message.chat.id, f'🆔 Твой Telegram ID: `{message.from_user.id}`',
                     reply_markup=main_menu(), parse_mode='Markdown')


@bot.message_handler(func=lambda message: message.text == MENU_IDEA)
def suggest_idea(message):
    if not ADMIN_ID:
        bot.send_message(message.chat.id, '💡 Приём идей пока настраивается. Напиши администратору: ' + SUPPORT,
                         reply_markup=main_menu())
        return
    prompt = bot.send_message(message.chat.id, '💡 Напиши одним сообщением свою идею для бота. Я передам её разработчику.\nДля отмены отправь /cancel.',
                              reply_markup=main_menu())
    bot.register_next_step_handler(prompt, receive_idea)


def receive_idea(message):
    if message.text and message.text.strip() == '/cancel':
        bot.send_message(message.chat.id, 'Окей, идею пока оставим в черновиках. 😎', reply_markup=main_menu())
        return
    if not message.text or not message.text.strip():
        prompt = bot.send_message(message.chat.id, 'Нужен обычный текст. Напиши идею или /cancel.')
        bot.register_next_step_handler(prompt, receive_idea)
        return
    sender = message.from_user
    who = f'@{sender.username}' if sender.username else f'{sender.first_name or "Пользователь"} (ID {sender.id})'
    try:
        bot.send_message(ADMIN_ID, f'💡 Новая идея от {who}\n\n{message.text}')
        bot.send_message(message.chat.id, '🚀 Идея улетела разработчику! Если её добавят — можешь считать себя частью команды.',
                         reply_markup=main_menu())
    except Exception:
        bot.send_message(message.chat.id, 'Не получилось передать идею. Попробуй позже или напиши администратору: ' + SUPPORT,
                         reply_markup=main_menu())


@bot.message_handler(commands=['id'])
def my_id(message):
    bot.send_message(message.chat.id, f'🆔 Твой Telegram ID: {message.from_user.id}', reply_markup=main_menu())


@bot.message_handler(commands=['help'])
def help_command(message):
    help_message(message)


@bot.message_handler(commands=['paysupport'])
def paysupport_command(message):
    support_button(message)


@bot.pre_checkout_query_handler(func=lambda query: True)
def checkout(query):
    # Не даём оплатить второй раз
    if db.has_purchase(query.from_user.id):
        bot.answer_pre_checkout_query(query.id, ok=False, error_message='Режим «Хардкор» у вас уже куплен.')
    else:
        bot.answer_pre_checkout_query(query.id, ok=True)


@bot.message_handler(content_types=['successful_payment'])
def got_payment(message):
    pay = message.successful_payment
    db.add_purchase(message.from_user.id, pay.telegram_payment_charge_id, pay.total_amount)
    bot.send_message(
        message.chat.id,
        '✅ Оплата прошла! Режим «Хардкор» разблокирован.\n\n'
        'Возвращайтесь в игру через кнопку «Играть»! 🔥'
    )


# ---------- команды администратора ----------
@bot.message_handler(commands=['refund'])
def refund(message):
    """/refund <user_id> — вернуть звёзды и закрыть доступ."""
    if message.from_user.id != ADMIN_ID:
        return
    parts = message.text.split()
    if len(parts) != 2 or not parts[1].isdigit():
        bot.reply_to(message, 'Использование: /refund <user_id>')
        return
    uid = int(parts[1])
    charge_id = db.get_charge_id(uid)
    paid_amount = db.get_purchase_amount(uid)
    if not charge_id:
        bot.reply_to(message, 'Покупка этого пользователя не найдена.')
        return
    try:
        bot.refund_star_payment(uid, charge_id)
        db.delete_purchase(uid)
        bot.reply_to(message, f'✅ Возврат {paid_amount or PRICE_STARS} ⭐ пользователю {uid} выполнен, доступ закрыт.')
    except Exception as e:
        bot.reply_to(message, f'Не удалось вернуть: {e}')


def is_admin(user_id):
    return ADMIN_ID != 0 and user_id == ADMIN_ID


def admin_keyboard():
    markup = InlineKeyboardMarkup(row_width=2)
    markup.add(
        InlineKeyboardButton('📊 Статистика', callback_data='admin:stats'),
        InlineKeyboardButton('👥 Пользователи', callback_data='admin:users'),
        InlineKeyboardButton('💳 Покупки', callback_data='admin:purchases'),
        InlineKeyboardButton('📢 Рассылка', callback_data='admin:broadcast'),
        InlineKeyboardButton('🔄 Обновить', callback_data='admin:refresh'),
    )
    return markup


def admin_home(chat_id, message_id=None):
    text = '🛠 *Панель администратора «Треш Тест»*\n\nВыбери нужный раздел:'
    if message_id:
        bot.edit_message_text(text, chat_id, message_id, reply_markup=admin_keyboard(), parse_mode='Markdown')
    else:
        bot.send_message(chat_id, text, reply_markup=admin_keyboard(), parse_mode='Markdown')


@bot.message_handler(commands=['admin'])
def admin_panel(message):
    if not is_admin(message.from_user.id):
        return
    admin_home(message.chat.id)


@bot.message_handler(commands=['stats'])
def stats(message):
    if not is_admin(message.from_user.id):
        return
    show_admin_stats(message.chat.id)


def show_admin_stats(chat_id, message_id=None):
    users, purchases = db.admin_stats()
    total_users, starts, games_started, games_completed = users
    purchase_count, stars = purchases
    text = (
        '📊 *Статистика бота*\n\n'
        f'👥 Пользователей: *{total_users}*\n'
        f'▶️ Запусков бота: *{starts}*\n'
        f'🎮 Начато игр: *{games_started}*\n'
        f'🏁 Завершено игр: *{games_completed}*\n'
        f'💳 Покупок: *{purchase_count}*\n'
        f'⭐ Получено Stars: *{stars}*'
    )
    markup = InlineKeyboardMarkup().add(InlineKeyboardButton('⬅️ В меню', callback_data='admin:home'))
    if message_id:
        bot.edit_message_text(text, chat_id, message_id, reply_markup=markup, parse_mode='Markdown')
    else:
        bot.send_message(chat_id, text, reply_markup=markup, parse_mode='Markdown')


@bot.callback_query_handler(func=lambda call: call.data.startswith('admin:'))
def admin_callbacks(call):
    if not is_admin(call.from_user.id):
        bot.answer_callback_query(call.id, 'Нет доступа', show_alert=True)
        return
    bot.answer_callback_query(call.id)
    action = call.data.split(':', 1)[1]
    if action in ('home', 'refresh'):
        admin_home(call.message.chat.id, call.message.message_id)
    elif action == 'stats':
        show_admin_stats(call.message.chat.id, call.message.message_id)
    elif action == 'users':
        rows = db.recent_users(10)
        lines = ['👥 *Последние пользователи*\n']
        if not rows:
            lines.append('Пока никто не запускал бота через /start.')
        for row in rows:
            uid, username, first_name, starts, games, completed, seen = row
            label = ('@' + username) if username else (first_name or 'Без имени')
            lines.append(f'• {label} — `{uid}`\n  Запуски: {starts}, игр: {games}, завершено: {completed}')
        markup = InlineKeyboardMarkup().add(InlineKeyboardButton('⬅️ В меню', callback_data='admin:home'))
        bot.edit_message_text('\n'.join(lines), call.message.chat.id, call.message.message_id,
                              reply_markup=markup)
    elif action == 'purchases':
        count, total = db.stats()
        markup = InlineKeyboardMarkup().add(InlineKeyboardButton('⬅️ В меню', callback_data='admin:home'))
        bot.edit_message_text(f'💳 *Покупки*\n\nУспешных оплат: *{count}*\nПолучено: *{total}* ⭐',
                              call.message.chat.id, call.message.message_id,
                              reply_markup=markup, parse_mode='Markdown')
    elif action == 'broadcast':
        msg = bot.send_message(call.message.chat.id,
                               '📢 Отправь следующим сообщением текст рассылки.\n\nДля отмены отправь /cancel.')
        bot.register_next_step_handler(msg, process_broadcast)


def process_broadcast(message):
    if not is_admin(message.from_user.id):
        return
    if message.text and message.text.strip() == '/cancel':
        bot.send_message(message.chat.id, 'Рассылка отменена.')
        return
    if not message.text or not message.text.strip():
        msg = bot.send_message(message.chat.id, 'Нужен текст. Отправь текст рассылки или /cancel.')
        bot.register_next_step_handler(msg, process_broadcast)
        return
    ids = db.all_user_ids()
    sent = failed = 0
    for (uid,) in ids:
        try:
            bot.send_message(uid, message.text)
            sent += 1
        except Exception:
            failed += 1
    bot.send_message(message.chat.id, f'✅ Рассылка завершена.\nДоставлено: {sent}\nНе доставлено: {failed}')


@bot.message_handler(content_types=['text'])
def friendly_fallback(message):
    """Вежливый ответ на обычный текст, который не является командой или кнопкой."""
    text = (message.text or '').strip().lower()
    if any(word in text for word in ('оплат', 'звезд', 'платеж', 'возврат', 'купил')):
        support_button(message)
        return
    if any(word in text for word in ('привет', 'здаров', 'здравствуйте', 'хай', 'ку')):
        answer = 'О, живой человек! Привет! 👋 Я на месте. Выбирай кнопку меню — устроим проверку на трешоустойчивость. 💀'
    elif any(word in text for word in ('спасибо', 'благодар')):
        answer = 'Всегда пожалуйста! 😎 Не благодари, лучше пройди тест и проверь, кто из вас двоих главный источник хаоса.'
    elif text.startswith('/'):
        answer = 'Такой команды я пока не знаю. Нажми «❓ Помощь» — там весь список моих талантов. 🤖'
    else:
        answer = 'Я пока не всезнающий ИИ, а бот с характером. 😁 Выбери кнопку меню снизу — там игры, статистика, рейтинг и немного треша.'
    bot.send_message(message.chat.id, answer, reply_markup=main_menu())


def run_bot():
    # Регистрируем команды для всех личных чатов при каждом запуске.
    # Это помогает восстановить подсказки команд, даже если список в Telegram не отображается.
    try:
        commands = [
            telebot.types.BotCommand('start', 'Запустить бота'),
            telebot.types.BotCommand('menu', 'Открыть главное меню'),
            telebot.types.BotCommand('help', 'Помощь и список команд'),
            telebot.types.BotCommand('id', 'Узнать свой Telegram ID'),
            telebot.types.BotCommand('paysupport', 'Поддержка по платежам'),
        ]
        bot.set_my_commands(
            commands,
            scope=telebot.types.BotCommandScopeAllPrivateChats(),
        )
        bot.set_chat_menu_button(
            menu_button=telebot.types.MenuButtonCommands()
        )
        print('Telegram commands and menu button configured')
    except Exception as exc:
        # Не останавливаем бота, если Telegram временно не принял настройки меню.
        print(f'Could not configure Telegram commands/menu: {exc}')

    bot.infinity_polling()


if __name__ == '__main__':
    threading.Thread(target=run_bot, daemon=True).start()
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 8080)))
