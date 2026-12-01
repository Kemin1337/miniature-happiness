"""Хранилище покупок.

Если задана переменная DATABASE_URL (Postgres) — используется она, данные переживают перезапуски.
Иначе — локальный SQLite-файл (на бесплатном Render он стирается при перезапуске, годится для тестов).
"""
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
            result = None
            if fetch == 'one':
                result = cur.fetchone()
            elif fetch == 'all':
                result = cur.fetchall()
            conn.commit()
            return result
        finally:
            conn.close()


def init():
    _run('CREATE TABLE IF NOT EXISTS purchases ('
         'user_id BIGINT PRIMARY KEY, '
         'charge_id TEXT NOT NULL, '
         'amount INTEGER NOT NULL, '
         'paid_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)')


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
