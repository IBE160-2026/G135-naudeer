"""Private storage for demo feedback; no public read/list endpoint."""
import secrets

from flask import Blueprint, abort, flash, redirect, render_template, request, session, url_for

from .db import get_db

bp = Blueprint('feedback', __name__)


@bp.route('/feedback', methods=['GET', 'POST'])
def form():
    session.setdefault('feedback_visitor', secrets.token_urlsafe(24))
    session.setdefault('feedback_submission', secrets.token_urlsafe(24))
    error = None
    status = 200
    if request.method == 'POST':
        token = request.form.get('submission_token', '')
        if not secrets.compare_digest(token, session['feedback_submission']):
            abort(400, 'Last tilbakemeldingsskjemaet på nytt før du sender.')
        worked = request.form.get('worked', '').strip()
        improve = request.form.get('improve', '').strip()
        raw_rating = request.form.get('rating', '')
        if raw_rating not in ('1', '2', '3', '4', '5'):
            error = 'Velg en vurdering fra 1 til 5.'
        elif max(len(worked), len(improve)) > 1000:
            error = 'Bruk høyst 1000 tegn i hvert tekstfelt.'
        elif len(worked) + len(improve) < 3:
            error = 'Skriv litt om hva som fungerte eller hva vi bør forbedre.'
        if error:
            status = 400
        else:
            db = get_db()
            db.execute('BEGIN IMMEDIATE')
            try:
                # A repeated submit from the same form is acknowledged, not duplicated.
                existing = db.execute('SELECT id FROM feedback WHERE submission_token=?', (token,)).fetchone()
                recent = db.execute("SELECT COUNT(*) FROM feedback WHERE visitor_token=? AND created_at >= datetime('now','-10 minutes')",
                                    (session['feedback_visitor'],)).fetchone()[0]
                if not existing and recent >= 5:
                    error = 'Du har sendt flere tilbakemeldinger. Vent ti minutter før du sender igjen.'
                    status = 429
                elif not existing:
                    db.execute('INSERT INTO feedback(submission_token,visitor_token,rating,worked,improve) VALUES(?,?,?,?,?)',
                               (token, session['feedback_visitor'], int(raw_rating), worked, improve))
                db.commit()
            except Exception:
                db.rollback()
                raise
            if not error:
                flash('Takk! Tilbakemeldingen er lagret og vises ikke til andre testere.')
                return redirect(url_for('feedback.thanks'))
    return render_template('feedback.html', error=error), status


@bp.get('/feedback/thanks')
def thanks():
    # Generate the next form token only after the redirect, allowing POST retries.
    session['feedback_submission'] = secrets.token_urlsafe(24)
    return render_template('feedback_thanks.html')
