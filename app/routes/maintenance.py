from datetime import datetime, timezone, timedelta
from flask import (Blueprint, render_template, redirect, url_for, flash,
                   request, abort)
from flask_login import login_required, current_user

from ..models import db, MaintenanceSchedule, MaintenanceLog, Item

maintenance_bp = Blueprint('maintenance', __name__)


@maintenance_bp.route('/')
@login_required
def list_maintenance():
    now = datetime.now(timezone.utc)
    filter_by = request.args.get('filter', 'all')   # all | due | upcoming

    q = MaintenanceSchedule.query.filter_by(active=True)
    if filter_by == 'due':
        q = q.filter(MaintenanceSchedule.next_due <= now)
    elif filter_by == 'upcoming':
        q = q.filter(MaintenanceSchedule.next_due > now,
                     MaintenanceSchedule.next_due <= now + timedelta(days=30))

    schedules = q.order_by(MaintenanceSchedule.next_due.asc()).all()
    return render_template('maintenance/list.html',
                           schedules=schedules, now=now, filter_by=filter_by)


@maintenance_bp.route('/new', methods=['GET', 'POST'])
@login_required
def create():
    if not current_user.is_admin():
        abort(403)
    tools = Item.query.filter_by(item_type='tool').order_by(Item.name).all()

    if request.method == 'POST':
        item_id = int(request.form['item_id'])
        freq    = int(request.form.get('frequency_days', 30))
        sched   = MaintenanceSchedule(
            item_id        = item_id,
            title          = request.form['title'],
            description    = request.form.get('description', ''),
            frequency_days = freq,
            next_due       = datetime.now(timezone.utc) + timedelta(days=freq),
        )
        db.session.add(sched)
        db.session.commit()
        flash('Maintenance schedule created.', 'success')
        return redirect(url_for('maintenance.list_maintenance'))

    preselect = request.args.get('item_id', '')
    return render_template('maintenance/form.html', tools=tools,
                           sched=None, preselect=preselect)


@maintenance_bp.route('/<int:sched_id>/edit', methods=['GET', 'POST'])
@login_required
def edit(sched_id):
    if not current_user.is_admin():
        abort(403)
    sched = MaintenanceSchedule.query.get_or_404(sched_id)
    tools = Item.query.filter_by(item_type='tool').order_by(Item.name).all()

    if request.method == 'POST':
        sched.title          = request.form['title']
        sched.description    = request.form.get('description', '')
        sched.frequency_days = int(request.form.get('frequency_days', 30))
        due_str = request.form.get('next_due', '')
        if due_str:
            try:
                sched.next_due = datetime.strptime(due_str, '%Y-%m-%d').replace(tzinfo=timezone.utc)
            except ValueError:
                pass
        db.session.commit()
        flash('Maintenance schedule updated.', 'success')
        return redirect(url_for('maintenance.list_maintenance'))

    return render_template('maintenance/form.html', tools=tools, sched=sched)


@maintenance_bp.route('/<int:sched_id>/complete', methods=['POST'])
@login_required
def complete(sched_id):
    sched = MaintenanceSchedule.query.get_or_404(sched_id)
    now   = datetime.now(timezone.utc)

    log = MaintenanceLog(
        schedule_id     = sched.id,
        performed_by_id = current_user.id,
        performed_date  = now,
        notes           = request.form.get('notes', ''),
    )
    sched.last_performed = now
    sched.next_due       = now + timedelta(days=sched.frequency_days)

    db.session.add(log)
    db.session.commit()
    flash(f'"{sched.title}" marked complete. Next due: {sched.next_due.strftime("%b %d, %Y")}.', 'success')
    return redirect(url_for('maintenance.list_maintenance'))


@maintenance_bp.route('/<int:sched_id>/delete', methods=['POST'])
@login_required
def delete(sched_id):
    if not current_user.is_admin():
        abort(403)
    sched = MaintenanceSchedule.query.get_or_404(sched_id)
    db.session.delete(sched)
    db.session.commit()
    flash('Maintenance schedule deleted.', 'warning')
    return redirect(url_for('maintenance.list_maintenance'))


@maintenance_bp.route('/log')
@login_required
def log():
    logs = (MaintenanceLog.query
            .order_by(MaintenanceLog.performed_date.desc())
            .limit(100).all())
    return render_template('maintenance/log.html', logs=logs)
