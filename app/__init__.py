from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from config import config
import os

def datefmt(dt, fmt):
    """Cross-platform date formatting — replaces %-d (Linux) with day sans leading zero."""
    if dt is None:
        return ''
    # Replace %-d with day number without leading zero
    result = fmt.replace('%-d', str(dt.day))
    return dt.strftime(result)

db = SQLAlchemy()
login_manager = LoginManager()
login_manager.login_view = 'auth.login'
login_manager.login_message = 'Please log in to access this page.'
login_manager.login_message_category = 'info'

def create_app(config_name='default'):
    app = Flask(__name__)
    app.config.from_object(config[config_name])

    db.init_app(app)
    login_manager.init_app(app)

    # Register custom template filters
    app.jinja_env.filters['datefmt'] = datefmt

    # Ensure upload folder exists
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

    # Register blueprints
    from app.auth import auth as auth_blueprint
    app.register_blueprint(auth_blueprint, url_prefix='/auth')

    from app.listings import listings as listings_blueprint
    app.register_blueprint(listings_blueprint)

    from app.bookings import bookings as bookings_blueprint
    app.register_blueprint(bookings_blueprint, url_prefix='/bookings')

    from app.reviews import reviews as reviews_blueprint
    app.register_blueprint(reviews_blueprint, url_prefix='/reviews')

    from app.wishlist import wishlist as wishlist_blueprint
    app.register_blueprint(wishlist_blueprint, url_prefix='/wishlist')

    from app.dashboard import dashboard as dashboard_blueprint
    app.register_blueprint(dashboard_blueprint, url_prefix='/dashboard')

    return app
