import os
from flask import Flask
from flask_login import LoginManager
from flask_mail import Mail
from authlib.integrations.flask_client import OAuth

from .models import db, User
from config import config_map

login_manager = LoginManager()
mail = Mail()
oauth = OAuth()


def create_app(env=None):
    app = Flask(__name__, template_folder='templates', static_folder='static')

    # ── Config ───────────────────────────────────────────────────────
    env = env or os.environ.get('FLASK_ENV', 'development')
    app.config.from_object(config_map.get(env, config_map['default']))

    # Ensure upload/QR dirs exist
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    os.makedirs(app.config['QR_FOLDER'], exist_ok=True)

    # ── Extensions ───────────────────────────────────────────────────
    db.init_app(app)
    login_manager.init_app(app)
    mail.init_app(app)
    oauth.init_app(app)

    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Please sign in to continue.'
    login_manager.login_message_category = 'info'

    # ── Google OAuth registration ─────────────────────────────────────
    oauth.register(
        name='google',
        client_id=app.config['GOOGLE_CLIENT_ID'],
        client_secret=app.config['GOOGLE_CLIENT_SECRET'],
        server_metadata_url='https://accounts.google.com/.well-known/openid-configuration',
        client_kwargs={'scope': 'openid email profile'},
    )

    # ── Blueprints ────────────────────────────────────────────────────
    from .routes.auth        import auth_bp
    from .routes.main        import main_bp
    from .routes.items       import items_bp
    from .routes.loans       import loans_bp
    from .routes.maintenance import maintenance_bp
    from .routes.tasks       import tasks_bp
    from .routes.consumables import consumables_bp
    from .routes.analytics   import analytics_bp
    from .routes.api         import api_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(main_bp)
    app.register_blueprint(items_bp,       url_prefix='/items')
    app.register_blueprint(loans_bp,       url_prefix='/loans')
    app.register_blueprint(maintenance_bp, url_prefix='/maintenance')
    app.register_blueprint(tasks_bp,       url_prefix='/tasks')
    app.register_blueprint(consumables_bp, url_prefix='/consumables')
    app.register_blueprint(analytics_bp,   url_prefix='/analytics')
    app.register_blueprint(api_bp,         url_prefix='/api')

    # ── DB init ───────────────────────────────────────────────────────
    with app.app_context():
        db.create_all()
        _run_migrations()
        _seed_defaults(app)

    # ── Jinja globals ─────────────────────────────────────────────────
    app.jinja_env.globals['makerspace_name'] = app.config.get('MAKERSPACE_NAME', 'Makerspace')

    # ── Jinja filters ─────────────────────────────────────────────────
    import markdown as md
    import bleach
    ALLOWED_TAGS = list(bleach.sanitizer.ALLOWED_TAGS) + [
        'p', 'pre', 'code', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6',
        'table', 'thead', 'tbody', 'tr', 'th', 'td',
        'ul', 'ol', 'li', 'blockquote', 'hr', 'br', 'img',
        'strong', 'em', 'del', 'span', 'div',
    ]
    ALLOWED_ATTRS = {**bleach.sanitizer.ALLOWED_ATTRIBUTES, 'img': ['src', 'alt'], '*': ['class']}

    @app.template_filter('markdown')
    def render_markdown(text):
        if not text:
            return ''
        html = md.markdown(text, extensions=['tables', 'fenced_code', 'nl2br'])
        return bleach.clean(html, tags=ALLOWED_TAGS, attributes=ALLOWED_ATTRS)

    return app


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


def _run_migrations():
    """Apply any schema changes that db.create_all() won't handle (new columns on existing tables)."""
    from sqlalchemy import inspect, text
    inspector = inspect(db.engine)

    item_cols = [c['name'] for c in inspector.get_columns('items')]

    # items.collection_id — added when Collections feature was introduced
    if 'collection_id' not in item_cols:
        db.session.execute(text(
            'ALTER TABLE items ADD COLUMN collection_id INTEGER REFERENCES collections(id)'
        ))
        db.session.commit()

    # items.wiring_data — added for visual wiring diagrams
    if 'wiring_data' not in item_cols:
        db.session.execute(text('ALTER TABLE items ADD COLUMN wiring_data TEXT'))
        db.session.commit()


def _seed_defaults(app):
    """Create default categories and collections if the database is fresh."""
    from .models import ItemCategory, Collection

    # ── Collections (lab spaces) ──────────────────────────────────────
    lab_spaces = [
        Collection(name='Automation Lab',        icon='cpu',           color='#0d6efd', order_index=0,
                   description='Main robotics and automation lab with sensors, MCUs, and actuators.'),
        Collection(name='MakerLab',              icon='tools',         color='#198754', order_index=1,
                   description='General-purpose making and fabrication space.'),
        Collection(name='Digital Scholarship Lab', icon='laptop',      color='#6f42c1', order_index=2,
                   description='Digital humanities and research computing lab.'),
        Collection(name='Print Farm',            icon='printer',       color='#fd7e14', order_index=3,
                   description='3D printing farm and related equipment.'),
        Collection(name='Engineering Classroom', icon='mortarboard',  color='#dc3545', order_index=4,
                   description='Classroom equipment for engineering coursework.'),
    ]
    for lab in lab_spaces:
        if not Collection.query.filter_by(name=lab.name).first():
            db.session.add(lab)
    db.session.commit()

    if ItemCategory.query.count() == 0:
        defaults = [
            # Loanable
            ItemCategory(name='Microcontrollers & SBCs', item_type='loanable', icon='cpu', color='#0d6efd'),
            ItemCategory(name='Sensors',                 item_type='loanable', icon='thermometer-half', color='#198754'),
            ItemCategory(name='Actuators',               item_type='loanable', icon='gear', color='#fd7e14'),
            ItemCategory(name='Displays',                item_type='loanable', icon='display', color='#6f42c1'),
            ItemCategory(name='Robotic Platforms',       item_type='loanable', icon='robot', color='#dc3545'),
            ItemCategory(name='Communication Modules',   item_type='loanable', icon='broadcast', color='#20c997'),
            ItemCategory(name='Power & Wiring',          item_type='loanable', icon='lightning-charge', color='#ffc107'),
            ItemCategory(name='Cameras & Vision',        item_type='loanable', icon='camera', color='#0dcaf0'),
            # Tools
            ItemCategory(name='Laser & CNC',    item_type='tool', icon='scissors', color='#dc3545'),
            ItemCategory(name='3D Printers',    item_type='tool', icon='printer', color='#fd7e14'),
            ItemCategory(name='Hand Tools',     item_type='tool', icon='tools', color='#6c757d'),
            ItemCategory(name='Power Tools',    item_type='tool', icon='lightning', color='#ffc107'),
            ItemCategory(name='Soldering',      item_type='tool', icon='fire', color='#d63384'),
            ItemCategory(name='Measurement',    item_type='tool', icon='rulers', color='#0d6efd'),
            # Consumables
            ItemCategory(name='Fasteners',      item_type='consumable', icon='paperclip', color='#6c757d'),
            ItemCategory(name='Drill Bits',     item_type='consumable', icon='circle', color='#495057'),
            ItemCategory(name='3D Print Filament', item_type='consumable', icon='box', color='#fd7e14'),
            ItemCategory(name='Laser Materials', item_type='consumable', icon='square', color='#dc3545'),
            ItemCategory(name='Electronic Components', item_type='consumable', icon='cpu', color='#198754'),
            ItemCategory(name='Adhesives & Finishes', item_type='consumable', icon='droplet', color='#0dcaf0'),
            # Libib group-derived categories
            ItemCategory(name='Actuation',            item_type='loanable', icon='gear-wide-connected', color='#e63946'),
            ItemCategory(name='Environment Sensors',  item_type='loanable', icon='cloud-sun',           color='#2a9d8f'),
            ItemCategory(name='Human Interface & Bio',item_type='loanable', icon='person-arms-up',      color='#e9c46a'),
            ItemCategory(name='Interface & Shields',  item_type='loanable', icon='motherboard',         color='#457b9d'),
            ItemCategory(name='Audio & Sound',        item_type='loanable', icon='speaker',             color='#9b5de5'),
            ItemCategory(name='Combo / Multi-Function',item_type='loanable',icon='grid-1x2',            color='#f4a261'),
        ]
        db.session.add_all(defaults)
        db.session.commit()
