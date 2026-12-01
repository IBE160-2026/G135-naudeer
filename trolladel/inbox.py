from flask import Blueprint, abort, flash, g, redirect, render_template, request, url_for

from .auth import login_required
from .db import get_db
from .loans import LoanError, read_loan

bp = Blueprint('inbox', __name__)
EVENT_LABELS = {'request': 'Ny forespørsel', 'accept': 'Godkjent', 'decline': 'Avslått',
                'cancel': 'Avlyst', 'collect': 'Henting registrert',
                'report_return': 'Tilbakelevering meldt', 'return': 'Tilbakelevering bekreftet'}


def unread_count(db, user_id):
    if user_id is None:
        return 0
    messages = db.execute('SELECT COUNT(*) FROM messages m JOIN loans l ON l.id=m.loan_id JOIN items i ON i.id=l.item_id WHERE (i.owner_id=? OR l.borrower_id=?) AND m.sender_id!=? AND m.read_at IS NULL', (user_id, user_id, user_id)).fetchone()[0]
    events = db.execute('SELECT COUNT(*) FROM events e JOIN loans l ON l.id=e.loan_id JOIN items i ON i.id=l.item_id LEFT JOIN event_reads r ON r.event_id=e.id AND r.user_id=? WHERE (i.owner_id=? OR l.borrower_id=?) AND e.actor_id!=? AND r.event_id IS NULL', (user_id, user_id, user_id, user_id)).fetchone()[0]
    return messages + events


def accessible(loan_id):
    try:
        return read_loan(get_db(), loan_id, g.user['id'])
    except LoanError as error:
        abort(error.status, str(error))


@bp.get('/messages')
@login_required
def index():
    db, user = get_db(), g.user['id']
    threads = db.execute('SELECT l.*,i.title,i.owner_id,u.name AS owner_name,b.name AS borrower_name FROM loans l JOIN items i ON i.id=l.item_id JOIN users u ON u.id=i.owner_id JOIN users b ON b.id=l.borrower_id WHERE i.owner_id=? OR l.borrower_id=? ORDER BY l.id DESC', (user, user)).fetchall()
    cards = []
    for row in threads:
        card = dict(row)
        card['unread'] = db.execute('SELECT COUNT(*) FROM messages WHERE loan_id=? AND sender_id!=? AND read_at IS NULL', (row['id'], user)).fetchone()[0]
        card['unread'] += db.execute('SELECT COUNT(*) FROM events e LEFT JOIN event_reads r ON r.event_id=e.id AND r.user_id=? WHERE e.loan_id=? AND e.actor_id!=? AND r.event_id IS NULL', (user, row['id'], user)).fetchone()[0]
        card['latest'] = db.execute('SELECT body FROM messages WHERE loan_id=? ORDER BY id DESC LIMIT 1', (row['id'],)).fetchone()
        cards.append(card)
    cards.sort(key=lambda card: (card['unread'] > 0, card['id']), reverse=True)
    return render_template('inbox.html', threads=cards)


@bp.route('/messages/<int:loan_id>', methods=['GET', 'POST'])
@login_required
def thread(loan_id):
    loan = accessible(loan_id)
    db, user = get_db(), g.user['id']
    error, body = None, ''
    if request.method == 'POST':
        action = request.form.get('action', 'send')
        body = request.form.get('body', '').strip()
        if action not in ('send', 'read'):
            abort(400, 'Ukjent handling.')
        if action == 'send' and not 1 <= len(body) <= 2000:
            error = 'Skriv en melding på 1–2000 tegn.'
        else:
            db.execute('BEGIN IMMEDIATE')
            try:
                accessible(loan_id)
                if action == 'send':
                    db.execute('INSERT INTO messages(loan_id,sender_id,body) VALUES(?,?,?)', (loan_id, user, body))
                db.execute('UPDATE messages SET read_at=CURRENT_TIMESTAMP WHERE loan_id=? AND sender_id!=? AND read_at IS NULL', (loan_id, user))
                db.execute('INSERT OR IGNORE INTO event_reads(event_id,user_id) SELECT id,? FROM events WHERE loan_id=? AND actor_id!=?', (user, loan_id, user))
                db.commit()
            except Exception:
                db.rollback()
                raise
            flash('Meldingen er sendt i demoen.' if action == 'send' else 'Samtalen er merket som lest.')
            return redirect(url_for('inbox.thread', loan_id=loan_id))
    messages = db.execute('SELECT m.*,u.name FROM messages m JOIN users u ON u.id=m.sender_id WHERE loan_id=? ORDER BY m.id', (loan_id,)).fetchall()
    events = db.execute('SELECT e.*,u.name FROM events e JOIN users u ON u.id=e.actor_id WHERE loan_id=? ORDER BY e.id', (loan_id,)).fetchall()
    return render_template('thread.html', loan=loan, messages=messages, events=events, event_labels=EVENT_LABELS, error=error, body=body), 400 if error else 200
