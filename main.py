import hashlib
import hmac
import json
import os
import threading
import time
from urllib.parse import parse_qsl

import telebot
from telebot.types import LabeledPrice, WebAppInfo, InlineKeyboardMarkup, InlineKeyboardButton
from flask import Flask, request, jsonify
from flask_cors import CORS

import db

# Переменные окружения (на Render: Environment)
TOKEN = os.environ['BOT_TOKEN']              # токен от BotFather
_admin = os.environ.get('ADMIN_ID', '').strip()
ADMIN_ID = int(_admin) if _admin.isdigit() else 0  # ваш Telegram ID (только цифры) — для /refund и /stats
SUPPORT = os.environ.get('SUPPORT_CONTACT', 'напишите администратору бота')

GAME_URL = 'https://kemin1337.github.io/miniature-happiness/'
PRICE_STARS = 1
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
@bot.message_handler(commands=['start'])
def start_message(message):
    u = message.from_user
    db.register_user(u.id, u.username, u.first_name, u.last_name)
    markup = InlineKeyboardMarkup()
    markup.add(
        InlineKeyboardButton(text='🚀 ИГРАТЬ (Треш-тест)', web_app=WebAppInfo(url=GAME_URL)),
        InlineKeyboardButton(
            text='📢 Поделиться с другом',
            url='https://t.me/share/url?url=https://t.me/TreshCheckBot&text=Го проверить наши отношения!'
        ),
    )
    bot.send_message(
        message.chat.id,
        text=(
            "Привет! Это *Треш-тест для пар* 🔥\n\n"
            "Готовы проверить ваши границы, доверие и чувство юмора?\n\n"
            "💀 *UPD / ВНИМАНИЕ, ПАЦАНЫ, ВОЗДУХАНЫ, ГРЯЗНУЛЬКИ, СЕРЬЁЗКИ!*\n\n"
            "Первый запуск может длиться вечность — бот сделан на коленке, "
            "изоленте и вере в лучшее. Если долго им не пользоваться, "
            "он уходит спать и его приходится будить 💤\n\n"
            "Но если эта шайтан-машина вам зайдёт, будут ЖИРНЫЕ обновления! 🔥\n\n"
            "Буду добавлять ваши идеи: от тупейшего хихи-хаха "
            "до реально имбовых функций.\n\n"
            "Поддерживайте проект, кидайте предложения и помогайте "
            "этому недоразумению эволюционировать!\n\n"
            "Кто знает, может, получится что-то легендарное… "
            "Либо серьёзный проект, либо цифровая грязнулька. Другого не дано. 🤡\n\n"
            "👇 *Жмите на кнопку ниже, чтобы начать!*"
        ),
        reply_markup=markup,
        parse_mode='Markdown'
    )


@bot.message_handler(commands=['id'])
def my_id(message):
    bot.send_message(message.chat.id, f'Ваш Telegram ID: {message.from_user.id}')


@bot.message_handler(commands=['help', 'paysupport'])
def support_message(message):
    bot.send_message(
        message.chat.id,
        'Режим «Хардкор» покупается один раз за 1 ⭐ и привязан к вашему аккаунту Telegram — '
        'доступ сохранится на любом устройстве.\n\n'
        f'Вопросы по оплате и возврат: {SUPPORT}.'
    )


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
    if not charge_id:
        bot.reply_to(message, 'Покупка этого пользователя не найдена.')
        return
    try:
        bot.refund_star_payment(uid, charge_id)
        db.delete_purchase(uid)
        bot.reply_to(message, f'✅ Возврат {PRICE_STARS} ⭐ пользователю {uid} выполнен, доступ закрыт.')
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


def run_bot():
    # Регистрируем команды для всех личных чатов при каждом запуске.
    # Это помогает восстановить подсказки команд, даже если список в Telegram не отображается.
    try:
        commands = [
            telebot.types.BotCommand('start', 'Запустить бота'),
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
