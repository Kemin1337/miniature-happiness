"""Хранилище пользователей, игровой статистики и покупок."""
import os
import sqlite3
import threading

DATABASE_URL = os.environ.get('DATABASE_URL')
_lock = threading.Lock()

if DATABASE_URL:
    import psycopg2
    PH = '%s'

    def _connect():
        return psycopg2.connect(DATABASE_URL)
else:
    PH = '?'

    def _connect():
        return sqlite3.connect(os.environ.get('SQLITE_PATH', 'purchases.db'))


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
    _run('CREATE TABLE IF NOT EXISTS purchases ('
         'user_id BIGINT PRIMARY KEY, charge_id TEXT NOT NULL, amount INTEGER NOT NULL, '
         'paid_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)')
    _run('CREATE TABLE IF NOT EXISTS users ('
         'user_id BIGINT PRIMARY KEY, username TEXT, first_name TEXT, last_name TEXT, '
         'starts INTEGER NOT NULL DEFAULT 0, games_started INTEGER NOT NULL DEFAULT 0, '
         'games_completed INTEGER NOT NULL DEFAULT 0, first_seen TIMESTAMP DEFAULT CURRENT_TIMESTAMP, '
         'last_seen TIMESTAMP DEFAULT CURRENT_TIMESTAMP)')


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


def add_purchase(user_id, charge_id, amount):
    if has_purchase(user_id):
        return
    _run(f'INSERT INTO purchases (user_id, charge_id, amount) VALUES ({PH}, {PH}, {PH})',
         (user_id, charge_id, amount))


def has_purchase(user_id):
    return _run(f'SELECT 1 FROM purchases WHERE user_id = {PH}', (user_id,), 'one') is not None


def get_charge_id(user_id):
    row = _run(f'SELECT charge_id FROM purchases WHERE user_id = {PH}', (user_id,), 'one')
    return row[0] if row else None


def delete_purchase(user_id):
    _run(f'DELETE FROM purchases WHERE user_id = {PH}', (user_id,))


def stats():
    row = _run('SELECT COUNT(*), COALESCE(SUM(amount), 0) FROM purchases', fetch='one')
    return int(row[0]), int(row[1])
