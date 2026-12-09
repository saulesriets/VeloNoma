import os
from flask import Flask, redirect, url_for
from models import db, User
from flask_login import LoginManager
from routes_auth import auth_bp
from routes_listings import listings_bp
from routes_requests import requests_bp

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-123'

basedir = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', 'sqlite:///' + os.path.join(basedir, 'database.db'))
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

app.config['UPLOAD_FOLDER'] = os.path.join('static', 'uploads')
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

db.init_app(app)

login_manager = LoginManager()
login_manager.login_view = 'auth.login'
login_manager.init_app(app)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

app.register_blueprint(auth_bp)
app.register_blueprint(listings_bp)
app.register_blueprint(requests_bp)

# --- NEW CODE HERE ---
with app.app_context():
    db.create_all()
    # Import and run the seed function here
    from seed_data import seed_database
    seed_database()
# ---------------------

# ... (imports)
from routes_admin import admin_bp # Add this
# ... (app setup)
app.register_blueprint(admin_bp) # Add this

@app.route('/reset-db-secret-123')
def reset_db():
    from models import db
    db.drop_all()
    db.create_all()
    from seed_data import seed_database
    seed_database()
    return "Database reset and seeded successfully!"

if __name__ == '__main__':
    app.run(debug=True)