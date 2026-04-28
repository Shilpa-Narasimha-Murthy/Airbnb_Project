from flask import render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from datetime import datetime, date
from app import db
from app.bookings import bookings
from app.models import Property, Booking


@bookings.route('/property/<int:property_id>/book', methods=['GET', 'POST'])
@login_required
def book(property_id):
    prop = Property.query.get_or_404(property_id)
    if prop.host_id == current_user.id:
        flash("You can't book your own property.", 'warning')
        return redirect(url_for('listings.detail', id=property_id))

    if request.method == 'POST':
        check_in_str = request.form.get('check_in')
        check_out_str = request.form.get('check_out')
        guests = request.form.get('guests', 1, type=int)
        special_requests = request.form.get('special_requests', '')

        try:
            check_in = datetime.strptime(check_in_str, '%Y-%m-%d').date()
            check_out = datetime.strptime(check_out_str, '%Y-%m-%d').date()
        except (ValueError, TypeError):
            flash('Invalid dates provided.', 'danger')
            return redirect(url_for('listings.detail', id=property_id))

        if check_in >= check_out:
            flash('Check-out must be after check-in.', 'danger')
            return redirect(url_for('listings.detail', id=property_id))

        if check_in < date.today():
            flash('Check-in date must be in the future.', 'danger')
            return redirect(url_for('listings.detail', id=property_id))

        if guests > prop.max_guests:
            flash(f'Maximum {prop.max_guests} guests allowed.', 'danger')
            return redirect(url_for('listings.detail', id=property_id))

        if not prop.is_available(check_in, check_out):
            flash('Property is not available for selected dates.', 'danger')
            return redirect(url_for('listings.detail', id=property_id))

        nights = (check_out - check_in).days
        base_price = nights * prop.price_per_night
        cleaning_fee = prop.cleaning_fee
        service_fee = round(base_price * prop.service_fee_pct, 2)
        total_price = round(base_price + cleaning_fee + service_fee, 2)

        booking = Booking(
            property_id=prop.id,
            guest_id=current_user.id,
            check_in=check_in,
            check_out=check_out,
            guests=guests,
            nights=nights,
            base_price=base_price,
            cleaning_fee=cleaning_fee,
            service_fee=service_fee,
            total_price=total_price,
            status='confirmed',
            special_requests=special_requests
        )
        db.session.add(booking)
        db.session.commit()
        flash('Booking confirmed! 🎉 Have a great trip!', 'success')
        return redirect(url_for('bookings.confirmation', booking_id=booking.id))

    # GET: show booking form
    check_in_str = request.args.get('check_in', '')
    check_out_str = request.args.get('check_out', '')
    guests = request.args.get('guests', 1, type=int)
    return render_template('bookings/book.html', prop=prop,
                           check_in=check_in_str, check_out=check_out_str,
                           guests=guests)


@bookings.route('/confirmation/<int:booking_id>')
@login_required
def confirmation(booking_id):
    booking = Booking.query.get_or_404(booking_id)
    if booking.guest_id != current_user.id:
        flash('Access denied.', 'danger')
        return redirect(url_for('listings.index'))
    return render_template('bookings/confirmation.html', booking=booking)


@bookings.route('/trips')
@login_required
def trips():
    today = date.today()
    upcoming = Booking.query.filter(
        Booking.guest_id == current_user.id,
        Booking.check_in >= today,
        Booking.status != 'cancelled'
    ).order_by(Booking.check_in).all()

    past = Booking.query.filter(
        Booking.guest_id == current_user.id,
        Booking.check_out < today
    ).order_by(Booking.check_out.desc()).all()

    cancelled = Booking.query.filter(
        Booking.guest_id == current_user.id,
        Booking.status == 'cancelled'
    ).order_by(Booking.created_at.desc()).all()

    return render_template('bookings/trips.html',
                           upcoming=upcoming, past=past, cancelled=cancelled)


@bookings.route('/<int:booking_id>/cancel', methods=['POST'])
@login_required
def cancel(booking_id):
    booking = Booking.query.get_or_404(booking_id)
    if booking.guest_id != current_user.id:
        flash('Access denied.', 'danger')
        return redirect(url_for('bookings.trips'))
    if booking.status == 'cancelled':
        flash('Booking already cancelled.', 'info')
    else:
        booking.status = 'cancelled'
        db.session.commit()
        flash('Booking cancelled successfully.', 'info')
    return redirect(url_for('bookings.trips'))


@bookings.route('/api/availability/<int:property_id>')
def availability(property_id):
    """Returns booked date ranges as JSON for the calendar."""
    prop = Property.query.get_or_404(property_id)
    booked = Booking.query.filter(
        Booking.property_id == property_id,
        Booking.status.in_(['confirmed', 'pending'])
    ).all()
    ranges = [{'from': str(b.check_in), 'to': str(b.check_out)} for b in booked]
    return jsonify(ranges)
