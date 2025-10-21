# ingest_pdf.py
import pdfplumber, json, os, sys

def ingest(pdf_path, out_json="knowledge.json"):
    if not os.path.exists(pdf_path):
        print("File not found:", pdf_path)
        return

    filename = os.path.basename(pdf_path)
    pages = []

    # Extract text from each page
    with pdfplumber.open(pdf_path) as pdf:
        for i, page in enumerate(pdf.pages, start=1):
            text = page.extract_text() or ""
            if text.strip():
                pages.append({
                    "page": i,
                    "text": text.strip()
                })

    # Load existing knowledge if it exists
    if os.path.exists(out_json):
        with open(out_json, "r", encoding="utf-8") as f:
            existing_data = json.load(f)
        # Merge: if same file exists, replace pages
        existing_data[filename] = pages
    else:
        existing_data = {filename: pages}

    # Save to JSON
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(existing_data, f, ensure_ascii=False, indent=2)

    print(f"Ingested {len(pages)} pages from {filename} into {out_json}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(r"Usage: python ingest_pdf.py path\to\file.pdf")
    else:
        ingest(sys.argv[1])
