from app import create_app, db
from app.models import User, Property, Booking, Review, Wishlist

app = create_app()

@app.shell_context_processor
def make_shell_context():
    return dict(db=db, User=User, Property=Property, Booking=Booking, Review=Review, Wishlist=Wishlist)

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True, port=5000)
