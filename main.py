import os
import re
import sqlite3
from flask import Flask, render_template, request, jsonify, redirect, url_for, session
from werkzeug.security import generate_password_hash, check_password_hash
import requests

app = Flask(__name__)
app.secret_key = os.urandom(24)

SMS_API_URL = "https://api.orange.com/oauth/v3/token"
IVORY_COAST_PHONE_REGEX = r"^(01|05|07)\d{8}$"

def get_db_connection():
    conn = sqlite3.connect('monkoin.db')
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    conn.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            phone TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT NOT NULL
        )
    ''')
    conn.execute('''
        CREATE TABLE IF NOT EXISTS items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            category TEXT NOT NULL,
            price INTEGER,
            rating REAL,
            status TEXT,
            image_url TEXT
        )
    ''')
    conn.commit()
    conn.close()

def send_sms_notification(to_phone, message):
    if not re.match(IVORY_COAST_PHONE_REGEX, to_phone):
        return False
    
    payload = {
        "outboundSMSMessageRequest": {
            "address": f"tel:+225{to_phone}",
            "senderAddress": "tel:+22500000000",
            "outboundSMSTextMessage": {
                "message": message
            }
        }
    }
    headers = {
        "Authorization": f"Bearer {os.getenv('SMS_ACCESS_TOKEN')}",
        "Content-Type": "application/json"
    }
    try:
        response = requests.post(
            "https://api.orange.com/smsmessaging/v1/outbound/tel:+22500000000/requests",
            json=payload,
            headers=headers,
            timeout=5
        )
        return response.status_code == 201
    except requests.exceptions.RequestException:
        return False

@app.route('/')
def index():
    conn = get_db_connection()
    services = conn.execute("SELECT * FROM items WHERE category = 'service'").fetchall()
    products = conn.execute("SELECT * FROM items WHERE category = 'produit'").fetchall()
    conn.close()
    return render_template('index.html', services=services, products=products)

@app.route('/register', methods=['POST'])
def register():
    phone = request.form.get('phone')
    password = request.form.get('password')
    role = request.form.get('role', 'client')

    if not phone or not password or not re.match(IVORY_COAST_PHONE_REGEX, phone):
        return jsonify({"error": "Format de numéro ivoirien invalide"}), 400

    hashed_password = generate_password_hash(password)
    
    conn = get_db_connection()
    try:
        conn.execute(
            "INSERT INTO users (phone, password, role) VALUES (?, ?, ?)",
            (phone, hashed_password, role)
        )
        conn.commit()
        send_sms_notification(phone, "Bienvenue sur MonKoin ! Votre compte a été créé avec succès.")
        return redirect(url_for('login'))
    except sqlite3.IntegrityError:
        return jsonify({"error": "Ce numéro est déjà enregistré"}), 400
    finally:
        conn.close()

@app.route('/login', methods=['POST'])
def login():
    phone = request.form.get('phone')
    password = request.form.get('password')

    if not phone or not password:
        return jsonify({"error": "Identifiants requis"}), 400

    conn = get_db_connection()
    user = conn.execute("SELECT * FROM users WHERE phone = ?", (phone,)).fetchone()
    conn.close()

    if user and check_password_hash(user['password'], password):
        session['user_id'] = user['id']
        session['phone'] = user['phone']
        session['role'] = user['role']
        return redirect(url_for('index'))
    
    return jsonify({"error": "Numéro ou mot de passe incorrect"}), 401

@app.route('/order', methods=['POST'])
def create_order():
    if 'user_id' not in session:
        return jsonify({"error": "Non autorisé"}), 401
    
    item_id = request.form.get('item_id')
    conn = get_db_connection()
    item = conn.execute("SELECT * FROM items WHERE id = ?", (item_id,)).fetchone()
    conn.close()

    if item:
        message_client = f"MonKoin: Votre commande pour {item['title']} a été enregistrée."
        send_sms_notification(session['phone'], message_client)
        return jsonify({"success": "Commande validée"}), 200
    
    return jsonify({"error": "Article non trouvé"}), 404

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))

if __name__ == '__main__':
    init_db()
    app.run(host='0.0.0.0', port=5000, secure_headers=True)