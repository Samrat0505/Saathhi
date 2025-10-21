# nlp_engine.py
from kb import load_kb, search_kb
import db

# ensure KB loaded
load_kb()

def get_reply(user_text: str, session_id: str = None):
    # search KB
    results = search_kb(user_text, top_k=1)
    if not results:
        # strict business rule: topic outside KB
        reply = "The topic is not from Airlink!"
        # store memory of question only (optional)
        if session_id:
            db.save_message(session_id, "user", user_text)
            db.save_message(session_id, "bot", reply)
        return reply, {"source":"none"}

    entry = results[0]
    text = entry.get("text","").strip()
    # Optionally truncate or summarize. We'll send direct text and include source meta.
    reply = text if len(text) <= 1000 else text[:1000] + "..."
    meta = {"file": entry.get("file"), "page": entry.get("page"), "score": entry.get("score", None)}
    # save conversation
    if session_id:
        db.save_message(session_id, "user", user_text)
        db.save_message(session_id, "bot", reply)
    return reply, meta
