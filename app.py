# app.py
from flask import Flask, request, jsonify, render_template, session, redirect, url_for
import os
import json
import re
import difflib
import uuid
import db  # Your db.py
import re # Added import for re module
import kb as kb_module
import math
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__, template_folder="templates")
app.secret_key = os.urandom(24)  # Required for session management

# ------------------------------
# Initialize DB and Load KB
# ------------------------------
db.init_db()

KNOWLEDGE_FILE = "knowledge.json"
if not os.path.exists(KNOWLEDGE_FILE):
    print("knowledge.json not found! Please run ingest_pdf.py first.")
    exit(1)

def load_kb():
    global knowledge_base
    with open(KNOWLEDGE_FILE, "r", encoding="utf-8") as f:
        knowledge_data = json.load(f)
    knowledge_base = []
    for pdf_name, pages in knowledge_data.items():
        for page in pages:
            page_copy = page.copy()
            page_copy["file"] = pdf_name
            knowledge_base.append(page_copy)

load_kb()

# ------------------------------
# Helper: Fuzzy Search Reply
# ------------------------------
def get_reply(message, username=None, top_k=3):
    """
    Generate a reply based on user's query using the knowledge base.
    - Uses TF-IDF search (from kb.py)
    - Supports "in <number> words" requests
    - Saves user & bot messages in DB
    """

    message = message.strip()
    if not message:
        return "Please enter a valid question.", {}

    message_lower = message.lower()

    # --- Detect user request for specific word length ---
    match = re.search(r"(\b\d{2,4}\b)\s*words?", message_lower)
    desired_length = int(match.group(1)) if match else None
    default_length = 60  # default ~60 words

    # --- Step 1: Search in KB ---
    try:
        results = kb_module.search_kb(message, top_k=top_k)
    except Exception as e:
        print(f"[ERROR] KB search failed: {e}")
        results = []

    if not results:
        reply_text = "Sorry, I couldn’t find an answer in the knowledge base."
        meta = {}
    else:
        # --- Step 2: Build reply text ---
        parts = []
        meta = {"sources": []}

        for entry in results:
            text = entry.get("text", "").strip()
            if not text:
                continue

            # Clean and normalize text
            text = re.sub(r'\s+', ' ', text)
            parts.append(text)

            meta["sources"].append({
                "file": entry.get("file", ""),
                "page": entry.get("page", ""),
                "score": entry.get("score", 0)
            })

        combined_text = " ".join(parts)
        sentences = re.split(r'(?<=[.!?])\s+', combined_text)
        sentences = [s.strip() for s in sentences if len(s.strip()) > 0]

        # --- Step 3: Adjust length of reply ---
        reply_sentences = []
        word_count = 0
        target = desired_length or default_length

        for s in sentences:
            reply_sentences.append(s)
            word_count += len(s.split())
            if word_count >= target:
                break

        reply_text = " ".join(reply_sentences)

        # If still short, expand slightly
        if len(reply_text.split()) < target and len(sentences) > len(reply_sentences):
            next_sentence = sentences[len(reply_sentences)]
            reply_text += " " + next_sentence

        # --- Step 4: Add neat formatting ---
        reply_text = re.sub(r'(\. )', '.\n\n', reply_text).strip()

    # --- Step 5: Save chat history ---
    if username:
        session_id = session.get("session_id") or uuid.uuid4().hex
        session["session_id"] = session_id
        db.save_message(session_id, "user", message)
        db.save_message(session_id, "bot", reply_text)

    return reply_text, meta






# def get_reply(message, username=None):
#     message_lower = message.lower()
#     best_match = None
#     best_ratio = 0.0
#     meta = {}

#     for page in knowledge_base:
#         text = page.get("text", "")
#         sentences = re.split(r'\n|\. ', text)
#         for sentence in sentences:
#             sentence_lower = sentence.lower().strip()
#             ratio = difflib.SequenceMatcher(None, message_lower, sentence_lower).ratio()
#             if ratio > best_ratio:
#                 best_ratio = ratio
#                 best_match = sentence.strip()
#                 meta = {"file": page.get("file", ""), "page": page.get("page", "")}

#     # Check if user requested a specific word length
#     match = re.search(r'(\d+)\s*words?', message_lower)
#     if match:
#         desired_length = int(match.group(1))
#         reply_words = reply_text.split()
#         if len(reply_words) > desired_length:
#             reply_text = " ".join(reply_words[:desired_length]) + "..."
#         else:
#             # Expand by repeating or paraphrasing slightly
#             reply_text = reply_text + " " + " ".join(reply_words[:desired_length - len(reply_words)]) if reply_words else reply_text

#     # for the reply of the bot
#     if best_ratio > 0.4:
#         # Fetch nearby context to make the reply richer
#         context_sentences = [s.strip() for s in sentences if len(s.strip()) > 0]
#         idx = context_sentences.index(best_match) if best_match in context_sentences else 0

#         # Grab nearby sentences for more context
#         start = max(0, idx - 2)
#         end = min(len(context_sentences), idx + 3)
#         extended_reply = " ".join(context_sentences[start:end])

#         reply_text = extended_reply
#     else:
#         reply_text = "Sorry, I cannot find an answer in Airlink knowledge."
    
#     # for the formatting of the reply
#     reply_text = re.sub(r'(\. )', '.\n\n', reply_text)

#     # (old logic) reply_text = best_match if best_ratio > 0.4 else "Sorry, I cannot find an answer in Airlink knowledge."

#     # Store in DB
#     if username:
#         session_id = session.get("session_id") or uuid.uuid4().hex
#         session["session_id"] = session_id
#         db.save_message(session_id, "user", message)
#         db.save_message(session_id, "bot", reply_text)

#     return reply_text, meta

# ------------------------------
# Routes: Main Pages
# ------------------------------
@app.route("/")
def index():
    if "username" in session:
        return render_template("index.html", username=session["username"])
    return redirect(url_for("login"))

@app.route("/login", methods=["GET","POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        if db.verify_user(username, password):
            session["username"] = username
            session["session_id"] = None  # New chat session
            return redirect(url_for("index"))
        return render_template("login.html", error="Invalid username/password")
    return render_template("login.html")

@app.route("/signup", methods=["GET","POST"])
def signup():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        if db.add_user(username, password):
            return redirect(url_for("login"))
        return render_template("signup.html", error="Username already exists")
    return render_template("signup.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

# ------------------------------
# Routes: Chat API
# ------------------------------
@app.route("/chat", methods=["POST"])
def chat():
    if "username" not in session:
        return jsonify({"reply":"Please login first."}), 401

    data = request.json or {}
    message = data.get("message", "").strip()
    if not message:
        return jsonify({"reply":"Please send a non-empty message."}), 400

    reply, meta = get_reply(message, username=session["username"])
    return jsonify({"reply": reply, "meta": meta, "session_id": session.get("session_id")})

@app.route("/history", methods=["GET"])
def history():
    if "username" not in session:
        return jsonify({"error":"Please login first."}), 401

    session_id = session.get("session_id")
    if not session_id:
        return jsonify({"history": []})
    hist = db.get_history(session_id)
    return jsonify({"history": hist})

@app.route("/reload_kb", methods=["POST"])
def reload_kb():
    if not os.path.exists(KNOWLEDGE_FILE):
        return jsonify({"error": f"{KNOWLEDGE_FILE} not found!"}), 400
    load_kb()
    return jsonify({"status":"ok"})

# ------------------------------
# Run App
# ------------------------------
if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=5000)


#  For Session Management ------------------------------
@app.route("/sessions", methods=["GET"])
def list_sessions():
    if "username" not in session:
        return jsonify({"error": "Please login first."}), 401
    sessions = db.get_user_sessions(session["username"])
    return jsonify({"sessions": sessions})

@app.route("/session/delete/<session_id>", methods=["DELETE"])
def delete_session(session_id):
    if "username" not in session:
        return jsonify({"error": "Please login first."}), 401
    db.delete_session(session_id)
    return jsonify({"status": "deleted"})


# for clearing chat history
@app.route("/clear_history", methods=["POST"])
def clear_history():
    if "username" not in session:
        return jsonify({"error": "Please login first."}), 401
    db.clear_user_history(session["username"])
    return jsonify({"status": "cleared"})