from flask import Blueprint, redirect, url_for, flash, request, current_app, session
from flask_login import login_user, logout_user, login_required, current_user
from authlib.integrations.flask_client import OAuth

from ..models import db, User

auth_bp = Blueprint('auth', __name__)


def get_oauth():
    from app import oauth
    return oauth


@auth_bp.route('/login')
def login():
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
    redirect_uri = url_for('auth.callback', _external=True)
    return get_oauth().google.authorize_redirect(redirect_uri)


@auth_bp.route('/auth/callback')
def callback():
    try:
        token = get_oauth().google.authorize_access_token()
    except Exception as e:
        flash('Authentication failed. Please try again.', 'danger')
        return redirect(url_for('auth.login'))

    userinfo = token.get('userinfo')
    if not userinfo:
        flash('Could not retrieve user information.', 'danger')
        return redirect(url_for('auth.login'))

    email = userinfo.get('email', '')
    allowed_domain = current_app.config.get('ALLOWED_DOMAIN', '')
    if allowed_domain and not email.endswith(f'@{allowed_domain}'):
        flash(f'Only @{allowed_domain} accounts are allowed.', 'danger')
        return redirect(url_for('auth.login'))

    # Find or create user
    user = User.query.filter_by(google_id=userinfo['sub']).first()
    if not user:
        user = User.query.filter_by(email=email).first()

    if not user:
        # First user becomes admin
        is_first = User.query.count() == 0
        user = User(
            google_id  = userinfo['sub'],
            email      = email,
            name       = userinfo.get('name', email),
            avatar_url = userinfo.get('picture'),
            role       = 'admin' if is_first else 'student',
        )
        db.session.add(user)
    else:
        user.google_id  = userinfo['sub']
        user.name       = userinfo.get('name', user.name)
        user.avatar_url = userinfo.get('picture', user.avatar_url)

    db.session.commit()
    login_user(user, remember=True)

    next_page = request.args.get('next')
    return redirect(next_page or url_for('main.dashboard'))


@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been signed out.', 'info')
    return redirect(url_for('auth.login'))
