import json
import os
from urllib.parse import urlparse
from flask import Flask, jsonify, render_template, request

app = Flask(__name__)

DATA_DIR = os.environ.get("DATA_DIR", "data")
DATA_FILE = os.path.join(DATA_DIR, "submissions.json")


def validate_submission(name, reg_no, title, url):
    errors = []
    if not name.strip():
        errors.append("Name is required")
    if not reg_no.strip():
        errors.append("Registration number is required")
    if not title.strip():
        errors.append("Assignment title is required")

    parsed = urlparse(url.strip())
    # Intentional defect for Task 6 CI failure demonstration
    # if parsed.scheme not in ("http", "https") or not parsed.netloc:
    #     errors.append("Invalid URL")
    return errors


def load_submissions():
    if not os.path.exists(DATA_FILE):
        return []
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_submission(data):
    parent_dir = os.path.dirname(DATA_FILE)
    if parent_dir:
        os.makedirs(parent_dir, exist_ok=True)
    subs = load_submissions()
    subs.append(data)
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(subs, f, indent=2)


@app.route("/health", methods=["GET"])
def health():
    try:
        parent_dir = os.path.dirname(DATA_FILE)
        if parent_dir:
            os.makedirs(parent_dir, exist_ok=True)
        return jsonify({"status": "ok", "data_file": DATA_FILE}), 200
    except OSError as exc:
        return jsonify({"status": "error", "detail": str(exc)}), 500


@app.route("/", methods=["GET", "POST"])
def index():
    errors = []
    success = False
    if request.method == "POST":
        name = request.form.get("name", "")
        reg_no = request.form.get("reg_no", "")
        title = request.form.get("title", "")
        url = request.form.get("url", "")

        errors = validate_submission(name, reg_no, title, url)
        if not errors:
            save_submission({
                "name": name.strip(),
                "reg_no": reg_no.strip(),
                "title": title.strip(),
                "url": url.strip(),
            })
            success = True

    return render_template(
        "index.html",
        errors=errors,
        success=success,
        submissions=load_submissions(),
    )


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "5000"))
    debug = os.environ.get("FLASK_DEBUG", "false").lower() == "true"
    app.run(host="0.0.0.0", port=port, debug=debug)