# MistakeMap

**You are not alone in this mistake.**

MistakeMap is a privacy-first, anonymous misconception atlas. Students can share common wrong answers and reasoning so learners and teachers can discover patterns in misunderstandings.

## Technology
- Python 3.11+
- Flask 3.0
- SQLite
- Jinja2 templates (autoescaping enabled; no `|safe`)
- Vanilla CSS and minimal JavaScript
- Gunicorn

## Run locally
```bash
python -m venv venv
# Windows:
venv\\Scripts\\activate
# macOS/Linux:
source venv/bin/activate

pip install -r requirements.txt
python app.py
```
Open http://127.0.0.1:5000.

The SQLite database is created automatically at `instance/mistakemap.db`. Set `DATABASE_PATH` to use another location.

## MVP features
- Anonymous submission with server-side validation and answer normalization.
- Homepage with the latest 20 mistakes.
- Topic pages with all submissions and the top five exact normalized wrong-answer groups.
- Search by subject, topic, and question text.
- In-memory limit of 10 accepted submissions per client IP per rolling hour.
- About/privacy page, plus 404, 429, and 500 error pages.
- Mobile-first layout and accessible labels/focus states.

## Privacy
- No accounts, names, or email collection.
- IP addresses are used only as temporary in-memory rate-limit keys; they are never written to SQLite.
- No external analytics, tracking, or image uploads.
- Submission text rejects links and email addresses.
- Do not submit personal information. Users under 18 should tell a parent or teacher about the project.

The in-memory rate limiter is process-local. It resets when the app restarts and is not shared across multiple server workers; this matches the MVP brief's in-memory requirement.

## Render deployment
- Build command: `pip install -r requirements.txt`
- Start command: `gunicorn app:app`
- Set a strong `SECRET_KEY` environment variable in Render.

Render's free service filesystem is ephemeral. SQLite data may reset after a restart or redeploy; this is acceptable for the demo. Persistent production storage is outside this MVP.

## Current development status
### Stage 1 — Core foundation
- [x] Flask application and SQLite schema
- [x] Anonymous submission form and server-side validation
- [x] Wrong-answer normalization on insert
- [x] Homepage with latest 20 submissions
- [x] Responsive base interface

### Stage 2 — Complete MVP features
- [x] Topic pages and top-five misconception counts
- [x] Search by subject, topic, and question
- [x] In-memory rate limiting
- [x] About/privacy and 404/429/500 pages
- [x] Topic links and responsive/accessibility additions

### Stage 3 — Testing and launch
- [x] Automated acceptance test suite added (validation, submission, grouping, search, rate limit, escaping, privacy, and error pages)
- [x] GitHub Actions workflow added to run pytest on pushes and pull requests
- [x] Render Blueprint added with generated SECRET_KEY and /health check
- [x] Confirm automated workflow passes on GitHub (22 tests passed)
- [ ] Manual mobile and browser acceptance review
- [ ] Render deployment and live smoke test
- [ ] 60-second demo recording

### Stage 3 verification notes
The automated suite lives in `tests/test_app.py`. Run it locally with `pip install -r requirements.txt` followed by `pytest -q`. GitHub Actions runs the same suite for pushes to `main` and pull requests. The latest successful GitHub Actions run reports **22 passed**. The Render Blueprint is `render.yaml`; deployment is not considered complete until a live service passes the `/health` check and a manual smoke test.

## Demo script (60 seconds)
- 0–10s: “Students think mistakes are personal. They are not.”
- 10–30s: Submit a mistake anonymously.
- 30–50s: Open its topic page and show the top wrong answers with counts.
- 50–60s: “MistakeMap — see what everyone gets wrong.”

## Scope
AI clustering, accounts, comments, image uploads, multilingual UI, an admin dashboard, and analytics are intentionally out of scope.
