"""MistakeMap — privacy-first misconception sharing MVP."""
import os
import re
import sqlite3
import threading
import time
from collections import defaultdict, deque
from pathlib import Path

from flask import Flask, flash, redirect, render_template, request, url_for
from werkzeug.middleware.proxy_fix import ProxyFix

BASE_DIR = Path(__file__).resolve().parent
SUBJECTS = ("math", "science", "english")
MAX_LENGTHS = {
    "topic": 50,
    "question_text": 500,
    "wrong_answer": 200,
    "correct_answer": 200,
    "reasoning": 500,
}
LINK_OR_EMAIL_RE = re.compile(r"(https?://|www\.|@)", re.IGNORECASE)
RATE_LIMIT = 10
RATE_WINDOW_SECONDS = 60 * 60
_submission_times = defaultdict(deque)
_rate_limit_lock = threading.Lock()


def clean_text(value: str) -> str:
    """Trim text and collapse repeated whitespace."""
    return re.sub(r"\s+", " ", (value or "").strip())


def normalize_answer(text: str) -> str:
    """Normalize wrong answers for exact-match misconception grouping."""
    text = (text or "").lower().strip()
    text = re.sub(r"[^\w\s]", "", text)
    return re.sub(r"\s+", " ", text)


def get_db_path() -> Path:
    configured = os.environ.get("DATABASE_PATH")
    if configured:
        path = Path(configured)
    elif os.environ.get("VERCEL"):
        path = Path("/tmp/mistakemap.db")
    else:
        path = BASE_DIR / "instance" / "mistakemap.db"
    path.parent.mkdir(parents=True, exist_ok=True)
    return path


def get_db():
    connection = sqlite3.connect(get_db_path())
    connection.row_factory = sqlite3.Row
    return connection


def init_db():
    schema = (BASE_DIR / "schema.sql").read_text(encoding="utf-8")
    with get_db() as connection:
        connection.executescript(schema)


def is_rate_limited(client_key: str, now: float | None = None) -> bool:
    """Allow at most ten accepted submissions per client in a rolling hour.

    Client keys and timestamps remain in process memory only; they are never
    written to SQLite, logs, cookies, or templates.
    """
    current_time = time.monotonic() if now is None else now
    with _rate_limit_lock:
        events = _submission_times[client_key]
        cutoff = current_time - RATE_WINDOW_SECONDS
        while events and events[0] <= cutoff:
            events.popleft()
        if len(events) >= RATE_LIMIT:
            return True
        events.append(current_time)
        return False


def create_app():
    app = Flask(__name__)
    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "mistakemap-local-development-key")
    # Render sits behind one trusted reverse proxy; use its forwarded client IP
    # for the in-memory limiter without ever persisting it.
    app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1)
    init_db()

    @app.get("/")
    def home():
        with get_db() as connection:
            mistakes = connection.execute(
                """SELECT id, subject, topic, question_text, wrong_answer,
                          correct_answer, created_at
                   FROM mistakes ORDER BY created_at DESC, id DESC LIMIT 20"""
            ).fetchall()
        return render_template("index.html", mistakes=mistakes)

    @app.route("/submit", methods=["GET", "POST"])
    def submit():
        if request.method == "GET":
            return render_template("submit.html", subjects=SUBJECTS)

        values = {
            "subject": clean_text(request.form.get("subject", "")).lower(),
            "topic": clean_text(request.form.get("topic", "")).lower(),
            "question_text": clean_text(request.form.get("question_text", "")),
            "wrong_answer": clean_text(request.form.get("wrong_answer", "")),
            "correct_answer": clean_text(request.form.get("correct_answer", "")),
            "reasoning": clean_text(request.form.get("reasoning", "")),
        }
        required = ("subject", "topic", "question_text", "wrong_answer", "correct_answer")
        errors = []

        if values["subject"] not in SUBJECTS:
            errors.append("Choose a valid subject: math, science, or english.")
        for field in required:
            if not values[field]:
                errors.append(f"{field.replace('_', ' ').capitalize()} is required.")
        for field, maximum in MAX_LENGTHS.items():
            if len(values[field]) > maximum:
                errors.append(f"{field.replace('_', ' ').capitalize()} must be {maximum} characters or fewer.")
        for field in MAX_LENGTHS:
            if LINK_OR_EMAIL_RE.search(values[field]):
                errors.append("Please do not include links or email addresses.")

        if errors:
            for error in errors:
                flash(error, "error")
            return render_template("submit.html", subjects=SUBJECTS, values=values), 400

        # Flask's request.remote_addr is used only as an in-memory rate-limit key.
        # It is never persisted or exposed to the page.
        client_key = request.remote_addr or "unknown-client"
        if is_rate_limited(client_key):
            flash("Too many submissions. Try again later.", "error")
            return render_template("429.html"), 429

        with get_db() as connection:
            connection.execute(
                """INSERT INTO mistakes
                   (subject, topic, question_text, wrong_answer, correct_answer,
                    reasoning, normalized_wrong_answer)
                   VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (
                    values["subject"], values["topic"], values["question_text"],
                    values["wrong_answer"], values["correct_answer"], values["reasoning"],
                    normalize_answer(values["wrong_answer"]),
                ),
            )
        return redirect(url_for("home", submitted=1))

    @app.get("/topic/<subject>/<path:topic>")
    def topic(subject, topic):
        subject = clean_text(subject).lower()
        topic_name = clean_text(topic).lower()
        if subject not in SUBJECTS:
            return render_template("404.html"), 404

        with get_db() as connection:
            mistakes = connection.execute(
                """SELECT id, subject, topic, question_text, wrong_answer,
                          correct_answer, reasoning, created_at
                   FROM mistakes
                   WHERE subject = ? AND topic = ?
                   ORDER BY created_at DESC, id DESC""",
                (subject, topic_name),
            ).fetchall()
            top_answers = connection.execute(
                """SELECT normalized_wrong_answer,
                          MIN(wrong_answer) AS display_answer,
                          COUNT(*) AS answer_count
                   FROM mistakes
                   WHERE subject = ? AND topic = ?
                   GROUP BY normalized_wrong_answer
                   ORDER BY answer_count DESC, display_answer COLLATE NOCASE ASC
                   LIMIT 5""",
                (subject, topic_name),
            ).fetchall()

        if not mistakes:
            return render_template("404.html"), 404
        return render_template(
            "topic.html", subject=subject, topic_name=topic_name,
            mistakes=mistakes, top_answers=top_answers,
        )

    @app.get("/search")
    def search():
        query = clean_text(request.args.get("q", ""))[:100]
        results = []
        if query:
            pattern = f"%{query}%"
            with get_db() as connection:
                results = connection.execute(
                    """SELECT id, subject, topic, question_text, wrong_answer,
                              correct_answer, created_at
                       FROM mistakes
                       WHERE subject LIKE ? OR topic LIKE ? OR question_text LIKE ?
                       ORDER BY created_at DESC, id DESC LIMIT 100""",
                    (pattern, pattern, pattern),
                ).fetchall()
        return render_template("search.html", query=query, results=results)

    @app.get("/health")
    def health():
        # Lightweight platform health check; no personal or database data returned.
        return {"status": "ok"}, 200

    @app.get("/about")
    def about():
        return render_template("about.html")

    @app.errorhandler(404)
    def not_found(_error):
        return render_template("404.html"), 404

    @app.errorhandler(429)
    def too_many_requests(_error):
        return render_template("429.html"), 429

    @app.errorhandler(500)
    def server_error(_error):
        return render_template("500.html"), 500

    return app


app = create_app()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", "5000")), debug=False)
