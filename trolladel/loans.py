from datetime import date

from flask import Blueprint, abort, flash, g, jsonify, redirect, render_template, request, url_for

from . import today
from .auth import login_required
from .catalogue import get_item
from .db import get_db
from .pricing import quote

bp = Blueprint('loans', __name__)
STATUS_LABELS = {'REQUESTED': 'Venter på svar', 'ACCEPTED': 'Godkjent', 'DECLINED': 'Avslått',
                 'CANCELLED': 'Avlyst', 'COLLECTED': 'Hentet', 'RETURNED': 'Tilbakelevert'}


class LoanError(ValueError):
    def __init__(self, message, status=409):
        super().__init__(message)
        self.status = status


def validate_dates(start, end, current):
    try:
        start_date, end_date = date.fromisoformat(start), date.fromisoformat(end)
        if start_date.isoformat() != start or end_date.isoformat() != end:
            raise ValueError()
    except (ValueError, TypeError):
        raise LoanError('Bruk gyldige kalenderdatoer.', 400)
    if start_date < current:
        raise LoanError('Startdatoen kan ikke være før i dag i Norge.', 400)
    if end_date < start_date:
        raise LoanError('Sluttdatoen må være samme dag som eller etter startdatoen.', 400)


def read_loan(db, loan_id, actor_id):
    loan = db.execute('SELECT l.*,i.owner_id,i.title,i.area,u.name AS owner_name,b.name AS borrower_name FROM loans l JOIN items i ON i.id=l.item_id JOIN users u ON u.id=i.owner_id JOIN users b ON b.id=l.borrower_id WHERE l.id=?', (loan_id,)).fetchone()
    # Identical response for nonexistent and forbidden records.
    if loan is None or actor_id not in (loan['owner_id'], loan['borrower_id']):
        raise LoanError('Lånet finnes ikke eller er ikke tilgjengelig for deg.', 404)
    return dict(loan)


def overdue_exists(db, item_id, current):
    return bool(db.execute("SELECT 1 FROM loans WHERE item_id=? AND state='COLLECTED' AND end_date<?", (item_id, current.isoformat())).fetchone())


def transition(db, loan_id, actor_id, action, current):
    """Serialize every decision and re-read authoritative state inside the transaction."""
    db.execute('BEGIN IMMEDIATE')
    try:
        loan = read_loan(db, loan_id, actor_id)
        state = loan['state']
        owner = actor_id == loan['owner_id']
        next_state = None
        if action in ('accept', 'decline'):
            if not owner:
                raise LoanError('Bare eieren kan godkjenne eller avslå.', 403)
            if state != 'REQUESTED':
                raise LoanError('Forespørselen er allerede behandlet.')
            if action == 'accept':
                validate_dates(loan['start_date'], loan['end_date'], current)
                if overdue_exists(db, loan['item_id'], current):
                    raise LoanError('Et tidligere lån er forsinket. Bekreft tilbakelevering før du godkjenner flere lån.')
                conflict = db.execute("SELECT 1 FROM loans WHERE item_id=? AND state IN ('ACCEPTED','COLLECTED') AND start_date<=? AND end_date>=?", (loan['item_id'], loan['end_date'], loan['start_date'])).fetchone()
                if conflict:
                    raise LoanError('Datoene overlapper et godkjent lån. Begge datoene er inkludert.')
                next_state = 'ACCEPTED'
            else:
                next_state = 'DECLINED'
        elif action == 'cancel':
            if state not in ('REQUESTED', 'ACCEPTED'):
                raise LoanError('Lånet kan bare avlyses før henting.')
            next_state = 'CANCELLED'
        elif action == 'collect':
            if not owner:
                raise LoanError('Bare eieren kan registrere henting.', 403)
            if state != 'ACCEPTED':
                raise LoanError('Bare godkjente lån kan hentes.')
            if not loan['start_date'] <= current.isoformat() <= loan['end_date']:
                raise LoanError('Henting må skje i den godkjente låneperioden.')
            if overdue_exists(db, loan['item_id'], current):
                raise LoanError('Henting er blokkert til et forsinket lån er tilbakelevert.')
            next_state = 'COLLECTED'
        elif action == 'report_return':
            if owner:
                raise LoanError('Låntakeren melder tilbakelevering; eieren bekrefter den.', 403)
            if state != 'COLLECTED':
                raise LoanError('Bare et hentet lån kan meldes tilbakelevert.')
            if db.execute("SELECT 1 FROM events WHERE loan_id=? AND action='report_return'", (loan_id,)).fetchone():
                raise LoanError('Tilbakelevering er allerede meldt. Vent på eierens bekreftelse.')
        elif action == 'return':
            if not owner:
                raise LoanError('Bare eieren kan bekrefte tilbakelevering etter kontroll.', 403)
            if state != 'COLLECTED':
                raise LoanError('Bare et hentet lån kan bekreftes tilbakelevert.')
            next_state = 'RETURNED'
        else:
            raise LoanError('Ukjent handling.', 400)
        if next_state:
            db.execute('UPDATE loans SET state=? WHERE id=?', (next_state, loan_id))
        db.execute('INSERT INTO events(loan_id,actor_id,action) VALUES(?,?,?)', (loan_id, actor_id, action))
        db.commit()
    except Exception:
        db.rollback()
        raise


def presentation(loan, db, actor_id):
    current = today()
    state = loan['state']
    loan['overdue'] = state == 'COLLECTED' and loan['end_date'] < current.isoformat()
    loan['missed'] = state == 'ACCEPTED' and loan['end_date'] < current.isoformat()
    loan['blocked'] = state == 'ACCEPTED' and overdue_exists(db, loan['item_id'], current)
    loan['return_reported'] = bool(db.execute("SELECT 1 FROM events WHERE loan_id=? AND action='report_return'", (loan['id'],)).fetchone())
    actions = []
    owner = actor_id == loan['owner_id']
    if state == 'REQUESTED':
        if owner:
            if loan['start_date'] < current.isoformat():
                loan['accept_block_reason'] = 'Startdatoen er passert. Forespørselen kan avslås eller avlyses.'
            elif overdue_exists(db, loan['item_id'], current):
                loan['accept_block_reason'] = 'Et tidligere lån er forsinket. Godkjenning er blokkert til tilbakelevering er bekreftet.'
            elif db.execute("SELECT 1 FROM loans WHERE item_id=? AND state IN ('ACCEPTED','COLLECTED') AND start_date<=? AND end_date>=?", (loan['item_id'], loan['end_date'], loan['start_date'])).fetchone():
                loan['accept_block_reason'] = 'Datoene overlapper et godkjent lån. Forespørselen kan avslås eller avlyses.'
            else:
                actions += [('accept', 'Godkjenn lån')]
            actions += [('decline', 'Avslå forespørsel')]
        actions += [('cancel', 'Avlys forespørsel')]
    elif state == 'ACCEPTED':
        if owner and loan['start_date'] <= current.isoformat() <= loan['end_date'] and not loan['blocked']:
            actions += [('collect', 'Registrer henting')]
        actions += [('cancel', 'Avlys lån')]
    elif state == 'COLLECTED':
        if owner:
            actions += [('return', 'Bekreft tilbakelevering etter kontroll')]
        elif not loan['return_reported']:
            actions += [('report_return', 'Meld tilbakelevering')]
    loan['actions'] = actions
    if state in ('ACCEPTED', 'COLLECTED', 'RETURNED'):
        contacts = db.execute('SELECT id,contact FROM users WHERE id IN (?,?)', (loan['owner_id'], loan['borrower_id'])).fetchall()
        loan['contacts'] = {str(user['id']): user['contact'] for user in contacts}
    return loan


@bp.post('/items/<int:item_id>/request')
@login_required
def create_request(item_id):
    item = get_item(item_id)
    values = {'start_date': request.form.get('start_date', ''), 'end_date': request.form.get('end_date', '')}
    try:
        if item['owner_id'] == g.user['id']:
            raise LoanError('Du kan ikke låne din egen gjenstand.', 400)
        validate_dates(values['start_date'], values['end_date'], today())
        db = get_db()
        db.execute('BEGIN IMMEDIATE')
        item = get_item(item_id)
        price_quote = quote(values['start_date'], values['end_date'], item['daily_price_ore'])
        if request.form.get('preview') == '1':
            db.rollback()
            return render_template('item.html', item=item, values=values, error=None, price_quote=price_quote)
        if item['daily_price_ore'] and (request.form.get('quoted_rate') != str(item['daily_price_ore'])
                                      or request.form.get('quoted_start') != values['start_date']
                                      or request.form.get('quoted_end') != values['end_date']):
            db.rollback()
            return render_template('item.html', item=item, values=values, error='Se og bekreft gjeldende pris før du sender leieforespørselen.', price_quote=price_quote), 409
        result = db.execute('INSERT INTO loans(item_id,borrower_id,start_date,end_date,daily_price_ore,total_price_ore) VALUES(?,?,?,?,?,?)',
                            (item_id, g.user['id'], values['start_date'], values['end_date'], price_quote['daily_price_ore'], price_quote['total_price_ore']))
        db.execute("INSERT INTO events(loan_id,actor_id,action) VALUES(?,?,'request')", (result.lastrowid, g.user['id']))
        db.commit()
    except LoanError as error:
        return render_template('item.html', item=item, values=values, error=str(error)), error.status
    except Exception:
        get_db().rollback()
        raise
    flash('Forespørselen er sendt i den lokale demonstrasjonen.')
    return redirect(url_for('loans.detail', loan_id=result.lastrowid))


@bp.get('/loans')
@login_required
def index():
    db = get_db()
    rows = db.execute('SELECT l.*,i.owner_id,i.title FROM loans l JOIN items i ON i.id=l.item_id WHERE i.owner_id=? OR l.borrower_id=? ORDER BY l.id DESC', (g.user['id'], g.user['id'])).fetchall()
    loans = [presentation(dict(row), db, g.user['id']) for row in rows]
    return render_template('loans.html', owned=[loan for loan in loans if loan['owner_id'] == g.user['id']], borrowed=[loan for loan in loans if loan['borrower_id'] == g.user['id']])


def accessible_loan(loan_id):
    try:
        return presentation(read_loan(get_db(), loan_id, g.user['id']), get_db(), g.user['id'])
    except LoanError as error:
        abort(error.status, str(error))


@bp.get('/loans/<int:loan_id>')
@login_required
def detail(loan_id):
    return render_template('loan.html', loan=accessible_loan(loan_id), error=None)


@bp.get('/api/loans/<int:loan_id>')
@login_required
def api_detail(loan_id):
    return jsonify(accessible_loan(loan_id))


@bp.post('/loans/<int:loan_id>/<action>')
@login_required
def act(loan_id, action):
    try:
        transition(get_db(), loan_id, g.user['id'], action, today())
    except LoanError as error:
        if error.status in (403, 404):
            abort(error.status, str(error))
        return render_template('loan.html', loan=accessible_loan(loan_id), error=str(error)), error.status
    flash('Lånet er oppdatert.')
    return redirect(url_for('loans.detail', loan_id=loan_id))
