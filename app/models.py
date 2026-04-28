from datetime import datetime, date
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from app import db, login_manager


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


class User(UserMixin, db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(256), nullable=False)
    avatar = db.Column(db.String(200), default='default_avatar.png')
    bio = db.Column(db.Text, default='')
    phone = db.Column(db.String(20), default='')
    is_host = db.Column(db.Boolean, default=False)
    joined_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    properties = db.relationship('Property', backref='host', lazy='dynamic', foreign_keys='Property.host_id')
    bookings = db.relationship('Booking', backref='guest', lazy='dynamic', foreign_keys='Booking.guest_id')
    reviews = db.relationship('Review', backref='reviewer', lazy='dynamic', foreign_keys='Review.reviewer_id')
    wishlist_items = db.relationship('Wishlist', backref='user', lazy='dynamic')

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def __repr__(self):
        return f'<User {self.email}>'


# Association table for amenities
property_amenities = db.Table('property_amenities',
    db.Column('property_id', db.Integer, db.ForeignKey('properties.id'), primary_key=True),
    db.Column('amenity_id', db.Integer, db.ForeignKey('amenities.id'), primary_key=True)
)


class Amenity(db.Model):
    __tablename__ = 'amenities'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), unique=True, nullable=False)
    icon = db.Column(db.String(50), default='fa-check')


class Property(db.Model):
    __tablename__ = 'properties'
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    address = db.Column(db.String(300), nullable=False)
    city = db.Column(db.String(100), nullable=False, index=True)
    state = db.Column(db.String(100), default='')
    country = db.Column(db.String(100), nullable=False)
    latitude = db.Column(db.Float, default=0.0)
    longitude = db.Column(db.Float, default=0.0)
    price_per_night = db.Column(db.Float, nullable=False)
    cleaning_fee = db.Column(db.Float, default=0.0)
    service_fee_pct = db.Column(db.Float, default=0.12)
    max_guests = db.Column(db.Integer, nullable=False, default=2)
    bedrooms = db.Column(db.Integer, default=1)
    beds = db.Column(db.Integer, default=1)
    bathrooms = db.Column(db.Float, default=1.0)
    property_type = db.Column(db.String(50), nullable=False, default='Entire place')  # Room, Shared room, Entire place
    category = db.Column(db.String(50), default='House')  # House, Apartment, Cabin, Beach, etc.
    cover_image = db.Column(db.String(200), default='default_property.jpg')
    images = db.Column(db.Text, default='')  # comma-separated filenames
    is_active = db.Column(db.Boolean, default=True)
    host_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    amenities = db.relationship('Amenity', secondary=property_amenities, backref='properties')
    bookings = db.relationship('Booking', backref='property', lazy='dynamic')
    reviews = db.relationship('Review', backref='property', lazy='dynamic')
    wishlist_items = db.relationship('Wishlist', backref='property', lazy='dynamic')

    @property
    def avg_rating(self):
        reviews = self.reviews.all()
        if not reviews:
            return 0
        return round(sum(r.rating for r in reviews) / len(reviews), 1)

    @property
    def review_count(self):
        return self.reviews.count()

    @property
    def image_list(self):
        if self.images:
            return [img.strip() for img in self.images.split(',') if img.strip()]
        return []

    def is_available(self, check_in, check_out):
        """Check if property is available for given dates."""
        overlapping = Booking.query.filter(
            Booking.property_id == self.id,
            Booking.status.in_(['confirmed', 'pending']),
            Booking.check_in < check_out,
            Booking.check_out > check_in
        ).first()
        return overlapping is None

    def __repr__(self):
        return f'<Property {self.title}>'


class Booking(db.Model):
    __tablename__ = 'bookings'
    id = db.Column(db.Integer, primary_key=True)
    property_id = db.Column(db.Integer, db.ForeignKey('properties.id'), nullable=False)
    guest_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    check_in = db.Column(db.Date, nullable=False)
    check_out = db.Column(db.Date, nullable=False)
    guests = db.Column(db.Integer, nullable=False, default=1)
    nights = db.Column(db.Integer, nullable=False, default=1)
    base_price = db.Column(db.Float, nullable=False)
    cleaning_fee = db.Column(db.Float, default=0.0)
    service_fee = db.Column(db.Float, default=0.0)
    total_price = db.Column(db.Float, nullable=False)
    status = db.Column(db.String(20), default='pending')  # pending, confirmed, cancelled, completed
    special_requests = db.Column(db.Text, default='')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    @property
    def is_upcoming(self):
        return self.check_in >= date.today() and self.status not in ['cancelled']

    @property
    def is_past(self):
        return self.check_out < date.today()

    @property
    def can_review(self):
        return self.is_past and self.status == 'completed' and \
               not Review.query.filter_by(booking_id=self.id).first()

    def __repr__(self):
        return f'<Booking {self.id}>'


class Review(db.Model):
    __tablename__ = 'reviews'
    id = db.Column(db.Integer, primary_key=True)
    property_id = db.Column(db.Integer, db.ForeignKey('properties.id'), nullable=False)
    reviewer_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    booking_id = db.Column(db.Integer, db.ForeignKey('bookings.id'), nullable=False)
    rating = db.Column(db.Integer, nullable=False)  # 1-5
    cleanliness = db.Column(db.Integer, default=5)
    accuracy = db.Column(db.Integer, default=5)
    location = db.Column(db.Integer, default=5)
    value = db.Column(db.Integer, default=5)
    comment = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<Review {self.id}>'


class Wishlist(db.Model):
    __tablename__ = 'wishlist'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    property_id = db.Column(db.Integer, db.ForeignKey('properties.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    __table_args__ = (db.UniqueConstraint('user_id', 'property_id', name='unique_wishlist'),)

    def __repr__(self):
        return f'<Wishlist user={self.user_id} property={self.property_id}>'
