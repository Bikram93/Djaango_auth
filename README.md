# Django Unified Authentication & Role-Based Access System

A modular, secure, and modern Django Authentication architecture featuring asynchronous threaded mailbox drivers, a unified custom user account schema (`Customer` vs `Seller`), dual-mode render engines (Server-Side HTML & JSON API), and a responsive frontend interface.

---

## 📁 Project Architecture

```text
Djaango_auth/
├── .gitignore                    # Git tracking rules (venv, sqlite3, bytecode, caches)
├── requirements.txt              # Core application dependencies
├── README.md                     # Comprehensive project documentation & operational manual
└── core_project/
    ├── accounts/
    │   ├── migrations/
    │   │   ├── 0001_initial.py   # CustomUser table migration
    │   │   └── __init__.py
    │   ├── __init__.py
    │   ├── admin.py              # CustomUserAdmin dashboard with role & permission fieldsets
    │   ├── apps.py               # Accounts app configuration
    │   ├── models.py             # Unified User Account Schema (CustomUserManager & CustomUser)
    │   ├── urls.py               # Dual-Mode Routing Hub (Pages, APIs, Aliases)
    │   ├── utils.py              # Threaded Mailbox Drivers (Non-blocking async email delivery)
    │   └── views.py              # Render Engines & JSON Logic Controllers
    ├── core_project/
    │   ├── __init__.py
    │   ├── asgi.py               # ASGI async server gateway
    │   ├── settings.py           # Global Django Config Matrix (Auth, DB, Templates, Email)
    │   ├── urls.py               # Root Project Routing Hub & Static Asset Fallbacks
    │   └── wsgi.py               # WSGI production server gateway
    ├── frontend/                 # Client UI & Interaction Layer
    │   ├── css/
    │   │   └── style.css         # Responsive card styling, form groups, alert containers
    │   ├── js/
    │   │   ├── api.js            # Network client with credentials and JSON headers
    │   │   └── auth.js           # Form submission loops, role caching, and DOM handlers
    │   ├── dashboard.html        # Role-segregated workspace portal
    │   ├── login.html            # Authentication gateway
    │   └── register.html         # User onboarding with role selection
    ├── db.sqlite3                # SQLite database storing user and session records
    └── manage.py                 # Django command-line interface driver
```

---

## 🚀 Key Architectural Modules

### 1. Unified User Account Schema (`accounts/models.py`)
- **Email-First Authentication:** Uses `email` as the `USERNAME_FIELD` rather than a standard username.
- **Role-Based Access Control (RBAC):** Built-in `role` field supporting `'customer'` and `'seller'`.
- **Account Verification Lifecycle:** `is_active` defaults to `False` on registration to enforce email activation before granting login access.
- **Cryptographic Security:** Passwords are cryptographically salted and hashed using PBKDF2/Argon2.

### 2. Threaded Mailbox Drivers (`accounts/utils.py`)
- **Non-blocking Daemon Threads:** Utilizes `EmailThread(threading.Thread)` with `daemon = True` so that sending activation emails does not block or slow down HTTP client responses.
- **Safe Network Execution:** Safely catches SMTP or network connection issues so that external mail server delays (such as Mailtrap) do not cause user request failures.
- **Tokenized Activation Links:** Uses Django’s `default_token_generator` to generate secure, time-sensitive single-use activation URLs (`/activate/<uid>/<token>/`).

### 3. Dual-Mode Render Engines & Controllers (`accounts/views.py`)
- **Dual-Mode Pages & APIs:** The controllers (`login_page`, `register_page`) handle both `GET` (delivering HTML forms) and `POST` (executing JSON API logic) seamlessly.
- **Defensive Error Handling:**
  - Enforces `405 Method Not Allowed` on unsupported HTTP methods instead of returning `None`.
  - Distinguishes between incorrect passwords (`400 Bad Request`) and unverified accounts (`403 Forbidden: Please activate your account via email before logging in.`).
- **Role Protection Decorator:** Protects endpoints (`@api_login_required`) and validates user roles (`seller_dashboard_api` restricts access to users with `role == 'seller'`).

### 4. Routing Hub & Static Asset Resolver (`accounts/urls.py` & `core_project/urls.py`)
- **Direct & API Compatibility:** Routes both direct requests (`/register/`, `/login/`, `/logout/`) and standard API paths (`/api/register/`, `/api/login/`).
- **File Extensions & Page Aliases:** Supports `.html` aliases (`/login.html`, `/register.html`, `/dashboard.html`) to eliminate 404 errors.
- **Static Fallback:** Dynamically maps `css/` and `js/` from any sub-path (e.g., `/register/css/style.css` resolves to `frontend/css/style.css`).

---

## 🔌 API Endpoint Matrix

| Method | Route / Endpoint | Description | Payload Schema | Expected Response |
| :--- | :--- | :--- | :--- | :--- |
| `GET` | `/` or `/login/` | Renders the Login page | None | HTML document (`200 OK`) |
| `GET` | `/register/` | Renders the Registration page | None | HTML document (`200 OK`) |
| `GET` | `/dashboard/` | Renders the Dashboard portal | None | HTML document (`200 OK`) |
| `POST` | `/api/register/` (or `/register/`) | Registers a new user account | `{ "email": "...", "password": "...", "first_name": "...", "role": "customer" \| "seller" }` | `201 Created` (`{ "message": "...", "role": "..." }`) |
| `POST` | `/api/login/` (or `/login/`) | Authenticates user session | `{ "email": "...", "password": "..." }` | `200 OK` (`{ "message": "...", "role": "...", "redirect": "..." }`) |
| `GET` | `/activate/<uid>/<token>/` | Validates token and activates account | None (URL Parameters) | HTML confirmation page (`200 OK`) |
| `GET` | `/dashboard/customer/` | Fetches customer workspace data | Session Cookie required | `200 OK` (`{ "message": "..." }`) |
| `GET` | `/dashboard/seller/` | Fetches seller workspace data | Session Cookie (Seller role) | `200 OK` (`{ "message": "..." }`) |
| `POST` | `/api/logout/` (or `/logout/`) | Clears session cookie | None | `200 OK` (`{ "message": "Session cleared." }`) |

---

## 🛠️ Step-by-Step Setup & Execution Guide

### Step 1: Install Dependencies
Open your terminal in the repository root:
```powershell
pip install -r requirements.txt
```

### Step 2: Database Schema & Migrations
Ensure the database tables are migrated:
```powershell
cd core_project
python manage.py makemigrations accounts
python manage.py migrate
```

### Step 3: Default Administrator Credentials
The superuser account has already been generated:
* **Admin Portal:** `http://127.0.0.1:8000/admin/`
* **Email:** `admin@email.com`
* **Password:** `admin123`

To create additional administrators:
```powershell
python manage.py createsuperuser
```

### Step 4: Run the Development Server
```powershell
python manage.py runserver
```
The server will start at **`http://127.0.0.1:8000/`**.

---

## 🧪 Testing the Complete Authentication Flow

### 1. Register a Test User
1. Open your browser and navigate to:
   👉 **`http://127.0.0.1:8000/register/`**
2. Fill in:
   * **First Name:** `Alice`
   * **Email:** `alice@example.com`
   * **Password:** `TestPass123!`
   * **Role:** Choose `Seller` or `Customer`
3. Click **Sign Up**.
4. You will see a success alert: *"Registration successful! Check your email for activation link."*

### 2. Verify / Activate the Account
Because `is_active` defaults to `False`:
- **Option A (Via Admin):** 
  1. Visit `http://127.0.0.1:8000/admin/` and log in as `admin@email.com`.
  2. Click **Custom users**, select `alice@example.com`, check **Active**, and click **Save**.
- **Option B (Via Email Link):**
  Check the activation link printed in your terminal or Mailtrap inbox and visit:
  `http://127.0.0.1:8000/activate/<user_id>/<token>/`

### 3. Log In & View Role-Based Dashboard
1. Visit:
   👉 **`http://127.0.0.1:8000/`**
2. Enter `alice@example.com` and `TestPass123!`.
3. Click **Log In**.
4. You are redirected to **`http://127.0.0.1:8000/dashboard/`** displaying your designated workspace:
   * If registered as `Customer` → Displays **CUSTOMER Workspace**.
   * If registered as `Seller` → Displays **SELLER Workspace**.

### 4. Sign Out
Click the **Sign Out** button on the dashboard to clear `localStorage` and invalidate the Django session cookie, returning you to the login screen.

---

## ⚙️ Mailtrap & SMTP Configuration (Optional)
In `core_project/core_project/settings.py`, email delivery is routed through Mailtrap:
```python
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = 'sandbox.smtp.mailtrap.io'
EMAIL_HOST_USER = 'YOUR_MAILTRAP_USERNAME'
EMAIL_HOST_PASSWORD = 'YOUR_MAILTRAP_PASSWORD'
EMAIL_PORT = 2525
EMAIL_USE_TLS = True
DEFAULT_FROM_EMAIL = 'noreply@myapp.com'
```
*To test emails in the local terminal instead of Mailtrap, set:*
```python
EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'
```
