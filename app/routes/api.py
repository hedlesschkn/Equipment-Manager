"""
Simple JSON API — used for AJAX calls from the frontend.
"""
from flask import Blueprint, jsonify, request
from flask_login import login_required

from ..models import db, Item, User, Loan

api_bp = Blueprint('api', __name__)


@api_bp.route('/items/search')
@login_required
def search_items():
    q   = request.args.get('q', '').strip()
    typ = request.args.get('type', 'loanable')
    items = (Item.query
             .filter_by(item_type=typ)
             .filter(Item.name.ilike(f'%{q}%'))
             .limit(20).all())
    return jsonify([{
        'id':   i.id,
        'name': i.name,
        'available': i.quantity_available,
        'location': i.location or '',
    } for i in items])


@api_bp.route('/users/search')
@login_required
def search_users():
    q = request.args.get('q', '').strip()
    users = (User.query
             .filter(User.name.ilike(f'%{q}%') | User.email.ilike(f'%{q}%'))
             .limit(20).all())
    return jsonify([{
        'id':    u.id,
        'name':  u.name,
        'email': u.email,
    } for u in users])


@api_bp.route('/loans/active')
@login_required
def active_loans():
    loans = Loan.query.filter_by(status='active').all()
    return jsonify([{
        'id':       l.id,
        'item':     l.item.name,
        'user':     l.user.name,
        'email':    l.user.email,
        'due_date': l.due_date.isoformat() if l.due_date else None,
    } for l in loans])
