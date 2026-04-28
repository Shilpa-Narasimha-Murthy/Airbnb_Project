from flask import render_template, redirect, url_for, flash, request, current_app
from flask_login import login_required, current_user
from app import db
from app.listings import listings
from app.models import Property, Booking, Wishlist, Amenity, User
import os, uuid
from werkzeug.utils import secure_filename

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}
CATEGORIES = ['House', 'Apartment', 'Cabin', 'Beach', 'Countryside', 'City', 'Lake', 'Ski', 'Pool', 'Tropical', 'Castle', 'Cave', 'Island', 'Farm', 'Tiny home', 'Treehouse', 'Boat', 'Desert']
PROPERTY_TYPES = ['Entire place', 'Private room', 'Shared room', 'Hotel room', 'Guest house', 'Villa', 'Boutique hotel']
AMENITY_LIST = [
    ('Wifi', 'fa-wifi'), ('Kitchen', 'fa-utensils'), ('Washer', 'fa-soap'),
    ('Dryer', 'fa-wind'), ('Air conditioning', 'fa-snowflake'), ('Heating', 'fa-fire'),
    ('TV', 'fa-tv'), ('Pool', 'fa-swimming-pool'), ('Hot tub', 'fa-hot-tub'),
    ('Free parking', 'fa-parking'), ('EV charger', 'fa-charging-station'),
    ('Gym', 'fa-dumbbell'), ('BBQ grill', 'fa-fire-alt'), ('Breakfast', 'fa-coffee'),
    ('Beachfront', 'fa-umbrella-beach'), ('Waterfront', 'fa-water'),
    ('Indoor fireplace', 'fa-fire'), ('Smoking allowed', 'fa-smoking'),
    ('Pets allowed', 'fa-paw'), ('Events allowed', 'fa-calendar-check'),
    ('Dedicated workspace', 'fa-laptop'), ('First aid kit', 'fa-medkit'),
    ('Smoke alarm', 'fa-bell'), ('Carbon monoxide alarm', 'fa-bell'),
    ('Fire extinguisher', 'fa-fire-extinguisher'), ('Crib', 'fa-baby-carriage'),
]

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def save_image(file):
    if file and allowed_file(file.filename):
        ext = file.filename.rsplit('.', 1)[1].lower()
        filename = f"{uuid.uuid4().hex}.{ext}"
        file.save(os.path.join(current_app.config['UPLOAD_FOLDER'], filename))
        return filename
    return None


@listings.route('/')
def index():
    category = request.args.get('category', '')
    query = Property.query.filter_by(is_active=True)
    if category:
        query = query.filter_by(category=category)
    featured = query.order_by(Property.created_at.desc()).limit(12).all()

    wishlisted_ids = set()
    if current_user.is_authenticated:
        wishlisted_ids = {w.property_id for w in current_user.wishlist_items.all()}

    return render_template('index.html',
                           properties=featured,
                           categories=CATEGORIES,
                           selected_category=category,
                           wishlisted_ids=wishlisted_ids)


@listings.route('/search')
def search():
    city = request.args.get('city', '').strip()
    check_in = request.args.get('check_in', '')
    check_out = request.args.get('check_out', '')
    guests = request.args.get('guests', 1, type=int)
    min_price = request.args.get('min_price', 0, type=float)
    max_price = request.args.get('max_price', 10000, type=float)
    property_type = request.args.get('property_type', '')
    category = request.args.get('category', '')
    page = request.args.get('page', 1, type=int)

    query = Property.query.filter_by(is_active=True)
    if city:
        query = query.filter(Property.city.ilike(f'%{city}%') | Property.country.ilike(f'%{city}%'))
    if guests:
        query = query.filter(Property.max_guests >= guests)
    if min_price:
        query = query.filter(Property.price_per_night >= min_price)
    if max_price < 10000:
        query = query.filter(Property.price_per_night <= max_price)
    if property_type:
        query = query.filter_by(property_type=property_type)
    if category:
        query = query.filter_by(category=category)

    pagination = query.order_by(Property.created_at.desc()).paginate(
        page=page, per_page=12, error_out=False)
    props = pagination.items

    wishlisted_ids = set()
    if current_user.is_authenticated:
        wishlisted_ids = {w.property_id for w in current_user.wishlist_items.all()}

    return render_template('listings/search.html',
                           properties=props,
                           pagination=pagination,
                           categories=CATEGORIES,
                           property_types=PROPERTY_TYPES,
                           city=city, check_in=check_in, check_out=check_out,
                           guests=guests, min_price=min_price, max_price=max_price,
                           selected_type=property_type, selected_category=category,
                           wishlisted_ids=wishlisted_ids)


@listings.route('/listings/<int:id>')
def detail(id):
    prop = Property.query.get_or_404(id)
    reviews = prop.reviews.order_by(db.text('created_at DESC')).all()
    wishlisted = False
    user_booking = None
    if current_user.is_authenticated:
        wishlisted = Wishlist.query.filter_by(
            user_id=current_user.id, property_id=id).first() is not None
        user_booking = Booking.query.filter_by(
            guest_id=current_user.id, property_id=id, status='confirmed').first()

    # Rating breakdown
    rating_counts = {5: 0, 4: 0, 3: 0, 2: 0, 1: 0}
    if reviews:
        for r in reviews:
            rating_counts[r.rating] = rating_counts.get(r.rating, 0) + 1

    return render_template('listings/detail.html',
                           prop=prop,
                           reviews=reviews,
                           wishlisted=wishlisted,
                           rating_counts=rating_counts,
                           user_booking=user_booking)


@listings.route('/listings/create', methods=['GET', 'POST'])
@login_required
def create():
    # Seed amenities if empty
    if Amenity.query.count() == 0:
        for name, icon in AMENITY_LIST:
            db.session.add(Amenity(name=name, icon=icon))
        db.session.commit()

    all_amenities = Amenity.query.all()

    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        description = request.form.get('description', '').strip()
        address = request.form.get('address', '').strip()
        city = request.form.get('city', '').strip()
        state = request.form.get('state', '').strip()
        country = request.form.get('country', '').strip()
        price = request.form.get('price_per_night', 0, type=float)
        cleaning_fee = request.form.get('cleaning_fee', 0, type=float)
        max_guests = request.form.get('max_guests', 2, type=int)
        bedrooms = request.form.get('bedrooms', 1, type=int)
        beds = request.form.get('beds', 1, type=int)
        bathrooms = request.form.get('bathrooms', 1.0, type=float)
        property_type = request.form.get('property_type', 'Entire place')
        category = request.form.get('category', 'House')
        amenity_ids = request.form.getlist('amenities', type=int)

        if not all([title, description, address, city, country, price]):
            flash('Please fill all required fields.', 'danger')
            return render_template('listings/create.html',
                                   amenities=all_amenities, categories=CATEGORIES,
                                   property_types=PROPERTY_TYPES)

        prop = Property(
            title=title, description=description, address=address,
            city=city, state=state, country=country,
            price_per_night=price, cleaning_fee=cleaning_fee,
            max_guests=max_guests, bedrooms=bedrooms, beds=beds,
            bathrooms=bathrooms, property_type=property_type,
            category=category, host_id=current_user.id
        )

        # Handle image uploads
        images = request.files.getlist('images')
        saved = []
        for f in images:
            fname = save_image(f)
            if fname:
                saved.append(fname)
        if saved:
            prop.cover_image = saved[0]
            prop.images = ','.join(saved)

        # Link amenities
        if amenity_ids:
            prop.amenities = Amenity.query.filter(Amenity.id.in_(amenity_ids)).all()

        # Make user a host
        current_user.is_host = True
        db.session.add(prop)
        db.session.commit()
        flash('Your listing has been created! 🏠', 'success')
        return redirect(url_for('listings.detail', id=prop.id))

    return render_template('listings/create.html',
                           amenities=all_amenities,
                           categories=CATEGORIES,
                           property_types=PROPERTY_TYPES)


@listings.route('/listings/<int:id>/edit', methods=['GET', 'POST'])
@login_required
def edit(id):
    prop = Property.query.get_or_404(id)
    if prop.host_id != current_user.id:
        flash('You are not authorized to edit this listing.', 'danger')
        return redirect(url_for('listings.detail', id=id))

    all_amenities = Amenity.query.all()

    if request.method == 'POST':
        prop.title = request.form.get('title', prop.title).strip()
        prop.description = request.form.get('description', prop.description).strip()
        prop.address = request.form.get('address', prop.address).strip()
        prop.city = request.form.get('city', prop.city).strip()
        prop.state = request.form.get('state', prop.state).strip()
        prop.country = request.form.get('country', prop.country).strip()
        prop.price_per_night = request.form.get('price_per_night', prop.price_per_night, type=float)
        prop.cleaning_fee = request.form.get('cleaning_fee', prop.cleaning_fee, type=float)
        prop.max_guests = request.form.get('max_guests', prop.max_guests, type=int)
        prop.bedrooms = request.form.get('bedrooms', prop.bedrooms, type=int)
        prop.beds = request.form.get('beds', prop.beds, type=int)
        prop.bathrooms = request.form.get('bathrooms', prop.bathrooms, type=float)
        prop.property_type = request.form.get('property_type', prop.property_type)
        prop.category = request.form.get('category', prop.category)

        amenity_ids = request.form.getlist('amenities', type=int)
        prop.amenities = Amenity.query.filter(Amenity.id.in_(amenity_ids)).all()

        images = request.files.getlist('images')
        saved = []
        for f in images:
            fname = save_image(f)
            if fname:
                saved.append(fname)
        if saved:
            prop.cover_image = saved[0]
            prop.images = ','.join(saved)

        db.session.commit()
        flash('Listing updated successfully! ✅', 'success')
        return redirect(url_for('listings.detail', id=prop.id))

    return render_template('listings/edit.html', prop=prop,
                           amenities=all_amenities,
                           categories=CATEGORIES,
                           property_types=PROPERTY_TYPES)


@listings.route('/listings/<int:id>/delete', methods=['POST'])
@login_required
def delete(id):
    prop = Property.query.get_or_404(id)
    if prop.host_id != current_user.id:
        flash('Unauthorized.', 'danger')
        return redirect(url_for('listings.index'))
    prop.is_active = False
    db.session.commit()
    flash('Listing removed.', 'info')
    return redirect(url_for('dashboard.host'))
