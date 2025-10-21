# db.py
import sqlite3
import datetime
from werkzeug.security import generate_password_hash, check_password_hash

DB_PATH = "chat_memory.db"

# ------------------ Database Connection ------------------
def get_conn():
    return sqlite3.connect(DB_PATH, check_same_thread=False)

# ------------------ Initialize Database ------------------
def init_db():
    conn = get_conn()
    c = conn.cursor()
    
    # Messages table
    c.execute('''CREATE TABLE IF NOT EXISTS messages
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  session_id TEXT,
                  role TEXT,
                  message TEXT,
                  ts TEXT)''')
    
    # Users table
    c.execute('''CREATE TABLE IF NOT EXISTS users
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  username TEXT UNIQUE,
                  password TEXT,
                  created_at TEXT)''')
    
    conn.commit()
    conn.close()

# ------------------ Messages ------------------
def save_message(session_id, role, message):
    conn = get_conn()
    c = conn.cursor()
    c.execute("INSERT INTO messages(session_id, role, message, ts) VALUES (?,?,?,?)",
              (session_id, role, message, datetime.datetime.utcnow().isoformat()))
    conn.commit()
    conn.close()

def get_history(session_id, limit=100):
    conn = get_conn()
    c = conn.cursor()
    c.execute("SELECT role,message,ts FROM messages WHERE session_id=? ORDER BY id DESC LIMIT ?",
              (session_id, limit))
    rows = c.fetchall()
    conn.close()
    # return oldest-first
    return [{'role': r[0], 'message': r[1], 'ts': r[2]} for r in reversed(rows)]

# ------------------ User Authentication ------------------
def add_user(username, password):
    """Add a new user. Returns True if success, False if username exists."""
    conn = get_conn()
    c = conn.cursor()
    try:
        hashed_pw = generate_password_hash(password)
        c.execute("INSERT INTO users(username,password,created_at) VALUES (?,?,?)",
                  (username, hashed_pw, datetime.datetime.utcnow().isoformat()))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()

def verify_user(username, password):
    """Verify username/password. Returns True if correct."""
    conn = get_conn()
    c = conn.cursor()
    c.execute("SELECT password FROM users WHERE username=?", (username,))
    row = c.fetchone()
    conn.close()
    if row:
        return check_password_hash(row[0], password)
    return False

def get_user(username):
    """Get user info by username."""
    conn = get_conn()
    c = conn.cursor()
    c.execute("SELECT id, username, created_at FROM users WHERE username=?", (username,))
    row = c.fetchone()
    conn.close()
    if row:
        return {'id': row[0], 'username': row[1], 'created_at': row[2]}
    return None

# for getting the user session id and saving messages
def get_user_sessions(username):
    conn = get_conn()
    c = conn.cursor()
    c.execute("""
        SELECT DISTINCT session_id, MAX(ts)
        FROM messages
        WHERE session_id IS NOT NULL
        GROUP BY session_id
        ORDER BY MAX(ts) DESC
    """)
    sessions = [{"session_id": row[0], "last_updated": row[1]} for row in c.fetchall()]
    conn.close()
    return sessions

def delete_session(session_id):
    conn = get_conn()
    c = conn.cursor()
    c.execute("DELETE FROM messages WHERE session_id=?", (session_id,))
    conn.commit()
    conn.close()

# For clearing the chat History
def clear_user_history(username):
    conn = get_conn()
    c = conn.cursor()
    c.execute("""
        DELETE FROM messages
        WHERE session_id IN (
            SELECT DISTINCT session_id FROM messages
        )
    """)
    conn.commit()
    conn.close()
