from datetime import datetime, timezone, timedelta
from flask import (Blueprint, render_template, redirect, url_for, flash,
                   request, abort, current_app)
from flask_login import login_required, current_user
from sqlalchemy import or_

from ..models import db, Loan, Item, User
from ..utils.email import send_loan_email, send_return_email

loans_bp = Blueprint('loans', __name__)


# ─────────────────────────────────────────────
# LIST
# ─────────────────────────────────────────────
@loans_bp.route('/')
@login_required
def list_loans():
    status  = request.args.get('status', 'active')
    search  = request.args.get('q', '').strip()
    user_id = request.args.get('user_id', '')

    # Students can only see their own loans
    if not current_user.is_admin():
        user_id = str(current_user.id)

    q = Loan.query
    if status == 'active':
        q = q.filter(Loan.status == 'active', Loan.return_date.is_(None))
    elif status == 'overdue':
        now = datetime.now(timezone.utc)
        q = q.filter(Loan.status == 'active',
                     Loan.due_date < now,
                     Loan.return_date.is_(None))
    elif status == 'returned':
        q = q.filter(Loan.return_date.isnot(None))
    elif status == 'all':
        pass

    if user_id:
        q = q.filter(Loan.user_id == int(user_id))

    if search:
        q = q.join(Item).join(User).filter(
            or_(Item.name.ilike(f'%{search}%'),
                User.name.ilike(f'%{search}%'),
                User.email.ilike(f'%{search}%'))
        )

    loans = q.order_by(Loan.loan_date.desc()).all()
    users = User.query.order_by(User.name).all() if current_user.is_admin() else []

    now = datetime.now(timezone.utc)
    return render_template('loans/list.html',
                           loans=loans, status=status, search=search,
                           users=users, user_id=user_id, now=now)


# ─────────────────────────────────────────────
# CREATE LOAN
# ─────────────────────────────────────────────
@loans_bp.route('/new', methods=['GET', 'POST'])
@login_required
def create():
    if not current_user.is_admin():
        abort(403)

    items = (Item.query
             .filter_by(item_type='loanable')
             .filter(Item.quantity_available > 0)
             .order_by(Item.name).all())
    users = User.query.order_by(User.name).all()
    default_days = current_app.config.get('LOAN_DEFAULT_DAYS', 7)

    if request.method == 'POST':
        item = Item.query.get_or_404(request.form['item_id'])
        user = User.query.get_or_404(request.form['user_id'])
        qty  = int(request.form.get('quantity', 1))

        if qty > item.quantity_available:
            flash(f'Only {item.quantity_available} unit(s) available.', 'danger')
            return redirect(url_for('loans.create'))

        due_str = request.form.get('due_date', '')
        due_date = None
        if due_str:
            try:
                due_date = datetime.strptime(due_str, '%Y-%m-%d').replace(tzinfo=timezone.utc)
            except ValueError:
                pass
        if not due_date:
            due_date = datetime.now(timezone.utc) + timedelta(days=default_days)

        loan = Loan(
            item_id  = item.id,
            user_id  = user.id,
            quantity = qty,
            due_date = due_date,
            notes    = request.form.get('notes', ''),
        )
        item.quantity_available -= qty
        if item.quantity_available == 0:
            item.status = 'loaned'

        db.session.add(loan)
        db.session.commit()

        # Email notification
        try:
            send_loan_email(loan)
        except Exception as e:
            current_app.logger.warning(f'Email failed: {e}')

        flash(f'Loan created for {user.name} — {item.name} (x{qty}).', 'success')
        return redirect(url_for('loans.list_loans'))

    # Pre-select item from query param
    preselect_item = request.args.get('item_id', '')
    return render_template('loans/form.html',
                           items=items, users=users,
                           default_days=default_days,
                           preselect_item=preselect_item)


# ─────────────────────────────────────────────
# RETURN
# ─────────────────────────────────────────────
@loans_bp.route('/<int:loan_id>/return', methods=['POST'])
@login_required
def return_loan(loan_id):
    if not current_user.is_admin():
        abort(403)
    loan = Loan.query.get_or_404(loan_id)
    if loan.return_date:
        flash('This loan was already returned.', 'info')
        return redirect(url_for('loans.list_loans'))

    loan.return_date = datetime.now(timezone.utc)
    loan.status      = 'returned'
    loan.item.quantity_available += loan.quantity
    if loan.item.quantity_available > 0:
        loan.item.status = 'available'

    db.session.commit()

    try:
        send_return_email(loan)
    except Exception as e:
        current_app.logger.warning(f'Email failed: {e}')

    flash(f'{loan.item.name} returned by {loan.user.name}.', 'success')
    return redirect(url_for('loans.list_loans'))


# ─────────────────────────────────────────────
# MARK LOST
# ─────────────────────────────────────────────
@loans_bp.route('/<int:loan_id>/lost', methods=['POST'])
@login_required
def mark_lost(loan_id):
    if not current_user.is_admin():
        abort(403)
    loan = Loan.query.get_or_404(loan_id)
    loan.status = 'lost'
    loan.item.quantity_total = max(0, loan.item.quantity_total - loan.quantity)
    db.session.commit()
    flash(f'{loan.item.name} marked as lost.', 'warning')
    return redirect(url_for('loans.list_loans'))


# ─────────────────────────────────────────────
# EXTEND DUE DATE
# ─────────────────────────────────────────────
@loans_bp.route('/<int:loan_id>/extend', methods=['POST'])
@login_required
def extend_loan(loan_id):
    if not current_user.is_admin():
        abort(403)
    loan = Loan.query.get_or_404(loan_id)
    days = int(request.form.get('days', 7))
    if loan.due_date:
        base = loan.due_date.replace(tzinfo=timezone.utc)
    else:
        base = datetime.now(timezone.utc)
    loan.due_date = base + timedelta(days=days)
    loan.reminder_sent = False
    db.session.commit()
    flash(f'Due date extended by {days} day(s).', 'success')
    return redirect(url_for('loans.list_loans'))


# ─────────────────────────────────────────────
# SEND REMINDER (manual)
# ─────────────────────────────────────────────
@loans_bp.route('/<int:loan_id>/remind', methods=['POST'])
@login_required
def send_reminder(loan_id):
    if not current_user.is_admin():
        abort(403)
    loan = Loan.query.get_or_404(loan_id)
    try:
        from ..utils.email import send_reminder_email
        send_reminder_email(loan)
        flash(f'Reminder sent to {loan.user.email}.', 'success')
    except Exception as e:
        flash(f'Failed to send reminder: {e}', 'danger')
    return redirect(url_for('loans.list_loans'))
