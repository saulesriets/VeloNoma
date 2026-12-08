import os
from flask import Flask, redirect, url_for
from models import db, User
from flask_login import LoginManager
from routes_auth import auth_bp
from routes_listings import listings_bp
from routes_requests import requests_bp

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-123'

# Database Setup (Works locally with SQLite, Render uses PostgreSQL)
basedir = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', 'sqlite:///' + os.path.join(basedir, 'database.db'))
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

login_manager = LoginManager()
login_manager.login_view = 'auth.login'
login_manager.init_app(app)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Register Blueprints
app.register_blueprint(auth_bp)
app.register_blueprint(listings_bp)
app.register_blueprint(requests_bp)

# Create DB tables if they don't exist
with app.app_context():
    db.create_all()

if __name__ == '__main__':
    app.run(debug=True)