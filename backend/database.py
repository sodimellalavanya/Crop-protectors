import sqlite3
import os

# Always save DB inside backend folder (no matter where app.py is run)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "database.db")

def init_db():
    os.makedirs(BASE_DIR, exist_ok=True)  # Ensure folder exists
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS farmers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            phone TEXT,
            email TEXT UNIQUE,
            crop TEXT,
            password TEXT,
            model_trained INTEGER DEFAULT 0,
            language TEXT DEFAULT 'en'
        )
    ''')
    c.execute('''
        CREATE TABLE IF NOT EXISTS predictions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            farmer_id INTEGER,
            crop TEXT,
            prediction TEXT,
            confidence REAL,
            image_path TEXT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (farmer_id) REFERENCES farmers(id)
        )
    ''')
    conn.commit()
    conn.close()

def add_farmer(name, phone, email, crop, password):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    try:
        c.execute("INSERT INTO farmers (name, phone, email, crop, password, model_trained) VALUES (?, ?, ?, ?, ?, ?)",
                  (name, phone, email, crop, password, 0))
        conn.commit()
        farmer_id = c.lastrowid
        conn.close()
        return farmer_id
    except sqlite3.IntegrityError:
        conn.close()
        return None

def verify_farmer(email, password):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT * FROM farmers WHERE email=? AND password=?", (email, password))
    farmer = c.fetchone()
    conn.close()
    return farmer

def get_farmer_by_email(email):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT * FROM farmers WHERE email=?", (email,))
    farmer = c.fetchone()
    conn.close()
    return farmer

def update_farmer(email, new_name, new_phone, new_crop):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("UPDATE farmers SET name=?, phone=?, crop=? WHERE email=?",
              (new_name, new_phone, new_crop, email))
    conn.commit()
    conn.close()

def update_language(email, language):
    """Update farmer's language preference"""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("UPDATE farmers SET language=? WHERE email=?", (language, email))
    conn.commit()
    conn.close()

def get_language(email):
    """Get farmer's language preference"""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT language FROM farmers WHERE email=?", (email,))
    result = c.fetchone()
    conn.close()
    return result[0] if result else 'en'

def mark_model_trained(farmer_id):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("UPDATE farmers SET model_trained=1 WHERE id=?", (farmer_id,))
    conn.commit()
    conn.close()

def add_prediction(farmer_id, crop, prediction, confidence, image_path=""):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("INSERT INTO predictions (farmer_id, crop, prediction, confidence, image_path) VALUES (?, ?, ?, ?, ?)",
              (farmer_id, crop, prediction, confidence, image_path))
    conn.commit()
    conn.close()

def get_prediction_history(farmer_id):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT crop, prediction, confidence, timestamp FROM predictions WHERE farmer_id=? ORDER BY timestamp DESC",
              (farmer_id,))
    history = c.fetchall()
    conn.close()
    return history
