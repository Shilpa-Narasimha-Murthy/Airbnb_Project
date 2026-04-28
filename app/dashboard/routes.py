from flask import render_template, redirect, url_for, flash, request, current_app
from flask_login import login_required, current_user
from datetime import date
from app import db
from app.dashboard import dashboard
from app.models import Property, Booking, Review, User
import os, uuid
from werkzeug.utils import secure_filename

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}

def allowed_file(f):
    return '.' in f.filename and f.filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@dashboard.route('/host')
@login_required
def host():
    properties = Property.query.filter_by(host_id=current_user.id).all()
    prop_ids = [p.id for p in properties]
    recent_bookings = Booking.query.filter(
        Booking.property_id.in_(prop_ids)
    ).order_by(Booking.created_at.desc()).limit(10).all() if prop_ids else []

    total_earnings = sum(
        b.total_price for b in Booking.query.filter(
            Booking.property_id.in_(prop_ids), Booking.status == 'confirmed'
        ).all()
    ) if prop_ids else 0

    upcoming_count = Booking.query.filter(
        Booking.property_id.in_(prop_ids),
        Booking.check_in >= date.today(),
        Booking.status == 'confirmed'
    ).count() if prop_ids else 0

    return render_template('dashboard/host.html',
                           properties=properties,
                           recent_bookings=recent_bookings,
                           total_earnings=total_earnings,
                           upcoming_count=upcoming_count)


@dashboard.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    if request.method == 'POST':
        current_user.name = request.form.get('name', current_user.name).strip()
        current_user.bio = request.form.get('bio', '').strip()
        current_user.phone = request.form.get('phone', '').strip()

        # Password change
        new_password = request.form.get('new_password', '')
        if new_password:
            current_password = request.form.get('current_password', '')
            if not current_user.check_password(current_password):
                flash('Current password is incorrect.', 'danger')
                return redirect(url_for('dashboard.profile'))
            if len(new_password) < 6:
                flash('New password must be at least 6 characters.', 'danger')
                return redirect(url_for('dashboard.profile'))
            current_user.set_password(new_password)

        # Avatar upload
        avatar_file = request.files.get('avatar')
        if avatar_file and allowed_file(avatar_file):
            ext = avatar_file.filename.rsplit('.', 1)[1].lower()
            filename = f"avatar_{uuid.uuid4().hex}.{ext}"
            avatar_file.save(os.path.join(current_app.config['UPLOAD_FOLDER'], filename))
            current_user.avatar = filename

        db.session.commit()
        flash('Profile updated successfully! ✅', 'success')
        return redirect(url_for('dashboard.profile'))

    return render_template('dashboard/profile.html')
