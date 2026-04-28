from flask import render_template, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from app import db
from app.wishlist import wishlist
from app.models import Wishlist, Property


@wishlist.route('/toggle/<int:property_id>', methods=['POST'])
@login_required
def toggle(property_id):
    prop = Property.query.get_or_404(property_id)
    existing = Wishlist.query.filter_by(
        user_id=current_user.id, property_id=property_id).first()
    if existing:
        db.session.delete(existing)
        db.session.commit()
        return jsonify({'status': 'removed', 'message': 'Removed from wishlist'})
    else:
        item = Wishlist(user_id=current_user.id, property_id=property_id)
        db.session.add(item)
        db.session.commit()
        return jsonify({'status': 'added', 'message': 'Added to wishlist'})


@wishlist.route('/')
@login_required
def view():
    items = Wishlist.query.filter_by(user_id=current_user.id).order_by(
        Wishlist.created_at.desc()).all()
    properties = [item.property for item in items if item.property.is_active]
    return render_template('wishlist/wishlist.html', properties=properties)
