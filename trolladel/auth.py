import functools
import secrets
from urllib.parse import parse_qsl, urlsplit

from flask import Blueprint, abort, current_app, flash, g, redirect, render_template, request, session, url_for
from werkzeug.exceptions import HTTPException
from werkzeug.security import check_password_hash

from .db import get_db

bp = Blueprint('auth', __name__)

# Only navigation pages, never login/logout, APIs, images or mutation endpoints.
RETURN_PAGES = {
    'catalogue.index': {'q', 'area', 'category', 'mode', 'max_price', 'sort',
                        'start_date', 'end_date', 'favorites'},
    'catalogue.detail': {'start_date', 'end_date'},
    'catalogue.edit': set(), 'loans.index': set(), 'loans.detail': set(),
    'inbox.index': set(), 'inbox.thread': set(),
    'community.index': {'place', 'kind', 'q', 'mine', 'page'},
    'community.create': {'place'}, 'community.detail': set(),
    'community.edit': set(),
}


def safe_login_return(value):
    """Rebuild a whitelisted local GET URL; this grants no data permissions."""
    fallback = url_for('catalogue.index')
    if (not isinstance(value, str) or len(value) > 2000
            or not value.startswith('/') or value.startswith('//')
            or '\\' in value or any(ord(c) < 32 or ord(c) == 127 for c in value)):
        return fallback
    try:
        parts = urlsplit(value)
        if parts.scheme or parts.netloc or parts.fragment or '%' in parts.path:
            return fallback
        if any(segment in ('.', '..') for segment in parts.path.split('/')):
            return fallback
        endpoint, route_values = current_app.url_map.bind('localhost').match(parts.path, method='GET')
        if endpoint not in RETURN_PAGES:
            return fallback
        if endpoint.startswith('community.') and not current_app.config['COMMUNITY_ENABLED']:
            return fallback
        query = parse_qsl(parts.query, keep_blank_values=True, max_num_fields=20,
                          encoding='utf-8', errors='strict')
        if (len({key for key, _ in query}) != len(query)
                or any(key not in RETURN_PAGES[endpoint] for key, _ in query)
                or any(ord(c) < 32 or ord(c) == 127 or c == '\\'
                       for key, val in query for c in key + val)):
            return fallback
        return url_for(endpoint, **route_values, **dict(query))
    except (ValueError, UnicodeError, HTTPException):
        return fallback


@bp.app_context_processor
def login_destination():
    # POST bodies are never replayed or stored across login.
    if request.endpoint == 'auth.login':
        target = request.form.get('next') if request.method == 'POST' else request.args.get('next')
    else:
        target = request.full_path if request.method == 'GET' else None
    return {'login_return': safe_login_return(target)}


@bp.before_app_request
def load_user():
    g.user = get_db().execute('SELECT * FROM users WHERE id=?', (session.get('user_id'),)).fetchone()


def login_required(view):
    @functools.wraps(view)
    def wrapped(*args, **kwargs):
        if g.user is None:
            abort(401, 'Logg inn for å se lån og gjøre endringer.')
        return view(*args, **kwargs)
    return wrapped


@bp.route('/login', methods=['GET', 'POST'])
def login():
    error = None
    destination = safe_login_return(request.form.get('next') if request.method == 'POST'
                                    else request.args.get('next'))
    if request.method == 'POST':
        user = get_db().execute('SELECT * FROM users WHERE username=?',
                                (request.form.get('username', '').strip().lower(),)).fetchone()
        if user is None or not check_password_hash(user['password_hash'], request.form.get('password', '')):
            error = 'Brukernavn eller passord er feil.'
        else:
            session.clear()
            session['user_id'] = user['id']
            session['csrf'] = secrets.token_urlsafe(32)
            session.permanent = True
            return redirect(destination)
    return render_template('login.html', error=error, destination=destination), 400 if error else 200


@bp.post('/logout')
@login_required
def logout():
    session.clear()
    flash('Du er logget ut.')
    return redirect(url_for('catalogue.index'))
