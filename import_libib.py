"""
Libib CSV importer for the Makerspace Equipment Manager.

Usage (from Equipment Manager folder, venv active):
    python import_libib.py

Reads all library_*.csv files in the current directory and imports them.
- Constructs clean item names from title + creators fields
- Maps libib 'group' to ItemCategory
- Sets quantity from 'copies'
- Assigns everything to the 'Automation Lab' collection
- Updates quantities on items that already exist (from seed_demo.py)
- Skips true duplicates silently
"""

from __future__ import annotations
import os, sys, csv, re, glob

sys.path.insert(0, os.path.dirname(__file__))
from app import create_app
from app.models import db, Item, ItemCategory, Collection

app = create_app('development')

# ── Name-building helpers ──────────────────────────────────────────────────

def slugify(text):
    text = text.lower().strip()
    text = re.sub(r'[^\w\s-]', '', text)
    text = re.sub(r'[\s_-]+', '-', text)
    return text

def unique_slug(base, exclude_id=None):
    slug = slugify(base)
    n, candidate = 1, slug
    while True:
        q = Item.query.filter_by(slug=candidate)
        if exclude_id:
            q = q.filter(Item.id != exclude_id)
        if not q.first():
            return candidate
        candidate = f'{slug}-{n}'
        n += 1

# Parts of creators that are just repeating the title word-for-word
# or are obviously barcode/ISBN noise → treat as blank
NOISE = re.compile(
    r'^(unknown|n/?a|none|item|default|[0-9]{8,}|[A-Z]{2,3}[0-9]{6,})$',
    re.IGNORECASE,
)

def build_name(title: str, creators: str) -> str:
    """
    Combine libib title + creators into a clean item name.
    e.g. ("Arduino", "Uno") → "Arduino Uno"
         ("Batteries holder", "4 x 18650") → "Battery Holder 4×18650"
         ("Dust", "") → "Dust Sensor"
    """
    title    = title.strip()
    creators = creators.strip()

    # If creators is noise/blank or identical to title, drop it
    creators_words = set(creators.lower().split())
    title_words    = set(title.lower().split())
    if (not creators
            or NOISE.match(creators)
            or creators_words == title_words
            or creators_words.issubset(title_words)):
        creators = ''

    name = f'{title} {creators}'.strip() if creators else title

    # ── Cosmetic fixes ────────────────────────────────────────────────
    replacements = [
        (r'\bx\b',                     '×'),
        (r'Batteries holder',          'Battery Holder'),
        (r'Batteries Holder',          'Battery Holder'),
        (r'Motor Stepper\b',           'Stepper Motor'),
        (r'Printer Board\b',           'Printer Control Board'),
        (r'\bMirco\b',                 'Micro'),
        (r'\bReciever\b',              'Receiver'),
        (r'\bSheild\b',                'Shield'),
        (r'\bsheild\b',                'Shield'),
        (r'DC\\DC',                    'DC/DC'),
        (r'7-Sef\b',                   '7-Segment'),
        (r'14-Seg\b',                  '14-Segment'),
        (r'(?<!\w)Haptoc\b',           'Haptic'),
        (r'\bMega Servo\b',            'Mega Servo'),
        (r'\bBig Servo\b',             'Large Servo'),
        (r'\bBaby Stepper Motors\b',   'Baby Stepper Motor'),
    ]
    for pattern, repl in replacements:
        name = re.sub(pattern, repl, name, flags=re.IGNORECASE)

    return name.strip()


# ── Group → Category mapping ──────────────────────────────────────────────

GROUP_TO_CATEGORY = {
    'Actuation':      'Actuation',
    'Combo':          'Combo / Multi-Function',
    'Communication':  'Communication Modules',
    'Display':        'Displays',
    'Distance':       'Sensors',
    'Environment':    'Environment Sensors',
    'Human':          'Human Interface & Bio',
    'Interface':      'Interface & Shields',
    'Microcontroller':'Microcontrollers & SBCs',
    'Power':          'Power & Wiring',
    'Sound':          'Audio & Sound',
    'Vision':         'Cameras & Vision',
}

# ── Fuzzy match against existing items ───────────────────────────────────

def find_existing(name: str) -> Item | None:
    """
    Try to match an incoming item to an already-seeded item.
    Checks exact name match (case-insensitive) plus a set of known aliases.
    """
    # Exact case-insensitive match
    item = Item.query.filter(Item.name.ilike(name)).first()
    if item:
        return item

    # Alias map: libib-constructed name → seed_demo name
    aliases = {
        'arduino uno':                 'Arduino Uno R3',
        'arduino mega':                'Arduino Mega 2560',
        'arduino nano':                'Arduino Nano',
        'arduino pro micro':           'Arduino Pro Micro',
        'arduino digispark':           'Digispark (ATtiny85)',
        'digispark digispark':         'Digispark (ATtiny85)',
        'arduino espduino':            'ESPDuino (ESP8266 Arduino Shield)',
        'esp8266 esp8266':             'ESP8266 NodeMCU',
        'esp32 esp32':                 'ESP32 DevKit',
        'ultrasonic proximity':        'HC-SR04 Ultrasonic Sensor',
        'ultrasonic proximity hc-sr04':'HC-SR04 Ultrasonic Sensor',
        'infrared proximity e18-d80nk':'E18-D80NK Proximity Sensor',
        'infrared proximity gp2y0':    'GP2Y0A21YK0F IR Distance Sensor',
        'infrared proximity gp2y0a21yk0f': 'GP2Y0A21YK0F IR Distance Sensor',
        'time of flight vl6180x':      'VL6180X Time-of-Flight Sensor',
    }
    key = name.lower().strip()
    if key in aliases:
        return Item.query.filter(Item.name.ilike(aliases[key])).first()

    return None


# ══════════════════════════════════════════════════════════════════════════
# MAIN IMPORT
# ══════════════════════════════════════════════════════════════════════════

with app.app_context():

    # ── Apply SQLite migration for new column ─────────────────────────
    # db.create_all() adds new tables but not new columns on existing tables.
    # We run ALTER TABLE manually for the collection_id column.
    from sqlalchemy import text, inspect
    inspector = inspect(db.engine)
    existing_cols = [c['name'] for c in inspector.get_columns('items')]
    if 'collection_id' not in existing_cols:
        print('Migrating: adding collection_id column to items...')
        with db.engine.connect() as conn:
            conn.execute(text('ALTER TABLE items ADD COLUMN collection_id INTEGER REFERENCES collections(id)'))
            conn.commit()

    # Create any missing tables (e.g. collections)
    db.create_all()

    # ── Get/verify Automation Lab collection ──────────────────────────
    automation_lab = Collection.query.filter_by(name='Automation Lab').first()
    if not automation_lab:
        print('ERROR: Automation Lab collection not found. Run the app once first to seed collections.')
        sys.exit(1)

    # Assign all existing items to Automation Lab if not already assigned
    unassigned = Item.query.filter(Item.collection_id.is_(None)).all()
    for item in unassigned:
        item.collection_id = automation_lab.id
    if unassigned:
        db.session.commit()
        print(f'Assigned {len(unassigned)} existing items to Automation Lab.')

    # ── Load all CSVs ─────────────────────────────────────────────────
    csv_files = sorted(glob.glob(os.path.join(os.path.dirname(__file__), 'library_*.csv')))
    if not csv_files:
        print('No library_*.csv files found.')
        sys.exit(0)

    all_rows = []
    for fpath in csv_files:
        with open(fpath, newline='', encoding='utf-8-sig') as f:
            all_rows.extend(list(csv.DictReader(f)))
    print(f'Loaded {len(all_rows)} rows from {len(csv_files)} CSV file(s).\n')

    # ── Process rows ──────────────────────────────────────────────────
    added   = 0
    updated = 0
    skipped = 0

    for row in all_rows:
        raw_title    = row.get('title', '').strip()
        raw_creators = row.get('creators', '').strip()
        group        = row.get('group', '').strip()
        copies_str   = row.get('copies', '1').strip()
        notes        = row.get('notes', '').strip()

        if not raw_title:
            skipped += 1
            continue

        name     = build_name(raw_title, raw_creators)
        quantity = max(1, int(copies_str)) if copies_str.isdigit() else 1

        # ── Category lookup ───────────────────────────────────────────
        cat_name = GROUP_TO_CATEGORY.get(group, 'Microcontrollers & SBCs')
        category = ItemCategory.query.filter_by(name=cat_name).first()
        if not category:
            print(f'  ⚠  Unknown category for group "{group}", skipping: {name}')
            skipped += 1
            continue

        # ── Check for existing item ───────────────────────────────────
        existing = find_existing(name)

        if existing:
            # Update quantity and collection if not already set
            changed = False
            if existing.quantity_total != quantity:
                existing.quantity_total     = quantity
                existing.quantity_available = quantity
                changed = True
            if existing.collection_id is None:
                existing.collection_id = automation_lab.id
                changed = True
            if changed:
                print(f'  ↺  Updated: {existing.name} (qty={quantity})')
                updated += 1
            else:
                skipped += 1
            continue

        # ── Build notes / external URL ────────────────────────────────
        item_notes    = ''
        ext_docs_url  = ''
        if notes.startswith('http'):
            ext_docs_url = notes
        elif notes:
            item_notes = notes

        # ── Create new item ───────────────────────────────────────────
        item = Item(
            name               = name,
            slug               = unique_slug(name),
            description        = f'{raw_title} — {raw_creators}'.strip(' —') if raw_creators else raw_title,
            category_id        = category.id,
            item_type          = category.item_type,
            location           = 'Automation Lab',
            status             = 'available',
            quantity_total     = quantity,
            quantity_available = quantity,
            notes              = item_notes,
            external_docs_url  = ext_docs_url,
            collection_id      = automation_lab.id,
        )
        db.session.add(item)
        print(f'  ✓  Added [{group:15s}]  {name}  (×{quantity})')
        added += 1

    db.session.commit()

    print(f'\n{"─"*60}')
    print(f'Import complete.')
    print(f'  Added:   {added}')
    print(f'  Updated: {updated}')
    print(f'  Skipped: {skipped}')
    print(f'  Total items in DB: {Item.query.count()}')
