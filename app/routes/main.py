from datetime import datetime, timezone, timedelta
from flask import Blueprint, render_template, current_app
from flask_login import login_required, current_user

from ..models import db, Item, Loan, MaintenanceSchedule, DailyTask, TaskCompletion, User

main_bp = Blueprint('main', __name__)


@main_bp.route('/')
@login_required
def dashboard():
    now = datetime.now(timezone.utc)
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)

    # ── Stats ─────────────────────────────────────────────────────────
    active_loans   = Loan.query.filter_by(status='active').count()
    overdue_loans  = Loan.query.filter(
        Loan.status == 'active',
        Loan.due_date < now,
        Loan.return_date.is_(None)
    ).count()
    due_today = Loan.query.filter(
        Loan.status == 'active',
        Loan.due_date >= today_start,
        Loan.due_date < today_start + timedelta(days=1),
        Loan.return_date.is_(None)
    ).count()
    low_stock = Item.query.filter(
        Item.item_type == 'consumable',
        Item.stock_quantity <= Item.min_quantity
    ).count()

    # ── Maintenance due ───────────────────────────────────────────────
    maintenance_due = MaintenanceSchedule.query.filter(
        MaintenanceSchedule.active == True,
        MaintenanceSchedule.next_due <= now
    ).count()

    # ── Tasks completed today ─────────────────────────────────────────
    tasks_today_total = DailyTask.query.filter_by(active=True, frequency='daily').count()
    tasks_today_done  = TaskCompletion.query.filter(
        TaskCompletion.completed_date >= today_start
    ).count()

    # ── Recent activity ───────────────────────────────────────────────
    recent_loans = (Loan.query
                    .order_by(Loan.loan_date.desc())
                    .limit(8).all())

    # ── Overdue list ──────────────────────────────────────────────────
    overdue_list = (Loan.query
                    .filter(Loan.status == 'active',
                            Loan.due_date < now,
                            Loan.return_date.is_(None))
                    .order_by(Loan.due_date.asc())
                    .limit(5).all())

    # ── Due soon (next 3 days) ────────────────────────────────────────
    due_soon = (Loan.query
                .filter(Loan.status == 'active',
                        Loan.due_date >= now,
                        Loan.due_date < now + timedelta(days=3),
                        Loan.return_date.is_(None))
                .order_by(Loan.due_date.asc())
                .limit(5).all())

    # ── Maintenance upcoming ──────────────────────────────────────────
    maint_due_list = (MaintenanceSchedule.query
                      .filter(MaintenanceSchedule.active == True,
                              MaintenanceSchedule.next_due <= now + timedelta(days=7))
                      .order_by(MaintenanceSchedule.next_due.asc())
                      .limit(5).all())

    return render_template('dashboard.html',
        active_loans=active_loans,
        overdue_loans=overdue_loans,
        due_today=due_today,
        low_stock=low_stock,
        maintenance_due=maintenance_due,
        tasks_today_total=tasks_today_total,
        tasks_today_done=tasks_today_done,
        recent_loans=recent_loans,
        overdue_list=overdue_list,
        due_soon=due_soon,
        maint_due_list=maint_due_list,
        now=now,
    )


@main_bp.route('/users')
@login_required
def users():
    if not current_user.is_admin():
        from flask import abort
        abort(403)
    all_users = User.query.order_by(User.name).all()
    return render_template('users.html', users=all_users)


@main_bp.route('/users/<int:uid>/toggle-role', methods=['POST'])
@login_required
def toggle_role(uid):
    if not current_user.is_admin():
        from flask import abort
        abort(403)
    from flask import redirect, url_for, flash
    user = User.query.get_or_404(uid)
    if user.id == current_user.id:
        flash("You can't change your own role.", 'warning')
        return redirect(url_for('main.users'))
    user.role = 'student' if user.role == 'admin' else 'admin'
    db.session.commit()
    flash(f'{user.name} is now {user.role}.', 'success')
    return redirect(url_for('main.users'))
