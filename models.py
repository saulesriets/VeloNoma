from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime

db = SQLAlchemy()

# T1: Lietotaji
class User(UserMixin, db.Model):
    __tablename__ = 'lietotaji'
    id = db.Column(db.Integer, primary_key=True)
    lietotajvards = db.Column(db.String(80), unique=True, nullable=False)
    vards = db.Column(db.String(80), nullable=False)
    uzvards = db.Column(db.String(80), nullable=False)
    e_pasts = db.Column(db.String(120), unique=True, nullable=False)
    parole = db.Column(db.String(200), nullable=False) # Store hashed
    admin = db.Column(db.Boolean, default=False)

# T2: Sludinajumi
class Listing(db.Model):
    __tablename__ = 'sludinajumi'
    id = db.Column(db.Integer, primary_key=True)
    lietotaja_id = db.Column(db.Integer, db.ForeignKey('lietotaji.id'), nullable=False)
    nosaukums = db.Column(db.String(100), nullable=False)
    apraksts = db.Column(db.Text, nullable=False)
    cena = db.Column(db.Float, nullable=False)
    pieejams_no = db.Column(db.Date, nullable=False)
    pieejams_lidz = db.Column(db.Date, nullable=False)
    statuss = db.Column(db.String(20), default='aktīvs') # aktīvs, dzēsts
    
    # Relationship
    owner = db.relationship('User', backref='listings')

# T3: N_Pieteikumi
class Request(db.Model):
    __tablename__ = 'n_pieteikumi'
    id = db.Column(db.Integer, primary_key=True)
    sludinajuma_id = db.Column(db.Integer, db.ForeignKey('sludinajumi.id'), nullable=False)
    pieteikuma_autor_id = db.Column(db.Integer, db.ForeignKey('lietotaji.id'), nullable=False)
    statuss = db.Column(db.String(20), default='gaida') # gaida, apstiprinats, noraidits
    
    listing = db.relationship('Listing', backref='requests')
    applicant = db.relationship('User', backref='my_requests')