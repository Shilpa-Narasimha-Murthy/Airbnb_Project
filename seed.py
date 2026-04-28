"""
Seed script – populates the database with sample users, properties, bookings and reviews.
Run with:  python seed.py
"""
from app import create_app, db
from app.models import User, Property, Booking, Review, Amenity
from datetime import date, timedelta

app = create_app()

AMENITIES = [
    ('Wifi', 'fa-wifi'), ('Kitchen', 'fa-utensils'), ('Washer', 'fa-soap'),
    ('Dryer', 'fa-wind'), ('Air conditioning', 'fa-snowflake'), ('Heating', 'fa-fire'),
    ('TV', 'fa-tv'), ('Pool', 'fa-swimming-pool'), ('Hot tub', 'fa-hot-tub'),
    ('Free parking', 'fa-parking'), ('Gym', 'fa-dumbbell'), ('BBQ grill', 'fa-fire-alt'),
    ('Breakfast', 'fa-coffee'), ('Beachfront', 'fa-umbrella-beach'),
    ('Pets allowed', 'fa-paw'), ('Indoor fireplace', 'fa-fire'),
]

PROPERTIES = [
    {
        'title': 'Stunning Beachfront Villa with Infinity Pool',
        'description': 'Wake up to breathtaking ocean views from this luxurious beachfront villa. Featuring a private infinity pool, spacious open-plan living, and direct beach access. Perfect for families and groups seeking the ultimate coastal getaway. Enjoy sunsets on the deck and explore the vibrant local culture just minutes away.',
        'address': '12 Oceanview Drive', 'city': 'Malibu', 'state': 'CA', 'country': 'United States',
        'price_per_night': 450, 'cleaning_fee': 80, 'max_guests': 8, 'bedrooms': 4, 'beds': 5, 'bathrooms': 3,
        'property_type': 'Entire place', 'category': 'Beach',
        'latitude': 34.0259, 'longitude': -118.7798,
        'amenities': ['Wifi', 'Kitchen', 'Pool', 'Free parking', 'Air conditioning', 'BBQ grill', 'Beachfront'],
    },
    {
        'title': 'Cozy Mountain Cabin with Hot Tub & Fireplace',
        'description': 'Escape to this charming rustic cabin nestled in the mountains. Relax in the outdoor hot tub after a day of hiking, warm up by the crackling indoor fireplace, and fall asleep to the sound of nature. Ski resorts and hiking trails are just minutes away.',
        'address': '78 Pine Ridge Road', 'city': 'Aspen', 'state': 'CO', 'country': 'United States',
        'price_per_night': 220, 'cleaning_fee': 50, 'max_guests': 6, 'bedrooms': 3, 'beds': 4, 'bathrooms': 2,
        'property_type': 'Entire place', 'category': 'Cabin',
        'latitude': 39.1911, 'longitude': -106.8175,
        'amenities': ['Wifi', 'Kitchen', 'Hot tub', 'Indoor fireplace', 'Free parking', 'Heating'],
    },
    {
        'title': 'Modern Downtown Apartment — Walk to Everything',
        'description': 'Stylish, fully-equipped apartment in the heart of downtown. Enjoy stunning city skyline views from the floor-to-ceiling windows. Steps from top restaurants, museums, and nightlife. High-speed wifi perfect for remote work.',
        'address': '300 Central Park West', 'city': 'New York', 'state': 'NY', 'country': 'United States',
        'price_per_night': 185, 'cleaning_fee': 40, 'max_guests': 3, 'bedrooms': 1, 'beds': 2, 'bathrooms': 1,
        'property_type': 'Entire place', 'category': 'City',
        'latitude': 40.7128, 'longitude': -74.0060,
        'amenities': ['Wifi', 'Kitchen', 'Washer', 'Air conditioning', 'TV'],
    },
    {
        'title': 'Tropical Paradise — Private Pool & Garden',
        'description': 'Immerse yourself in a lush tropical escape. This stunning villa boasts a private pool surrounded by exotic gardens, open-air pavilions, and traditional Balinese architecture. A true sanctuary away from the hustle and bustle.',
        'address': '5 Jalan Ubud Raya', 'city': 'Bali', 'state': '', 'country': 'Indonesia',
        'price_per_night': 130, 'cleaning_fee': 30, 'max_guests': 4, 'bedrooms': 2, 'beds': 2, 'bathrooms': 2,
        'property_type': 'Entire place', 'category': 'Tropical',
        'latitude': -8.4095, 'longitude': 115.1889,
        'amenities': ['Wifi', 'Kitchen', 'Pool', 'Air conditioning', 'Breakfast'],
    },
    {
        'title': 'Lakeside Retreat with Private Dock',
        'description': 'A peaceful lakeside getaway with a private dock for swimming and fishing. Enjoy morning coffee on the deck while watching the sunrise reflect off the calm waters. Canoes and kayaks included. Perfect for a family vacation.',
        'address': '22 Lakeshore Lane', 'city': 'Lake Tahoe', 'state': 'CA', 'country': 'United States',
        'price_per_night': 310, 'cleaning_fee': 65, 'max_guests': 10, 'bedrooms': 5, 'beds': 7, 'bathrooms': 3,
        'property_type': 'Entire place', 'category': 'Lake',
        'latitude': 39.0968, 'longitude': -120.0324,
        'amenities': ['Wifi', 'Kitchen', 'Free parking', 'Heating', 'BBQ grill', 'Pets allowed'],
    },
    {
        'title': 'Charming Countryside Farmhouse with Views',
        'description': 'Step back in time at this beautifully restored farmhouse in the rolling Tuscan countryside. Enjoy panoramic vineyard views, fresh farm produce, and the authentic slow life. Perfect for couples and families seeking a peaceful escape from city life.',
        'address': 'Via delle Vigne 7', 'city': 'Siena', 'state': 'Tuscany', 'country': 'Italy',
        'price_per_night': 175, 'cleaning_fee': 45, 'max_guests': 6, 'bedrooms': 3, 'beds': 3, 'bathrooms': 2,
        'property_type': 'Entire place', 'category': 'Countryside',
        'latitude': 43.3183, 'longitude': 11.3307,
        'amenities': ['Wifi', 'Kitchen', 'Free parking', 'BBQ grill', 'Breakfast', 'Pets allowed'],
    },
]

with app.app_context():
    print("[*] Resetting database...")
    db.drop_all()
    db.create_all()

    print("[*] Creating amenities...")
    amenity_map = {}
    for name, icon in AMENITIES:
        a = Amenity(name=name, icon=icon)
        db.session.add(a)
        amenity_map[name] = a
    db.session.flush()

    print("[*] Creating users...")
    host = User(name='Sarah Johnson', email='host@demo.com', is_host=True)
    host.set_password('password123')

    guest = User(name='Alex Chen', email='guest@demo.com', is_host=False)
    guest.set_password('password123')

    db.session.add_all([host, guest])
    db.session.flush()

    print("[*] Creating properties...")
    for pdata in PROPERTIES:
        amenity_names = pdata.pop('amenities')
        prop = Property(**pdata, host_id=host.id)
        prop.amenities = [amenity_map[n] for n in amenity_names if n in amenity_map]
        db.session.add(prop)
    db.session.flush()

    print("[*] Creating sample bookings and reviews...")
    from app.models import Property as Prop
    first_prop = Prop.query.first()
    if first_prop:
        past_checkin  = date.today() - timedelta(days=20)
        past_checkout = date.today() - timedelta(days=15)
        nights = (past_checkout - past_checkin).days
        base = nights * first_prop.price_per_night
        svc  = round(base * first_prop.service_fee_pct, 2)
        booking = Booking(
            property_id=first_prop.id, guest_id=guest.id,
            check_in=past_checkin, check_out=past_checkout,
            guests=2, nights=nights, base_price=base,
            cleaning_fee=first_prop.cleaning_fee, service_fee=svc,
            total_price=round(base + first_prop.cleaning_fee + svc, 2),
            status='completed'
        )
        db.session.add(booking)
        db.session.flush()

        # Removed seeded review so we can test the 'Leave a review' flow.
        # (host leaving own review – just for demo data)

    db.session.commit()
    print("\nDatabase seeded successfully!")
    print("=" * 45)
    print("Demo accounts:")
    print("  Host  -> host@demo.com  / password123")
    print("  Guest -> guest@demo.com / password123")
    print("=" * 45)
    print("Run the app: python run.py")
