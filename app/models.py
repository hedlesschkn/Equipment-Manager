from datetime import datetime, timezone
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin

db = SQLAlchemy()

# ─────────────────────────────────────────────
# COLLECTIONS  (lab spaces)
# ─────────────────────────────────────────────
class Collection(db.Model):
    __tablename__ = 'collections'
    id          = db.Column(db.Integer, primary_key=True)
    name        = db.Column(db.String(128), unique=True, nullable=False)
    description = db.Column(db.Text, nullable=True)
    icon        = db.Column(db.String(64), default='building')
    color       = db.Column(db.String(16), default='#6c757d')
    order_index = db.Column(db.Integer, default=0)

    items = db.relationship('Item', back_populates='collection', lazy='dynamic')

    def __repr__(self):
        return f'<Collection {self.name}>'


# ─────────────────────────────────────────────
# USERS
# ─────────────────────────────────────────────
class User(UserMixin, db.Model):
    __tablename__ = 'users'
    id            = db.Column(db.Integer, primary_key=True)
    google_id     = db.Column(db.String(128), unique=True, nullable=True)
    email         = db.Column(db.String(256), unique=True, nullable=False)
    name          = db.Column(db.String(256), nullable=False)
    avatar_url    = db.Column(db.String(512), nullable=True)
    role          = db.Column(db.String(16), default='student')   # 'admin' | 'student'
    created_at    = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    active        = db.Column(db.Boolean, default=True)

    loans         = db.relationship('Loan', back_populates='user', lazy='dynamic')
    task_completions = db.relationship('TaskCompletion', back_populates='user', lazy='dynamic')
    maintenance_logs = db.relationship('MaintenanceLog', back_populates='performed_by', lazy='dynamic')

    def is_admin(self):
        return self.role == 'admin'

    def __repr__(self):
        return f'<User {self.email}>'


# ─────────────────────────────────────────────
# ITEM CATEGORIES
# ─────────────────────────────────────────────
class ItemCategory(db.Model):
    __tablename__ = 'item_categories'
    id          = db.Column(db.Integer, primary_key=True)
    name        = db.Column(db.String(128), nullable=False)
    item_type   = db.Column(db.String(32), nullable=False)   # 'loanable' | 'tool' | 'consumable'
    description = db.Column(db.Text, nullable=True)
    icon        = db.Column(db.String(64), default='box')    # Bootstrap icon name
    color       = db.Column(db.String(16), default='#6c757d')

    items       = db.relationship('Item', back_populates='category', lazy='dynamic')

    def __repr__(self):
        return f'<Category {self.name}>'


# ─────────────────────────────────────────────
# ITEMS  (unified model for all three types)
# ─────────────────────────────────────────────
class Item(db.Model):
    __tablename__ = 'items'
    id              = db.Column(db.Integer, primary_key=True)
    name            = db.Column(db.String(256), nullable=False)
    slug            = db.Column(db.String(256), unique=True, nullable=False)
    description     = db.Column(db.Text, nullable=True)
    category_id     = db.Column(db.Integer, db.ForeignKey('item_categories.id'), nullable=False)
    item_type       = db.Column(db.String(32), nullable=False)   # mirrors category type for quick filter
    location        = db.Column(db.String(256), nullable=True)
    status          = db.Column(db.String(32), default='available')   # available|loaned|maintenance|retired
    image_url       = db.Column(db.String(512), nullable=True)
    notes           = db.Column(db.Text, nullable=True)
    documentation   = db.Column(db.Text, nullable=True)   # Markdown
    code_examples   = db.Column(db.Text, nullable=True)   # Markdown with ## Platform sections
    wiring_data     = db.Column(db.Text, nullable=True)   # JSON: {"Arduino":[{from,to,color,note},...], ...}
    external_docs_url = db.Column(db.String(512), nullable=True)
    qr_code_path    = db.Column(db.String(512), nullable=True)
    collection_id   = db.Column(db.Integer, db.ForeignKey('collections.id'), nullable=True)
    created_at      = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at      = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc),
                                onupdate=lambda: datetime.now(timezone.utc))

    # Loanable: total stock / available stock
    quantity_total     = db.Column(db.Integer, default=1)
    quantity_available = db.Column(db.Integer, default=1)

    # Consumable: current stock, min stock, unit
    stock_quantity  = db.Column(db.Float, default=0)
    min_quantity    = db.Column(db.Float, default=0)
    unit            = db.Column(db.String(32), nullable=True)

    # Tool / equipment: manufacturer, model, serial
    manufacturer    = db.Column(db.String(128), nullable=True)
    model_number    = db.Column(db.String(128), nullable=True)
    serial_number   = db.Column(db.String(128), nullable=True)
    purchase_date   = db.Column(db.Date, nullable=True)

    # Relationships
    category        = db.relationship('ItemCategory', back_populates='items')
    collection      = db.relationship('Collection', back_populates='items')
    loans           = db.relationship('Loan', back_populates='item', lazy='dynamic')
    maintenance_schedules = db.relationship('MaintenanceSchedule', back_populates='item', lazy='dynamic')
    tags            = db.relationship('ItemTag', back_populates='item', lazy='dynamic', cascade='all, delete-orphan')

    @property
    def is_low_stock(self):
        if self.item_type == 'consumable':
            return self.stock_quantity <= self.min_quantity
        return False

    @property
    def active_loans(self):
        return self.loans.filter(Loan.return_date.is_(None)).all()

    def __repr__(self):
        return f'<Item {self.name}>'


class ItemTag(db.Model):
    __tablename__ = 'item_tags'
    id      = db.Column(db.Integer, primary_key=True)
    item_id = db.Column(db.Integer, db.ForeignKey('items.id'), nullable=False)
    tag     = db.Column(db.String(64), nullable=False)
    item    = db.relationship('Item', back_populates='tags')


# ─────────────────────────────────────────────
# LOANS
# ─────────────────────────────────────────────
class Loan(db.Model):
    __tablename__ = 'loans'
    id          = db.Column(db.Integer, primary_key=True)
    item_id     = db.Column(db.Integer, db.ForeignKey('items.id'), nullable=False)
    user_id     = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    quantity    = db.Column(db.Integer, default=1)
    loan_date   = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    due_date    = db.Column(db.DateTime, nullable=True)
    return_date = db.Column(db.DateTime, nullable=True)
    status      = db.Column(db.String(16), default='active')   # active|returned|overdue|lost
    notes       = db.Column(db.Text, nullable=True)
    reminder_sent = db.Column(db.Boolean, default=False)
    overdue_sent  = db.Column(db.Boolean, default=False)

    item = db.relationship('Item', back_populates='loans')
    user = db.relationship('User', back_populates='loans')

    @property
    def is_overdue(self):
        if self.return_date:
            return False
        if self.due_date and datetime.now(timezone.utc) > self.due_date.replace(tzinfo=timezone.utc):
            return True
        return False

    def __repr__(self):
        return f'<Loan item={self.item_id} user={self.user_id}>'


# ─────────────────────────────────────────────
# MAINTENANCE
# ─────────────────────────────────────────────
class MaintenanceSchedule(db.Model):
    __tablename__ = 'maintenance_schedules'
    id              = db.Column(db.Integer, primary_key=True)
    item_id         = db.Column(db.Integer, db.ForeignKey('items.id'), nullable=False)
    title           = db.Column(db.String(256), nullable=False)
    description     = db.Column(db.Text, nullable=True)
    frequency_days  = db.Column(db.Integer, nullable=False, default=30)
    last_performed  = db.Column(db.DateTime, nullable=True)
    next_due        = db.Column(db.DateTime, nullable=True)
    active          = db.Column(db.Boolean, default=True)

    item = db.relationship('Item', back_populates='maintenance_schedules')
    logs = db.relationship('MaintenanceLog', back_populates='schedule', lazy='dynamic',
                           cascade='all, delete-orphan')

    @property
    def is_due(self):
        if not self.next_due:
            return True
        return datetime.now(timezone.utc) >= self.next_due.replace(tzinfo=timezone.utc)

    def __repr__(self):
        return f'<MaintenanceSchedule {self.title}>'


class MaintenanceLog(db.Model):
    __tablename__ = 'maintenance_logs'
    id               = db.Column(db.Integer, primary_key=True)
    schedule_id      = db.Column(db.Integer, db.ForeignKey('maintenance_schedules.id'), nullable=False)
    performed_by_id  = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    performed_date   = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    notes            = db.Column(db.Text, nullable=True)

    schedule     = db.relationship('MaintenanceSchedule', back_populates='logs')
    performed_by = db.relationship('User', back_populates='maintenance_logs')


# ─────────────────────────────────────────────
# DAILY TASKS
# ─────────────────────────────────────────────
class DailyTask(db.Model):
    __tablename__ = 'daily_tasks'
    id          = db.Column(db.Integer, primary_key=True)
    title       = db.Column(db.String(256), nullable=False)
    description = db.Column(db.Text, nullable=True)
    area        = db.Column(db.String(128), nullable=True)
    frequency   = db.Column(db.String(16), default='daily')   # daily|weekly|monthly
    day_of_week = db.Column(db.Integer, nullable=True)         # 0=Mon … 6=Sun
    day_of_month = db.Column(db.Integer, nullable=True)
    active      = db.Column(db.Boolean, default=True)
    order_index = db.Column(db.Integer, default=0)

    completions = db.relationship('TaskCompletion', back_populates='task', lazy='dynamic',
                                  cascade='all, delete-orphan')

    def __repr__(self):
        return f'<DailyTask {self.title}>'


class TaskCompletion(db.Model):
    __tablename__ = 'task_completions'
    id               = db.Column(db.Integer, primary_key=True)
    task_id          = db.Column(db.Integer, db.ForeignKey('daily_tasks.id'), nullable=False)
    completed_by_id  = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    completed_date   = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    notes            = db.Column(db.Text, nullable=True)

    task         = db.relationship('DailyTask', back_populates='completions')
    user         = db.relationship('User', back_populates='task_completions')
