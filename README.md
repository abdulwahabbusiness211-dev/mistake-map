# MistakeMap

**You are not alone in this mistake.**

MistakeMap is a privacy-first, anonymous misconception atlas. Students can share common wrong answers and reasoning so that learners and teachers can discover patterns in misunderstandings.

## Technology

- Python 3.11+
- Flask 3.0
- SQLite
- Jinja2 templates
- Vanilla CSS and minimal JavaScript
- Gunicorn

## Run locally

```bash
python -m venv venv
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:5000.

The SQLite database is created automatically at `instance/mistakemap.db`. Set `DATABASE_PATH` to use another location.

## MVP privacy rules

- No accounts, names, or email collection.
- No IP addresses are written to the database.
- Do not submit personal information.
- No external analytics or image uploads.
- Submission text rejects links and email addresses.

## Current development status

### Stage 1 — Core foundation
- [x] Flask application and SQLite schema
- [x] Anonymous submission form and server-side validation
- [x] Wrong-answer normalization on insert
- [x] Homepage with latest 20 submissions
- [x] Responsive base interface

### Stage 2 — Complete MVP features
- [ ] Topic pages and top-five misconception counts
- [ ] Search
- [ ] In-memory rate limiting
- [ ] About/privacy and error pages
- [ ] Accessibility and responsive polish

### Stage 3 — Testing and launch
- [ ] Manual/automated tests
- [ ] README deployment guide
- [ ] Render deployment
- [ ] Final acceptance checklist and demo script

## Render deployment

- Build command: `pip install -r requirements.txt`
- Start command: `gunicorn app:app`

Render's free service filesystem is ephemeral. SQLite data can reset after a restart or redeploy, which is acceptable for the PDF's MVP demo.

## Scope

This MVP follows the supplied MistakeMap build brief. AI clustering, accounts, comments, image uploads, analytics, multilingual UI, and an admin dashboard are intentionally out of scope.
