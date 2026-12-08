import os
import secrets
import sqlite3
from datetime import timedelta
from flask import Flask, request, jsonify
from flask_jwt_extended import JWTManager, create_access_token, create_refresh_token, jwt_required, get_jwt, get_jwt_identity

app = Flask(__name__)
app.config.update(JWT_SECRET_KEY=os.getenv('JWT_SECRET_KEY') or secrets.token_hex(32), JWT_ACCESS_TOKEN_EXPIRES=timedelta(minutes=15), JWT_REFRESH_TOKEN_EXPIRES=timedelta(days=7))
jwt = JWTManager(app)
DB = os.getenv('TOKEN_DB', 'revoked.db')
with sqlite3.connect(DB) as db:
    db.execute('CREATE TABLE IF NOT EXISTS revoked (jti TEXT PRIMARY KEY)')

@jwt.token_in_blocklist_loader
def blocked(header, payload):
    with sqlite3.connect(DB) as db:
        return db.execute('SELECT 1 FROM revoked WHERE jti=?', (payload['jti'],)).fetchone() is not None

@app.post('/login')
def login():
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or data.get('username') != 'admin' or data.get('password') != 'admin123':
        return jsonify(message='Invalid credentials'), 401
    return jsonify(access_token=create_access_token(identity='admin'), refresh_token=create_refresh_token(identity='admin'))

@app.get('/protected')
@jwt_required()
def protected():
    return jsonify(message='Protected resource accessed', user=get_jwt_identity())

@app.post('/refresh')
@jwt_required(refresh=True)
def refresh():
    return jsonify(access_token=create_access_token(identity=get_jwt_identity()))

@app.post('/logout')
@jwt_required(verify_type=False)
def logout():
    with sqlite3.connect(DB) as db:
        db.execute('INSERT OR IGNORE INTO revoked VALUES (?)', (get_jwt()['jti'],))
    return jsonify(message='Token revoked')

if __name__ == '__main__':
    app.run()
