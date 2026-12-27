"""MistakeMap — privacy-first misconception sharing MVP."""
import os
import re
import sqlite3
from pathlib import Path

from flask import Flask, flash, redirect, render_template, request, url_for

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
    path = Path(configured) if configured else BASE_DIR / "instance" / "mistakemap.db"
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


def create_app():
    app = Flask(__name__)
    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "mistakemap-local-development-key")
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
        flash("Thanks for sharing. Your mistake has been added anonymously.", "success")
        return redirect(url_for("home"))

    return app


app = create_app()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", "5000")), debug=False)
