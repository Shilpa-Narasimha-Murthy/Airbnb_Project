from flask import render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app import db
from app.reviews import reviews
from app.models import Review, Booking, Property
from sqlalchemy.exc import IntegrityError


@reviews.route('/property/<int:property_id>', methods=['POST'])
@login_required
def submit(property_id):
    prop = Property.query.get_or_404(property_id)
    booking_id = request.form.get('booking_id', type=int)
    rating = request.form.get('rating', type=int)
    cleanliness = request.form.get('cleanliness', 5, type=int)
    accuracy = request.form.get('accuracy', 5, type=int)
    location = request.form.get('location', 5, type=int)
    value = request.form.get('value', 5, type=int)
    comment = request.form.get('comment', '').strip()

    if not rating or not comment:
        flash('Rating and comment are required.', 'danger')
        return redirect(url_for('listings.detail', id=property_id))

    if rating < 1 or rating > 5:
        flash('Rating must be between 1 and 5.', 'danger')
        return redirect(url_for('listings.detail', id=property_id))

    # Verify booking
    booking = Booking.query.get(booking_id)
    if not booking or booking.guest_id != current_user.id or booking.property_id != property_id:
        flash('You can only review properties you have stayed at.', 'danger')
        return redirect(url_for('listings.detail', id=property_id))

    if Review.query.filter_by(booking_id=booking_id).first():
        flash('You have already reviewed this stay.', 'warning')
        return redirect(url_for('listings.detail', id=property_id))

    review = Review(
        property_id=property_id,
        reviewer_id=current_user.id,
        booking_id=booking_id,
        rating=rating,
        cleanliness=cleanliness,
        accuracy=accuracy,
        location=location,
        value=value,
        comment=comment
    )
    db.session.add(review)
    db.session.commit()
    flash('Thanks for your review! ⭐', 'success')
    return redirect(url_for('listings.detail', id=property_id))


@reviews.route('/delete/<int:review_id>', methods=['POST'])
@login_required
def delete(review_id):
    review = Review.query.get_or_404(review_id)
    if review.reviewer_id != current_user.id:
        flash('Unauthorized.', 'danger')
        return redirect(url_for('listings.index'))
    property_id = review.property_id
    db.session.delete(review)
    db.session.commit()
    flash('Review deleted.', 'info')
    return redirect(url_for('listings.detail', id=property_id))


@reviews.route('/write/<int:booking_id>', methods=['GET', 'POST'])
@login_required
def write_review(booking_id):
    booking = Booking.query.get_or_404(booking_id)
    
    # Validation
    if booking.guest_id != current_user.id:
        flash('Unauthorized.', 'danger')
        return redirect(url_for('bookings.trips'))
        
    if not booking.can_review:
        flash('You cannot review this booking yet, or it has already been reviewed.', 'warning')
        return redirect(url_for('bookings.trips'))
        
    if request.method == 'POST':
        rating = request.form.get('rating', type=int)
        cleanliness = request.form.get('cleanliness', 5, type=int)
        accuracy = request.form.get('accuracy', 5, type=int)
        location = request.form.get('location', 5, type=int)
        value = request.form.get('value', 5, type=int)
        comment = request.form.get('comment', '').strip()

        if not rating or not comment:
            flash('Overall rating and comment are required.', 'danger')
            return redirect(url_for('reviews.write_review', booking_id=booking.id))

        if rating < 1 or rating > 5:
            flash('Rating must be between 1 and 5.', 'danger')
            return redirect(url_for('reviews.write_review', booking_id=booking.id))

        review = Review(
            property_id=booking.property_id,
            reviewer_id=current_user.id,
            booking_id=booking.id,
            rating=rating,
            cleanliness=cleanliness,
            accuracy=accuracy,
            location=location,
            value=value,
            comment=comment
        )
        
        try:
            db.session.add(review)
            db.session.commit()
            flash('Thanks for your review! ⭐', 'success')
            return redirect(url_for('listings.detail', id=booking.property_id))
        except IntegrityError:
            db.session.rollback()
            flash('It looks like you have already submitted a review for this trip.', 'warning')
            return redirect(url_for('listings.detail', id=booking.property_id))

    return render_template('reviews/create.html', booking=booking)
