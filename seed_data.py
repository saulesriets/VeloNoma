from models import db, User, Listing, Attels
from werkzeug.security import generate_password_hash
from datetime import date, timedelta
import random

def seed_database():
    RANDOM_BIKE_IMAGES = [
        "https://images.unsplash.com/photo-1485965120184-e220f721d03e?w=500&q=80",
        "https://images.unsplash.com/photo-1532298229144-0ec0c57515c7?w=500&q=80",
        "https://images.unsplash.com/photo-1571068316344-75bc76f77890?w=500&q=80",
        "https://images.unsplash.com/photo-1502744688674-c619d1586c9e?w=500&q=80",
        "https://images.unsplash.com/photo-1511994298241-608e28f14fde?w=500&q=80"
    ]

    base_lat = 56.5047
    base_lon = 21.0124

    # Helper function to create a user if they don't exist
    def create_user(username, vards, uzvards, email, phone, is_admin=False):
        user = User.query.filter_by(lietotajvards=username).first()
        if not user:
            user = User(
                lietotajvards=username,
                vards=vards,
                uzvards=uzvards,
                e_pasts=email,
                telefons=phone,
                parole=generate_password_hash('123', method='pbkdf2:sha256'),
                admin=is_admin,
                autorizets=True
            )
            db.session.add(user)
            db.session.commit()
            print(f"Created User: {username}")
        return user

    # 1. Create the 3 Users
    admin = create_user('Admin1', 'Admin', 'Administrators', 'admin1@example.com', '00000000', is_admin=True)
    test1 = create_user('Test1', 'Jānis', 'Bērziņš', 'test1@example.com', '29111111')
    test2 = create_user('Test2', 'Andrejs', 'Vilks', 'test2@example.com', '29222222')

    # Helper function to generate 3 listings for a user
    def generate_listings(user, start_index):
        # Check if the user already has listings
        if len(user.listings) == 0:
            for i in range(1, 4):
                lat = base_lat + random.uniform(-0.01, 0.01)
                lon = base_lon + random.uniform(-0.01, 0.01)
                
                new_listing = Listing(
                    lietotaja_id=user.id,
                    nosaukums=f"Velosipēds {start_index + i}",
                    apraksts=f"Labs velosipēds ikdienas lietošanai. Pieder {user.lietotajvards}.",
                    cena=float(random.randint(5, 15)),
                    pieejams_no=date.today(),
                    pieejams_lidz=date.today() + timedelta(days=30),
                    pilseta="Bāriņu iela 25, Liepāja",
                    lat=lat,
                    lon=lon,
                    statuss='aktīvs'
                )
                db.session.add(new_listing)
                db.session.commit()

                # Add a random image
                new_image = Attels(
                    sludinajuma_id=new_listing.id,
                    fails=random.choice(RANDOM_BIKE_IMAGES),
                    galvenais=True
                )
                db.session.add(new_image)
                db.session.commit()
            print(f"Created 3 Test Listings for {user.lietotajvards}")

    # 2. Generate listings for Test1 and Test2
    generate_listings(test1, 0)
    generate_listings(test2, 3) # Start numbering from 4 for Test2