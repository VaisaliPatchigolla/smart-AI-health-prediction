from database.db import get_connection

def save_user_profile(email, name=None, age=None, gender=None, budget=None):
    """Save or update user profile."""
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT id FROM users WHERE email = ?", (email,))
    user = cursor.fetchone()
    
    if user:
        cursor.execute('''
            UPDATE users SET name = COALESCE(?, name), age = COALESCE(?, age), gender = COALESCE(?, gender), budget = COALESCE(?, budget)
            WHERE email = ?
        ''', (name, age, gender, budget, email))
    else:
        cursor.execute('''
            INSERT INTO users (email, name, age, gender, budget)
            VALUES (?, ?, ?, ?, ?)
        ''', (email, name, age, gender, budget))
        
    conn.commit()
    conn.close()

def get_user_profile(email):
    """Retrieve user profile."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE email = ?", (email,))
    user = cursor.fetchone()
    conn.close()
    return dict(user) if user else None

def create_session(email, session_id):
    """Create a new consultation session for the user."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT OR IGNORE INTO sessions (email, session_id)
        VALUES (?, ?)
    ''', (email, session_id))
    conn.commit()
    conn.close()

def get_user_sessions(email):
    """Retrieve all session IDs and creation times for a user."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT session_id, created_at FROM sessions WHERE email = ? ORDER BY created_at DESC
    ''', (email,))
    sessions = cursor.fetchall()
    conn.close()
    return [{"session_id": row["session_id"], "created_at": row["created_at"]} for row in sessions]

def save_chat_message(email, session_id, role, content):
    """Save a chat message."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO conversations (email, session_id, role, content)
        VALUES (?, ?, ?, ?)
    ''', (email, session_id, role, content))
    conn.commit()
    conn.close()

def get_chat_history(email, session_id):
    """Retrieve chat history for a session."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT role, content FROM conversations WHERE email = ? AND session_id = ? ORDER BY timestamp ASC
    ''', (email, session_id))
    history = cursor.fetchall()
    conn.close()
    return [{"role": row["role"], "content": row["content"]} for row in history]

def save_report(email, session_id, report_text):
    """Save the final diagnostic report."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO reports (email, session_id, report_text)
        VALUES (?, ?, ?)
    ''', (email, session_id, report_text))
    conn.commit()
    conn.close()

def get_report(session_id):
    """Retrieve a saved report for a specific session."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT report_text FROM reports WHERE session_id = ? ORDER BY timestamp DESC LIMIT 1
    ''', (session_id,))
    report = cursor.fetchone()
    conn.close()
    return report["report_text"] if report else None
