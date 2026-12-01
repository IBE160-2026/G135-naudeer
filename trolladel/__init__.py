import os
import secrets
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

from flask import Flask, abort, g, render_template, request, session
from werkzeug.exceptions import HTTPException, SecurityError


def today():
    from flask import current_app
    clock = current_app.config.get('TODAY')
    return clock() if clock else datetime.now(ZoneInfo('Europe/Oslo')).date()


def create_app(test_config=None, *, instance_path=None):
    app = Flask(__name__, instance_relative_config=True, instance_path=instance_path)
    app.config.from_mapping(
        DATABASE=str(Path(app.instance_path) / 'trolladel.sqlite'),
        UPLOAD_FOLDER=str(Path(app.instance_path) / 'uploads'),
        MAX_CONTENT_LENGTH=32 * 1024 * 1024,
        SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE='Lax',
        SESSION_REFRESH_EACH_REQUEST=False,
        PERMANENT_SESSION_LIFETIME=timedelta(hours=2),
        PUBLIC_DEMO=False,
        COMMUNITY_ENABLED=True, COMMUNITY_MODERATORS=(),
    )
    if test_config:
        app.config.update(test_config)
    # Shared demo identities are not suitable for public community governance.
    if app.config['PUBLIC_DEMO']:
        app.config['COMMUNITY_ENABLED'] = False
    Path(app.instance_path).mkdir(parents=True, exist_ok=True)
    Path(app.config['DATABASE']).parent.mkdir(parents=True, exist_ok=True)
    Path(app.config['UPLOAD_FOLDER']).mkdir(parents=True, exist_ok=True)
    if not app.config.get('SECRET_KEY'):
        secret_path = Path(app.instance_path) / 'session-secret'
        try:
            descriptor = os.open(secret_path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        except FileExistsError:
            pass
        else:
            with os.fdopen(descriptor, 'w', encoding='ascii') as stream:
                stream.write(secrets.token_hex(32))
        app.config['SECRET_KEY'] = secret_path.read_text(encoding='ascii')

    from . import auth, catalogue, db, loans, inbox, feedback, community
    from .discovery import CATEGORIES, favorite_ids
    from .pricing import money
    app.jinja_env.filters['money'] = money
    app.teardown_appcontext(db.close_db)
    app.cli.add_command(db.init_db_command)
    app.register_blueprint(auth.bp)
    app.register_blueprint(catalogue.bp)
    app.register_blueprint(loans.bp)
    app.register_blueprint(inbox.bp)
    app.register_blueprint(feedback.bp)
    app.register_blueprint(community.bp)

    @app.before_request
    def protect_mutations():
        if 'csrf' not in session:
            session['csrf'] = secrets.token_urlsafe(32)
        if request.method in ('POST', 'PUT', 'PATCH', 'DELETE'):
            submitted = request.form.get('csrf_token', '')
            if not secrets.compare_digest(submitted.encode('utf-8'), session['csrf'].encode('utf-8')):
                abort(400, 'Skjemaet er utløpt eller mangler sikkerhetskode. Last siden på nytt.')

    @app.context_processor
    def shared():
        return {'csrf_token': session.get('csrf'), 'current_user': g.get('user'),
                'favorite_ids': favorite_ids(db.get_db(), g.user['id'] if g.get('user') else None),
                'item_images': catalogue.item_images,
                'today': today().isoformat(), 'status_labels': loans.STATUS_LABELS,
                'categories': CATEGORIES, 'unread_count': inbox.unread_count(db.get_db(), g.user['id'] if g.get('user') else None)}

    @app.after_request
    def security_headers(response):
        response.headers['Content-Security-Policy'] = "default-src 'self'; img-src 'self' https://tile.openstreetmap.org data:; style-src 'self'; script-src 'self'; form-action 'self'; frame-ancestors 'none'; base-uri 'self'"
        response.headers['X-Content-Type-Options'] = 'nosniff'
        response.headers['X-Frame-Options'] = 'DENY'
        response.headers['Referrer-Policy'] = 'no-referrer'
        response.headers['Cache-Control'] = 'no-store'
        if app.config['PUBLIC_DEMO']:
            response.headers['X-Robots-Tag'] = 'noindex, nofollow, noarchive'
        return response

    @app.errorhandler(HTTPException)
    def plain_error(error):
        if isinstance(error, SecurityError):
            # Host validation happens before a URL adapter exists; avoid Jinja/url_for.
            return error.get_response()
        message = 'Opplastingen er for stor. Velg opptil seks JPEG- eller PNG-bilder, hvert på høyst 5 MiB.' if error.code == 413 else error.description
        is_item_form = request.path == '/items/new' or (request.path.startswith('/items/') and request.path.endswith('/edit'))
        recovery_path = request.path if error.code in (400, 413) and is_item_form else None
        response = error.get_response()
        response.set_data(render_template('error.html', code=error.code, message=message, recovery_path=recovery_path))
        response.content_type = 'text/html; charset=utf-8'
        return response

    with app.app_context():
        db.init_db()
    return app
