from datetime import datetime, timezone, timedelta
from collections import defaultdict
from flask import Blueprint, render_template, jsonify, request
from flask_login import login_required, current_user
from sqlalchemy import func

from ..models import db, Loan, Item, User, ItemCategory

analytics_bp = Blueprint('analytics', __name__)


@analytics_bp.route('/')
@login_required
def index():
    now = datetime.now(timezone.utc)
    thirty_ago = now - timedelta(days=30)
    ninety_ago = now - timedelta(days=90)

    # ── Loan volume (last 30 days by day) ─────────────────────────────
    daily_loans = (db.session.query(
            func.date(Loan.loan_date).label('day'),
            func.count(Loan.id).label('cnt'))
        .filter(Loan.loan_date >= thirty_ago)
        .group_by(func.date(Loan.loan_date))
        .order_by('day')
        .all())

    # ── Top borrowed items (last 90 days) ─────────────────────────────
    top_items = (db.session.query(Item.name, func.count(Loan.id).label('cnt'))
        .join(Loan, Loan.item_id == Item.id)
        .filter(Loan.loan_date >= ninety_ago)
        .group_by(Item.id)
        .order_by(func.count(Loan.id).desc())
        .limit(10).all())

    # ── Most active borrowers (last 90 days) ─────────────────────────
    top_users = (db.session.query(User.name, func.count(Loan.id).label('cnt'))
        .join(Loan, Loan.user_id == User.id)
        .filter(Loan.loan_date >= ninety_ago)
        .group_by(User.id)
        .order_by(func.count(Loan.id).desc())
        .limit(10).all())

    # ── Overdue rate ──────────────────────────────────────────────────
    total_closed   = Loan.query.filter(Loan.return_date.isnot(None)).count()
    late_returns   = Loan.query.filter(
        Loan.return_date.isnot(None),
        Loan.return_date > Loan.due_date).count()
    overdue_rate   = round(late_returns / total_closed * 100, 1) if total_closed else 0

    # ── Average loan duration (days) ─────────────────────────────────
    closed_loans = Loan.query.filter(Loan.return_date.isnot(None)).all()
    if closed_loans:
        durations = []
        for l in closed_loans:
            rd = l.return_date.replace(tzinfo=timezone.utc) if l.return_date.tzinfo is None else l.return_date
            ld = l.loan_date.replace(tzinfo=timezone.utc) if l.loan_date.tzinfo is None else l.loan_date
            durations.append((rd - ld).days)
        avg_duration = round(sum(durations) / len(durations), 1)
    else:
        avg_duration = 0

    # ── Category breakdown ────────────────────────────────────────────
    cat_stats = (db.session.query(ItemCategory.name, func.count(Loan.id).label('cnt'))
        .join(Item, Item.category_id == ItemCategory.id)
        .join(Loan, Loan.item_id == Item.id)
        .filter(Loan.loan_date >= ninety_ago)
        .group_by(ItemCategory.id)
        .order_by(func.count(Loan.id).desc())
        .all())

    # Totals
    total_items   = Item.query.filter_by(item_type='loanable').count()
    total_loans   = Loan.query.count()
    active_loans  = Loan.query.filter_by(status='active').count()
    total_users   = User.query.count()

    return render_template('analytics/index.html',
        daily_loans=daily_loans,
        top_items=top_items,
        top_users=top_users,
        overdue_rate=overdue_rate,
        avg_duration=avg_duration,
        cat_stats=cat_stats,
        total_items=total_items,
        total_loans=total_loans,
        active_loans=active_loans,
        total_users=total_users,
        now=now,
    )


@analytics_bp.route('/data/daily')
@login_required
def daily_data():
    """JSON endpoint for Chart.js — last N days of loan activity."""
    days = int(request.args.get('days', 30))
    cutoff = datetime.now(timezone.utc) - timedelta(days=days)
    rows = (db.session.query(
                func.date(Loan.loan_date).label('day'),
                func.count(Loan.id).label('cnt'))
            .filter(Loan.loan_date >= cutoff)
            .group_by(func.date(Loan.loan_date))
            .order_by('day')
            .all())
    return jsonify([{'date': str(r.day), 'count': r.cnt} for r in rows])
