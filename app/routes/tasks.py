from datetime import datetime, timezone, date
from flask import (Blueprint, render_template, redirect, url_for, flash,
                   request, abort, jsonify)
from flask_login import login_required, current_user

from ..models import db, DailyTask, TaskCompletion

tasks_bp = Blueprint('tasks', __name__)

WEEKDAYS = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']


@tasks_bp.route('/')
@login_required
def list_tasks():
    now       = datetime.now(timezone.utc)
    today     = now.date()
    weekday   = today.weekday()
    day_of_m  = today.day

    # Which tasks are relevant today?
    all_tasks = DailyTask.query.filter_by(active=True).order_by(
        DailyTask.area, DailyTask.order_index, DailyTask.title).all()

    def is_due_today(t):
        if t.frequency == 'daily':
            return True
        if t.frequency == 'weekly' and t.day_of_week == weekday:
            return True
        if t.frequency == 'monthly' and t.day_of_month == day_of_m:
            return True
        return False

    today_tasks = [t for t in all_tasks if is_due_today(t)]

    # Which ones are completed today?
    start_of_day = datetime.combine(today, datetime.min.time()).replace(tzinfo=timezone.utc)
    completions_today = (TaskCompletion.query
                         .filter(TaskCompletion.completed_date >= start_of_day)
                         .all())
    completed_ids = {c.task_id for c in completions_today}

    areas = sorted({t.area or 'General' for t in today_tasks})

    return render_template('tasks/list.html',
                           today_tasks=today_tasks,
                           completed_ids=completed_ids,
                           areas=areas,
                           today=today,
                           weekday_name=WEEKDAYS[weekday])


@tasks_bp.route('/<int:task_id>/complete', methods=['POST'])
@login_required
def complete(task_id):
    task = DailyTask.query.get_or_404(task_id)
    comp = TaskCompletion(
        task_id         = task.id,
        completed_by_id = current_user.id,
        notes           = request.form.get('notes', ''),
    )
    db.session.add(comp)
    db.session.commit()
    flash(f'"{task.title}" marked complete!', 'success')
    return redirect(url_for('tasks.list_tasks'))


@tasks_bp.route('/manage')
@login_required
def manage():
    if not current_user.is_admin():
        abort(403)
    tasks = DailyTask.query.order_by(DailyTask.area, DailyTask.order_index).all()
    return render_template('tasks/manage.html', tasks=tasks, weekdays=WEEKDAYS)


@tasks_bp.route('/new', methods=['GET', 'POST'])
@login_required
def create():
    if not current_user.is_admin():
        abort(403)
    if request.method == 'POST':
        dow = request.form.get('day_of_week', '')
        dom = request.form.get('day_of_month', '')
        task = DailyTask(
            title       = request.form['title'],
            description = request.form.get('description', ''),
            area        = request.form.get('area', ''),
            frequency   = request.form.get('frequency', 'daily'),
            day_of_week = int(dow) if dow else None,
            day_of_month = int(dom) if dom else None,
            order_index = int(request.form.get('order_index', 0)),
        )
        db.session.add(task)
        db.session.commit()
        flash(f'Task "{task.title}" created.', 'success')
        return redirect(url_for('tasks.manage'))
    return render_template('tasks/form.html', task=None, weekdays=WEEKDAYS)


@tasks_bp.route('/<int:task_id>/edit', methods=['GET', 'POST'])
@login_required
def edit(task_id):
    if not current_user.is_admin():
        abort(403)
    task = DailyTask.query.get_or_404(task_id)
    if request.method == 'POST':
        dow = request.form.get('day_of_week', '')
        dom = request.form.get('day_of_month', '')
        task.title       = request.form['title']
        task.description = request.form.get('description', '')
        task.area        = request.form.get('area', '')
        task.frequency   = request.form.get('frequency', 'daily')
        task.day_of_week = int(dow) if dow else None
        task.day_of_month = int(dom) if dom else None
        task.order_index = int(request.form.get('order_index', 0))
        db.session.commit()
        flash(f'Task "{task.title}" updated.', 'success')
        return redirect(url_for('tasks.manage'))
    return render_template('tasks/form.html', task=task, weekdays=WEEKDAYS)


@tasks_bp.route('/<int:task_id>/delete', methods=['POST'])
@login_required
def delete(task_id):
    if not current_user.is_admin():
        abort(403)
    task = DailyTask.query.get_or_404(task_id)
    db.session.delete(task)
    db.session.commit()
    flash(f'Task "{task.title}" deleted.', 'warning')
    return redirect(url_for('tasks.manage'))
