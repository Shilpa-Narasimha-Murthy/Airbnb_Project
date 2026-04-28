from flask import Blueprint

wishlist = Blueprint('wishlist', __name__)

from app.wishlist import routes
