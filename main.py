import base64
import re
import hashlib
import hmac
import html
import io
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
from flask import Flask, request, jsonify, g
from flask_cors import CORS

import db

# Переменные окружения (на Render: Environment)
TOKEN = db.cfg('BOT_TOKEN')                   # токен от BotFather
if not TOKEN:
    raise RuntimeError('Не задан BOT_TOKEN: добавьте его в Render (Environment Variables или Secret Files)')
_admin = db.cfg('ADMIN_ID')
ADMIN_ID = int(_admin) if _admin.isdigit() else 0  # ваш Telegram ID (только цифры) — для /refund и /stats
SUPPORT = db.cfg('SUPPORT_CONTACT', 'напишите администратору бота')

GAME_URL = 'https://kemin1337.github.io/miniature-happiness/'
INIT_DATA_MAX_AGE = 7 * 24 * 3600
VERSION = 'v4.2'

# Платные паки. Цена — в звёздах (Telegram Stars). Сами вопросы лежат отдельно, в секретном файле (см. ниже).
PACKS = {
    'hard':    {'title': 'Хардкор',            'price': 149},
    'family':  {'title': 'Семья и будущее',    'price': 99},
    'secrets': {'title': 'Секреты и соцсети',  'price': 99},
}
BUNDLE_DISCOUNT = 0.25  # скидка на набор «все оставшиеся платные паки»


def parse_packs(raw, source):
    """Разбирает JSON с вопросами и прощает типичные ошибки вставки: BOM, лишние кавычки, текст до/после.
    Возвращает словарь {пак: [вопросы]} или None (тогда в логах будет подсказка, что не так)."""
    text = (raw or '').strip().lstrip('\ufeff')
    start, end = text.find('{'), text.rfind('}')
    if start == -1 or end <= start:
        print(f'ВНИМАНИЕ: значение {source} не похоже на JSON (длина {len(text)}, '
              f'код первого символа {ord(text[0]) if text else "-"}). Вставьте заново весь текст из файла PAID_PACKS_JSON.txt.')
        return None
    try:
        data = json.loads(text[start:end + 1])
    except ValueError as e:
        print(f'ВНИМАНИЕ: {source} вставлено не полностью или с искажениями ({e}). Вставьте заново весь текст из файла.')
        return None
    if not isinstance(data, dict) or not all(isinstance(v, list) for v in data.values()):
        print(f'ВНИМАНИЕ: {source} должно быть словарём вида {{"hard": [...], "family": [...], "secrets": [...]}}.')
        return None
    return data


def load_pack_questions():
    """Вопросы платных паков не должны лежать в публичном репозитории. Ищем их по очереди:
    1) PAID_PACKS_JSON (переменная или Secret File); 2) секретный файл paid_packs.json;
    3) файл paid_packs.json рядом с main.py (для локальных тестов);
    4) старая переменная HARD_QUESTIONS_JSON (только пак «Хардкор»)."""
    data = parse_packs(db.cfg('PAID_PACKS_JSON'), 'PAID_PACKS_JSON') if db.cfg('PAID_PACKS_JSON') else None
    if data:
        return data
    here = os.path.dirname(os.path.abspath(__file__))
    for path in ('/etc/secrets/paid_packs.json', os.path.join(here, 'paid_packs.json')):
        if os.path.exists(path):
            with open(path, encoding='utf-8') as f:
                data = parse_packs(f.read(), path)
            if data:
                return data
    legacy = db.cfg('HARD_QUESTIONS_JSON')
    if legacy:
        try:
            return {'hard': json.loads(legacy[legacy.find('['):legacy.rfind(']') + 1])}
        except ValueError:
            print('ВНИМАНИЕ: HARD_QUESTIONS_JSON тоже не читается.')
    raise RuntimeError('Не найдены вопросы платных паков: проверьте переменную PAID_PACKS_JSON (см. сообщения «ВНИМАНИЕ» выше в логах)')


PACK_QUESTIONS = load_pack_questions()
PACKS = {pid: meta for pid, meta in PACKS.items() if PACK_QUESTIONS.get(pid)}  # продаём только паки, у которых есть вопросы

db.init()
bot = telebot.TeleBot(TOKEN)
app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 4 * 1024 * 1024  # картинки результата
CORS(app)
_last_card = {}  # user_id -> время последней отправки картинки (защита от спама)


# ---------- цены и доступ ----------
def plural(n, one, few, many):
    """1 вопрос, 2 вопроса, 5 вопросов."""
    if n % 10 == 1 and n % 100 != 11:
        return one
    if n % 10 in (2, 3, 4) and n % 100 not in (12, 13, 14):
        return few
    return many


def owned_packs(uid):
    """Какие платные паки открыты у пользователя."""
    return {p for p in db.owned(uid) if p in PACKS}


def bundle_price(uid):
    """Цена набора «все оставшиеся паки» для пользователя или None, если набор не нужен (осталось меньше двух)."""
    left = [p for p in PACKS if p not in owned_packs(uid)]
    if len(left) < 2:
        return None
    return max(1, round(sum(PACKS[p]['price'] for p in left) * (1 - BUNDLE_DISCOUNT)))


# ---------- проверка, что запрос действительно от пользователя Telegram ----------
def check_init_data(init_data):
    """Проверяет подпись initData мини-приложения. Возвращает (id пользователя, None) или (None, причина отказа):
    no_init_data — игру открыли не inline-кнопкой; bad_signature — подпись не сошлась (токен на сервере не от этого бота);
    expired — данные устарели; malformed — данные повреждены."""
    if not init_data:
        return None, 'no_init_data'
    try:
        data = dict(parse_qsl(init_data, keep_blank_values=True))
        received_hash = data.pop('hash')
        check = '\n'.join(f'{k}={v}' for k, v in sorted(data.items()))
        secret = hmac.new(b'WebAppData', TOKEN.encode(), hashlib.sha256).digest()
        expected = hmac.new(secret, check.encode(), hashlib.sha256).hexdigest()
        if not hmac.compare_digest(expected, received_hash):
            return None, 'bad_signature'
        if time.time() - int(data.get('auth_date', 0)) > INIT_DATA_MAX_AGE:
            return None, 'expired'
        user = json.loads(data['user'])
        uid = int(user['id'])
    except Exception:
        return None, 'malformed'
    try:
        db.touch_user(uid, user.get('username'), user.get('first_name'), user.get('last_name'))
    except Exception as e:  # сбой записи в базу не должен лишать человека доступа к игре
        print(f'[db] не удалось обновить пользователя {uid}: {e}')
    return uid, None


def user_from_init_data(init_data):
    return check_init_data(init_data)[0]


AUTH_MESSAGES = {
    'no_init_data': 'Игра открыта не тем способом. Напишите боту /start и нажмите кнопку «🚀 Открыть игру».',
    'bad_signature': 'Сервер не узнал ваш аккаунт: токен бота на сервере не совпадает с токеном этого бота (администратору: проверьте BOT_TOKEN на Render).',
    'expired': 'Данные входа устарели. Закройте игру и откройте её заново.',
    'malformed': 'Данные входа повреждены. Закройте игру и откройте её заново.',
}


def read_request():
    body = request.get_json(silent=True) or {}
    uid, reason = check_init_data(body.get('initData', ''))
    g.auth_reason = reason
    return uid, body


def bad_auth():
    reason = getattr(g, 'auth_reason', None) or 'malformed'
    print(f'[auth] отказ в доступе: {reason}')
    return jsonify({'ok': False, 'reason': reason, 'error': AUTH_MESSAGES.get(reason, 'Откройте игру через Telegram')}), 401


# ---------- API для игры ----------
@app.route('/status', methods=['POST'])
def status():
    uid, _ = read_request()
    if not uid:
        return bad_auth()
    return jsonify({
        'ok': True,
        'owned': sorted(owned_packs(uid)),
        'prices': {p: m['price'] for p, m in PACKS.items()},
        'bundle_price': bundle_price(uid),
    })


@app.route('/game-start', methods=['POST'])
def game_start():
    uid, _ = read_request()
    if not uid:
        return bad_auth()
    db.track_game(uid, completed=False)
    return jsonify({'ok': True})


@app.route('/game-finish', methods=['POST'])
def game_finish():
    uid, _ = read_request()
    if not uid:
        return bad_auth()
    db.track_game(uid, completed=True)
    return jsonify({'ok': True})


@app.route('/pack-questions', methods=['POST'])
def pack_questions():
    uid, body = read_request()
    if not uid:
        return bad_auth()
    pack = body.get('pack')
    if pack not in PACKS:
        return jsonify({'ok': False, 'error': 'unknown_pack'}), 404
    if pack not in owned_packs(uid):
        return jsonify({'ok': False, 'error': 'not_paid'}), 402
    return jsonify({'ok': True, 'questions': PACK_QUESTIONS[pack]})


@app.route('/preview', methods=['POST'])
def preview():
    """Один пробный вопрос из платного пака. Для каждого пользователя он всегда один и тот же."""
    uid, body = read_request()
    if not uid:
        return bad_auth()
    pack = body.get('pack')
    if pack not in PACKS:
        return jsonify({'ok': False, 'error': 'unknown_pack'}), 404
    questions = [q for q in PACK_QUESTIONS[pack] if q.get('b') != 'босс'] or PACK_QUESTIONS[pack]
    q = questions[uid % len(questions)]
    return jsonify({'ok': True, 'question': q['t'], 'total': len(PACK_QUESTIONS[pack])})


@app.route('/create-invoice', methods=['POST'])
def create_invoice():
    uid, body = read_request()
    if not uid:
        return bad_auth()
    pack = body.get('pack')
    have = owned_packs(uid)
    if pack == 'bundle':
        price = bundle_price(uid)
        if price is None:
            return jsonify({'ok': False, 'error': 'already_paid'}), 409
        title = 'Все платные паки'
        description = 'Доступ ко всем платным пакам вопросов: ' + ', '.join(PACKS[p]['title'] for p in PACKS if p not in have) + '.'
    elif pack in PACKS:
        if pack in have:
            return jsonify({'ok': False, 'error': 'already_paid'}), 409
        price = PACKS[pack]['price']
        title = f"Пак «{PACKS[pack]['title']}»"
        description = f"Полный доступ к паку вопросов «{PACKS[pack]['title']}»."
    else:
        return jsonify({'ok': False, 'error': 'unknown_pack'}), 404
    try:
        # Telegram Stars: валюта XTR, provider_token пустой, сумма — в звёздах
        link = bot.create_invoice_link(
            title=title, description=description,
            payload=f'{pack}:{uid}',
            provider_token='', currency='XTR',
            prices=[LabeledPrice(label=title, amount=price)]
        )
        return jsonify({'ok': True, 'link': link})
    except Exception as e:
        print(f'Ошибка создания счета: {e}')
        return jsonify({'ok': False, 'error': str(e)}), 500


@app.route('/send-card', methods=['POST'])
def send_card():
    """Принимает PNG с результатом игры и присылает его пользователю в чат с ботом."""
    uid, body = read_request()
    if not uid:
        return bad_auth()
    now = time.time()
    if now - _last_card.get(uid, 0) < 10:
        return jsonify({'ok': False, 'error': 'Подождите несколько секунд'}), 429
    try:
        data = base64.b64decode(body.get('image', '').split(',', 1)[-1], validate=True)
        if not data.startswith(b'\x89PNG') or len(data) > 3 * 1024 * 1024:
            raise ValueError('bad image')
        _last_card[uid] = now
        photo = io.BytesIO(data)
        photo.name = 'result.png'
        bot.send_photo(uid, photo, caption='Наш результат в Треш-тесте 🔥\nПерешлите другу или выложите в историю!\nИграть: https://t.me/TreshCheckBot')
        return jsonify({'ok': True})
    except Exception as e:
        print(f'Ошибка отправки картинки: {e}')
        return jsonify({'ok': False, 'error': 'Не удалось отправить картинку'}), 400


_bot_username = []


def bot_username():
    if not _bot_username:
        try:
            _bot_username.append(bot.get_me().username)
        except Exception as e:
            return f'не удалось определить ({type(e).__name__})'
    return _bot_username[0]


def info_line():
    storage = 'postgres' if db.DATABASE_URL else 'ВРЕМЕННЫЙ файл (DATABASE_URL не задан — покупки пропадут при перезапуске!)'
    return f'ok | {VERSION} | бот: @{bot_username()} | паки: {", ".join(PACKS) or "нет"} | база: {storage}'


@app.route('/', methods=['GET'])
def health():
    """Для пинга (UptimeRobot) — чтобы бесплатный Render не засыпал. Заодно показывает, что реально запущено."""
    return info_line(), 200, {'Content-Type': 'text/plain; charset=utf-8'}


# ---------- бот ----------
# ---------- главное меню для обычных пользователей ----------
MENU_PLAY = '🎮 Играть'
MENU_STATS = '📊 Моя статистика'
MENU_TOP = '🏆 Рейтинг'
MENU_QUESTION = '🎲 Вопрос дня'
MENU_MOOD = '😂 Поднять настроение'
MENU_HARD = '⭐ Платные паки'
MENU_HELP = '❓ Помощь'
MENU_SUPPORT = '🆘 Поддержка'
MENU_ID = '🆔 Мой ID'
MENU_IDEA = '💡 Предложить идею'


def main_menu():
    """Постоянная клавиатура под полем ввода в личном чате."""
    markup = ReplyKeyboardMarkup(resize_keyboard=True, is_persistent=True, row_width=2)
    # Важно: кнопка клавиатуры с web_app запускает игру БЕЗ подписанных данных пользователя (initData),
    # и тогда покупка не работает. Поэтому «Играть» — обычная кнопка, а игру открывает inline-кнопка (play_button).
    markup.add(KeyboardButton(MENU_PLAY))
    markup.row(KeyboardButton(MENU_STATS), KeyboardButton(MENU_TOP))
    markup.row(KeyboardButton(MENU_QUESTION), KeyboardButton(MENU_MOOD))
    markup.row(KeyboardButton(MENU_HARD), KeyboardButton(MENU_HELP))
    markup.row(KeyboardButton(MENU_IDEA), KeyboardButton(MENU_SUPPORT))
    markup.row(KeyboardButton(MENU_ID))
    return markup


def play_button():
    """Inline-кнопка запуска игры: только так Telegram передаёт игре initData (нужно для покупок и статистики)."""
    markup = InlineKeyboardMarkup()
    markup.add(InlineKeyboardButton('🚀 Открыть игру', web_app=WebAppInfo(url=GAME_URL)))
    return markup


def send_welcome(message):
    bot.send_message(
        message.chat.id,
        "ЙООО! Добро пожаловать в *Треш-тест для пар* 🔥\n\n"
        "Здесь проверяют отношения, чувство юмора и способность "
        "не начать спор из-за ответа «НЕТ». 💀\n\n"
        "Выбирай кнопку в меню снизу. Кнопка «Играть» пришлёт кнопку запуска теста.\n\n"
        "Если бот долго молчал — он не игнорит, он просто просыпается на своей "
        "цифровой раскладушке. 💤",
        reply_markup=main_menu(),
        parse_mode='Markdown'
    )
    bot.send_message(message.chat.id, '👇 Жми, чтобы начать:', reply_markup=play_button())


@bot.message_handler(commands=['start'])
def start_message(message):
    u = message.from_user
    db.register_user(u.id, u.username, u.first_name, u.last_name)
    send_welcome(message)


@bot.message_handler(commands=['menu'])
def menu_command(message):
    send_welcome(message)


@bot.message_handler(func=lambda message: message.text == MENU_PLAY)
def play_game(message):
    bot.send_message(message.chat.id, '🎮 Жми кнопку — откроется игра 👇', reply_markup=play_button())


@bot.message_handler(func=lambda message: message.text == MENU_STATS)
def personal_stats(message):
    starts, games, completed, first_seen, last_seen, packs_open = db.user_stats(message.from_user.id)
    status = f'{packs_open} из {len(PACKS)} ✅' if packs_open else 'пока нет'
    bot.send_message(
        message.chat.id,
        "📊 *ТВОЁ ДОСЬЕ ТРЕШЕВОГО ИГРОКА*\n\n"
        f"👋 Запусков бота: *{starts}*\n"
        f"🎮 Начато игр: *{games}*\n"
        f"🏁 Завершено игр: *{completed}*\n"
        f"⭐ Платных паков открыто: *{status}*\n\n"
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
    'Ты согласишься, чтобы партнёр 10 минут читал твои мысли?',
    'Кто из вас дольше продержится без телефона?',
    'Можно ли считать «я уже выхожу» ложью, если человек ещё в полотенце?',
    'Ты доверишь партнёру выбрать тебе причёску вслепую?',
    'Кто из вас первым начнёт спорить, выбирая фильм, а потом уснёт?',
    'Если бы ваши отношения были сериалом, это была бы комедия или триллер?',
    'Ты отдашь партнёру последний кусок пиццы без внутреннего сожаления?',
    'Кто из вас лучше выживет неделю без доставки еды?',
    'Считается ли «я не голоден» приглашением доесть чужую картошку?',
    'Вы сможете вместе собрать шкаф без ссоры и лишних деталей?'
]

MOOD_LINES = [
    'Тебе не нужно быть идеальным. Даже Wi-Fi иногда без настроения. 📶',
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
def paid_packs_info(message):
    have = owned_packs(message.from_user.id)
    lines = []
    for pid, meta in PACKS.items():
        mark = '✅ куплен' if pid in have else f'{meta["price"]} ⭐'
        n = len(PACK_QUESTIONS[pid])
        lines.append(f'• *{meta["title"]}* — {n} {plural(n, "вопрос", "вопроса", "вопросов")} — {mark}')
    answer = ('⭐ *ПЛАТНЫЕ ПАКИ*\n\n' + '\n'.join(lines) +
              '\n\nКаждый пак покупается один раз и остаётся за твоим Telegram-аккаунтом. '
              'Если взять сразу несколько, в игре будет скидка 25% на набор.\n'
              'Покупка — в самой игре: открой её кнопкой «🚀 Открыть игру» и выбери пак.')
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
        '⭐ *Платные паки* — что есть и сколько стоит.\n'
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
        'Платные паки покупаются один раз за звёзды ⭐ и привязываются к Telegram-аккаунту.\n'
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


def parse_payload(payload):
    pack, _, uid = payload.partition(':')
    return pack, int(uid) if uid.isdigit() else 0


@bot.pre_checkout_query_handler(func=lambda query: True)
def checkout(query):
    pack, uid = parse_payload(query.invoice_payload)
    valid = uid == query.from_user.id and (
        (pack == 'bundle' and bundle_price(uid) is not None) or
        (pack in PACKS and pack not in owned_packs(uid))
    )
    if valid:
        bot.answer_pre_checkout_query(query.id, ok=True)
    else:
        bot.answer_pre_checkout_query(query.id, ok=False, error_message='Этот пак у вас уже куплен.')


@bot.message_handler(content_types=['successful_payment'])
def got_payment(message):
    pay = message.successful_payment
    uid = message.from_user.id
    pack, _ = parse_payload(pay.invoice_payload)
    packs = [p for p in PACKS if p not in owned_packs(uid)] if pack == 'bundle' else [pack]
    db.grant(uid, packs, pay.telegram_payment_charge_id, pay.total_amount)
    names = ', '.join(f'«{PACKS[p]["title"]}»' for p in packs if p in PACKS)
    bot.send_message(
        message.chat.id,
        f'✅ Оплата прошла! Открыто: {names}.\n\n'
        'Возвращайтесь в игру через кнопку «Играть»! 🔥'
    )


# ---------- команды администратора ----------
@bot.message_handler(commands=['refund'])
def refund(message):
    """/refund <user_id> [пак] — вернуть звёзды за платёж и закрыть доступ (для набора закрываются все его паки)."""
    if not is_admin(message.from_user.id):
        return
    parts = message.text.split()
    if len(parts) not in (2, 3) or not parts[1].isdigit():
        bot.reply_to(message, 'Использование: /refund <user_id> [hard|family|secrets]')
        return
    uid = int(parts[1])
    charges = db.charges(uid)
    if not charges:
        bot.reply_to(message, 'Покупки этого пользователя не найдены.')
        return
    if len(parts) == 3:
        matching = [c for c, packs in charges.items() if parts[2] in packs]
    else:
        matching = list(charges) if len(charges) == 1 else []
    if len(matching) != 1:
        info = '; '.join(', '.join(p) for p in charges.values())
        bot.reply_to(message, f'Уточните пак: /refund {uid} <пак>. У пользователя куплено: {info}')
        return
    try:
        bot.refund_star_payment(uid, matching[0])
        closed = ', '.join(charges[matching[0]])
        db.delete_charge(uid, matching[0])
        bot.reply_to(message, f'✅ Возврат пользователю {uid} выполнен, доступ закрыт: {closed}.')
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
        per_pack = db.pack_counts()
        by_pack = '\n'.join(f'• {PACKS[p]["title"]}: {n}' for p, n in per_pack.items() if p in PACKS) or '—'
        markup = InlineKeyboardMarkup().add(InlineKeyboardButton('⬅️ В меню', callback_data='admin:home'))
        bot.edit_message_text(f'💳 *Покупки*\n\nУспешных оплат: *{count}*\nПолучено: *{total}* ⭐\n\nОткрыто паков:\n{by_pack}',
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
    if any(word in text for word in ('оплат', 'звезд', 'звёзд', 'платеж', 'платёж', 'возврат', 'купил', 'подписк', 'не работает')):
        support_button(message)
        return
    if re.search(r'\b(привет|здаров\w*|здравствуй\w*|хай|ку|хелло|hi|hello)\b', text):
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
    print('Запуск:', info_line())
    threading.Thread(target=run_bot, daemon=True).start()
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 8080)))
