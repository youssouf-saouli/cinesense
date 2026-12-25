# -*- coding: utf-8 -*-
"""JWT authentication middleware."""

import os

import jwt
from functools import wraps
from flask import request, g, current_app
from models import db, User


def _user_from(payload):
    """The user of a signed token, or None."""
    user = db.session.get(User, payload['user_id'])
    # The demo database is rebuilt now and then: the same number can become someone else.
    if user and user.username == payload.get('username'):
        return user
    if not os.environ.get('VERCEL') or not payload.get('username'):
        return None
    # Vercel can run several copies of the server, each with its own temporary database.
    # The token is signed by us, so a copy that has not met this visitor yet adds them.
    name = payload['username']
    user = User.query.filter_by(username=name).first()
    if not user:
        user = User(username=name, email=f"{name.lower().replace(' ', '_')}@films.local")
        db.session.add(user)
        db.session.commit()
    return user


def token_required(f):
    """Decorator: route requires a valid JWT token."""
    @wraps(f)
    def decorated(*args, **kwargs):
        token = _extract_token()
        if not token:
            return {
                "success": False,
                "error": "Token d'authentification requis",
                "code": "AUTH_REQUIRED"
            }, 401

        try:
            payload = jwt.decode(
                token,
                current_app.config['JWT_SECRET_KEY'],
                algorithms=['HS256']
            )
            user = _user_from(payload)
            if not user:
                return {
                    "success": False,
                    "error": "Utilisateur introuvable",
                    "code": "USER_NOT_FOUND"
                }, 401
            g.current_user = user
            g.is_admin = payload.get('role') == 'admin'
        except jwt.ExpiredSignatureError:
            return {
                "success": False,
                "error": "Token expiré",
                "code": "TOKEN_EXPIRED"
            }, 401
        except jwt.InvalidTokenError:
            return {
                "success": False,
                "error": "Token invalide",
                "code": "TOKEN_INVALID"
            }, 401

        return f(*args, **kwargs)
    return decorated


def admin_required(f):
    """Decorator: route requires a valid token that carries the admin role."""
    @wraps(f)
    @token_required
    def decorated(*args, **kwargs):
        if not g.is_admin:
            return {
                "success": False,
                "error": "Réservé à l'administrateur",
                "code": "ADMIN_ONLY"
            }, 403
        return f(*args, **kwargs)
    return decorated


def token_optional(f):
    """Decorator: extracts user from JWT if present, but doesn't block."""
    @wraps(f)
    def decorated(*args, **kwargs):
        token = _extract_token()
        g.current_user = None

        if token:
            try:
                payload = jwt.decode(
                    token,
                    current_app.config['JWT_SECRET_KEY'],
                    algorithms=['HS256']
                )
                user = _user_from(payload)
                if user:
                    g.current_user = user
            except (jwt.ExpiredSignatureError, jwt.InvalidTokenError):
                pass  # Silently ignore bad tokens on optional routes

        return f(*args, **kwargs)
    return decorated


def _extract_token():
    """Extract Bearer token from Authorization header."""
    auth_header = request.headers.get('Authorization', '')
    if auth_header.startswith('Bearer '):
        return auth_header[7:]
    return None
