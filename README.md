# Pulse

**Pulse** is a real-time creator social media web application built with **Django** and **SQLite**. It pairs a high-contrast Kinetic Tangerine & Acid Lime visual identity (`#EE5001` canvas, `#FCFFFF` calm reading cards, `#C8FD03` pill actions, `#111111` ink) with progressive-enhancement JavaScript for instant Like, Follow, and Comment interactions without full-page reloads.

---

## Features

- **Accounts & Profiles:** Registration (with automatic `Profile` creation), login with open-redirect protection, POST-only logout, editable bio (up to 300 characters), and validated avatar uploads with monogram fallbacks.
- **Personalized Home Feed & Discovery:**
  - **Home (`/`):** Personalized feed of posts from followed creators and your own updates, plus an inline post composer and Suggested Creators rail (or public landing overview when signed out).
  - **Explore (`/explore/`):** All community posts and an Active Creators strip.
  - **Search (`/search/?q=...`):** Search creators by username or bio keywords.
- **Posts, Media & Threads:** Create, edit, and delete posts (up to 1,000 characters) with optional safe image uploads (JPEG, PNG, WEBP, GIF up to 5 MB) and live client-side previews.
- **No-Reload Interactions:**
  - **Likes (`/api/posts/<pk>/like/`):** Instant CSRF-protected JSON toggle with optimistic UI state.
  - **Follows (`/api/u/<username>/follow/`):** Instant CSRF-protected JSON toggle that updates follower counts across the page and blocks self-follows.
  - **Comments (`/posts/<pk>/comment/` & `/comments/<pk>/delete/`):** Progressive-enhancement AJAX create/delete using safe `textContent` DOM rendering, with standard POST fallback.
- **Security & Accessibility:** Strict ownership checks (`403 Forbidden`), `401 JSON` on unauthenticated API calls, CSRF enforcement, Pillow image signature verification, HTML auto-escaping, `prefers-reduced-motion` support, `:focus-visible` keyboard rings, and SVG-only iconography.

---

## Tech Stack

- **Backend:** Python 3.14, Django `6.1.4`, SQLite (`db.sqlite3`)
- **Image Processing:** Pillow `13.0.0`
- **Frontend:** Django Templates, Vanilla CSS (`static/css/pulse.css`), Vanilla JavaScript (`static/js/pulse.js`)

---

## Setup & Running Locally

> **Windows Note:** Always invoke Python and pip via `.venv\Scripts\python.exe` (for example `.venv\Scripts\python.exe -m pip ...`) rather than calling `pip.exe` directly.

### 1. Create and Activate Virtual Environment

**Windows (PowerShell):**
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**macOS / Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 2. Install Dependencies

```powershell
.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### 3. Apply Database Migrations

```powershell
.venv\Scripts\python.exe manage.py migrate
```

### 4. Seed Demo Data (Idempotent)

Creates 4 sample creators with generated PNG avatars, 6 posts (with demo post graphics), 5 comments, 9 likes, and 7 follows. Running this command again is safe and creates zero duplicates.

```powershell
.venv\Scripts\python.exe manage.py seed_demo
```

### 5. Run the Development Server

```powershell
.venv\Scripts\python.exe manage.py runserver
```

Open `http://127.0.0.1:8000/` in your browser.

### 6. Run System Checks & Automated Tests

```powershell
.venv\Scripts\python.exe manage.py check
.venv\Scripts\python.exe manage.py test
```

---

## Demo Accounts

After running `seed_demo`, you can sign in with any of the following accounts (all share the same demo password):

| Username | Role / Bio Summary | Password |
|---|---|---|
| `alex` | Creative director & kinetic design enthusiast | `PulseDemo123!` |
| `maya` | Frontend craftsperson, runner, and coffee nerd | `PulseDemo123!` |
| `zoe` | Sound designer & street photographer | `PulseDemo123!` |
| `leo` | Indie maker shipping small web experiments | `PulseDemo123!` |

---

## Project Structure

```text
Social Media Platform/
├── manage.py                         # Django CLI entrypoint
├── requirements.txt                  # Pinned Python dependencies (Django, Pillow)
├── pulse_project/                    # Django project configuration
│   ├── settings.py                   # SQLite, static/media paths, auth redirects, 5 MB upload limit
│   └── urls.py                       # Root URLs (/admin/, social app routes, DEBUG media serving)
├── social/                           # Core Pulse social application
│   ├── models.py                     # Profile (+ post_save signal), Post, Comment, Like, Follow
│   ├── forms.py                      # Auth, Profile, Post, Comment forms + validate_safe_image()
│   ├── views.py                      # Feed, Explore, Search, Profile, CRUD, and JSON API views
│   ├── urls.py                       # 16 named URL routes for pages and JSON toggle APIs
│   ├── admin.py                      # Django admin registrations
│   ├── tests.py                      # Auth, E2E, 403/401, CSRF, upload, XSS, seed & a11y tests
│   └── management/commands/
│       └── seed_demo.py              # Idempotent demo data + Pillow PNG generator
├── templates/                        # HTML templates (auto-escaped by Django)
│   ├── base.html                     # Floating glass pill navbar, CSRF meta tag, toast alerts
│   └── social/
│       ├── home.html                 # Hero wordmark, post composer, home feed, suggested rail
│       ├── explore.html              # Active creators strip & community post grid
│       ├── search.html               # Creator search by username or bio
│       ├── login.html / register.html
│       ├── profile.html / profile_edit.html
│       ├── post_form.html / post_detail.html / post_confirm_delete.html
│       └── partials/                 # Reusable _post_card, _creator_card, _follow_button, _avatar
├── static/
│   ├── css/pulse.css                 # Design tokens, responsive grid (375–1440px), reduced-motion
│   └── js/pulse.js                   # No-reload Like/Follow/Comment fetch handlers & safe previews
├── media/                            # User-uploaded and seeded avatars/ & posts/ images
└── design-system/pulse/              # MASTER.md and page-level UI/UX specifications
```

---

## How Each Layer Works

1. **Data & Integrity (`social/models.py`):**
   - `Profile` attaches to Django's built-in `User` via a `OneToOneField` and is auto-created by a `post_save` signal whenever a user is created.
   - `Like` enforces a `UniqueConstraint` on `(user, post)`.
   - `Follow` enforces a `UniqueConstraint` on `(follower, following)` plus both a model-level `clean()` guard and a database `CheckConstraint` preventing self-follows.
2. **Forms & Upload Security (`social/forms.py`):**
   - `PostForm`, `CommentForm`, `ProfileForm`, and `RegisterForm` strip surrounding whitespace and reject empty posts or comments.
   - `validate_safe_image()` checks file size (`<= 5 MB`), extension allowlist (`.jpg`, `.jpeg`, `.png`, `.webp`, `.gif`), and calls Pillow `Image.open().verify()` so disguised non-image files (e.g., text or SVG renamed `.png`) are rejected before saving.
3. **Views & APIs (`social/views.py`, `social/urls.py`):**
   - `_annotate_posts()` and `_annotate_users()` preload `author__profile` and compute counts and `is_liked` / `is_following` booleans efficiently.
   - Mutating actions require `POST` (`logout`, `comment_create`, `comment_delete`, `toggle_like`, `toggle_follow`), enforce ownership (`403` for non-owners), and return structured JSON errors (`401` when unauthenticated, `400` on self-follow).
4. **Templates & Progressive Enhancement (`templates/`, `static/`):**
   - Server-rendered HTML works out of the box even without JavaScript.
   - When JS is enabled, `static/js/pulse.js` reads the CSRF token from `<meta name="csrf-token">` (or the `csrftoken` cookie), sends `X-CSRFToken` on `fetch()` calls, updates Like/Follow buttons and counters in place, renders new comments with `textContent` (preventing DOM XSS), and previews selected images safely via `URL.createObjectURL()`.
