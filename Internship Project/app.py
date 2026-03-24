# AI Assistant App
# Final Year Mini Project
# Features: Chat Assistant + Image Generator + Language Translator + Login/Signup

from flask import Flask, render_template, request, jsonify, redirect, url_for, session, flash
from googletrans import Translator
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3

app = Flask(__name__)
app.secret_key = "ai_assistant_secret_key_123"   # change this if you want

translator = Translator()

# -------------------------------
# DATABASE SETUP
# -------------------------------
def init_db():
    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

init_db()

# -------------------------------
# HOME PAGE (Protected)
# -------------------------------
@app.route('/')
def home():
    if "user_id" not in session:
        return redirect(url_for("login"))
    return render_template('index.html', username=session.get("username"))

# -------------------------------
# SIGNUP PAGE
# -------------------------------
@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '').strip()

        if not username or not email or not password:
            flash("All fields are required!", "error")
            return redirect(url_for('signup'))

        hashed_password = generate_password_hash(password)

        try:
            conn = sqlite3.connect("users.db")
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO users (username, email, password) VALUES (?, ?, ?)",
                (username, email, hashed_password)
            )
            conn.commit()
            conn.close()

            flash("Signup successful! Please login.", "success")
            return redirect(url_for('login'))

        except sqlite3.IntegrityError:
            flash("Email already exists!", "error")
            return redirect(url_for('signup'))

    return render_template('signup.html')

# -------------------------------
# LOGIN PAGE
# -------------------------------
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '').strip()

        if not email or not password:
            flash("Email and Password are required!", "error")
            return redirect(url_for('login'))

        conn = sqlite3.connect("users.db")
        cursor = conn.cursor()
        cursor.execute("SELECT id, username, password FROM users WHERE email = ?", (email,))
        user = cursor.fetchone()
        conn.close()

        if user and check_password_hash(user[2], password):
            session["user_id"] = user[0]
            session["username"] = user[1]
            flash("Login successful!", "success")
            return redirect(url_for('home'))
        else:
            flash("Invalid email or password!", "error")
            return redirect(url_for('login'))

    return render_template('login.html')

# -------------------------------
# LOGOUT
# -------------------------------
@app.route('/logout')
def logout():
    session.clear()
    flash("Logged out successfully!", "success")
    return redirect(url_for('login'))

# -------------------------------
# CHAT ASSISTANT API (Protected)
# -------------------------------
@app.route('/chat', methods=['POST'])
def chat():
    if "user_id" not in session:
        return jsonify({"error": "Please login first"}), 401

    data = request.get_json()
    user_message = data.get('message', '').lower()

    # Simple intelligent responses
    responses = {
        "hello": "Hello! How can I help you today?",
        "hi": "Hi! Welcome to AI Assistant App.",
        "what is ai": "Artificial Intelligence is the simulation of human intelligence in machines.",
        "python": "Python is a high-level, interpreted, easy-to-learn programming language.",
        "html": "HTML stands for HyperText Markup Language. It is used to structure web pages.",
        "css": "CSS stands for Cascading Style Sheets. It is used to style web pages.",
        "javascript": "JavaScript is a programming language used to make web pages interactive.",
        "who are you": "I am your AI Assistant. I can chat, generate images, and translate text.",
        "bye": "Goodbye! Have a great day!"
    }

    reply = "Sorry, I don't have an exact answer for that. But I am learning! 😊"

    for key in responses:
        if key in user_message:
            reply = responses[key]
            break

    return jsonify({"reply": reply})

# -------------------------------
# IMAGE GENERATOR API (Protected)
# -------------------------------
@app.route('/generate-image', methods=['POST'])
def generate_image():
    if "user_id" not in session:
        return jsonify({"error": "Please login first"}), 401

    data = request.get_json()
    prompt = data.get('prompt', '').strip().lower()

    if not prompt:
        return jsonify({"error": "Please enter an image name"}), 400

    # Keyword-based free image mapping
    image_map = {
        "sun": "https://images.unsplash.com/photo-1502082553048-f009c37129b9?auto=format&fit=crop&w=800&q=80",
        "lion": "https://images.unsplash.com/photo-1546182990-dffeafbe841d?auto=format&fit=crop&w=800&q=80",
        "cat": "https://images.unsplash.com/photo-1518791841217-8f162f1e1131?auto=format&fit=crop&w=800&q=80",
        "dog": "https://images.unsplash.com/photo-1517841905240-472988babdf9?auto=format&fit=crop&w=800&q=80",
        "flower": "https://images.unsplash.com/photo-1490750967868-88aa4486c946?auto=format&fit=crop&w=800&q=80",
        "rose": "https://images.unsplash.com/photo-1468327768560-75b778cbb551?auto=format&fit=crop&w=800&q=80",
        "tree": "https://images.unsplash.com/photo-1441974231531-c6227db76b6e?auto=format&fit=crop&w=800&q=80",
        "mountain": "https://images.unsplash.com/photo-1501785888041-af3ef285b470?auto=format&fit=crop&w=800&q=80",
        "waterfall": "https://images.unsplash.com/photo-1506744038136-46273834b3fb?auto=format&fit=crop&w=800&q=80",
        "river": "https://images.unsplash.com/photo-1500530855697-b586d89ba3ee?auto=format&fit=crop&w=800&q=80",
        "beach": "https://images.unsplash.com/photo-1507525428034-b723cf961d3e?auto=format&fit=crop&w=800&q=80",
        "moon": "https://images.unsplash.com/photo-1532693322450-2cb5c511067d?auto=format&fit=crop&w=800&q=80",
        "star": "https://images.unsplash.com/photo-1462331940025-496dfbfc7564?auto=format&fit=crop&w=800&q=80",
        "bird": "https://images.unsplash.com/photo-1444464666168-49d633b86797?auto=format&fit=crop&w=800&q=80",
        "horse": "https://images.unsplash.com/photo-1504593811423-6dd665756598?auto=format&fit=crop&w=800&q=80",
        "elephant": "https://images.unsplash.com/photo-1557050543-4d5f4e07ef46?auto=format&fit=crop&w=800&q=80",
        "tiger": "https://images.unsplash.com/photo-1549366021-9f761d450615?auto=format&fit=crop&w=800&q=80",
        "car": "https://images.unsplash.com/photo-1492144534655-ae79c964c9d7?auto=format&fit=crop&w=800&q=80",
        "bike": "https://images.unsplash.com/photo-1558981806-ec527fa84c39?auto=format&fit=crop&w=800&q=80",
        "house": "https://images.unsplash.com/photo-1568605114967-8130f3a36994?auto=format&fit=crop&w=800&q=80"
    }

    image_url = None
    for keyword, url in image_map.items():
        if keyword in prompt:
            image_url = url
            break

    if not image_url:
        image_url = "https://images.unsplash.com/photo-1506744038136-46273834b3fb?auto=format&fit=crop&w=800&q=80"

    return jsonify({"image_url": image_url})

# -------------------------------
# TRANSLATOR API (Protected)
# -------------------------------
@app.route('/translate', methods=['POST'])
def translate_text():
    if "user_id" not in session:
        return jsonify({"error": "Please login first"}), 401

    data = request.get_json()
    text = data.get('text', '')
    target_lang = data.get('target_lang', 'en')

    if not text.strip():
        return jsonify({"error": "Please enter text to translate"}), 400

    try:
        translated = translator.translate(text, dest=target_lang)
        return jsonify({"translated_text": translated.text})
    except Exception as e:
        return jsonify({"error": f"Translation failed: {str(e)}"}), 500

if __name__ == '__main__':
    app.run(debug=True)