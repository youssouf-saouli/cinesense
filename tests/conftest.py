# -*- coding: utf-8 -*-
"""Pytest fixtures for integration tests."""

import sys
import os
import pytest
import jwt
import datetime
from flask.testing import FlaskClient

# Add project root to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))

os.environ['JWT_SECRET_KEY'] = 'only-for-the-tests-' + 'x' * 32

from app import create_app  # noqa: E402
from models import User, db as _db  # noqa: E402


@pytest.fixture(scope='function')
def app():
    """Create a fresh app instance for each test."""
    app = create_app(testing=True)
    with app.app_context():
        _db.create_all()
        yield app
        _db.session.remove()
        _db.drop_all()


class AuthClient(FlaskClient):
    """Test client. as_user=<id or 'admin'> says who acts; without it, nobody is logged in.

    The identity is never read from the body: the first version did that,
    and no test could see that the API trusted the body too."""

    def open(self, *args, as_user=None, **kwargs):
        if as_user is not None:
            kwargs['headers'] = {'Authorization': f'Bearer {self.token(as_user)}', **kwargs.get('headers', {})}
        return super().open(*args, **kwargs)

    def token(self, who):
        role = 'admin' if who == 'admin' else 'user'
        if who == 'admin':
            user = User.query.filter_by(username='admin').first() or User(username='admin', email='admin@test.com')
            _db.session.add(user)
            _db.session.commit()
        else:
            user = _db.session.get(User, who)
        return jwt.encode(
            {'user_id': user.id if user else who, 'username': user.username if user else 'ghost', 'role': role,
             'exp': datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=1)},
            self.application.config['JWT_SECRET_KEY'], algorithm='HS256')


@pytest.fixture(scope='function')
def client(app):
    """Test client for making HTTP requests."""
    app.test_client_class = AuthClient
    return app.test_client()


@pytest.fixture(scope='function')
def db_session(app):
    """Database session for direct DB operations in tests."""
    with app.app_context():
        yield _db.session
