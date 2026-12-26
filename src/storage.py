import sqlite3, time, hashlib, secrets, json, os
from contextlib import contextmanager, closing


@contextmanager
def database():
    with (
        closing(sqlite3.connect(os.getenv("DREAM_DB", "dreamledger.sqlite3"))) as db,
        db,
    ):
        db.execute("PRAGMA foreign_keys=ON")
        db.executescript("""
    CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT UNIQUE, salt BLOB, digest BLOB);
    CREATE TABLE IF NOT EXISTS sessions(token BLOB PRIMARY KEY, owner INTEGER REFERENCES users ON DELETE CASCADE, expires INTEGER);
    CREATE TABLE IF NOT EXISTS plans(id INTEGER PRIMARY KEY AUTOINCREMENT, owner INTEGER REFERENCES users ON DELETE CASCADE, payload TEXT, created TEXT DEFAULT CURRENT_TIMESTAMP);
    """)
        yield db


def derive(password, salt):
    return hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 600000)


def register(username, password):
    salt = secrets.token_bytes(16)
    with database() as db:
        db.execute(
            "INSERT INTO users(username,salt,digest) VALUES(?,?,?)",
            (username.casefold(), salt, derive(password, salt)),
        )


def digest(token):
    return hashlib.sha256(token.encode()).digest()


def login(username, password):
    with database() as db:
        row = db.execute(
            "SELECT id,salt,digest FROM users WHERE username=?", (username.casefold(),)
        ).fetchone()
        candidate = derive(password, row[1] if row else bytes(16))
        if not row or not secrets.compare_digest(candidate, row[2]):
            return None
        token = secrets.token_urlsafe(32)
        db.execute("DELETE FROM sessions WHERE expires<=?", (time.time(),))
        db.execute(
            "INSERT INTO sessions VALUES(?,?,?)",
            (digest(token), row[0], int(time.time()) + 86400),
        )
        return token


def owner(token):
    with database() as db:
        row = db.execute(
            "SELECT owner FROM sessions WHERE token=? AND expires>?",
            (digest(token), time.time()),
        ).fetchone()
        return row and row[0]


def logout(token):
    with database() as db:
        db.execute("DELETE FROM sessions WHERE token=?", (digest(token),))


def delete_account(uid):
    with database() as db:
        db.execute("DELETE FROM users WHERE id=?", (uid,))


def save(uid, payload):
    with database() as db:
        return db.execute(
            "INSERT INTO plans(owner,payload) VALUES(?,?)", (uid, json.dumps(payload))
        ).lastrowid


def plans(uid, plan_id=None):
    with database() as db:
        rows = db.execute(
            "SELECT id,payload,created FROM plans WHERE owner=? AND (? IS NULL OR id=?) ORDER BY id DESC",
            (uid, plan_id, plan_id),
        )
        return [dict(id=i, plan=json.loads(p), created=t) for i, p, t in rows]


def delete_plan(uid, i):
    with database() as db:
        return db.execute("DELETE FROM plans WHERE owner=? AND id=?", (uid, i)).rowcount
