# Rent Tracker PWA

A professional Progressive Web App for landlords to track rent received from tenants and payments made for expenses.

---

## Features

- Credit section: Track rent from tenants with green/orange/red status cells
- Debit section: Track expense payments (electricity, water, maintenance, etc.)
- Three-month view: Previous, Current, and Next month always shown
- Partial payments: Multiple installments per tenant per month
- Dashboard summary: Expected / Received / Pending totals
- Reminder system: Automatically detects overdue payments
- Excel export: Color-coded .xlsx export for all data
- Search and filter: By house number, tenant name, or expense name
- PWA: Installable on Android, Desktop, and iOS home screen
- Push notifications: Reminders for pending payments

---

## Technology Stack

| Layer     | Technology          |
|-----------|---------------------|
| Frontend  | HTML, CSS, Vanilla JS |
| Backend   | Python Flask        |
| Database  | MongoDB Atlas       |
| Export    | openpyxl            |
| Hosting   | Render              |
| PWA       | manifest.json + service-worker.js |

---

## Local Development Setup

### 1. Clone the repository

```bash
git clone <your-repo-url>
cd rent-tracker
```

### 2. Create virtual environment

```bash
python -m venv venv
source venv/bin/activate      # Linux / macOS
venv\Scripts\activate         # Windows
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment

```bash
cp .env.example .env
# Edit .env and set your MONGO_URI
```

### 5. Run the application

```bash
python app.py
```

Open `http://localhost:5000` in your browser.

---

## Deploying to Render

1. Push code to GitHub
2. Create a new **Web Service** on [Render](https://render.com)
3. Set Build Command: `pip install -r requirements.txt`
4. Set Start Command: `gunicorn app:app`
5. Add environment variables:
   - `MONGO_URI` — your MongoDB Atlas connection string
   - `SECRET_KEY` — a strong random string
6. Deploy

---

## MongoDB Atlas Setup

1. Create a free cluster at [mongodb.com/atlas](https://www.mongodb.com/atlas)
2. Create a database user with read/write access
3. Whitelist `0.0.0.0/0` (all IPs) for Render hosting
4. Copy the connection string into your `.env` file as `MONGO_URI`
5. Replace `<dbname>` in the URI with `rent_tracker`

---

## Project Structure

```
rent-tracker/
├── app.py                    # Flask app entry point
├── config.py                 # Configuration
├── requirements.txt
├── runtime.txt               # Python version for Render
├── Procfile                  # Gunicorn start command
├── routes/
│   ├── credit_routes.py      # Tenant & payment API
│   ├── debit_routes.py       # Expense & payment API
│   ├── dashboard_routes.py   # Summary API
│   ├── export_routes.py      # Excel export API
│   └── notification_routes.py
├── utils/
│   ├── db.py                 # MongoDB connection
│   ├── month_utils.py        # Three-month logic
│   ├── status_utils.py       # Green/orange/red logic
│   ├── excel_export.py       # openpyxl export
│   └── reminder_engine.py    # Overdue payment detection
├── templates/
│   └── index.html            # Single-page application
├── static/
│   ├── css/style.css
│   ├── js/
│   │   ├── app.js
│   │   ├── credit.js
│   │   ├── debit.js
│   │   ├── dashboard.js
│   │   ├── export.js
│   │   ├── notifications.js
│   │   └── sw-register.js
│   ├── icons/
│   │   ├── icon-192.png
│   │   └── icon-512.png
│   ├── manifest.json
│   └── service-worker.js
├── exports/                  # Generated .xlsx files (gitignored)
└── models/
    └── schema_reference.txt  # MongoDB schema documentation
```

---

## Cell Color Rules

| Condition                        | Color  |
|----------------------------------|--------|
| Received >= Expected             | Green  |
| 0 < Received < Expected          | Orange |
| Received = 0                     | Red    |

---

## API Endpoints

### Credit
- `GET  /api/credit/tenants` — List all tenants with month data
- `POST /api/credit/tenants` — Add tenant
- `PUT  /api/credit/tenants/<id>` — Update tenant
- `DELETE /api/credit/tenants/<id>` — Delete tenant + payments
- `GET  /api/credit/payments/<tenant_id>/<month_key>` — Payments for a month
- `POST /api/credit/payments` — Add payment
- `PUT  /api/credit/payments/<id>` — Edit payment
- `DELETE /api/credit/payments/<id>` — Delete payment

### Debit
- `GET  /api/debit/expenses` — List all expenses with month data
- `POST /api/debit/expenses` — Add expense
- `PUT  /api/debit/expenses/<id>` — Update expense
- `DELETE /api/debit/expenses/<id>` — Delete expense + payments
- `GET  /api/debit/expense-payments/<expense_id>/<month_key>`
- `POST /api/debit/expense-payments`
- `PUT  /api/debit/expense-payments/<id>`
- `DELETE /api/debit/expense-payments/<id>`

### Dashboard
- `GET /api/dashboard/summary` — Current month totals for credit and debit

### Export
- `GET /api/export/credit` — Download credit .xlsx
- `GET /api/export/debit` — Download debit .xlsx
- `GET /api/export/complete` — Download complete report .xlsx

### Notifications
- `GET  /api/notifications/reminders` — Get overdue payment list
- `POST /api/notifications/subscribe` — Save push subscription
- `POST /api/notifications/unsubscribe` — Remove push subscription
