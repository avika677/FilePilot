from flask import Flask, render_template, request, redirect, url_for, flash, send_file, session, abort
from pathlib import Path
from werkzeug.utils import secure_filename
from collections import defaultdict
from datetime import datetime
import hashlib, os, uuid, zipfile, io, json, mimetypes

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "filepilot-demo-change-this-secret")
app.config["MAX_CONTENT_LENGTH"] = 100 * 1024 * 1024  # 100 MB per request
ROOT = Path(__file__).resolve().parent
DATA = ROOT / "instance" / "workspaces"
DATA.mkdir(parents=True, exist_ok=True)

CATEGORIES = {
    "Images": {".jpg", ".jpeg", ".png", ".gif", ".bmp", ".webp", ".svg", ".heic"},
    "Documents": {".pdf", ".doc", ".docx", ".txt", ".rtf", ".odt", ".ppt", ".pptx", ".xls", ".xlsx", ".csv"},
    "Audio": {".mp3", ".wav", ".aac", ".flac", ".ogg", ".m4a"},
    "Videos": {".mp4", ".mov", ".avi", ".mkv", ".webm", ".3gp"},
    "Archives": {".zip", ".rar", ".7z", ".tar", ".gz"},
    "Code": {".py", ".java", ".c", ".cpp", ".js", ".html", ".css", ".php", ".sql", ".json", ".xml"},
}

def workspace():
    wid = session.get("workspace_id")
    if not wid:
        wid = uuid.uuid4().hex
        session["workspace_id"] = wid
    path = DATA / wid
    path.mkdir(parents=True, exist_ok=True)
    (path / "files").mkdir(exist_ok=True)
    return path

def category_for(filename):
    ext = Path(filename).suffix.lower()
    for category, extensions in CATEGORIES.items():
        if ext in extensions:
            return category
    return "Other"

def file_hash(path):
    digest = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()

def load_records():
    p = workspace() / "records.json"
    if not p.exists():
        return []
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return []

def save_records(records):
    (workspace() / "records.json").write_text(json.dumps(records, indent=2), encoding="utf-8")

def add_activity(message):
    p = workspace() / "activity.json"
    try:
        events = json.loads(p.read_text(encoding="utf-8")) if p.exists() else []
    except (json.JSONDecodeError, OSError):
        events = []
    events.insert(0, {"message": message, "time": datetime.now().strftime("%d %b %Y, %I:%M %p")})
    p.write_text(json.dumps(events[:30], indent=2), encoding="utf-8")

def dashboard_data():
    records = load_records()
    counts = defaultdict(int)
    total = 0
    for r in records:
        counts[r["category"]] += 1
        total += r["size"]
    hashes = defaultdict(list)
    for r in records:
        hashes[r["sha256"]].append(r)
    duplicate_groups = [group for group in hashes.values() if len(group) > 1]
    duplicate_count = sum(len(g)-1 for g in duplicate_groups)
    largest = sorted(records, key=lambda r: r["size"], reverse=True)[:5]
    activity_path = workspace() / "activity.json"
    try:
        activity = json.loads(activity_path.read_text(encoding="utf-8")) if activity_path.exists() else []
    except (json.JSONDecodeError, OSError):
        activity = []
    return records, dict(counts), total, duplicate_groups, duplicate_count, largest, activity

def human_size(n):
    value = float(n)
    for unit in ("B", "KB", "MB", "GB"):
        if value < 1024 or unit == "GB":
            return f"{value:.1f} {unit}" if unit != "B" else f"{int(value)} B"
        value /= 1024
    return f"{value:.1f} GB"

@app.template_filter("filesize")
def filesize(n):
    return human_size(n)

@app.route("/")
def index():
    records, counts, total, duplicate_groups, duplicate_count, largest, activity = dashboard_data()
    return render_template("index.html", records=records, counts=counts, total=total,
                           duplicate_groups=duplicate_groups, duplicate_count=duplicate_count,
                           largest=largest, activity=activity, human_size=human_size)

@app.route("/upload", methods=["POST"])
def upload():
    incoming = request.files.getlist("files")
    if not incoming or all(not f.filename for f in incoming):
        flash("Choose at least one file first.", "warning")
        return redirect(url_for("index"))
    folder = workspace() / "files"
    records = load_records()
    known = {r["stored_name"] for r in records}
    added = 0
    for file in incoming:
        if not file or not file.filename:
            continue
        original = secure_filename(file.filename) or "uploaded_file"
        stored = f"{uuid.uuid4().hex}_{original}"
        while stored in known:
            stored = f"{uuid.uuid4().hex}_{original}"
        target = folder / stored
        file.save(target)
        size = target.stat().st_size
        record = {
            "id": uuid.uuid4().hex,
            "name": original,
            "stored_name": stored,
            "size": size,
            "category": category_for(original),
            "sha256": file_hash(target),
            "uploaded": datetime.now().strftime("%d %b %Y, %I:%M %p")
        }
        records.append(record)
        known.add(stored)
        added += 1
    save_records(records)
    add_activity(f"Uploaded {added} file(s)")
    flash(f"Added {added} file(s). Your files have been analysed.", "success")
    return redirect(url_for("index"))

@app.route("/download-organized")
def download_organized():
    records = load_records()
    if not records:
        flash("Upload files before creating an organized ZIP.", "warning")
        return redirect(url_for("index"))
    memory = io.BytesIO()
    with zipfile.ZipFile(memory, "w", zipfile.ZIP_DEFLATED) as zf:
        used = set()
        for r in records:
            source = workspace() / "files" / r["stored_name"]
            if not source.exists():
                continue
            arcname = f"{r['category']}/{r['name']}"
            if arcname in used:
                stem, suffix = os.path.splitext(r["name"])
                arcname = f"{r['category']}/{stem}_{r['id'][:6]}{suffix}"
            used.add(arcname)
            zf.write(source, arcname)
        summary = {
            "project": "FilePilot - Smart File Organizer",
            "created": datetime.now().isoformat(timespec="seconds"),
            "files_included": len(used),
            "categories": dict((c, sum(1 for r in records if r["category"] == c)) for c in sorted({r["category"] for r in records}))
        }
        zf.writestr("FilePilot_summary.json", json.dumps(summary, indent=2))
    memory.seek(0)
    add_activity("Created organized ZIP archive")
    return send_file(memory, mimetype="application/zip", as_attachment=True, download_name="FilePilot_Organized_Files.zip")

@app.route("/clear", methods=["POST"])
def clear():
    folder = workspace()
    shutil_files = folder / "files"
    for p in shutil_files.iterdir():
        if p.is_file():
            p.unlink()
    save_records([])
    add_activity("Cleared this workspace")
    flash("Workspace cleared. Your original files on your device were not changed.", "success")
    return redirect(url_for("index"))

@app.errorhandler(413)
def too_large(_error):
    flash("The upload is larger than the 100 MB request limit. Try fewer or smaller files.", "warning")
    return redirect(url_for("index"))

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=False)
