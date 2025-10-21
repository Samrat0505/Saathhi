# # kb.py
# import json, os
# from sklearn.feature_extraction.text import TfidfVectorizer
# from sklearn.metrics.pairwise import linear_kernel

# KB_PATH = "knowledge.json"
# KB = []
# VECT = None
# MATRIX = None

# def load_kb(path=KB_PATH):
#     global KB, VECT, MATRIX
#     if not os.path.exists(path):
#         KB = []
#         VECT = None
#         MATRIX = None
#         return KB
#     with open(path, "r", encoding="utf-8") as f:
#         KB = json.load(f)
#     texts = [entry.get("text","") for entry in KB]
#     if texts:
#         VECT = TfidfVectorizer(stop_words="english").fit(texts)
#         MATRIX = VECT.transform(texts)
#     else:
#         VECT = None
#         MATRIX = None
#     return KB

# def search_kb(query, top_k=1):
#     if not KB:
#         return []
#     if not VECT or MATRIX is None:
#         # fallback simple substring check
#         q = query.lower()
#         matches = []
#         for entry in KB:
#             t = entry.get("text","").lower()
#             if q in t:
#                 matches.append(entry)
#             if len(matches) >= top_k:
#                 break
#         return matches
#     qvec = VECT.transform([query])
#     cosine_similarities = linear_kernel(qvec, MATRIX).flatten()
#     top_idxs = cosine_similarities.argsort()[-top_k:][::-1]
#     results = []
#     for idx in top_idxs:
#         score = float(cosine_similarities[idx])
#         if score <= 0:
#             continue
#         entry = dict(KB[idx])
#         entry["score"] = score
#         results.append(entry)
#     return results

# # Auto-load on import
# load_kb()


import json
import os
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import linear_kernel

KB_PATH = "knowledge.json"
KB = []          # List of dict entries
VECT = None
MATRIX = None


def load_kb(path=KB_PATH):
    """
    Loads knowledge base from JSON file and flattens nested structure like:
    {
        "file1.pdf": [{"page":1, "text":"..."}, {"page":2, "text":"..."}],
        "file2.pdf": [{"page":1, "text":"..."}]
    }
    into a list of dicts: [{"file":"file1.pdf","page":1,"text":"..."}, ...]
    """
    global KB, VECT, MATRIX

    if not os.path.exists(path):
        KB = []
        VECT = None
        MATRIX = None
        print(f"[WARN] Knowledge file not found: {path}")
        return KB

    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    # Flatten structure: {file_name: [pages]} → [{"file": file_name, "page": page_num, "text": text}]
    KB = []
    for file_name, pages in data.items():
        for p in pages:
            KB.append({
                "file": file_name,
                "page": p.get("page", ""),
                "text": p.get("text", "")
            })

    texts = [entry["text"] for entry in KB if entry["text"].strip()]
    if texts:
        VECT = TfidfVectorizer(stop_words="english").fit(texts)
        MATRIX = VECT.transform(texts)
        print(f"[INFO] Loaded {len(KB)} knowledge entries from {path}")
    else:
        VECT = None
        MATRIX = None
        print("[WARN] No valid text entries found in knowledge base.")

    return KB


def search_kb(query, top_k=3):
    """
    Search the knowledge base using TF-IDF + cosine similarity.
    Returns top_k most relevant entries.
    """
    if not KB:
        print("[WARN] Knowledge base is empty.")
        return []

    if not VECT or MATRIX is None:
        # Fallback to simple text search
        q = query.lower()
        matches = []
        for entry in KB:
            if q in entry["text"].lower():
                matches.append(entry)
            if len(matches) >= top_k:
                break
        return matches

    qvec = VECT.transform([query])
    cosine_similarities = linear_kernel(qvec, MATRIX).flatten()
    top_idxs = cosine_similarities.argsort()[-top_k:][::-1]

    results = []
    for idx in top_idxs:
        score = float(cosine_similarities[idx])
        if score <= 0:
            continue
        entry = dict(KB[idx])
        entry["score"] = round(score, 4)
        results.append(entry)
    return results


# Auto-load KB when module is imported
load_kb()
