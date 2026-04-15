================================================================================
  MAKERSPACE EQUIPMENT MANAGER
  A web-based inventory and loan tracking system for makerspaces
================================================================================

WHAT IS THIS?
-------------
A self-hosted web application for managing makerspace equipment. It tracks
three types of items:

  - Loanable items  (sensors, MCUs, robotics components — check in/check out)
  - Tools           (machines and tools with maintenance scheduling)
  - Consumables     (filament, fasteners, adhesives — stock levels)

Key features:
  - Google Workspace (institutional) sign-in — no separate password needed
  - QR codes for every item linking to its documentation and code examples
  - Loan tracking with email notifications when items are borrowed/returned
  - Low-stock alerts for consumables
  - Maintenance schedule for tools
  - Daily task checklists for student workers
  - Analytics dashboard (loan trends, top items, overdue rate)
  - Lab-space collections (Automation Lab, MakerLab, Print Farm, etc.)
  - Markdown documentation and code examples per item


QUICK START
-----------
Requirements: Python 3.10+, a Google Cloud project (for sign-in), a Gmail
account with an App Password (for email).

1. Open Terminal and navigate to this folder:

     cd "Equipment Manager"

2. Create and activate a virtual environment:

     python3 -m venv venv
     source venv/bin/activate          # Mac/Linux
     venv\Scripts\activate             # Windows

3. Install dependencies:

     pip install -r requirements.txt

4. Copy the example environment file and fill it in:

     cp .env.example .env

   Open .env in a text editor and set at minimum:
     SECRET_KEY        — any long random string
     GOOGLE_CLIENT_ID  — from Google Cloud Console
     GOOGLE_CLIENT_SECRET
     ALLOWED_DOMAIN    — e.g. brandeis.edu  (leave blank to allow anyone)
     BASE_URL          — http://localhost:5000

   See SETUP.md for detailed instructions on Google OAuth and Gmail setup.

5. Start the app:

     python run.py

6. Open http://localhost:5000 in your browser and sign in with Google.
   The first account to sign in automatically becomes an admin.


IMPORTING EXISTING INVENTORY
-----------------------------
If you have a Libib CSV export:

  1. Place the file(s) named library_*.csv in this folder.
  2. With the venv activated, run:

       python import_libib.py

  The script maps Libib's "group" field to equipment categories,
  combines "title" and "creators" into a clean item name, and sets
  quantity from the "copies" column.


FILE OVERVIEW
-------------
  run.py                 — Start the application
  config.py              — All configuration (reads from .env)
  requirements.txt       — Python package list
  .env.example           — Template for your .env file
  import_libib.py        — Libib CSV importer
  seed_demo.py           — Optional: seeds example items for testing
  SETUP.md               — Detailed setup and deployment guide
  SUMMARY.md             — Technical deep-dive for developers
  app/
    models.py            — Database models
    routes/              — URL handlers (auth, items, loans, tasks, etc.)
    templates/           — HTML templates
    static/              — CSS, uploaded images, QR code PNGs
    utils/               — QR code generation, email sending


ADDING ITEMS
------------
Sign in as an admin and click "Add Item" from the Items page. Choose a
category — this determines whether the item is Loanable, a Tool, or a
Consumable, and shows the appropriate fields (quantity, stock level,
manufacturer, serial number, etc.).

Each item has a Documentation tab (Markdown) and a Code Examples tab for
storing pinouts, wiring diagrams, setup instructions, and sample code.


LAB SPACES (COLLECTIONS)
-------------------------
Items can be organized by lab space. Five spaces are created by default:
  - Automation Lab
  - MakerLab
  - Digital Scholarship Lab
  - Print Farm
  - Engineering Classroom

Filter by lab space using the tabs at the top of the Items page.


ADMIN vs. REGULAR USERS
------------------------
Regular users (any @<ALLOWED_DOMAIN> account) can:
  - Browse and search items
  - Scan QR codes to view item documentation
  - View active loans (read-only)

Admins can:
  - Add, edit, and delete items
  - Create and return loans
  - Manage maintenance schedules
  - Adjust consumable stock levels
  - Manage daily task checklists
  - View analytics

The first Google account to sign in receives admin rights automatically.
Additional admins can be promoted in the database directly, or via a future
admin management UI.


DEPLOYMENT
----------
For running beyond localhost, see SETUP.md for instructions on deploying
to Railway or Render (free tier available). The app supports PostgreSQL for
production — set DATABASE_URL to a postgres:// connection string in .env.


SUPPORT / RECREATION
--------------------
If you need to rebuild or move this app, SUMMARY.md contains a complete
technical guide covering every library, database model, design decision,
and deployment step.

================================================================================
