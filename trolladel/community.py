"""Local-only community prototype; never a real tender or payment service."""
import secrets

from flask import Blueprint, abort, current_app, flash, g, redirect, render_template, request, session, url_for

from .auth import login_required
from .db import get_db
from .pricing import daily_price

bp = Blueprint('community', __name__, url_prefix='/community')
PLACES = {'trolla':'Trolla', 'trondheim':'Trondheim', 'molde':'Molde',
          'oslo':'Oslo', 'bergen':'Bergen', 'tromso':'Tromsø'}
KINDS = {'discussion':'Naboprat', 'help_need':'Trenger hjelp', 'help_offer':'Tilbyr hjelp',
         'job':'Oppdrag / ønsker tilbud', 'sale':'Til salgs', 'giveaway':'Gis bort', 'event':'Aktiviteter'}
REASONS = {'privacy':'Personopplysninger', 'harassment':'Trakassering', 'spam':'Spam',
           'unsafe':'Utrygt innhold', 'other':'Annet'}
STATES = {'OPEN':'Åpent', 'CLOSED':'Avsluttet', 'WITHDRAWN':'Trukket tilbake'}


@bp.before_request
def local_only():
    if not current_app.config['COMMUNITY_ENABLED']:
        abort(404)


@bp.app_context_processor
def labels():
    return {'community_places': PLACES, 'community_kinds': KINDS,
            'community_reasons': REASONS, 'community_states': STATES,
            'community_moderator': is_moderator()}


def is_moderator():
    return bool(g.get('user') and g.user['id'] in current_app.config['COMMUNITY_MODERATORS'])


def read_post(post_id, *, moderation=False):
    row = get_db().execute('SELECT p.*,u.name AS author_name FROM community_posts p '
                           'JOIN users u ON u.id=p.author_id WHERE p.id=?', (post_id,)).fetchone()
    if row is None:
        abort(404)
    own = g.get('user') and row['author_id'] == g.user['id']
    if (row['hidden'] or row['state'] == 'WITHDRAWN') and not own and not (moderation and is_moderator()):
        abort(404)
    return row


def writable(row):
    if row['hidden'] or row['state'] != 'OPEN':
        abort(409, 'Innlegget er ikke åpent for nye svar. Last siden på nytt.')


def rate(db, action):
    limits = {'post':5, 'reply':15, 'offer':10, 'report':10}
    recent = db.execute("SELECT COUNT(*) FROM community_activity WHERE user_id=? AND action=? "
                        "AND created_at>=datetime('now','-10 minutes')", (g.user['id'], action)).fetchone()[0]
    if recent >= limits[action]:
        abort(429, 'Du har gjort dette flere ganger. Vent ti minutter før du prøver igjen.')
    db.execute('INSERT INTO community_activity(user_id,action) VALUES(?,?)', (g.user['id'], action))


def valid_text(field, limit):
    text = request.form.get(field, '').strip()
    if not 1 <= len(text) <= limit:
        raise ValueError(f'Fyll ut {"tittel" if field == "title" else "tekst"} med 1–{limit} tegn.')
    return text


def total_price(amount, *, zero=False):
    if zero and amount in ('0','0,00','0.00'):
        return 0
    try:
        return daily_price('rental',amount)
    except ValueError:
        raise ValueError('Skriv en totalpris i kr med høyst to desimaler, opptil 99 999,99 kr. '
                         'Salgspris må være større enn 0 kr; privat prisforslag kan være 0 kr.') from None


@bp.get('')
@bp.get('/')
def index():
    filters = {key:request.args.get(key, '').strip() for key in ('place','kind','q','mine')}
    filters['place'] = filters['place'] or 'trolla'
    raw_page = request.args.get('page', '1')
    if (filters['place'] not in PLACES or (filters['kind'] and filters['kind'] not in KINDS)
            or len(filters['q']) > 120 or filters['mine'] not in ('','1')
            or not raw_page.isascii() or not raw_page.isdigit() or len(raw_page)>6 or int(raw_page)<1):
        abort(400, 'Velg et gyldig område, filter og sidenummer. Søk kan ha høyst 120 tegn.')
    if filters['mine'] and not g.get('user'):
        abort(401, 'Logg inn for å se dine innlegg.')
    page = int(raw_page)
    clauses, params = ['p.place=?'], [filters['place']]
    if filters['mine']:
        clauses.append('p.author_id=?')
        params.append(g.user['id'])
    else:
        clauses += ["p.state<>'WITHDRAWN'", 'p.hidden=0']
    if filters['kind']:
        clauses.append('p.kind=?')
        params.append(filters['kind'])
    if filters['q']:
        clauses.append("instr(unicode_casefold(p.title||' '||p.body),?)>0")
        params.append(filters['q'].casefold())
    where = ' AND '.join(clauses)
    db = get_db()
    total = db.execute('SELECT COUNT(*) FROM community_posts p WHERE '+where, params).fetchone()[0]
    posts = db.execute('SELECT p.*,u.name AS author_name, '
                       '(SELECT COUNT(*) FROM community_replies r WHERE r.post_id=p.id) AS replies '
                       'FROM community_posts p JOIN users u ON u.id=p.author_id WHERE '+where+
                       ' ORDER BY p.id DESC LIMIT 12 OFFSET?', (*params, (page-1)*12)).fetchall()
    pages = max(1, (total+11)//12)
    return render_template('community.html', posts=posts, total=total, page=page, pages=pages, filters=filters)


@bp.route('/new', methods=['GET','POST'])
@login_required
def create():
    session.setdefault('community_post_token', secrets.token_urlsafe(24))
    values = {'place':request.args.get('place','trolla'), 'kind':'discussion', 'title':'', 'body':'', 'price':''}
    error = None
    if request.method == 'POST':
        values = {key:request.form.get(key,'').strip() for key in values}
        token = request.form.get('submission_token','')
        db = get_db()
        db.execute('BEGIN IMMEDIATE')
        try:
            existing = db.execute('SELECT id FROM community_posts WHERE submission_token=? AND author_id=?',
                                  (token, g.user['id'])).fetchone()
            if existing:
                db.commit()
                return redirect(url_for('community.detail', post_id=existing['id']))
            if not secrets.compare_digest(token.encode(), session['community_post_token'].encode()):
                raise ValueError('Skjemaet er utløpt. Last nytt innlegg på nytt.')
            title, body = valid_text('title',120), valid_text('body',2000)
            if values['place'] not in PLACES or values['kind'] not in KINDS:
                raise ValueError('Velg et område og en innleggstype.')
            if request.form.get('rules') != '1':
                raise ValueError('Bekreft at du bruker fiktiv tekst og følger samtalereglene.')
            price = total_price(values['price']) if values['kind'] == 'sale' else None
            rate(db,'post')
            result = db.execute('INSERT INTO community_posts(author_id,submission_token,place,kind,title,body,price_ore) '
                                'VALUES(?,?,?,?,?,?,?)', (g.user['id'],token,values['place'],values['kind'],title,body,price))
            post_id = result.lastrowid
            db.commit()
        except Exception as problem:
            db.rollback()
            if not isinstance(problem,ValueError):
                raise
            error = str(problem)
        else:
            session['community_post_token'] = secrets.token_urlsafe(24)
            flash('Innlegget er lagt ut i den lokale demoen. Ingen ekte avtale er opprettet.')
            return redirect(url_for('community.detail',post_id=post_id))
    return render_template('community_form.html',values=values,error=error), 400 if error else 200


@bp.get('/posts/<int:post_id>')
def detail(post_id):
    row = read_post(post_id)
    return render_post(row)


def editable(row):
    if row['author_id'] != g.user['id']:
        abort(403, 'Bare forfatteren kan rette innleggets tekst.')
    if row['hidden'] or row['state'] != 'OPEN':
        abort(409, 'Tekst kan bare endres i åpne innlegg som ikke er skjult.')


@bp.route('/posts/<int:post_id>/edit', methods=['GET', 'POST'])
@login_required
def edit(post_id):
    row = read_post(post_id)
    editable(row)
    values = {'title':row['title'], 'body':row['body'], 'version':str(row['version'])}
    error, conflict = None, False
    if request.method == 'POST':
        # Do not silently upgrade a stale form's revision or change its scope/type.
        values = {key:request.form.get(key,'') for key in values}
        db = get_db()
        db.execute('BEGIN IMMEDIATE')
        try:
            row = read_post(post_id)
            editable(row)
            revision = values['version']
            if (not revision.isascii() or not revision.isdigit() or len(revision)>10
                    or int(revision)<1):
                raise ValueError('Skjemaets versjon mangler eller er ugyldig. Åpne redigeringen på nytt.')
            if int(revision) != row['version']:
                conflict = True
                raise ValueError('Innlegget eller statusen er endret siden du åpnet skjemaet. '
                                 'Kopier utkastet ditt, les siste versjon og åpne redigeringen på nytt.')
            title, body = valid_text('title',120), valid_text('body',2000)
            if request.form.get('rules') != '1':
                raise ValueError('Bekreft at teksten er fiktiv og følger samtalereglene.')
            if (title,body) != (row['title'],row['body']):
                count = db.execute("SELECT COUNT(*) FROM community_edits WHERE actor_id=? "
                                   "AND created_at>=datetime('now','-10 minutes')",
                                   (g.user['id'],)).fetchone()[0]
                if count >= 15:
                    abort(429, 'Du har rettet flere innlegg. Vent ti minutter før du prøver igjen.')
                db.execute('UPDATE community_posts SET title=?,body=?,version=version+1, '
                           'edited_at=CURRENT_TIMESTAMP WHERE id=? AND version=?',
                           (title,body,post_id,row['version']))
                db.execute('INSERT INTO community_edits(post_id,actor_id,version) VALUES(?,?,?)',
                           (post_id,g.user['id'],row['version']+1))
            db.commit()
        except ValueError as problem:
            db.rollback()
            error = str(problem)
            # Bound oversized submitted drafts without hiding normal validation errors.
            values['title'], values['body'] = values['title'][:241], values['body'][:4001]
        except Exception:
            db.rollback()
            raise
        else:
            flash('Teksten er lagret i demoen. Tidligere svar er bevart; ingen avtale er endret.')
            return redirect(url_for('community.detail',post_id=post_id))
    return render_template('community_edit.html',post=row,values=values,error=error,
                           conflict=conflict), 409 if conflict else 400 if error else 200


def render_post(row, *, error=None, reply_body='', offer_body=None, offer_amount=None):
    post_id = row['id']
    replies = get_db().execute('SELECT r.*,u.name FROM community_replies r JOIN users u ON u.id=r.author_id '
                               'WHERE post_id=? ORDER BY r.id', (post_id,)).fetchall()
    offers = []
    if g.get('user') and row['kind'] == 'job':
        if row['author_id'] == g.user['id']:
            offers = get_db().execute('SELECT o.*,u.name FROM community_offers o JOIN users u ON u.id=o.sender_id '
                                      'WHERE post_id=? ORDER BY o.id', (post_id,)).fetchall()
        else:
            offers = get_db().execute('SELECT o.*,u.name FROM community_offers o JOIN users u ON u.id=o.sender_id '
                                      'WHERE post_id=? AND sender_id=?', (post_id,g.user['id'])).fetchall()
    # A per-thread token avoids duplicates on retry, but reading never marks replies read.
    tokens = session.get('community_reply_tokens',{})
    if str(post_id) not in tokens:
        # Bound signed-cookie growth; losing a token only requires a new GET.
        tokens = dict(list(tokens.items())[-7:])
        tokens[str(post_id)] = secrets.token_urlsafe(24)
        session['community_reply_tokens'] = tokens
    return render_template('community_post.html',post=row,replies=replies,offers=offers,
                           reply_token=tokens[str(post_id)],error=error,reply_body=reply_body,
                           offer_body=offer_body,offer_amount=offer_amount)


@bp.post('/posts/<int:post_id>/reply')
@login_required
def reply(post_id):
    db = get_db()
    db.execute('BEGIN IMMEDIATE')
    try:
        row = read_post(post_id)
        if row['kind'] == 'job':
            abort(400, 'Oppdrag bruker private svar, ikke offentlige kommentarer.')
        token = request.form.get('submission_token','')
        existing = db.execute('SELECT post_id FROM community_replies WHERE submission_token=? AND author_id=?',
                              (token,g.user['id'])).fetchone()
        if existing and existing['post_id'] == post_id:
            db.commit()
            return redirect(url_for('community.detail',post_id=post_id))
        expected = session.get('community_reply_tokens',{}).get(str(post_id),'')
        if not expected or not secrets.compare_digest(token.encode(),expected.encode()):
            abort(400, 'Skjemaet er utløpt. Last innlegget på nytt.')
        writable(row)
        body = valid_text('body',1000)
        rate(db,'reply')
        db.execute('INSERT INTO community_replies(post_id,author_id,submission_token,body) VALUES(?,?,?,?)',
                   (post_id,g.user['id'],token,body))
        db.commit()
    except ValueError as problem:
        db.rollback()
        return render_post(row,error=str(problem),reply_body=request.form.get('body','')[:2001]),400
    except Exception:
        db.rollback()
        raise
    tokens = dict(session.get('community_reply_tokens',{}))
    tokens[str(post_id)] = secrets.token_urlsafe(24)
    session['community_reply_tokens'] = tokens
    flash('Svaret er lagt til. Det er synlig for alle som kan se innlegget.')
    return redirect(url_for('community.detail',post_id=post_id))


@bp.post('/posts/<int:post_id>/offer')
@login_required
def offer(post_id):
    db = get_db()
    db.execute('BEGIN IMMEDIATE')
    try:
        row = read_post(post_id)
        writable(row)
        if row['kind'] != 'job' or row['author_id'] == g.user['id']:
            abort(400, 'Private tilbud gjelder bare andres oppdragsinnlegg.')
        body = valid_text('body',1000)
        amount = request.form.get('amount','').strip()
        price = None if not amount else total_price(amount,zero=True)
        existing = db.execute('SELECT body,amount_ore FROM community_offers WHERE post_id=? AND sender_id=?',
                              (post_id,g.user['id'])).fetchone()
        if not existing or tuple(existing) != (body,price):
            rate(db,'offer')
            db.execute('INSERT INTO community_offers(post_id,sender_id,body,amount_ore) VALUES(?,?,?,?) '
                       'ON CONFLICT(post_id,sender_id) DO UPDATE SET body=excluded.body, '
                       'amount_ore=excluded.amount_ore,updated_at=CURRENT_TIMESTAMP',
                       (post_id,g.user['id'],body,price))
        db.commit()
    except ValueError as problem:
        db.rollback()
        return render_post(row,error=str(problem),offer_body=request.form.get('body','')[:2001],
                           offer_amount=request.form.get('amount','')[:20]),400
    except Exception:
        db.rollback()
        raise
    flash('Ditt private demosvar er lagret. Bare du og oppdragsforfatteren kan se det. Ingen avtale eller betaling.')
    return redirect(url_for('community.detail',post_id=post_id))


@bp.post('/posts/<int:post_id>/state')
@login_required
def state(post_id):
    db = get_db()
    db.execute('BEGIN IMMEDIATE')
    try:
        row = read_post(post_id)
        if row['author_id'] != g.user['id']:
            abort(403, 'Bare forfatteren kan endre innleggets status.')
        value = request.form.get('state')
        if value not in STATES:
            abort(400, 'Velg gyldig status.')
        db.execute('UPDATE community_posts SET state=?,version=version+1 WHERE id=? AND state<>?',
                   (value,post_id,value))
        db.commit()
    except Exception:
        db.rollback()
        raise
    flash('Status er oppdatert i demoen. Dette bekrefter ikke noen ekte handel eller jobb.')
    return redirect(url_for('community.detail',post_id=post_id))


@bp.post('/posts/<int:post_id>/report')
@login_required
def report(post_id):
    db = get_db()
    db.execute('BEGIN IMMEDIATE')
    try:
        read_post(post_id)
        reason, note = request.form.get('reason',''), request.form.get('note','').strip()
        if reason not in REASONS or len(note)>300:
            abort(400, 'Velg en årsak og bruk høyst 300 tegn. Ikke ta med personopplysninger.')
        existing = db.execute('SELECT id FROM community_reports WHERE post_id=? AND reporter_id=?',
                              (post_id,g.user['id'])).fetchone()
        if not existing:
            rate(db,'report')
            db.execute('INSERT INTO community_reports(post_id,reporter_id,reason,note) VALUES(?,?,?,?)',
                       (post_id,g.user['id'],reason,note))
        db.commit()
    except Exception:
        db.rollback()
        raise
    flash('Rapporten er lagret i lokal kø. Innlegget skjules ikke automatisk; ingen mottar e-post.')
    return redirect(url_for('community.detail',post_id=post_id))


@bp.get('/moderation')
@login_required
def moderation():
    if not is_moderator():
        abort(403)
    reports = get_db().execute('SELECT r.*,p.title,p.hidden,p.place FROM community_reports r '
                              'JOIN community_posts p ON p.id=r.post_id ORDER BY r.id DESC LIMIT 100').fetchall()
    return render_template('community_moderation.html', reports=reports)


@bp.get('/moderation/posts/<int:post_id>')
@login_required
def moderation_post(post_id):
    if not is_moderator():
        abort(403)
    # Moderation can inspect a hidden public thread, never other people's private offers.
    return render_post(read_post(post_id,moderation=True))


@bp.post('/posts/<int:post_id>/moderate')
@login_required
def moderate(post_id):
    if not is_moderator():
        abort(403)
    db = get_db()
    db.execute('BEGIN IMMEDIATE')
    try:
        read_post(post_id, moderation=True)
        action = request.form.get('action')
        if action not in ('hide','show','review'):
            abort(400)
        if action != 'review':
            hidden = int(action == 'hide')
            db.execute('UPDATE community_posts SET hidden=?,version=version+1 WHERE id=? AND hidden<>?',
                       (hidden,post_id,hidden))
        db.execute("UPDATE community_reports SET state='REVIEWED' WHERE post_id=?", (post_id,))
        db.execute('INSERT INTO community_moderation(post_id,actor_id,action) VALUES(?,?,?)',
                   (post_id,g.user['id'],action))
        db.commit()
    except Exception:
        db.rollback()
        raise
    flash('Lokal modereringshandling er loggført. Ingen data er slettet.')
    return redirect(url_for('community.moderation'))
