import os
import secrets
from datetime import datetime, timedelta
from urllib.parse import urlencode

import requests
from flask import Blueprint, current_app, flash, redirect, render_template, request, session, url_for
from flask_jwt_extended import create_access_token, create_refresh_token, get_jwt, jwt_required, set_access_cookies, set_refresh_cookies, unset_jwt_cookies
from werkzeug.security import check_password_hash, generate_password_hash

from app.models import User
from app.repositories import UserRepository
from app.services import AuthService

auth_bp = Blueprint('auth', __name__, url_prefix='/auth')

# OAuth configuration
GOOGLE_CLIENT_ID = os.environ.get('GOOGLE_CLIENT_ID')
GOOGLE_CLIENT_SECRET = os.environ.get('GOOGLE_CLIENT_SECRET')
FACEBOOK_CLIENT_ID = os.environ.get('FACEBOOK_CLIENT_ID')
FACEBOOK_CLIENT_SECRET = os.environ.get('FACEBOOK_CLIENT_SECRET')

# OAuth URLs
GOOGLE_AUTH_URL = 'https://accounts.google.com/o/oauth2/auth'
GOOGLE_TOKEN_URL = 'https://oauth2.googleapis.com/token'
GOOGLE_USERINFO_URL = 'https://www.googleapis.com/oauth2/v2/userinfo'

FACEBOOK_AUTH_URL = 'https://www.facebook.com/v13.0/dialog/oauth'
FACEBOOK_TOKEN_URL = 'https://graph.facebook.com/v13.0/oauth/access_token'
FACEBOOK_USERINFO_URL = 'https://graph.facebook.com/me?fields=id,email,name'


def get_auth_service():
    """Get AuthService instance with config"""
    return AuthService(current_app.config['JWT_SECRET_KEY'])


def get_user_repo():
    """Get UserRepository instance"""
    return UserRepository()


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')

        if not email or not password:
            flash('Email e senha são obrigatórios', 'error')
            return redirect(url_for('auth.login'))

        user_repo = get_user_repo()
        user = user_repo.get_first_by_filter(email=email)

        if not user or not user.check_password(password):
            flash('Credenciais inválidas', 'error')
            return redirect(url_for('auth.login'))

        if not user.is_verified:
            flash('Conta não verificada. Verifique seu email.', 'warning')
            return redirect(url_for('auth.login'))

        # Create tokens
        auth_service = get_auth_service()
        tokens = auth_service.create_tokens(user)

        # Set cookies
        response = redirect(url_for('public.home'))
        set_access_cookies(response, tokens['access_token'])
        set_refresh_cookies(response, tokens['refresh_token'])

        return response

    return render_template('auth/login.html')


@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        name = request.form.get('name')

        if not email or not password or not name:
            flash('Todos os campos são obrigatórios', 'error')
            return redirect(url_for('auth.register'))

        user_repo = get_user_repo()
        existing_user = user_repo.get_first_by_filter(email=email)

        if existing_user:
            flash('Email já cadastrado', 'error')
            return redirect(url_for('auth.register'))

        # Create user
        user = User(email=email, name=name, role='buyer')
        user.set_password(password)

        user_repo.add(user)
        user_repo.commit()

        flash('Conta criada com sucesso! Faça login.', 'success')
        return redirect(url_for('auth.login'))

    return render_template('auth/register.html')


@auth_bp.route('/oauth/google')
def oauth_google():
    """Initiate Google OAuth flow"""
    if not GOOGLE_CLIENT_ID:
        flash('OAuth Google não configurado', 'error')
        return redirect(url_for('auth.login'))

    # Generate state token for CSRF protection
    state = secrets.token_urlsafe(32)
    session['oauth_state'] = state

    params = {
        'client_id': GOOGLE_CLIENT_ID,
        'redirect_uri': url_for('auth.oauth_google_callback', _external=True),
        'scope': 'openid email profile',
        'response_type': 'code',
        'state': state,
        'access_type': 'offline',
        'prompt': 'consent'
    }

    auth_url = f"{GOOGLE_AUTH_URL}?{urlencode(params)}"
    return redirect(auth_url)


@auth_bp.route('/oauth/google/callback')
def oauth_google_callback():
    """Handle Google OAuth callback"""
    code = request.args.get('code')
    state = request.args.get('state')
    error = request.args.get('error')

    if error:
        flash(f'Erro no OAuth: {error}', 'error')
        return redirect(url_for('auth.login'))

    if not code:
        flash('Código de autorização não recebido', 'error')
        return redirect(url_for('auth.login'))

    # Validate state
    if state != session.get('oauth_state'):
        flash('Estado OAuth inválido', 'error')
        return redirect(url_for('auth.login'))

    # Clear state
    session.pop('oauth_state', None)

    # Exchange code for tokens
    token_data = {
        'client_id': GOOGLE_CLIENT_ID,
        'client_secret': GOOGLE_CLIENT_SECRET,
        'code': code,
        'grant_type': 'authorization_code',
        'redirect_uri': url_for('auth.oauth_google_callback', _external=True)
    }

    try:
        token_response = requests.post(GOOGLE_TOKEN_URL, data=token_data)
        token_response.raise_for_status()
        tokens = token_response.json()

        # Get user info
        headers = {'Authorization': f"Bearer {tokens['access_token']}"}
        user_response = requests.get(GOOGLE_USERINFO_URL, headers=headers)
        user_response.raise_for_status()
        user_info = user_response.json()

        # Create or get user
        user = create_or_get_oauth_user(user_info, 'google')

        # Create JWT tokens
        auth_service = get_auth_service()
        jwt_tokens = auth_service.create_tokens(user)

        # Set cookies and redirect
        response = redirect(url_for('public.home'))
        set_access_cookies(response, jwt_tokens['access_token'])
        set_refresh_cookies(response, jwt_tokens['refresh_token'])

        return response

    except requests.RequestException as e:
        current_app.logger.error(f"OAuth Google error: {e}")
        flash('Erro na autenticação Google', 'error')
        return redirect(url_for('auth.login'))


@auth_bp.route('/oauth/facebook')
def oauth_facebook():
    """Initiate Facebook OAuth flow"""
    if not FACEBOOK_CLIENT_ID:
        flash('OAuth Facebook não configurado', 'error')
        return redirect(url_for('auth.login'))

    # Generate state token
    state = secrets.token_urlsafe(32)
    session['oauth_state'] = state

    params = {
        'client_id': FACEBOOK_CLIENT_ID,
        'redirect_uri': url_for('auth.oauth_facebook_callback', _external=True),
        'scope': 'email,public_profile',
        'response_type': 'code',
        'state': state
    }

    auth_url = f"{FACEBOOK_AUTH_URL}?{urlencode(params)}"
    return redirect(auth_url)


@auth_bp.route('/oauth/facebook/callback')
def oauth_facebook_callback():
    """Handle Facebook OAuth callback"""
    code = request.args.get('code')
    state = request.args.get('state')
    error = request.args.get('error')

    if error:
        flash(f'Erro no OAuth: {error}', 'error')
        return redirect(url_for('auth.login'))

    if not code:
        flash('Código de autorização não recebido', 'error')
        return redirect(url_for('auth.login'))

    # Validate state
    if state != session.get('oauth_state'):
        flash('Estado OAuth inválido', 'error')
        return redirect(url_for('auth.login'))

    # Clear state
    session.pop('oauth_state', None)

    # Exchange code for tokens
    token_data = {
        'client_id': FACEBOOK_CLIENT_ID,
        'client_secret': FACEBOOK_CLIENT_SECRET,
        'code': code,
        'grant_type': 'authorization_code',
        'redirect_uri': url_for('auth.oauth_facebook_callback', _external=True)
    }

    try:
        token_response = requests.post(FACEBOOK_TOKEN_URL, data=token_data)
        token_response.raise_for_status()
        tokens = token_response.json()

        # Get user info
        user_response = requests.get(f"{FACEBOOK_USERINFO_URL}&access_token={tokens['access_token']}")
        user_response.raise_for_status()
        user_info = user_response.json()

        # Create or get user
        user = create_or_get_oauth_user(user_info, 'facebook')

        # Create JWT tokens
        auth_service = get_auth_service()
        jwt_tokens = auth_service.create_tokens(user)

        # Set cookies and redirect
        response = redirect(url_for('public.home'))
        set_access_cookies(response, jwt_tokens['access_token'])
        set_refresh_cookies(response, jwt_tokens['refresh_token'])

        return response

    except requests.RequestException as e:
        current_app.logger.error(f"OAuth Facebook error: {e}")
        flash('Erro na autenticação Facebook', 'error')
        return redirect(url_for('auth.login'))


def create_or_get_oauth_user(user_info, provider):
    """Create or get user from OAuth info"""
    user_repo = get_user_repo()

    # Use email as unique identifier
    email = user_info.get('email')
    if not email:
        raise ValueError("Email não fornecido pelo provedor OAuth")

    user = user_repo.get_first_by_filter(email=email)

    if not user:
        # Create new user
        name = user_info.get('name', email.split('@')[0])
        user = User(email=email, name=name, role='buyer', is_verified=True)
        user_repo.add(user)
        user_repo.commit()

    return user


@auth_bp.route('/refresh', methods=['POST'])
@jwt_required(refresh=True)
def refresh():
    """Refresh access token and rotate refresh token"""
    try:
        # Get current user identity
        current_user_id = get_jwt()['user_id']

        user_repo = get_user_repo()
        user = user_repo.get_by_id(current_user_id)

        if not user:
            return {'error': 'User not found'}, 404

        # Create new token pair
        auth_service = get_auth_service()
        new_tokens = auth_service.create_tokens(user)

        # Set new cookies (this automatically replaces old ones)
        response = {'message': 'Tokens refreshed', 'expires_in': new_tokens['expires_in']}
        set_access_cookies(response, new_tokens['access_token'])
        set_refresh_cookies(response, new_tokens['refresh_token'])

        return response

    except Exception as e:
        current_app.logger.error(f"Token refresh error: {e}")
        return {'error': 'Invalid refresh token'}, 401


@auth_bp.route('/logout')
def logout():
    """Logout user by clearing JWT cookies"""
    response = redirect(url_for('public.home'))
    unset_jwt_cookies(response)
    flash('Logout realizado com sucesso', 'success')
    return response
