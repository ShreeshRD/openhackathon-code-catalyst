import sqlite3
import json
from datetime import datetime

DB_PATH = 'radar.db'

def get_db_connection(db_path=DB_PATH):
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn

def init_db(db_path=DB_PATH):
    conn = get_db_connection(db_path)
    cursor = conn.cursor()
    
    # 1. sub_areas
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS sub_areas (
            id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            description TEXT
        )
    ''')
    
    # 2. companies
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS companies (
            ticker TEXT PRIMARY KEY,
            sub_area_id TEXT NOT NULL,
            name TEXT NOT NULL,
            FOREIGN KEY (sub_area_id) REFERENCES sub_areas (id)
        )
    ''')
    
    # 3. news_items
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS news_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sub_area_id TEXT NOT NULL,
            company_id TEXT,
            headline TEXT NOT NULL,
            summary TEXT,
            source_url TEXT,
            source_name TEXT,
            fetched_at TEXT NOT NULL,
            is_mock INTEGER DEFAULT 0,
            FOREIGN KEY (sub_area_id) REFERENCES sub_areas (id),
            FOREIGN KEY (company_id) REFERENCES companies (ticker)
        )
    ''')
    
    # 4. stock_snapshots
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS stock_snapshots (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            company_id TEXT NOT NULL,
            price REAL,
            fetched_at TEXT NOT NULL,
            source_name TEXT NOT NULL,
            is_mock INTEGER DEFAULT 0,
            FOREIGN KEY (company_id) REFERENCES companies (ticker)
        )
    ''')
    
    # 5. signals
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS signals (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            company_id TEXT NOT NULL,
            momentum TEXT NOT NULL, -- elevated, stable, declining
            attention_score INTEGER NOT NULL, -- 0 to 100
            risk_indicators TEXT NOT NULL, -- JSON list of strings
            explanation TEXT NOT NULL,
            source_url TEXT NOT NULL,
            generated_at TEXT NOT NULL,
            FOREIGN KEY (company_id) REFERENCES companies (ticker)
        )
    ''')
    
    conn.commit()
    conn.close()

# Insert Helpers
def insert_sub_area(sub_area_id, name, description, db_path=DB_PATH):
    conn = get_db_connection(db_path)
    cursor = conn.cursor()
    cursor.execute('''
        INSERT OR REPLACE INTO sub_areas (id, name, description)
        VALUES (?, ?, ?)
    ''', (sub_area_id, name, description))
    conn.commit()
    conn.close()

def insert_company(ticker, sub_area_id, name, db_path=DB_PATH):
    conn = get_db_connection(db_path)
    cursor = conn.cursor()
    cursor.execute('''
        INSERT OR REPLACE INTO companies (ticker, sub_area_id, name)
        VALUES (?, ?, ?)
    ''', (ticker, sub_area_id, name))
    conn.commit()
    conn.close()

def insert_news_item(sub_area_id, company_id, headline, summary, source_url, source_name, fetched_at, is_mock, db_path=DB_PATH):
    conn = get_db_connection(db_path)
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO news_items (sub_area_id, company_id, headline, summary, source_url, source_name, fetched_at, is_mock)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ''', (sub_area_id, company_id, headline, summary, source_url, source_name, fetched_at, int(is_mock)))
    conn.commit()
    inserted_id = cursor.lastrowid
    conn.close()
    return inserted_id

def insert_stock_snapshot(company_id, price, fetched_at, source_name, is_mock, db_path=DB_PATH):
    conn = get_db_connection(db_path)
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO stock_snapshots (company_id, price, fetched_at, source_name, is_mock)
        VALUES (?, ?, ?, ?, ?)
    ''', (company_id, price, fetched_at, source_name, int(is_mock)))
    conn.commit()
    inserted_id = cursor.lastrowid
    conn.close()
    return inserted_id

def insert_signal(company_id, momentum, attention_score, risk_indicators, explanation, source_url, generated_at, db_path=DB_PATH):
    conn = get_db_connection(db_path)
    cursor = conn.cursor()
    risk_indicators_str = json.dumps(risk_indicators)
    cursor.execute('''
        INSERT INTO signals (company_id, momentum, attention_score, risk_indicators, explanation, source_url, generated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', (company_id, momentum, attention_score, risk_indicators_str, explanation, source_url, generated_at))
    conn.commit()
    inserted_id = cursor.lastrowid
    conn.close()
    return inserted_id

# Read Helpers
def get_sub_areas(db_path=DB_PATH):
    conn = get_db_connection(db_path)
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM sub_areas')
    rows = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return rows

def get_companies(db_path=DB_PATH):
    conn = get_db_connection(db_path)
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM companies')
    rows = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return rows

def get_news_items(db_path=DB_PATH):
    conn = get_db_connection(db_path)
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM news_items')
    rows = []
    for row in cursor.fetchall():
        d = dict(row)
        d['is_mock'] = bool(d['is_mock'])
        rows.append(d)
    conn.close()
    return rows

def get_stock_snapshots(db_path=DB_PATH):
    conn = get_db_connection(db_path)
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM stock_snapshots')
    rows = []
    for row in cursor.fetchall():
        d = dict(row)
        d['is_mock'] = bool(d['is_mock'])
        rows.append(d)
    conn.close()
    return rows

def get_signals(db_path=DB_PATH):
    conn = get_db_connection(db_path)
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM signals')
    rows = []
    for row in cursor.fetchall():
        d = dict(row)
        d['risk_indicators'] = json.loads(d['risk_indicators'])
        rows.append(d)
    conn.close()
    return rows
