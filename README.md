# Secure Flask API with JWT and refresh tokens

## Setup (Windows)
```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python app.py
```
Base URL: http://127.0.0.1:5000
Demo credentials: admin / admin123. Access lifetime: 15 minutes; refresh lifetime: 7 days.

| Method | Endpoint | Authorization | Expected |
|---|---|---|---|
| POST | /login | JSON username and password | 200, both tokens |
| GET | /protected | Bearer access token | 200 |
| POST | /refresh | Bearer refresh token | 200, new access token |
| POST | /logout | Bearer access or refresh token | 200, revokes supplied token |

Import postman_collection.json into Postman and run the collection in order. Tests save tokens automatically and check successful and rejected requests. Logout revokes only the supplied token; revoke both tokens separately. Previously issued access tokens remain valid until individually revoked or expired. SQLite persists revoked token IDs. Set JWT_SECRET_KEY to a strong stable secret in production; otherwise a random key is generated each startup, invalidating old tokens. Hard-coded credentials are for demonstration only. Production requires HTTPS, hashed passwords and rate limiting.
