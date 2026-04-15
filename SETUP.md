# Makerspace Equipment Manager — Setup Guide

## Quick Start (Local)

### 1. Install Python 3.10+
Make sure Python 3.10 or newer is installed.

### 2. Create a virtual environment
```bash
cd "Equipment Manager"
python -m venv venv
source venv/bin/activate        # Mac/Linux
venv\Scripts\activate           # Windows
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure environment
```bash
cp .env.example .env
# Edit .env with your values (see below)
```

### 5. Run
```bash
python run.py
```
Open http://localhost:5000 — the first user to sign in with Google becomes **Admin**.

---

## Google OAuth Setup

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project (e.g. "Makerspace Equipment Manager")
3. Enable the **Google+ API** (or "Google Identity")
4. Go to **APIs & Services → Credentials → Create Credentials → OAuth 2.0 Client ID**
5. Application type: **Web application**
6. Authorized redirect URIs:
   - Local: `http://localhost:5000/auth/callback`
   - Production: `https://yourdomain.com/auth/callback`
7. Copy the **Client ID** and **Client Secret** into your `.env`

Set `ALLOWED_DOMAIN=brandeis.edu` to restrict logins to your institution.

---

## Gmail Email Setup

1. Use a dedicated Gmail account for the makerspace (e.g. `makerspace@gmail.com`)
2. Enable 2-Factor Authentication on the account
3. Go to **Google Account → Security → App passwords**
4. Generate an App Password for "Mail"
5. Use this 16-character password as `MAIL_PASSWORD` in `.env`

---

## Deploying to the Cloud (Railway / Render)

Both Railway and Render offer free tiers that work well for this app.

### Railway
```bash
# Install Railway CLI
npm i -g @railway/cli
railway login
railway init
railway up
```
Set your environment variables in the Railway dashboard.
Use a PostgreSQL add-on from Railway and set `DATABASE_URL`.

### Render
1. Push this folder to a GitHub repository
2. Create a new Web Service on Render, connecting to your repo
3. Build command: `pip install -r requirements.txt`
4. Start command: `gunicorn run:app`
5. Add environment variables in the Render dashboard

### Production notes
- Set `FLASK_ENV=production`
- Set `BASE_URL` to your actual domain
- Update the Google OAuth authorized redirect URI to your production URL
- Migrate from SQLite to PostgreSQL: set `DATABASE_URL=postgresql://...`

---

## First Steps After Launch

1. **Sign in** — first user becomes Admin
2. **Add items** — start with your loanable inventory (Arduino Unos, Raspberry Pis, sensors, etc.)
3. **Add tools** — laser cutter, 3D printers, etc.
4. **Add maintenance schedules** for each tool
5. **Add daily tasks** for student workers (sweep, restock, clean beds, etc.)
6. **Print QR codes** — download from each item's detail page, attach to item/shelf
7. **Create a loan** — search for item, select borrower, set due date

---

## QR Codes

Each item gets a unique QR code linking to its public detail page where students can see:
- Description and documentation
- Example code (with syntax highlighting)
- Links to datasheets

Admins can download the QR PNG from any item detail page.
Print them on label paper and stick them to the item or its storage bin.

---

## Features Overview

| Feature | Description |
|---------|-------------|
| **Loanable Inventory** | Track sensors, MCUs, actuators — who has what, due dates |
| **Email Notifications** | Auto-email on loan, return, reminder, overdue |
| **QR Codes** | Per-item QR linking to docs & code examples |
| **Tool Maintenance** | Scheduled maintenance with email reminders |
| **Daily Tasks** | Checklist for student workers, by area |
| **Consumables** | Track stock, get low-stock alerts |
| **Analytics** | Loan activity, top items, overdue rate |
| **Google SSO** | Sign in with institutional Google account |
| **Role Management** | Admin vs. Student roles |
