# CampusFind – Smart Campus Lost & Found Management System

**Bangladesh University of Business and Technology (BUBT)**
Department of Computer Science and Engineering · Software Development Project IV

| | |
|---|---|
| Student Name | Most. Renajaj Shammia |
| Student ID | 21224103035 |
| Group | 11 |

CampusFind is a simple web application where students can report lost items, post found items,
search for belongings, see smart match suggestions and request to claim their items.
An administrator reviews claims and marks items as returned.

## Technology Stack
HTML5 · CSS3 · Bootstrap 5 (local copy) · Bootstrap Icons (local copy) · Vanilla JavaScript ·
Python Flask · SQLite · Jinja2 templates. No internet connection is needed to run the demo.

## How to Run (Windows)

**Easiest way:** double-click **`run.bat`**. It checks that Python is installed, installs the
requirements, starts the server and opens the website in your browser. Close the window or press
CTRL+C to stop the server.

**Manual way:**

```
pip install -r requirements.txt
python app.py
```

Open **http://127.0.0.1:5000** in your browser.

The database file `campusfind.db` and the demo data are created automatically on the first run.
To reset everything back to the original demo data, stop the server and run:

```
python database.py
```

## Demo Accounts

| Role | Email | Password |
|---|---|---|
| Admin | admin@campusfind.test | Admin123! |
| Student | student@campusfind.test | Student123! |
| Student | rahim@campusfind.test | Student123! |
| Student | nusrat@campusfind.test | Student123! |

## Features
1. Home page with introduction, statistics, recent lost and found items
2. Student registration and login (hashed passwords, session login)
3. Report lost items (name, category, description, location, date, optional photo)
4. Report found items (same fields)
5. Browse items with photos, status badges, keyword search and filters
6. Item details page
7. Smart matching (name 50 + category 30 + location 20 points, no AI API)
8. Claim found items with an ownership explanation
9. My Reports page (edit, delete, mark as returned, see claim status)
10. Admin dashboard (statistics, approve/reject claims, delete reports, mark returned)
11. About page with project and student details

## Security
- Passwords are hashed with Werkzeug (`generate_password_hash`)
- All SQL queries use `?` parameters (no SQL injection)
- Every form has a CSRF token checked by the server
- Server-side validation of all forms
- Login-required and admin-required checks on protected pages
- Uploaded images get a random file name and only image extensions are allowed (max 3 MB)

## Project Structure
```
app.py              Flask routes and logic
database.py         SQLite tables + demo data
requirements.txt    Python packages
templates/          Jinja2 HTML pages (admin/ has the dashboard)
static/css/         style.css
static/js/          main.js
static/images/      logo and demo item pictures (SVG)
static/uploads/     photos uploaded by users
static/vendor/      Bootstrap 5 and Bootstrap Icons (offline copies)
docs/               Academic documentation
```

See `docs/Project_Documentation.md` for the full report, diagrams, viva questions, presentation speech
and demonstration guide.
