# MistakeMap

**You are not alone in this mistake.**

Privacy-first anonymous misconception atlas.

## Stack
Python 3.11+, Flask 3.0, SQLite, Jinja2, vanilla HTML/CSS/JS, GSAP 3.12.5 + ScrollTrigger, Three.js 0.160.0.

## Run locally
```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python app.py
```
Open http://127.0.0.1:5000.

## Test
```bash
pytest -q
```
GitHub Actions runs this suite on pushes and pull requests to `main`.

## Deploy to Vercel
1. Import `abdulwahabbusiness211-dev/mistake-map` in Vercel (**Add New → Project**).
2. Keep the project root as Root Directory and let Vercel detect the Flask/Python application.
3. Add `SECRET_KEY` in Production and Preview environment variables.
4. Deploy and verify `/health`, `/`, `/submit`, `/about`, search, and topic routes.

### Important Vercel storage limitation
This MVP's required SQLite database and in-memory rate limiter are not durable or globally shared on Vercel's serverless runtime. When deployed, SQLite uses writable `/tmp/mistakemap.db`; that storage is temporary and isolated to a function instance. Submissions can disappear when instances are recycled, and visitors routed to different instances may see different data. The 10/hour limiter is likewise per running instance. This is suitable for a technical demo, not a durable public launch. Durable submissions and globally consistent rate limiting require shared storage, which changes the PDF's SQLite/in-memory-only constraints. IP addresses are never persisted.

## Privacy
No accounts, names, emails, image uploads, analytics, or tracking. IP addresses are transient in-memory rate-limit keys only. Links and emails are rejected. Do not submit personal information. Under-18 users should tell a parent or teacher about the project.

## Features
Latest 20 submissions; topic pages and top-five exact normalized groups; search; 10/hour in-memory rate limit; privacy page; friendly errors; toasts; 24-dot success burst; back-to-top; route progress; dark responsive theme; reduced-motion support; Three.js constellation and GSAP motion.

## 60-second demo
0–10s: “Students think mistakes are personal. They are not.”
10–25s: Submit a common wrong answer anonymously.
25–40s: Open its topic page and show the top five misconceptions.
40–52s: Search a different subject or question.
52–60s: “MistakeMap — you are not alone in this mistake.”

## Out of scope
No accounts, comments, AI features, image uploads, analytics, admin dashboard, or CSS framework.
