# server.py
from flask import Flask, request, jsonify
import sqlite3
import os

app = Flask(__name__)

# هذا السطر يخبر Render أين يحفظ قاعدة البيانات بشكل دائم
# لا تحتاج لتغيير أي شيء هنا، Render سيفهم هذا تلقائيًا
DATA_DIR = os.environ.get('RENDER_DISK_PATH', '.')
DB_NAME = os.path.join(DATA_DIR, 'clinic_server.db')

def initialize_database():
    """تُنشئ قاعدة البيانات والجداول إذا لم تكن موجودة."""
    print(f"Initializing database at: {DB_NAME}")
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("""
    CREATE TABLE IF NOT EXISTS patients (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        age INTEGER,
        phone TEXT,
        disease TEXT
    )""")
    conn.commit()
    conn.close()
    print("Database initialized.")

# --- نقاط الوصول (API Endpoints) ---
@app.route('/')
def home():
    return "Clinic Server is running successfully!"

@app.route('/patients', methods=['GET'])
def get_all_patients():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()
    cur.execute("SELECT * FROM patients ORDER BY id DESC")
    rows = cur.fetchall()
    conn.close()
    return jsonify([dict(row) for row in rows])

@app.route('/patients', methods=['POST'])
def add_new_patient():
    data = request.get_json()
    if not data or not data.get('name'):
        return jsonify({"error": "Name is required"}), 400
    try:
        conn = sqlite3.connect(DB_NAME)
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO patients (name, age, phone, disease) VALUES (?, ?, ?, ?)",
            (data.get('name'), data.get('age'), data.get('phone'), data.get('disease'))
        )
        conn.commit()
        conn.close()
        return jsonify({"message": "Patient added successfully"}), 201
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/search', methods=['GET'])
def search_for_patient():
    search_key = request.args.get('name', '')
    if not search_key:
        return jsonify([])
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()
    cur.execute("SELECT * FROM patients WHERE name LIKE ?", ('%' + search_key + '%',))
    rows = cur.fetchall()
    conn.close()
    return jsonify([dict(row) for row in rows])

# تأكد من إنشاء قاعدة البيانات عند بدء التشغيل
initialize_database()
