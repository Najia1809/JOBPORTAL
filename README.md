# Job Portal (Flask + SQLAlchemy)

Web Engineering project made by Najia.

A simple job portal where companies post jobs and people apply for them.
There are 3 types of users: **Job Seeker**, **Employer** and **Admin**.

## What it does

- **Job Seeker**: register, login, edit profile and skills, search jobs, apply, save jobs, see application status, withdraw an application
- **Employer**: add company details, post / edit / delete jobs, see applications, change status (Applied, Shortlisted, Interview, Offered, Rejected)
- **Admin**: one generic panel to Create, Read, Update and Delete records of **all 44 tables**
- **Everyone** (no login needed): job assistant chat window, statistics page with charts, light / dark theme

## New in version 2

- **Purple design** with a left sidebar, job cards and a new login / register page (Candidate / Employer tabs)
- **Dark theme**: the moon / sun button at the top. The choice is saved in a cookie called `theme`
- **Job Assistant** (chat button in the bottom corner): type skills, city, job type or level, for example `Python Lahore`, `Remote jobs`, `fresher design`. It replies with matching jobs and links. It understands English, Roman Urdu (`mujhe design ki job chahiye`) and a few Urdu words. It is keyword based, so it needs no paid AI service and no API key
- **Statistics page** (`/statistics`): top rated companies, companies whose rating is going up or down in the last 3 months, monthly rating trend, jobs by category / city and applications by status (drawn with Chart.js)
- Jobs whose last date is over are hidden automatically

## How to run

1. Make a virtual environment and activate it

   ```
   python -m venv venv
   venv\Scripts\activate        (Windows)
   source venv/bin/activate     (Linux / Mac)
   ```

2. Install packages

   ```
   pip install -r requirements.txt
   ```

3. Create the database with sample data (this deletes the old database)

   ```
   python seed.py
   ```

4. Start the website

   ```
   python app.py
   ```

   Open http://127.0.0.1:5000

## Deploy on Render

The repository includes a `render.yaml` Blueprint. To deploy:

1. Extract the project folder and push its contents (including `render.yaml`) to a GitHub repository.
2. In Render, choose **New + → Blueprint**, connect the repository, and apply the Blueprint.
3. Render creates a Python web service and a PostgreSQL database. The Blueprint sets `DATABASE_URL` from the database connection string and generates `SECRET_KEY` automatically.
4. Wait for the first deploy to finish, then open the `onrender.com` URL shown on the web service page.

The Blueprint uses these commands:
- Build: `pip install -r requirements.txt`
- Start: `python seed.py --if-empty && gunicorn "app:create_app()" --workers 1 --bind 0.0.0.0:$PORT`

For safety, the Blueprint generates separate passwords for the seeded Admin, Employer and Job Seeker demo accounts. You can view them in the web service's **Environment** settings in Render. Do not publish those values. The simple passwords in the table below are for local development only.

The seed command creates the sample database only when it is empty. **Do not remove `--if-empty` and do not run `python seed.py` on a live database**, because the plain command deletes and recreates the data. If you intentionally want to reset the sample database, set `RESEED=1` for one deploy only, then remove that variable immediately.

Render's free web services sleep after 15 minutes without traffic and can take about a minute to wake up. Free Render Postgres databases expire 30 days after creation, so use a paid database or another persistent PostgreSQL provider if you need to keep the project and its data longer. The free web service also has an ephemeral filesystem, which is why this project uses PostgreSQL rather than SQLite on Render.

## Local sample accounts (made by seed.py)

| Role | Email | Password |
|------|-------|----------|
| Admin | admin@jobportal.com | admin123 |
| Employer | employer@technova.com | employer123 |
| Job Seeker | seeker@example.com | seeker123 |

## Environment variables (optional)

- `SECRET_KEY` - secret key for sessions (a default dev key is used if not set)
- `DATABASE_URL` - database address (default is a local SQLite file `jobportal.db`; on Render it is PostgreSQL)
- `RESEED` - set to `1` for one deploy to delete old data and make fresh sample data (see Render deployment instructions)
- `ADMIN_PASSWORD`, `EMPLOYER_PASSWORD`, `SEEKER_PASSWORD` - override the local demo passwords; Render generates secure values automatically

## Project structure

```
app.py              app factory, registers blueprints
config.py           settings
extensions.py       db and csrf objects
forms.py            Flask-WTF forms with server side validation
utils.py            login_required / role_required helpers
insights.py         numbers for the home page and the statistics page
assistant.py        the keyword based job assistant (chat brain)
seed.py             sample data for all tables
models/             44 SQLAlchemy models in 7 files
blueprints/         auth, main, seeker, employer, admin, chatbot
templates/          Jinja2 templates (all extend base.html)
static/             style.css (light + dark theme), app.js, chatbot.js, statistics.js, images/
```

## Database (44 tables)

- Accounts: users, roles, permissions, role_permissions, countries, cities
- Job seeker: job_seekers, resumes, education, work_experience, skills, job_seeker_skills, certifications, languages, job_seeker_languages
- Company: industries, companies, company_branches, employers, company_reviews, company_documents
- Jobs: job_categories, job_types, experience_levels, salary_ranges, jobs, job_skills, job_locations
- Hiring: application_statuses, applications, application_status_history, saved_jobs, interviews, interview_feedback, job_offers, shortlisted_candidates
- Communication: messages, notifications, job_alerts, email_logs, reports
- Billing: subscription_plans, company_subscriptions, payments

Every table is connected to another table with a foreign key. SQLite foreign key checking is turned on in `app.py`.

## Flask concepts used

- Routing with `<int:id>` converters and correct GET / POST methods
- Blueprints
- Jinja2 template inheritance (`extends` / `block`), loops, conditions, macros
- SQLAlchemy models, relationships and full CRUD
- Server side validation with Flask-WTF (and manual validation in the admin panel)
- Sessions (login), cookies (last search, theme), flash messages
- JSON route (`/chatbot`) used by JavaScript `fetch`, protected with the CSRF token header
- Charts: Python calculates the numbers, the template passes them as JSON and Chart.js draws them
- Post-Redirect-Get after every form submit
- CSRF protection on all forms
