import sqlite3
from pathlib import Path

import click
from flask import current_app, g
from PIL import Image, ImageDraw
from werkzeug.security import generate_password_hash


def connect(path):
    db = sqlite3.connect(path, timeout=15, isolation_level=None)
    db.row_factory = sqlite3.Row
    db.create_function('unicode_casefold', 1, lambda value: (value or '').casefold(), deterministic=True)
    db.execute('PRAGMA foreign_keys = ON')
    db.execute('PRAGMA busy_timeout = 15000')
    return db


def get_db():
    if 'db' not in g:
        g.db = connect(current_app.config['DATABASE'])
    return g.db


def close_db(_error=None):
    db = g.pop('db', None)
    if db is not None:
        db.close()


def init_db():
    db = get_db()
    db.executescript(Path(__file__).with_name('schema.sql').read_text(encoding='utf-8'))
    # Additive, transactional upgrade: historical loans remain free, never repriced.
    db.execute('BEGIN IMMEDIATE')
    try:
        for table, columns in {
            'items': [('daily_price_ore', 'INTEGER NOT NULL DEFAULT 0 CHECK(daily_price_ore BETWEEN 0 AND 9999999)'),
                      ('category', "TEXT NOT NULL DEFAULT 'other'"),
                      ('latitude_tenths', 'INTEGER CHECK(latitude_tenths BETWEEN 570 AND 810)'),
                      ('longitude_tenths', 'INTEGER CHECK(longitude_tenths BETWEEN -100 AND 350)')],
            'loans': [('daily_price_ore', 'INTEGER NOT NULL DEFAULT 0 CHECK(daily_price_ore BETWEEN 0 AND 9999999)'),
                      ('total_price_ore', 'INTEGER NOT NULL DEFAULT 0 CHECK(total_price_ore >= 0)')],
            'community_posts': [('version', 'INTEGER NOT NULL DEFAULT 1 CHECK(version>=1)'),
                                ('edited_at', 'TEXT')],
        }.items():
            existing = {row['name'] for row in db.execute(f'PRAGMA table_info({table})')}
            for name, definition in columns:
                if name not in existing:
                    db.execute(f'ALTER TABLE {table} ADD COLUMN {name} {definition}')
        db.commit()
    except Exception:
        db.rollback()
        raise
    # Add fictional starter data only to a genuinely empty database. Never reset it.
    if db.execute('SELECT COUNT(*) FROM users').fetchone()[0]:
        return
    image_name = 'demo-drill.png'
    upload_dir = Path(current_app.config['UPLOAD_FOLDER'])
    upload_dir.mkdir(parents=True, exist_ok=True)
    picture = Image.new('RGB', (800, 520), '#ece8d9')
    draw = ImageDraw.Draw(picture)
    draw.rounded_rectangle((220, 130, 540, 270), radius=25, fill='#315f48')
    draw.rectangle((370, 250, 465, 400), fill='#315f48')
    draw.rectangle((515, 165, 650, 210), fill='#89948f')
    draw.rectangle((330, 390, 485, 430), fill='#253e32')
    picture.save(upload_dir / image_name, 'PNG')
    db.execute('BEGIN IMMEDIATE')
    try:
        if db.execute('SELECT COUNT(*) FROM users').fetchone()[0]:
            db.commit()
            return
        for username, name, contact in [
            ('astrid', 'Astrid Eksempel', 'astrid@example.invalid'),
            ('bjorn', 'Bjørn Eksempel', 'bjorn@example.invalid'),
            ('celine', 'Celine Eksempel', 'celine@example.invalid'),
        ]:
            db.execute('INSERT INTO users(username,name,password_hash,contact) VALUES(?,?,?,?)',
                       (username, name, generate_password_hash('Demo26!'), contact))
        db.execute('INSERT INTO items(owner_id,title,description,condition,area,image) VALUES(1,?,?,?,?,?)',
                   ('Batteridrill', 'En illustrert, fiktiv drill til små prosjekter. Lader følger med.',
                    'God stand', 'Trolla-området (fiktivt)', image_name))
        db.commit()
    except Exception:
        db.rollback()
        raise


@click.command('init-db')
def init_db_command():
    """Create missing tables and seed an empty database without deleting anything."""
    init_db()
    click.echo('Databasen er klar. Eksisterende data er bevart.')
