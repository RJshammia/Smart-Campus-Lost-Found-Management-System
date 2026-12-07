# Smart Campus Lost & Found Management System (CampusFind)

**University:** Bangladesh University of Business and Technology (BUBT)
**Department:** Computer Science and Engineering
**Course:** Software Development Project IV
**Student Name:** Most. Renajaj Shammia
**Student ID:** 21224103035
**Group:** 11

---

## 1. Project Introduction

CampusFind is a web-based Lost & Found system for a university campus. Students can report items
they have lost, post items they have found, search all reports, and ask to claim an item that belongs
to them. A simple "smart matching" feature compares lost and found reports and suggests possible
matches. An administrator checks ownership claims and marks items as returned.

The project is built with Python Flask, SQLite and Bootstrap 5, and runs on a single computer without
internet access.

## 2. Problem Statement

On a busy campus, students often lose ID cards, phones, wallets, keys and calculators. Today these
items are usually reported through notice boards, word of mouth or social media groups. This causes
several problems:

- There is no central place to record lost and found items.
- People who find an item cannot easily reach the owner.
- Searching through many posts takes time and items are missed.
- Anyone can say "this is mine", so there is no proper ownership check.
- The university has no records or statistics about lost and returned items.

## 3. Objectives

1. Build one central website where students report lost and found items.
2. Let students search and filter items by keyword, category, type and status.
3. Automatically suggest possible matches between lost and found items.
4. Provide a claim process where students explain why an item is theirs.
5. Give an administrator tools to approve or reject claims and mark items as returned.
6. Keep user data safe with password hashing, CSRF protection and access control.
7. Keep the system simple, fast and easy to use on mobile phones and computers.

## 4. Features (as implemented)

| # | Feature | Description |
|---|---|---|
| 1 | Home page | Introduction, search bar, statistics, 4 recent lost and 4 recent found items, "How it works" section |
| 2 | Registration & Login | Name, student ID, email, password. Passwords are hashed. Session-based login and logout |
| 3 | Report Lost Item | Item name, category, description, location, date, optional photo |
| 4 | Report Found Item | Same fields as lost item |
| 5 | Browse Items | Cards with photos, red **Lost** / green **Found** badges, status badges, search and filters |
| 6 | Item Details | Full information, reporter name, contact email (for logged-in users), management buttons |
| 7 | Smart Matching | Shows similar items of the opposite type using a point system (name, category, location) |
| 8 | Claim Item | Logged-in students can claim an open *found* item with a written explanation |
| 9 | My Reports | List of the student's own reports with match count, edit, delete, mark returned; list of the student's claims and their status |
| 10 | Admin Dashboard | Statistics, reports by category, approve/reject claims, delete reports, mark items as returned, quick table filter |
| 11 | About Page | University, department, course, project title, student name, ID and group |

**Item status flow:** `Open` → `Claimed` (admin approved a claim) → `Returned` (item handed over).
An owner or admin can also mark an item as `Returned` directly (for example, when a lost item is found
outside the system).

**Claim status flow:** `Pending` → `Approved` or `Rejected`. When one claim is approved, all other
pending claims on the same item are rejected automatically.

## 5. Technology Stack

| Layer | Technology | Purpose |
|---|---|---|
| Structure | HTML5 | Page markup |
| Style | CSS3 + Bootstrap 5 | Responsive, mobile-friendly design (navy blue and white theme) |
| Icons | Bootstrap Icons | Icons in buttons, badges and cards |
| Client logic | Vanilla JavaScript | Image preview, delete confirmation, character counter, password toggle, claim & table filters |
| Server | Python Flask | Routing, forms, sessions, business logic |
| Templates | Jinja2 | Dynamic HTML pages with reusable macros |
| Database | SQLite | Stores users, items and claims in one file (`campusfind.db`) |
| Security | Werkzeug | Password hashing (`generate_password_hash` / `check_password_hash`) |

All Bootstrap files are stored in `static/vendor/`, so the website works without internet.

## 6. System Workflow

```
Student registers / logs in
          │
          ├──► Reports a LOST item ───┐
          │                           ├──► System saves report ──► Smart matching shows similar items
          ├──► Reports a FOUND item ──┘
          │
          ├──► Browses / searches items ──► Opens item details
          │                                         │
          │                       (found item, open)│
          │                                         ▼
          │                          Submits ownership claim (Pending)
          │                                         │
Admin logs in ──► Admin Dashboard ──► Reviews claim ─┤
                                                    ├── Approve ──► Item = Claimed ──► Student collects item ──► Admin marks Returned
                                                    └── Reject  ──► Claim = Rejected
```

**Smart matching algorithm (in `app.py`):**

1. For a lost item, look at all found items that are not returned (and the other way round).
2. Split item names and locations into keywords (lower-case words of 3+ letters, common words removed).
3. Give points:
   - Names share a keyword → **+50**
   - Same category → **+30**
   - Locations share a keyword → **+20**
4. Show items with a score of **50 or more**, highest first (maximum 6).

Example: Lost "Student ID Card" at "Central Library" and found "Student ID Card with blue lanyard" at
"Central Library, 2nd Floor" → 50 + 30 + 20 = **100% match**.

## 7. Database Design

The database has three tables.

### users
| Column | Type | Notes |
|---|---|---|
| id | INTEGER | Primary key, auto increment |
| name | TEXT | Full name |
| student_id | TEXT | Unique |
| email | TEXT | Unique, used for login |
| password_hash | TEXT | Hashed password (never plain text) |
| role | TEXT | `student` or `admin` |
| created_at | TEXT | Date/time of registration |

### items
| Column | Type | Notes |
|---|---|---|
| id | INTEGER | Primary key |
| user_id | INTEGER | Foreign key → users.id (who reported it) |
| type | TEXT | `lost` or `found` |
| name | TEXT | Item name |
| category | TEXT | One of 8 categories |
| description | TEXT | Details |
| location | TEXT | Where it was lost/found |
| date | TEXT | Date lost/found (YYYY-MM-DD) |
| image | TEXT | Photo path inside `static/` (optional) |
| status | TEXT | `open`, `claimed` or `returned` |
| created_at | TEXT | Date/time of report |

### claims
| Column | Type | Notes |
|---|---|---|
| id | INTEGER | Primary key |
| item_id | INTEGER | Foreign key → items.id |
| user_id | INTEGER | Foreign key → users.id (who claims) |
| explanation | TEXT | Why the student thinks the item is theirs |
| status | TEXT | `pending`, `approved` or `rejected` |
| created_at | TEXT | Date/time of claim |

**Categories:** ID Cards & Documents, Electronics, Wallets & Purses, Keys, Bags, Books & Stationery,
Accessories, Others.

## 8. ER Diagram

```mermaid
erDiagram
    USERS ||--o{ ITEMS : "reports"
    USERS ||--o{ CLAIMS : "submits"
    ITEMS ||--o{ CLAIMS : "receives"

    USERS {
        int id PK
        text name
        text student_id UK
        text email UK
        text password_hash
        text role
        text created_at
    }
    ITEMS {
        int id PK
        int user_id FK
        text type
        text name
        text category
        text description
        text location
        text date
        text image
        text status
        text created_at
    }
    CLAIMS {
        int id PK
        int item_id FK
        int user_id FK
        text explanation
        text status
        text created_at
    }
```

Text version (for printing):

```
+-----------+  1      N  +-----------+  1      N  +-----------+
|   USERS   |------------|   ITEMS   |------------|  CLAIMS   |
+-----------+  reports   +-----------+  receives  +-----------+
| id (PK)   |            | id (PK)   |            | id (PK)   |
| name      |            | user_id FK|            | item_id FK|
| student_id|            | type      |            | user_id FK|
| email     |            | name      |            | explanation
| password_ |            | category  |            | status    |
|   hash    |            | location  |            | created_at|
| role      |            | date,image|            +-----------+
+-----------+            | status    |                  ^
      |                  +-----------+                  |
      |  1                        N                     |
      +------------------ submits ----------------------+
```

- One user can report many items (1 : N).
- One user can submit many claims (1 : N).
- One item can receive many claims (1 : N), but only one can be approved.

## 9. Use Case Diagram

```mermaid
flowchart LR
    Visitor((Visitor))
    Student((Student))
    Admin((Admin))

    subgraph CampusFind
        UC1[View home page]
        UC2[Browse and search items]
        UC3[View item details and matches]
        UC4[Register]
        UC5[Login / Logout]
        UC6[Report lost item]
        UC7[Report found item]
        UC8[Claim found item]
        UC9[Manage my reports]
        UC10[View my claims]
        UC11[Approve / reject claims]
        UC12[Delete reports]
        UC13[Mark item as returned]
        UC14[View statistics]
    end

    Visitor --> UC1 & UC2 & UC3 & UC4
    Student --> UC1 & UC2 & UC3 & UC5 & UC6 & UC7 & UC8 & UC9 & UC10
    Admin --> UC5 & UC11 & UC12 & UC13 & UC14 & UC2
```

Text version:

```
 Visitor ── View home, Browse/Search, View details, Register
 Student ── (all Visitor actions) + Login/Logout, Report lost, Report found,
            Claim found item, Manage my reports (edit/delete/mark returned), View my claims
 Admin   ── Login/Logout, View all items, Approve/Reject claims, Delete any report,
            Mark item as returned, View statistics
```

## 10. Security Measures

| Measure | How it is done |
|---|---|
| Password hashing | `generate_password_hash()` when registering, `check_password_hash()` when logging in |
| SQL injection protection | All queries use `?` placeholders, e.g. `execute("SELECT * FROM users WHERE email = ?", (email,))` |
| CSRF protection | A random token is stored in the session and placed in every form; POST requests without the right token get error 400 |
| Session authentication | After login, `session["user_id"]` is stored in a signed cookie; the session is cleared on login and logout |
| Authorization | `login_required` and `admin_required` decorators; owners can only edit/delete their own reports (403 otherwise) |
| Server-side validation | Lengths, email format, student ID digits, valid category, no future dates, password rules |
| Safe uploads | Only PNG/JPG/JPEG/GIF/WEBP (extension + image file header checked), maximum 3 MB, random file name using `uuid4` |
| Safe redirects & headers | Redirects (`next`, `referrer`) are validated to stay on the local server; `X-Content-Type-Options` and `X-Frame-Options` headers are added |

## 11. Project Structure

```
app.py               All Flask routes, matching logic, security checks
database.py          Creates tables and inserts demo data
requirements.txt     Flask
templates/           base.html, index.html, items.html, item_detail.html, report.html,
                     login.html, register.html, my_reports.html, about.html, error.html,
                     _macros.html, admin/dashboard.html
static/css/style.css Custom navy/white theme
static/js/main.js    Small JavaScript helpers
static/images/       Logo and demo item pictures
static/uploads/      Photos uploaded by students
static/vendor/       Offline Bootstrap 5 and Bootstrap Icons
docs/                This documentation
```

## 12. Conclusion

CampusFind solves a real everyday problem on campus by giving students one simple place to report,
search and claim lost items. The smart matching feature saves time by automatically showing similar
reports, and the admin approval process makes sure items go back to their real owners. The project
uses beginner-friendly technologies (Flask, SQLite, Bootstrap) while still following important
security practices such as password hashing, parameterized queries and CSRF protection.

**Future improvements:** email notifications when a match is found, QR codes on found items,
image-based matching, and integration with the official university student database.

---

## 13. Viva Questions with Easy Answers

1. **What is your project about?**
   It is a Lost & Found website for our campus. Students report lost or found items, search them, get
   match suggestions and claim their items. An admin approves claims.

2. **Why did you choose Flask?**
   Flask is a lightweight Python framework. It is easy to learn, needs little code, and is perfect for a
   small project like this.

3. **Why SQLite instead of MySQL?**
   SQLite stores the whole database in one file and needs no separate server. It is ideal for a demo
   and small applications.

4. **What tables are in your database?**
   Three tables: `users`, `items` and `claims`.

5. **What are the relationships between the tables?**
   One user can report many items, one user can make many claims, and one item can receive many claims.
   All are one-to-many relationships using foreign keys.

6. **How does your smart matching work?**
   It compares a lost item with found items (or the opposite). Same name keyword gives 50 points, same
   category 30 points, same location keyword 20 points. Items with 50 or more points are shown.

7. **Why didn't you use AI for matching?**
   The project should work offline and for free. A simple point-based rule is fast, easy to explain and
   gives good results for campus items.

8. **How are passwords stored?**
   They are never stored as plain text. We store a hash made by Werkzeug's `generate_password_hash`.
   At login we compare with `check_password_hash`.

9. **What is SQL injection and how do you prevent it?**
   It is an attack where a user types SQL code into a form. We prevent it by using parameterized queries
   with `?` placeholders, so input is always treated as data.

10. **What is CSRF and how did you protect against it?**
    Cross-Site Request Forgery tricks a logged-in user into submitting a form from another site. Every
    form in our site has a secret random token that the server checks before accepting a POST request.

11. **How does login work?**
    The user enters email and password. If the password hash matches, we save the user's id in the
    session. On each request we read the session to know who is logged in.

12. **How do you stop students from opening the admin page?**
    The `admin_required` decorator checks the user's role. If it is not `admin`, the server returns
    error 403 (Forbidden).

13. **What happens when a student claims an item?**
    A row is added to the `claims` table with status `pending`. The admin sees it on the dashboard and
    approves or rejects it.

14. **What happens when the admin approves a claim?**
    The claim becomes `approved`, the item becomes `claimed`, and other pending claims on that item are
    rejected automatically.

15. **Can a student claim a lost item?**
    No. Only found items can be claimed, because the owner is claiming something that someone else
    found. For lost items the finder can contact the reporter by email or post a found report.

16. **How are images uploaded safely?**
    Only image extensions (PNG, JPG, JPEG, GIF, WEBP) and valid image file headers are allowed, the size limit is 3 MB, and each file is saved with a random name so it cannot overwrite other files.

17. **What is Jinja2?**
    Jinja2 is Flask's template engine. It lets us put Python data into HTML using `{{ }}` and use loops
    and conditions with `{% %}`. It also escapes HTML automatically to prevent XSS.

18. **What is Bootstrap used for?**
    Bootstrap gives ready-made responsive styles: grid, cards, navbar, forms, badges and buttons, so the
    site looks good on mobile and desktop.

19. **What does JavaScript do in your project?**
    It shows an image preview before uploading, toggles password visibility, validates matching passwords inline, asks for confirmation before deleting or rejecting, counts characters in text boxes, and filters claims and items on the admin dashboard instantly.

20. **What are the limitations and future work?**
    Matching is keyword-based only, there are no email notifications, and it runs locally. In future we
    can add email alerts, QR codes and image recognition.

---

## 14. 3-Minute Presentation Speech

> Assalamu Alaikum. Good morning respected teachers and friends.
>
> I am **Most. Renajaj Shammia**, Student ID **21224103035**, from **Group 11**. Today I will present our
> Software Development Project IV: **"Smart Campus Lost & Found Management System"**, which we named
> **CampusFind**.
>
> Every day on our campus, students lose ID cards, phones, wallets, keys and calculators. Usually they
> post on notice boards or Facebook groups, but there is no central place, no proper search and no way to
> check who the real owner is. CampusFind solves this problem.
>
> Our website was built with **HTML, CSS, Bootstrap 5, JavaScript, Python Flask and SQLite**. It works
> completely offline on one computer.
>
> First, a student **registers** with name, student ID, email and password. The password is stored
> securely as a hash. After logging in, the student can **report a lost item** or **report a found item**
> with the item name, category, description, location, date and an optional photo.
>
> All reports appear on the **Browse page**, where students can search by keyword and filter by
> category, type and status. Lost items have a **red badge** and found items have a **green badge**.
>
> The special feature is **Smart Matching**. When you open a report, the system compares it with the
> opposite type of reports. A similar name gives 50 points, the same category 30 points, and the same
> location 20 points. So a lost ID card from the library immediately shows the found ID card from the
> library as a 100% match. No paid AI service is needed.
>
> If a student sees their item, they can **claim it** by explaining details only the owner would know.
> The **admin** reviews these claims on the dashboard, approves or rejects them, and marks the item as
> **returned** after handing it over. The admin can also delete inappropriate reports and see statistics.
>
> Students also have a **My Reports** page to edit or delete their own reports and track their claims.
>
> For security we used password hashing, parameterized SQL queries, CSRF tokens, server-side validation
> and role-based access control.
>
> In future, we want to add email notifications, QR codes and image-based matching.
>
> Thank you for listening. Now I will show a short live demonstration.

---

## 15. Step-by-Step Demonstration Guide

**Before the viva**

1. Open Command Prompt in the project folder.
2. (Optional, for a clean demo) run `python database.py` to reset the demo data.
3. Run `python app.py`.
4. Open **http://127.0.0.1:5000** in the browser.

**Demo steps**

| Step | Action | What to show / say |
|---|---|---|
| 1 | Open the **Home** page | Hero section, search bar, statistics, recent lost (red) and found (green) items |
| 2 | Click **Browse Items** | Item cards with photos and badges. Search "wallet". Then filter Category = Electronics, Type = Found |
| 3 | Open **Student ID Card** (lost) | Item details and **Potential Matches** → the found ID card shows **100% match** with reasons |
| 4 | Click **Register** | Create a new account (e.g. name "Viva Tester", ID 21224100001, any email, password `Viva12345`). Show validation by entering mismatched passwords first |
| 5 | **Login** as `student@campusfind.test` / `Student123!` | Show the welcome message and the "My Reports" menu |
| 6 | Click **Report Lost** | Fill: "Black Mobile Phone", Electronics, description, location "Cafeteria", today's date, choose a photo (the preview appears). Submit |
| 7 | New item page opens | Smart matches appear automatically (the found black phone in the Cafeteria) |
| 8 | Open the found item **Bunch of Keys** | Submit a claim: "These are my keys, the red key ring has a small football keychain." |
| 9 | Open **My Reports** | Own reports with match count, edit / mark returned / delete buttons, and the claim with **Pending** status |
| 10 | **Logout**, then login as `admin@campusfind.test` / `Admin123!` | Admin Dashboard opens with statistics and reports by category |
| 11 | In **Ownership Claims**, approve the keys claim | Item becomes **Claimed**; other pending claims are rejected |
| 12 | In **All Reported Items**, click **Mark as Returned** for the keys | Status becomes **Returned** (green) |
| 13 | Delete an inappropriate report | Confirmation dialog, then the report disappears |
| 14 | Try to open `/admin` as a student (optional) | Shows **403 Forbidden** – role-based security |
| 15 | Open the **About** page | University, project title, student name, ID and group |

**Demo accounts**

| Role | Email | Password |
|---|---|---|
| Admin | admin@campusfind.test | Admin123! |
| Student | student@campusfind.test | Student123! |
| Student | rahim@campusfind.test | Student123! |
| Student | nusrat@campusfind.test | Student123! |
