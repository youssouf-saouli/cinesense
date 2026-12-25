# -*- coding: utf-8 -*-
"""Film Management API — Flask Application."""

from flask import Flask
from dotenv import load_dotenv
from models import db
import os
import secrets

# Load environment variables
load_dotenv()


# Values that were once written in this public repository: anyone could sign tokens with them
PUBLISHED_SECRETS = {'dev-secret-key-change-in-production', 'change-me-to-a-long-random-string'}


# Written by the build on Vercel (see vercel.json): a new random key for each deployment, never in git
BUILD_SECRET = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'build_secret.txt')


def jwt_secret(local):
    """The key that signs the tokens. Without a real one, only a local run may start."""
    secret = os.environ.get('JWT_SECRET_KEY', '').strip()
    if not secret and os.path.exists(BUILD_SECRET):
        with open(BUILD_SECRET, encoding='utf-8') as f:
            secret = f.read().strip()
    if len(secret) >= 32 and secret not in PUBLISHED_SECRETS:
        return secret
    if local and not os.environ.get('VERCEL'):
        return secrets.token_hex(32)  # new at each start: everybody has to log in again
    raise RuntimeError('JWT_SECRET_KEY is missing, too short (32 characters at least) or public. See docs/INSTALL.md.')


def create_app(testing=False, local=False):
    """Application factory."""
    app = Flask(__name__)

    # Database configuration
    if testing:
        app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
        app.config['TESTING'] = True
    else:
        # Serverless platforms (Vercel) only allow writes in /tmp
        default_db = 'sqlite:////tmp/movies.db' if os.environ.get('VERCEL') else 'sqlite:///movies.db'
        app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', default_db)

    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['JWT_SECRET_KEY'] = jwt_secret(local or testing)
    app.config['ADMIN_KEY'] = os.environ.get('ADMIN_KEY', '').strip()

    # Initialize extensions
    db.init_app(app)

    # Register blueprints
    from routes.auth import auth_bp
    from routes.users import users_bp
    from routes.movies import movies_bp
    from routes.favorites import favorites_bp
    from routes.ratings import ratings_bp
    from routes.reviews import reviews_bp
    from routes.recommendations import recommendations_bp
    from routes.sentiment import sentiment_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(users_bp)
    app.register_blueprint(movies_bp)
    app.register_blueprint(favorites_bp)
    app.register_blueprint(ratings_bp)
    app.register_blueprint(reviews_bp)
    app.register_blueprint(recommendations_bp)
    app.register_blueprint(sentiment_bp)

    # Create tables
    with app.app_context():
        db.create_all()
        if not testing:
            from seed import seed_if_empty
            seed_if_empty()

    return app


# 'python app.py' is a local run. Any other way to load this file is treated as production.
app = create_app(local=__name__ == '__main__')

if __name__ == '__main__':
    app.run(debug=True, host='127.0.0.1', port=5000)