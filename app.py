"""
CampusFind - Smart Campus Lost & Found Management System
BUBT, Department of CSE - Software Development Project IV

Main Flask application. Run it with:  python app.py
Then open:                             http://127.0.0.1:5000
"""

import os
import re
import secrets
import uuid
from datetime import date
from functools import wraps
from urllib.parse import urlparse

from flask import (Flask, abort, flash, g, redirect, render_template, request,
                   session, url_for)
from werkzeug.exceptions import RequestEntityTooLarge
from werkzeug.security import check_password_hash, generate_password_hash

from database import CATEGORIES, get_connection, init_db

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_FOLDER = os.path.join(BASE_DIR, "static", "uploads")
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "gif", "webp"}


# ---------------------------------------------------------------------------
# App setup
# ---------------------------------------------------------------------------
def load_secret_key():
    """Use SECRET_KEY from the environment, or create one and keep it in a file
    so that users stay logged in after restarting the server."""
    if os.environ.get("SECRET_KEY"):
        return os.environ["SECRET_KEY"]
    key_file = os.path.join(BASE_DIR, ".secret_key")
    if not os.path.exists(key_file):
        with open(key_file, "w") as f:
            f.write(secrets.token_hex(32))
    with open(key_file) as f:
        return f.read().strip()


app = Flask(__name__)
app.config["SECRET_KEY"] = load_secret_key()
app.config["MAX_CONTENT_LENGTH"] = 3 * 1024 * 1024        # 3 MB upload limit
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"


# ---------------------------------------------------------------------------
# Database helpers (one connection per request)
# ---------------------------------------------------------------------------
def get_db():
    if "db" not in g:
        g.db = get_connection()
    return g.db


@app.teardown_appcontext
def close_db(error):
    db = g.pop("db", None)
    if db is not None:
        db.close()


# ---------------------------------------------------------------------------
# Login, admin check and CSRF protection
# ---------------------------------------------------------------------------
@app.before_request
def load_logged_in_user():
    user_id = session.get("user_id")
    g.user = None
    if user_id:
        g.user = get_db().execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()


def get_csrf_token():
    """Create a random token once per session. Every form sends it back."""
    if "csrf_token" not in session:
        session["csrf_token"] = secrets.token_hex(32)
    return session["csrf_token"]


@app.before_request
def csrf_protect():
    """Reject any POST request that does not carry the correct CSRF token."""
    if request.method == "POST":
        sent_token = request.form.get("csrf_token", "")
        real_token = session.get("csrf_token", "")
        if not real_token or not secrets.compare_digest(sent_token, real_token):
            abort(400, description="Invalid or missing CSRF token. Please reload the page and try again.")


app.jinja_env.globals["csrf_token"] = get_csrf_token


def login_required(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        if g.user is None:
            flash("Please log in to continue.", "warning")
            return redirect(url_for("login", next=request.path))
        return view(*args, **kwargs)
    return wrapper


def admin_required(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        if g.user is None:
            return redirect(url_for("login", next=request.path))
        if g.user["role"] != "admin":
            abort(403)
        return view(*args, **kwargs)
    return wrapper


@app.context_processor
def inject_globals():
    return {"categories": CATEGORIES, "today": date.today().isoformat()}


@app.after_request
def add_security_headers(response):
    """Set basic browser security headers on every response."""
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault("X-Frame-Options", "SAMEORIGIN")
    return response


# ---------------------------------------------------------------------------
# Small helper functions
# ---------------------------------------------------------------------------
def safe_redirect_url(target, fallback):
    """Allow redirects only to local paths on this same server."""
    if not target:
        return fallback
    parsed = urlparse(target)
    if not parsed.netloc and target.startswith("/") and not target.startswith("//"):
        return target
    host_parsed = urlparse(request.host_url)
    if parsed.scheme in ("http", "https") and parsed.netloc == host_parsed.netloc:
        return target
    return fallback
def get_item_or_404(item_id):
    item = get_db().execute(
        """SELECT items.*, users.name AS reporter_name, users.email AS reporter_email
           FROM items JOIN users ON users.id = items.user_id
           WHERE items.id = ?""",
        (item_id,),
    ).fetchone()
    if item is None:
        abort(404)
    return item


def save_image(file):
    """Save an uploaded image with a random safe name. Returns path inside /static."""
    if file is None or file.filename == "":
        return None
    extension = file.filename.rsplit(".", 1)[-1].lower() if "." in file.filename else ""
    if extension not in ALLOWED_EXTENSIONS:
        raise ValueError("Image must be a PNG, JPG, JPEG, GIF or WEBP file.")
    header = file.stream.read(12)
    file.stream.seek(0)
    is_real_image = (
        header.startswith(b"\x89PNG\r\n\x1a\n")
        or header.startswith(b"\xff\xd8\xff")
        or header.startswith((b"GIF87a", b"GIF89a"))
        or (header.startswith(b"RIFF") and header[8:12] == b"WEBP")
    )
    if not is_real_image:
        raise ValueError("Uploaded file is not a valid image.")
    filename = uuid.uuid4().hex + "." + extension
    file.save(os.path.join(UPLOAD_FOLDER, filename))
    return "uploads/" + filename


def delete_uploaded_image(image_path):
    """Delete an uploaded photo (demo images in static/images are never deleted)."""
    if image_path and image_path.startswith("uploads/"):
        full_path = os.path.join(BASE_DIR, "static", image_path)
        if os.path.exists(full_path):
            os.remove(full_path)


def validate_item_form(form):
    """Server-side validation for the lost/found report form. Returns (data, errors)."""
    data = {
        "name": form.get("name", "").strip(),
        "category": form.get("category", "").strip(),
        "description": form.get("description", "").strip(),
        "location": form.get("location", "").strip(),
        "date": form.get("date", "").strip(),
    }
    errors = []
    if not 2 <= len(data["name"]) <= 100:
        errors.append("Item name must be between 2 and 100 characters.")
    if data["category"] not in CATEGORIES:
        errors.append("Please choose a valid category.")
    if not 10 <= len(data["description"]) <= 1000:
        errors.append("Description must be between 10 and 1000 characters.")
    if not 2 <= len(data["location"]) <= 100:
        errors.append("Location must be between 2 and 100 characters.")
    try:
        item_date = date.fromisoformat(data["date"])
        if item_date > date.today():
            errors.append("Date cannot be in the future.")
    except ValueError:
        errors.append("Please enter a valid date.")
    return data, errors


# ---------------------------------------------------------------------------
# Smart matching (simple keyword + category + location scoring, no AI API)
# ---------------------------------------------------------------------------
STOP_WORDS = {"the", "and", "with", "for", "from", "near", "inside", "floor", "room", "building", "area"}


def keywords(text):
    """Split text into lowercase words, ignoring short and common words."""
    words = re.findall(r"[a-z0-9]+", text.lower())
    return {w for w in words if len(w) >= 3 and w not in STOP_WORDS}


def match_score(item, other):
    """Give points when two items look alike.
       Similar name = 50 points, same category = 30 points, same location = 20 points."""
    score = 0
    reasons = []
    if keywords(item["name"]) & keywords(other["name"]):
        score += 50
        reasons.append("Similar name")
    if item["category"] == other["category"]:
        score += 30
        reasons.append("Same category")
    if keywords(item["location"]) & keywords(other["location"]):
        score += 20
        reasons.append("Same location")
    return score, reasons


def find_matches(item, minimum_score=50, limit=6):
    """Compare a lost item with all found items (or a found item with all lost items)."""
    opposite_type = "found" if item["type"] == "lost" else "lost"
    candidates = get_db().execute(
        "SELECT * FROM items WHERE type = ? AND status != 'returned' AND id != ?",
        (opposite_type, item["id"]),
    ).fetchall()

    matches = []
    for other in candidates:
        score, reasons = match_score(item, other)
        if score >= minimum_score:
            matches.append({"item": other, "score": score, "reasons": reasons})
    matches.sort(key=lambda m: m["score"], reverse=True)
    return matches[:limit]


# ---------------------------------------------------------------------------
# Public pages
# ---------------------------------------------------------------------------
@app.route("/")
def index():
    db = get_db()
    recent_lost = db.execute(
        "SELECT * FROM items WHERE type = 'lost' ORDER BY created_at DESC, id DESC LIMIT 4").fetchall()
    recent_found = db.execute(
        "SELECT * FROM items WHERE type = 'found' ORDER BY created_at DESC, id DESC LIMIT 4").fetchall()
    stats = {
        "lost": db.execute("SELECT COUNT(*) FROM items WHERE type = 'lost'").fetchone()[0],
        "found": db.execute("SELECT COUNT(*) FROM items WHERE type = 'found'").fetchone()[0],
        "returned": db.execute("SELECT COUNT(*) FROM items WHERE status = 'returned'").fetchone()[0],
        "users": db.execute("SELECT COUNT(*) FROM users WHERE role = 'student'").fetchone()[0],
    }
    return render_template("index.html", recent_lost=recent_lost, recent_found=recent_found, stats=stats)


@app.route("/about")
def about():
    return render_template("about.html")


@app.route("/items")
def browse_items():
    q = request.args.get("q", "").strip()
    category = request.args.get("category", "")
    item_type = request.args.get("type", "")
    status = request.args.get("status", "")

    # Build the WHERE clause step by step; values are always passed as parameters.
    sql = "SELECT * FROM items WHERE 1 = 1"
    params = []
    if q:
        sql += " AND (name LIKE ? OR description LIKE ? OR location LIKE ?)"
        like = "%" + q + "%"
        params += [like, like, like]
    if category in CATEGORIES:
        sql += " AND category = ?"
        params.append(category)
    if item_type in ("lost", "found"):
        sql += " AND type = ?"
        params.append(item_type)
    if status in ("open", "claimed", "returned"):
        sql += " AND status = ?"
        params.append(status)
    sql += " ORDER BY created_at DESC, id DESC"

    items = get_db().execute(sql, params).fetchall()
    return render_template("items.html", items=items, q=q, category=category,
                           item_type=item_type, status=status)


@app.route("/item/<int:item_id>")
def item_detail(item_id):
    item = get_item_or_404(item_id)
    db = get_db()
    matches = find_matches(item)

    my_claim = None
    if g.user:
        my_claim = db.execute("SELECT * FROM claims WHERE item_id = ? AND user_id = ?",
                              (item_id, g.user["id"])).fetchone()
    pending_claims = db.execute(
        "SELECT COUNT(*) FROM claims WHERE item_id = ? AND status = 'pending'", (item_id,)).fetchone()[0]

    can_claim = (g.user is not None and item["type"] == "found" and item["status"] == "open"
                 and item["user_id"] != g.user["id"] and my_claim is None)
    return render_template("item_detail.html", item=item, matches=matches, my_claim=my_claim,
                           can_claim=can_claim, pending_claims=pending_claims)


# ---------------------------------------------------------------------------
# Registration and login
# ---------------------------------------------------------------------------
@app.route("/register", methods=["GET", "POST"])
def register():
    if g.user:
        return redirect(url_for("index"))
    form = {}
    if request.method == "POST":
        form = request.form
        name = form.get("name", "").strip()
        student_id = form.get("student_id", "").strip()
        email = form.get("email", "").strip().lower()
        password = form.get("password", "")
        confirm = form.get("confirm_password", "")

        errors = []
        if not 3 <= len(name) <= 60:
            errors.append("Name must be between 3 and 60 characters.")
        if not re.fullmatch(r"\d{6,15}", student_id):
            errors.append("Student ID must contain 6 to 15 digits.")
        if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email) or len(email) > 100:
            errors.append("Please enter a valid email address.")
        if len(password) < 8 or not re.search(r"[A-Za-z]", password) or not re.search(r"\d", password):
            errors.append("Password must be at least 8 characters and contain letters and numbers.")
        if password != confirm:
            errors.append("Passwords do not match.")

        db = get_db()
        if not errors:
            if db.execute("SELECT id FROM users WHERE email = ?", (email,)).fetchone():
                errors.append("This email is already registered.")
            if db.execute("SELECT id FROM users WHERE student_id = ?", (student_id,)).fetchone():
                errors.append("This student ID is already registered.")

        if errors:
            for e in errors:
                flash(e, "danger")
        else:
            db.execute(
                "INSERT INTO users (name, student_id, email, password_hash) VALUES (?, ?, ?, ?)",
                (name, student_id, email, generate_password_hash(password)),
            )
            db.commit()
            flash("Registration successful! Please log in.", "success")
            return redirect(url_for("login"))
    return render_template("register.html", form=form)


@app.route("/login", methods=["GET", "POST"])
def login():
    if g.user:
        return redirect(url_for("index"))
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        user = get_db().execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()

        if user is None or not check_password_hash(user["password_hash"], password):
            flash("Incorrect email or password.", "danger")
        else:
            session.clear()                       # start a fresh session
            session["user_id"] = user["id"]
            flash(f"Welcome back, {user['name']}!", "success")
            next_page = safe_redirect_url(request.args.get("next", ""), "")
            if next_page:
                return redirect(next_page)
            return redirect(url_for("admin_dashboard" if user["role"] == "admin" else "index"))
    return render_template("login.html")


@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for("index"))


# ---------------------------------------------------------------------------
# Report, edit and manage items (students)
# ---------------------------------------------------------------------------
@app.route("/report/<item_type>", methods=["GET", "POST"])
@login_required
def report_item(item_type):
    if item_type not in ("lost", "found"):
        abort(404)
    form = {}
    if request.method == "POST":
        form = request.form
        data, errors = validate_item_form(request.form)
        image_path = None
        if not errors:
            try:
                image_path = save_image(request.files.get("image"))
            except ValueError as e:
                errors.append(str(e))
        if errors:
            for e in errors:
                flash(e, "danger")
        else:
            db = get_db()
            cursor = db.execute(
                """INSERT INTO items (user_id, type, name, category, description, location, date, image)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                (g.user["id"], item_type, data["name"], data["category"], data["description"],
                 data["location"], data["date"], image_path),
            )
            db.commit()
            flash(f"Your {item_type} item report has been posted. Check the potential matches below!", "success")
            return redirect(url_for("item_detail", item_id=cursor.lastrowid))
    return render_template("report.html", item_type=item_type, form=form, editing=False)


@app.route("/item/<int:item_id>/edit", methods=["GET", "POST"])
@login_required
def edit_item(item_id):
    item = get_item_or_404(item_id)
    if item["user_id"] != g.user["id"]:
        abort(403)
    form = dict(item)
    if request.method == "POST":
        form = request.form
        data, errors = validate_item_form(request.form)
        new_image = None
        if not errors:
            try:
                new_image = save_image(request.files.get("image"))
            except ValueError as e:
                errors.append(str(e))
        if errors:
            for e in errors:
                flash(e, "danger")
        else:
            image_path = item["image"]
            if new_image:
                delete_uploaded_image(item["image"])
                image_path = new_image
            db = get_db()
            db.execute(
                """UPDATE items SET name = ?, category = ?, description = ?, location = ?, date = ?, image = ?
                   WHERE id = ?""",
                (data["name"], data["category"], data["description"], data["location"],
                 data["date"], image_path, item_id),
            )
            db.commit()
            flash("Report updated.", "success")
            return redirect(url_for("item_detail", item_id=item_id))
    return render_template("report.html", item_type=item["type"], form=form, editing=True, item=item)


def remove_item(item):
    db = get_db()
    db.execute("DELETE FROM claims WHERE item_id = ?", (item["id"],))
    db.execute("DELETE FROM items WHERE id = ?", (item["id"],))
    db.commit()
    delete_uploaded_image(item["image"])


@app.route("/item/<int:item_id>/delete", methods=["POST"])
@login_required
def delete_item(item_id):
    item = get_item_or_404(item_id)
    if item["user_id"] != g.user["id"] and g.user["role"] != "admin":
        abort(403)
    remove_item(item)
    flash("Report deleted.", "info")
    if g.user["role"] == "admin" and request.form.get("from_admin"):
        return redirect(url_for("admin_dashboard"))
    return redirect(url_for("my_reports"))


@app.route("/item/<int:item_id>/returned", methods=["POST"])
@login_required
def mark_returned(item_id):
    item = get_item_or_404(item_id)
    if item["user_id"] != g.user["id"] and g.user["role"] != "admin":
        abort(403)
    db = get_db()
    db.execute("UPDATE items SET status = 'returned' WHERE id = ?", (item_id,))
    db.execute("UPDATE claims SET status = 'rejected' WHERE item_id = ? AND status = 'pending'", (item_id,))
    db.commit()
    flash(f"'{item['name']}' has been marked as returned.", "success")
    if g.user["role"] == "admin" and request.form.get("from_admin"):
        return redirect(url_for("admin_dashboard"))
    return redirect(safe_redirect_url(request.referrer, url_for("my_reports")))


@app.route("/item/<int:item_id>/claim", methods=["POST"])
@login_required
def claim_item(item_id):
    item = get_item_or_404(item_id)
    db = get_db()
    explanation = request.form.get("explanation", "").strip()

    if item["type"] != "found" or item["status"] != "open":
        flash("This item cannot be claimed.", "warning")
    elif item["user_id"] == g.user["id"]:
        flash("You cannot claim an item you reported yourself.", "warning")
    elif db.execute("SELECT id FROM claims WHERE item_id = ? AND user_id = ?",
                    (item_id, g.user["id"])).fetchone():
        flash("You have already submitted a claim for this item.", "warning")
    elif not 20 <= len(explanation) <= 1000:
        flash("Please explain why this item is yours (20 to 1000 characters).", "danger")
    else:
        db.execute("INSERT INTO claims (item_id, user_id, explanation) VALUES (?, ?, ?)",
                   (item_id, g.user["id"], explanation))
        db.commit()
        flash("Your claim has been submitted. The admin will review it soon.", "success")
    return redirect(url_for("item_detail", item_id=item_id))


@app.route("/my-reports")
@login_required
def my_reports():
    db = get_db()
    my_items = db.execute("SELECT * FROM items WHERE user_id = ? ORDER BY created_at DESC, id DESC",
                          (g.user["id"],)).fetchall()
    reports = []
    for item in my_items:
        match_count = len(find_matches(item)) if item["status"] != "returned" else 0
        reports.append({"item": item, "match_count": match_count})
    my_claims = db.execute(
        """SELECT claims.*, items.name AS item_name, items.image AS item_image
           FROM claims JOIN items ON items.id = claims.item_id
           WHERE claims.user_id = ? ORDER BY claims.created_at DESC, claims.id DESC""",
        (g.user["id"],),
    ).fetchall()
    return render_template("my_reports.html", reports=reports, my_claims=my_claims)


# ---------------------------------------------------------------------------
# Admin dashboard
# ---------------------------------------------------------------------------
@app.route("/admin")
@admin_required
def admin_dashboard():
    db = get_db()

    def count(sql):
        return db.execute(sql).fetchone()[0]

    stats = {
        "total": count("SELECT COUNT(*) FROM items"),
        "lost": count("SELECT COUNT(*) FROM items WHERE type = 'lost'"),
        "found": count("SELECT COUNT(*) FROM items WHERE type = 'found'"),
        "returned": count("SELECT COUNT(*) FROM items WHERE status = 'returned'"),
        "users": count("SELECT COUNT(*) FROM users WHERE role = 'student'"),
        "pending": count("SELECT COUNT(*) FROM claims WHERE status = 'pending'"),
    }
    by_category = db.execute(
        "SELECT category, COUNT(*) AS total FROM items GROUP BY category ORDER BY total DESC").fetchall()
    items = db.execute(
        """SELECT items.*, users.name AS reporter_name FROM items
           JOIN users ON users.id = items.user_id ORDER BY items.created_at DESC, items.id DESC""").fetchall()
    claims = db.execute(
        """SELECT claims.*, items.name AS item_name, items.status AS item_status,
                  users.name AS claimant_name, users.student_id AS claimant_sid, users.email AS claimant_email
           FROM claims
           JOIN items ON items.id = claims.item_id
           JOIN users ON users.id = claims.user_id
           ORDER BY CASE claims.status WHEN 'pending' THEN 0 ELSE 1 END, claims.created_at DESC, claims.id DESC"""
    ).fetchall()
    return render_template("admin/dashboard.html", stats=stats, by_category=by_category,
                           items=items, claims=claims)


@app.route("/admin/claim/<int:claim_id>/<action>", methods=["POST"])
@admin_required
def review_claim(claim_id, action):
    if action not in ("approve", "reject"):
        abort(404)
    db = get_db()
    claim = db.execute("SELECT * FROM claims WHERE id = ?", (claim_id,)).fetchone()
    if claim is None:
        abort(404)
    if claim["status"] != "pending":
        flash("This claim has already been reviewed.", "warning")
        return redirect(url_for("admin_dashboard"))

    if action == "approve":
        db.execute("UPDATE claims SET status = 'approved' WHERE id = ?", (claim_id,))
        # Only one person can own the item: reject the other pending claims.
        db.execute("UPDATE claims SET status = 'rejected' WHERE item_id = ? AND id != ? AND status = 'pending'",
                   (claim["item_id"], claim_id))
        db.execute("UPDATE items SET status = 'claimed' WHERE id = ?", (claim["item_id"],))
        flash("Claim approved. The item is now marked as claimed.", "success")
    else:
        db.execute("UPDATE claims SET status = 'rejected' WHERE id = ?", (claim_id,))
        flash("Claim rejected.", "info")
    db.commit()
    return redirect(url_for("admin_dashboard"))


# ---------------------------------------------------------------------------
# Error pages
# ---------------------------------------------------------------------------
@app.errorhandler(400)
def bad_request(e):
    return render_template("error.html", code=400, message=e.description), 400


@app.errorhandler(403)
def forbidden(e):
    return render_template("error.html", code=403, message="You do not have permission to view this page."), 403


@app.errorhandler(404)
def not_found(e):
    return render_template("error.html", code=404, message="The page you are looking for does not exist."), 404


@app.errorhandler(500)
def server_error(e):
    return render_template("error.html", code=500, message="Something went wrong on the server. Please try again."), 500


@app.errorhandler(RequestEntityTooLarge)
def too_large(e):
    flash("The image is too large. Maximum size is 3 MB.", "danger")
    return redirect(safe_redirect_url(request.referrer, url_for("index")))


# ---------------------------------------------------------------------------
# Start the server
# ---------------------------------------------------------------------------
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
init_db()          # creates campusfind.db and demo data on first run

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
