\"""Хранилище пользователей, игровой статистики и покупок."""
import os
import sqlite3
import threading

_lock = threading.Lock()


def cfg(name, default=''):
    """Читает настройку из переменной окружения Render, а если её нет — из Secret File с таким же именем.
    Так всё работает, куда бы вы её ни добавили: в Environment Variables или в Secret Files."""
    value = os.environ.get(name)
    if value:
        return value.strip()
    try:
        with open(f'/etc/secrets/{name}', encoding='utf-8') as f:
            return f.read().strip()
    except OSError:
        return default


DATABASE_URL = cfg('DATABASE_URL') or None

if DATABASE_URL:
    import psycopg2
    PH = '%s'

    def _connect():
        return psycopg2.connect(DATABASE_URL)
else:
    PH = '?'

    def _connect():
        return sqlite3.connect(cfg('SQLITE_PATH', 'purchases.db'))


def _run(sql, params=(), fetch=None):
    with _lock:
        conn = _connect()
        try:
            cur = conn.cursor()
            cur.execute(sql, params)
            result = cur.fetchone() if fetch == 'one' else cur.fetchall() if fetch == 'all' else None
            conn.commit()
            return result
        finally:
            conn.close()


def init():
    _run('CREATE TABLE IF NOT EXISTS pack_purchases ('
         'user_id BIGINT NOT NULL, pack_id TEXT NOT NULL, charge_id TEXT NOT NULL, amount INTEGER NOT NULL, '
         'paid_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP, PRIMARY KEY (user_id, pack_id))')
    _run('CREATE TABLE IF NOT EXISTS users ('
         'user_id BIGINT PRIMARY KEY, username TEXT, first_name TEXT, last_name TEXT, '
         'starts INTEGER NOT NULL DEFAULT 0, games_started INTEGER NOT NULL DEFAULT 0, '
         'games_completed INTEGER NOT NULL DEFAULT 0, first_seen TIMESTAMP DEFAULT CURRENT_TIMESTAMP, '
         'last_seen TIMESTAMP DEFAULT CURRENT_TIMESTAMP)')
    _migrate_legacy()


def _migrate_legacy():
    """Переносит покупки из старой таблицы purchases (был один платный режим «Хардкор») и удаляет её."""
    try:
        rows = _run('SELECT user_id, charge_id, amount FROM purchases', fetch='all')
    except Exception:
        return  # старой таблицы нет — переносить нечего
    for user_id, charge_id, amount in rows:
        grant(user_id, ['hard'], charge_id, amount)
    _run('DROP TABLE purchases')


def touch_user(user_id, username=None, first_name=None, last_name=None):
    sql = (f'INSERT INTO users (user_id, username, first_name, last_name, starts) '
           f'VALUES ({PH}, {PH}, {PH}, {PH}, 0) '
           f'ON CONFLICT (user_id) DO UPDATE SET username=excluded.username, '
           f'first_name=excluded.first_name, last_name=excluded.last_name, last_seen=CURRENT_TIMESTAMP')
    _run(sql, (user_id, username, first_name, last_name))


def register_user(user_id, username=None, first_name=None, last_name=None):
    sql = (f'INSERT INTO users (user_id, username, first_name, last_name, starts) '
           f'VALUES ({PH}, {PH}, {PH}, {PH}, 1) '
           f'ON CONFLICT (user_id) DO UPDATE SET username=excluded.username, '
           f'first_name=excluded.first_name, last_name=excluded.last_name, '
           f'starts=users.starts+1, last_seen=CURRENT_TIMESTAMP')
    _run(sql, (user_id, username, first_name, last_name))


def track_game(user_id, completed=False):
    column = 'games_completed' if completed else 'games_started'
    _run(f'UPDATE users SET {column}={column}+1, last_seen=CURRENT_TIMESTAMP WHERE user_id={PH}', (user_id,))


def admin_stats():
    users = _run('SELECT COUNT(*), COALESCE(SUM(starts),0), COALESCE(SUM(games_started),0), '
                 'COALESCE(SUM(games_completed),0) FROM users', fetch='one')
    purchases = stats()
    return tuple(int(x or 0) for x in users), purchases


def recent_users(limit=10, offset=0):
    return _run(f'SELECT user_id, username, first_name, starts, games_started, games_completed, last_seen '
                f'FROM users ORDER BY last_seen DESC LIMIT {PH} OFFSET {PH}', (limit, offset), 'all') or []


def all_user_ids():
    return _run('SELECT user_id FROM users ORDER BY user_id', fetch='all') or []


def owned(user_id):
    """Множество id паков, которые открыты у пользователя."""
    rows = _run(f'SELECT pack_id FROM pack_purchases WHERE user_id = {PH}', (user_id,), 'all') or []
    return {r[0] for r in rows}


def grant(user_id, pack_ids, charge_id, total_amount):
    """Открывает паки. Сумму платежа пишем в первую строку (в остальные — 0), чтобы статистика не удваивалась."""
    have = owned(user_id)
    first = True
    for pack_id in pack_ids:
        if pack_id in have:
            continue
        _run(f'INSERT INTO pack_purchases (user_id, pack_id, charge_id, amount) VALUES ({PH}, {PH}, {PH}, {PH})',
             (user_id, pack_id, charge_id, total_amount if first else 0))
        first = False


def charges(user_id):
    """{charge_id: [pack_id, ...]} — платежи пользователя и то, что они открыли."""
    rows = _run(f'SELECT charge_id, pack_id FROM pack_purchases WHERE user_id = {PH}', (user_id,), 'all') or []
    result = {}
    for charge_id, pack_id in rows:
        result.setdefault(charge_id, []).append(pack_id)
    return result


def delete_charge(user_id, charge_id):
    _run(f'DELETE FROM pack_purchases WHERE user_id = {PH} AND charge_id = {PH}', (user_id, charge_id))


def stats():
    """(число платежей, получено звёзд)"""
    row = _run('SELECT COUNT(DISTINCT charge_id), COALESCE(SUM(amount), 0) FROM pack_purchases', fetch='one')
    return int(row[0]), int(row[1])


def pack_counts():
    """{pack_id: сколько раз открыт}"""
    return dict(_run('SELECT pack_id, COUNT(*) FROM pack_purchases GROUP BY pack_id', fetch='all') or [])


def user_stats(user_id):
    """Личная статистика пользователя: запуски, игры, завершения и число открытых платных паков."""
    row = _run(
        f'SELECT starts, games_started, games_completed, first_seen, last_seen '
        f'FROM users WHERE user_id={PH}', (user_id,), 'one'
    )
    if not row:
        return (0, 0, 0, None, None, 0)
    return (int(row[0] or 0), int(row[1] or 0), int(row[2] or 0), row[3], row[4], len(owned(user_id)))


def top_users(limit=10):
    """Рейтинг по числу завершённых игр; пользователи без игр не попадают в топ."""
    return _run(
        f'SELECT user_id, username, first_name, games_completed '
        f'FROM users WHERE games_completed > 0 '
        f'ORDER BY games_completed DESC, last_seen DESC LIMIT {PH}',
        (limit,), 'all'
    ) or []
