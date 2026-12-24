# -*- coding: utf-8 -*-
# ЛР4. Хранение и защита данных: SQLite, блоки сохранения/чтения, SHA-256.
import sqlite3
import hashlib
import datetime
import numpy as np

DB = 'pr4_climate.db'

# --- обработанные данные из ЛР3 (последние значения фильтра EMA) ---
np.random.seed(5)
base_t = 22.0
measurements = [round(base_t + 0.5 * np.sin(i / 2.0) + 0.1 * np.random.randn(), 2)
                for i in range(10)]


def hash_value(value):
    """Защита целостности: SHA-256 от строки значения измерения."""
    return hashlib.sha256(str(value).encode('utf-8')).hexdigest()


# --- создание схемы БД ---
conn = sqlite3.connect(DB)
cur = conn.cursor()
cur.executescript('''
DROP TABLE IF EXISTS User;
DROP TABLE IF EXISTS Address;
DROP TABLE IF EXISTS Platform;
DROP TABLE IF EXISTS Sensor;
DROP TABLE IF EXISTS Measurement;

CREATE TABLE User (
    id       INTEGER PRIMARY KEY,
    username TEXT NOT NULL,
    email    TEXT NOT NULL UNIQUE,
    created  TEXT,
    active   INTEGER DEFAULT 1
);

CREATE TABLE Address (
    id        INTEGER PRIMARY KEY,
    line_1    TEXT NOT NULL,
    city      TEXT,
    country   TEXT,
    latitude  REAL,
    longitude REAL,
    ip        TEXT
);

CREATE TABLE Platform (
    id         INTEGER PRIMARY KEY,
    name       TEXT NOT NULL,
    created    TEXT,
    owner_id   INTEGER REFERENCES User(id),
    address_id INTEGER REFERENCES Address(id)
);

CREATE TABLE Sensor (
    id          INTEGER PRIMARY KEY,
    name        TEXT NOT NULL,
    uuid        TEXT,
    created     TEXT,
    platform_id INTEGER REFERENCES Platform(id)
);

CREATE TABLE Measurement (
    id         INTEGER PRIMARY KEY,
    value      REAL,
    created    TEXT,
    sensor_id  INTEGER REFERENCES Sensor(id),
    value_sha  TEXT
);
''')
conn.commit()
print('таблицы созданы')

# --- заполнение справочных таблиц ---
cur.execute("INSERT INTO User (username, email, created, active) VALUES (?, ?, ?, 1)",
            ('edgar_s', 'yolaratin@gmail.com', datetime.datetime.now().isoformat(' ')))
cur.execute("INSERT INTO Address (line_1, city, country, latitude, longitude, ip) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            ('ул. Зорге, 21к2', 'Ростов-на-Дону', 'Россия', 47.26, 39.63, '192.168.1.10'))
cur.execute("INSERT INTO Platform (name, created, owner_id, address_id) VALUES (?, ?, 1, 1)",
            ('LAB-PC (стенд мониторинга)', datetime.datetime.now().isoformat(' ')))
cur.execute("INSERT INTO Sensor (name, uuid, created, platform_id) VALUES (?, ?, ?, 1)",
            ('DS18B20 (virtual)', 'dS18b20-0001-aa', datetime.datetime.now().isoformat(' ')))
conn.commit()
print('User, Address, Platform, Sensor заполнены')

# --- блок сохранения измерений с защитой (SHA-256) ---
now = datetime.datetime.now()
for k, v in enumerate(measurements):
    cur.execute("INSERT INTO Measurement (value, created, sensor_id, value_sha) "
                "VALUES (?, ?, 1, ?)",
                (v, (now + datetime.timedelta(seconds=k)).isoformat(' '), hash_value(v)))
conn.commit()
print('сохранено измерений:', len(measurements))

# --- блок чтения с проверкой целостности ---
print('\nЧтение измерений и проверка SHA-256:')
cur.execute("SELECT id, value, created, value_sha FROM Measurement ORDER BY id")
ok, bad = 0, 0
for mid, value, created, vsha in cur.fetchall():
    good = hash_value(value) == vsha
    ok += good
    bad += (not good)
    if mid <= 3 or mid == 10:
        print('  id=%d  value=%5.2f  created=%s  hash_ok=%s' % (mid, value, created[:19], good))
print('проверка целостности: корректных %d, повреждённых %d' % (ok, bad))

# --- статистика по сохранённым данным ---
cur.execute("SELECT MIN(value), MAX(value), AVG(value) FROM Measurement")
mn, mx, av = cur.fetchone()
print('сохранённые значения: min = %.2f, max = %.2f, avg = %.2f' % (mn, mx, av))

conn.close()
print('БД %s готова' % DB)
