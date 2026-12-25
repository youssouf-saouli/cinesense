# -*- coding: utf-8 -*-
"""Who may write what: every write route is tried as nobody and as somebody else."""

import os
import subprocess
import sys

import jwt
import pytest

from app import PUBLISHED_SECRETS, jwt_secret
from models import Favorite, Movie, Rating, Review, User, db

PUBLIC = {'/auth/login', '/sentiment'}  # they store nothing for somebody else
ROOT = os.path.join(os.path.dirname(__file__), '..')


@pytest.fixture
def world(client):
    """Alice wrote things, Bob is another visitor."""
    alice, bob = User(username='alice', email='a@test.com'), User(username='bob', email='b@test.com')
    film = Movie(title='Film', genre='Drama', release_year=2000)
    db.session.add_all([alice, bob, film])
    db.session.commit()
    review = Review(user_id=alice.id, movie_id=film.id, content='Mine')
    db.session.add_all([review, Rating(user_id=alice.id, movie_id=film.id, score=4), Favorite(user_id=alice.id, movie_id=film.id)])
    db.session.commit()
    return {'alice': alice.id, 'bob': bob.id, 'film': film.id, 'review': review.id}


def write_routes(app):
    return [(m, r.rule) for r in app.url_map.iter_rules() for m in r.methods & {'POST', 'PUT', 'PATCH', 'DELETE'} if r.rule not in PUBLIC]


def address(rule, w):
    return rule.replace('<int:review_id>', str(w['review'])).replace('<int:movie_id>', str(w['film'])).replace('<int:user_id>', str(w['alice']))


def body(w):
    """A complete body that claims to be Alice, whoever sends it."""
    return {'user_id': w['alice'], 'movie_id': w['film'], 'score': 1, 'content': 'Changed', 'username': 'changed',
            'email': 'c@test.com', 'title': 'Changed', 'genre': 'Drama', 'release_year': 2001}


def snapshot():
    db.session.expire_all()
    return ([(r.id, r.user_id, r.content, r.is_hidden) for r in Review.query], [(r.user_id, r.score) for r in Rating.query],
            [f.user_id for f in Favorite.query], [(m.id, m.title) for m in Movie.query], [(u.id, u.username) for u in User.query])


def test_nobody_can_write(app, client, world):
    routes, before = write_routes(app), snapshot()
    assert len(routes) == 15  # a new write route must be looked at here
    for method, rule in routes:
        assert client.open(address(rule, world), method=method, json=body(world)).status_code == 401, (method, rule)
    assert snapshot() == before


def test_a_visitor_cannot_touch_films_or_users(app, client, world):
    before = snapshot()
    routes = [r for r in write_routes(app) if r[1].startswith(('/movies', '/users'))]
    assert len(routes) == 6
    for method, rule in routes:
        r = client.open(address(rule, world), method=method, json=body(world), as_user=world['bob'])
        assert r.status_code == 403, (method, rule)
    assert client.get('/users', as_user=world['bob']).status_code == 403
    assert client.get(f"/users/{world['alice']}").status_code == 401
    assert snapshot() == before


def test_bob_cannot_change_what_alice_did(client, world):
    before, b = snapshot(), body(world)
    assert client.put(f"/reviews/{world['review']}", json=b, as_user=world['bob']).status_code == 403
    assert client.delete(f"/reviews/{world['review']}", json=b, as_user=world['bob']).status_code == 403
    assert client.put('/ratings', json=b, as_user=world['bob']).status_code == 404  # Bob has no rating
    assert client.delete('/ratings', json=b, as_user=world['bob']).status_code == 404
    assert client.delete('/favorites', json=b, as_user=world['bob']).status_code == 404
    assert snapshot() == before


def test_what_bob_creates_belongs_to_bob(client, world):
    b, bob, alice = body(world), world['bob'], world['alice']
    assert client.post('/reviews', json=b, as_user=bob).get_json()['data']['user_id'] == bob
    assert client.post('/ratings', json=b, as_user=bob).get_json()['data']['user_id'] == bob
    assert client.post('/favorites', json=b, as_user=bob).get_json()['data']['user_id'] == bob
    # a report counts for its real sender: Alice cannot report herself by claiming to be Bob
    r = client.post(f"/reviews/{world['review']}/report", json={'user_id': bob}, as_user=alice)
    assert r.get_json()['code'] == 'SELF_REPORT'
    # and Bob counts once, whatever name he writes
    url = f"/reviews/{world['review']}/report"
    assert [client.post(url, json={'user_id': n}, as_user=bob).status_code for n in (1, 2, 3)] == [201, 409, 409]


def test_a_token_with_another_signature_or_name_is_refused(app, client, world):
    def write(payload, key):
        t = jwt.encode(payload, key, algorithm='HS256')
        return client.delete(f"/reviews/{world['review']}", headers={'Authorization': f'Bearer {t}'}).status_code
    good = {'user_id': world['alice'], 'username': 'alice'}
    assert write(good, 'dev-secret-key-change-in-production') == 401
    # after a reset of the demo, a number can belong to someone else
    assert write({**good, 'username': 'someone before the reset'}, app.config['JWT_SECRET_KEY']) == 401
    assert write(good, app.config['JWT_SECRET_KEY']) == 200


def test_the_admin_role_needs_the_key(app, client):
    app.config['ADMIN_KEY'] = 'a-long-key-for-the-tests'
    film = {'title': 'New', 'genre': 'Drama', 'release_year': 2001}

    def add(login):
        r = client.post('/auth/login', json=login)
        if r.status_code != 200:
            return r.status_code
        return client.post('/movies', json=film, headers={'Authorization': f"Bearer {r.get_json()['data']['token']}"}).status_code
    assert add({'username': 'admin'}) == 403  # the name alone gives nothing
    assert add({'username': 'admin', 'role': 'admin', 'is_admin': True}) == 403
    assert add({'username': 'admin', 'admin_key': 'wrong'}) == 403
    assert add({'username': 'admin', 'admin_key': 'a-long-key-for-the-tests'}) == 201
    app.config['ADMIN_KEY'] = ''
    assert add({'username': 'admin', 'admin_key': ''}) == 403
    assert add({'username': 'admin', 'admin_key': 'anything'}) == 403


def test_no_start_in_production_without_a_real_secret(monkeypatch):
    for bad in ['', 'short', *PUBLISHED_SECRETS]:
        monkeypatch.setenv('JWT_SECRET_KEY', bad)
        with pytest.raises(RuntimeError):
            jwt_secret(local=False)
        first, second = jwt_secret(local=True), jwt_secret(local=True)
        assert first != second and len(first) == 64
        monkeypatch.setenv('VERCEL', '1')
        with pytest.raises(RuntimeError):
            jwt_secret(local=True)
        monkeypatch.delenv('VERCEL')
    # the real door used by Vercel
    env = {**os.environ, 'JWT_SECRET_KEY': '', 'VERCEL': '1'}
    r = subprocess.run([sys.executable, 'api/index.py'], cwd=ROOT, env=env, capture_output=True, text=True)
    assert r.returncode != 0 and 'JWT_SECRET_KEY is missing' in r.stderr


def test_key_made_by_the_build_is_used_online(tmp_path, monkeypatch):
    import app as application
    monkeypatch.delenv('JWT_SECRET_KEY', raising=False)
    monkeypatch.setenv('VERCEL', '1')
    monkeypatch.setattr(application, 'BUILD_SECRET', str(tmp_path / 'build_secret.txt'))
    with pytest.raises(RuntimeError):
        application.jwt_secret(local=True)
    (tmp_path / 'build_secret.txt').write_text('k' * 64)
    assert application.jwt_secret(local=False) == 'k' * 64


def test_another_copy_of_the_server_accepts_the_visitor(client, monkeypatch):
    """On Vercel each copy has its own database: a signed token must work on all of them."""
    import jwt
    token = jwt.encode({'user_id': 999, 'username': 'traveller', 'role': 'user'}, client.application.config['JWT_SECRET_KEY'], algorithm='HS256')
    headers = {'Authorization': f'Bearer {token}'}
    assert client.get('/auth/me', headers=headers).status_code == 401
    monkeypatch.setenv('VERCEL', '1')
    me = client.get('/auth/me', headers=headers)
    assert me.status_code == 200 and 'traveller' in me.get_data(as_text=True)
    forged = jwt.encode({'user_id': 999, 'username': 'traveller'}, 'x' * 40, algorithm='HS256')
    assert client.get('/auth/me', headers={'Authorization': f'Bearer {forged}'}).status_code == 401
