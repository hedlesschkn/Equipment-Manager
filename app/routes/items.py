import os, re
from datetime import datetime, timezone
from flask import (Blueprint, render_template, redirect, url_for, flash,
                   request, current_app, send_file, abort, jsonify)
from flask_login import login_required, current_user

from ..models import db, Item, ItemCategory, ItemTag, Collection
from ..utils.qr import generate_qr

items_bp = Blueprint('items', __name__)


def slugify(text):
    text = text.lower().strip()
    text = re.sub(r'[^\w\s-]', '', text)
    text = re.sub(r'[\s_-]+', '-', text)
    return text


def unique_slug(base, exclude_id=None):
    slug = slugify(base)
    n = 1
    candidate = slug
    while True:
        q = Item.query.filter_by(slug=candidate)
        if exclude_id:
            q = q.filter(Item.id != exclude_id)
        if not q.first():
            return candidate
        candidate = f'{slug}-{n}'
        n += 1


# ─────────────────────────────────────────────
# LIST / SEARCH
# ─────────────────────────────────────────────
@items_bp.route('/')
@login_required
def list_items():
    item_type     = request.args.get('type', '')
    category_id   = request.args.get('category', '')
    search        = request.args.get('q', '').strip()
    status        = request.args.get('status', '')
    collection_id = request.args.get('collection', '')

    q = Item.query
    if item_type:
        q = q.filter_by(item_type=item_type)
    if category_id:
        q = q.filter_by(category_id=int(category_id))
    if status:
        q = q.filter_by(status=status)
    if collection_id:
        q = q.filter_by(collection_id=int(collection_id))
    if search:
        tag_item_ids = db.session.query(ItemTag.item_id).filter(
            ItemTag.tag.ilike(f'%{search}%')
        ).subquery()
        q = q.filter(
            Item.name.ilike(f'%{search}%') |
            Item.description.ilike(f'%{search}%') |
            Item.location.ilike(f'%{search}%') |
            Item.id.in_(tag_item_ids)
        )

    items       = q.order_by(Item.name).all()
    categories  = ItemCategory.query.order_by(ItemCategory.name).all()
    collections = Collection.query.order_by(Collection.order_index, Collection.name).all()
    return render_template('items/list.html',
                           items=items, categories=categories,
                           collections=collections,
                           item_type=item_type, category_id=category_id,
                           search=search, status=status,
                           collection_id=collection_id)


# ─────────────────────────────────────────────
# DETAIL  (public-accessible for QR scan)
# ─────────────────────────────────────────────
@items_bp.route('/<slug>')
def detail(slug):
    item = Item.query.filter_by(slug=slug).first_or_404()
    active_loans = item.loans.filter_by(status='active').all()
    return render_template('items/detail.html', item=item, active_loans=active_loans)


# ─────────────────────────────────────────────
# CREATE
# ─────────────────────────────────────────────
@items_bp.route('/new', methods=['GET', 'POST'])
@login_required
def create():
    if not current_user.is_admin():
        abort(403)
    categories = ItemCategory.query.order_by(ItemCategory.name).all()

    if request.method == 'POST':
        item = _item_from_form(Item(), request.form)
        item.slug = unique_slug(item.name)
        coll_id = request.form.get('collection_id', '')
        item.collection_id = int(coll_id) if coll_id else None
        db.session.add(item)
        db.session.flush()  # get id

        # Tags
        _save_tags(item, request.form.get('tags', ''))

        # Image upload
        _handle_image(item, request.files.get('image'))

        # Generate QR
        base_url = current_app.config.get('BASE_URL', request.host_url.rstrip('/'))
        qr_path = generate_qr(item, base_url, current_app.config['QR_FOLDER'])
        item.qr_code_path = qr_path

        db.session.commit()
        flash(f'"{item.name}" added successfully.', 'success')
        return redirect(url_for('items.detail', slug=item.slug))

    collections = Collection.query.order_by(Collection.order_index).all()
    return render_template('items/form.html', item=None, categories=categories,
                           collections=collections, action='Create')


# ─────────────────────────────────────────────
# EDIT
# ─────────────────────────────────────────────
@items_bp.route('/<int:item_id>/edit', methods=['GET', 'POST'])
@login_required
def edit(item_id):
    if not current_user.is_admin():
        abort(403)
    item = Item.query.get_or_404(item_id)
    categories = ItemCategory.query.order_by(ItemCategory.name).all()

    if request.method == 'POST':
        _item_from_form(item, request.form)
        item.slug = unique_slug(item.name, exclude_id=item.id)
        item.updated_at = datetime.now(timezone.utc)
        coll_id = request.form.get('collection_id', '')
        item.collection_id = int(coll_id) if coll_id else None

        # Tags
        ItemTag.query.filter_by(item_id=item.id).delete()
        _save_tags(item, request.form.get('tags', ''))

        # Image
        if request.files.get('image'):
            _handle_image(item, request.files.get('image'))

        # Regenerate QR
        base_url = current_app.config.get('BASE_URL', request.host_url.rstrip('/'))
        qr_path = generate_qr(item, base_url, current_app.config['QR_FOLDER'])
        item.qr_code_path = qr_path

        db.session.commit()
        flash(f'"{item.name}" updated.', 'success')
        return redirect(url_for('items.detail', slug=item.slug))

    collections  = Collection.query.order_by(Collection.order_index).all()
    current_tags = ','.join(t.tag for t in item.tags)
    return render_template('items/form.html', item=item, categories=categories,
                           collections=collections, action='Edit', current_tags=current_tags)


# ─────────────────────────────────────────────
# DELETE
# ─────────────────────────────────────────────
@items_bp.route('/<int:item_id>/delete', methods=['POST'])
@login_required
def delete(item_id):
    if not current_user.is_admin():
        abort(403)
    item = Item.query.get_or_404(item_id)
    name = item.name
    db.session.delete(item)
    db.session.commit()
    flash(f'"{name}" deleted.', 'warning')
    return redirect(url_for('items.list_items'))


# ─────────────────────────────────────────────
# QR code download
# ─────────────────────────────────────────────
@items_bp.route('/<int:item_id>/qr')
@login_required
def download_qr(item_id):
    item = Item.query.get_or_404(item_id)
    if not item.qr_code_path or not os.path.exists(item.qr_code_path):
        # Regenerate
        base_url = current_app.config.get('BASE_URL', request.host_url.rstrip('/'))
        qr_path = generate_qr(item, base_url, current_app.config['QR_FOLDER'])
        item.qr_code_path = qr_path
        db.session.commit()
    return send_file(item.qr_code_path, as_attachment=True,
                     download_name=f'qr-{item.slug}.png')


# ─────────────────────────────────────────────
# REGENERATE QR
# ─────────────────────────────────────────────
@items_bp.route('/<int:item_id>/qr/regenerate', methods=['POST'])
@login_required
def regenerate_qr(item_id):
    if not current_user.is_admin():
        abort(403)
    item = Item.query.get_or_404(item_id)
    base_url = current_app.config.get('BASE_URL', request.host_url.rstrip('/'))
    qr_path = generate_qr(item, base_url, current_app.config['QR_FOLDER'])
    item.qr_code_path = qr_path
    db.session.commit()
    flash('QR code regenerated.', 'success')
    return redirect(url_for('items.detail', slug=item.slug))


# ─────────────────────────────────────────────
# CATEGORIES (admin)
# ─────────────────────────────────────────────
@items_bp.route('/categories')
@login_required
def categories():
    if not current_user.is_admin():
        abort(403)
    cats = ItemCategory.query.order_by(ItemCategory.item_type, ItemCategory.name).all()
    return render_template('items/categories.html', categories=cats)


@items_bp.route('/categories/new', methods=['GET', 'POST'])
@login_required
def new_category():
    if not current_user.is_admin():
        abort(403)
    if request.method == 'POST':
        cat = ItemCategory(
            name      = request.form['name'],
            item_type = request.form['item_type'],
            description = request.form.get('description', ''),
            icon      = request.form.get('icon', 'box'),
            color     = request.form.get('color', '#6c757d'),
        )
        db.session.add(cat)
        db.session.commit()
        flash(f'Category "{cat.name}" created.', 'success')
        return redirect(url_for('items.categories'))
    return render_template('items/category_form.html', cat=None)


@items_bp.route('/categories/<int:cid>/edit', methods=['GET', 'POST'])
@login_required
def edit_category(cid):
    if not current_user.is_admin():
        abort(403)
    cat = ItemCategory.query.get_or_404(cid)
    if request.method == 'POST':
        cat.name = request.form['name']
        cat.item_type = request.form['item_type']
        cat.description = request.form.get('description', '')
        cat.icon = request.form.get('icon', 'box')
        cat.color = request.form.get('color', '#6c757d')
        db.session.commit()
        flash(f'Category "{cat.name}" updated.', 'success')
        return redirect(url_for('items.categories'))
    return render_template('items/category_form.html', cat=cat)


# ─────────────────────────────────────────────
# Helpers
# ─────────────────────────────────────────────
def _item_from_form(item, form):
    item.name        = form['name']
    item.description = form.get('description', '')
    item.category_id = int(form['category_id'])
    cat = ItemCategory.query.get(item.category_id)
    item.item_type   = cat.item_type if cat else form.get('item_type', 'loanable')
    item.location    = form.get('location', '')
    item.status      = form.get('status', 'available')
    item.notes       = form.get('notes', '')
    item.documentation  = form.get('documentation', '')
    item.code_examples  = form.get('code_examples', '')
    item.wiring_data    = form.get('wiring_data', '') or None
    item.external_docs_url = form.get('external_docs_url', '')

    # Loanable
    if item.item_type == 'loanable':
        item.quantity_total     = int(form.get('quantity_total', 1))
        item.quantity_available = int(form.get('quantity_available', item.quantity_total))

    # Consumable
    if item.item_type == 'consumable':
        item.stock_quantity = float(form.get('stock_quantity', 0))
        item.min_quantity   = float(form.get('min_quantity', 0))
        item.unit           = form.get('unit', '')

    # Tool
    if item.item_type == 'tool':
        item.manufacturer = form.get('manufacturer', '')
        item.model_number = form.get('model_number', '')
        item.serial_number = form.get('serial_number', '')
        pd = form.get('purchase_date', '')
        if pd:
            try:
                item.purchase_date = datetime.strptime(pd, '%Y-%m-%d').date()
            except ValueError:
                pass

    return item


def _save_tags(item, tag_string):
    for tag in [t.strip().lower() for t in tag_string.split(',') if t.strip()]:
        db.session.add(ItemTag(item_id=item.id, tag=tag))


# ─────────────────────────────────────────────
# TAG MANAGEMENT  (AJAX, admin only)
# ─────────────────────────────────────────────
@items_bp.route('/<int:item_id>/tags', methods=['POST'])
@login_required
def add_tag(item_id):
    if not current_user.is_admin():
        return jsonify({'error': 'forbidden'}), 403
    item = Item.query.get_or_404(item_id)
    tag  = request.json.get('tag', '').strip().lower()
    if not tag or len(tag) > 64:
        return jsonify({'error': 'invalid tag'}), 400
    # avoid duplicate
    if not ItemTag.query.filter_by(item_id=item.id, tag=tag).first():
        db.session.add(ItemTag(item_id=item.id, tag=tag))
        db.session.commit()
    return jsonify({'tag': tag, 'tags': [t.tag for t in item.tags]})


@items_bp.route('/<int:item_id>/tags/<tag>', methods=['DELETE'])
@login_required
def remove_tag(item_id, tag):
    if not current_user.is_admin():
        return jsonify({'error': 'forbidden'}), 403
    item = Item.query.get_or_404(item_id)
    ItemTag.query.filter_by(item_id=item.id, tag=tag).delete()
    db.session.commit()
    return jsonify({'tags': [t.tag for t in item.tags]})


def _handle_image(item, file):
    if not file or not file.filename:
        return
    allowed = {'.jpg', '.jpeg', '.png', '.gif', '.webp'}
    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in allowed:
        return
    filename = f'{item.slug}{ext}'
    save_path = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
    file.save(save_path)
    item.image_url = url_for('static', filename=f'uploads/{filename}')
