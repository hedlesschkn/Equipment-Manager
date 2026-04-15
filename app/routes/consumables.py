from flask import (Blueprint, render_template, redirect, url_for, flash,
                   request, abort)
from flask_login import login_required, current_user

from ..models import db, Item, ItemCategory

consumables_bp = Blueprint('consumables', __name__)


@consumables_bp.route('/')
@login_required
def list_consumables():
    filter_by = request.args.get('filter', 'all')   # all | low
    search    = request.args.get('q', '').strip()
    cat_id    = request.args.get('category', '')

    q = Item.query.filter_by(item_type='consumable')
    if filter_by == 'low':
        q = q.filter(Item.stock_quantity <= Item.min_quantity)
    if cat_id:
        q = q.filter_by(category_id=int(cat_id))
    if search:
        q = q.filter(Item.name.ilike(f'%{search}%') |
                     Item.location.ilike(f'%{search}%'))

    consumables = q.order_by(Item.name).all()
    categories  = ItemCategory.query.filter_by(item_type='consumable').order_by(ItemCategory.name).all()
    return render_template('consumables/list.html',
                           consumables=consumables,
                           categories=categories,
                           filter_by=filter_by, search=search, cat_id=cat_id)


@consumables_bp.route('/<int:item_id>/adjust', methods=['POST'])
@login_required
def adjust_stock(item_id):
    if not current_user.is_admin():
        abort(403)
    item   = Item.query.get_or_404(item_id)
    action = request.form.get('action', 'set')   # set | add | subtract
    try:
        amount = float(request.form.get('amount', 0))
    except ValueError:
        amount = 0

    if action == 'set':
        item.stock_quantity = amount
    elif action == 'add':
        item.stock_quantity += amount
    elif action == 'subtract':
        item.stock_quantity = max(0, item.stock_quantity - amount)

    db.session.commit()
    flash(f'{item.name} stock updated to {item.stock_quantity} {item.unit or "units"}.', 'success')
    return redirect(url_for('consumables.list_consumables'))
