from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime

db = SQLAlchemy()

class User(UserMixin, db.Model):
    __tablename__ = 'lietotaji'
    id = db.Column(db.Integer, primary_key=True)
    lietotajvards = db.Column(db.String(80), unique=True, nullable=False)
    vards = db.Column(db.String(80), nullable=False)
    uzvards = db.Column(db.String(80), nullable=False)
    e_pasts = db.Column(db.String(120), unique=True, nullable=False)
    telefons = db.Column(db.String(20), nullable=True)
    parole = db.Column(db.String(200), nullable=False)
    admin = db.Column(db.Boolean, default=False)
    autorizets = db.Column(db.Boolean, default=False, nullable=False)
    # NEW: Account Status (active, limited, closed)
    konta_statuss = db.Column(db.String(20), default='aktīvs')


class Listing(db.Model):
    __tablename__ = 'sludinajumi'
    id = db.Column(db.Integer, primary_key=True)
    lietotaja_id = db.Column(db.Integer, db.ForeignKey('lietotaji.id'), nullable=False)
    nosaukums = db.Column(db.String(100), nullable=False)
    apraksts = db.Column(db.Text, nullable=False)
    cena = db.Column(db.Float, nullable=False)
    pieejams_no = db.Column(db.Date, nullable=False)
    pieejams_lidz = db.Column(db.Date, nullable=False)
    
    # Store full address here
    pilseta = db.Column(db.String(200), nullable=True) 
    
    # New columns for map coordinates
    lat = db.Column(db.Float, nullable=True)
    lon = db.Column(db.Float, nullable=True)
    
    statuss = db.Column(db.String(20), default='aktīvs')
    
    owner = db.relationship('User', backref='listings')
    images = db.relationship('Attels', backref='listing', cascade="all, delete-orphan")

class Attels(db.Model):
    __tablename__ = 'atteli'
    id = db.Column(db.Integer, primary_key=True)
    sludinajuma_id = db.Column(db.Integer, db.ForeignKey('sludinajumi.id'), nullable=False)
    fails = db.Column(db.String(500), nullable=False) 
    galvenais = db.Column(db.Boolean, default=False)

class Request(db.Model):
    __tablename__ = 'n_pieteikumi'
    id = db.Column(db.Integer, primary_key=True)
    sludinajuma_id = db.Column(db.Integer, db.ForeignKey('sludinajumi.id'), nullable=False)
    pieteikuma_autor_id = db.Column(db.Integer, db.ForeignKey('lietotaji.id'), nullable=False)
    nomas_sakums = db.Column(db.Date, nullable=False)
    nomas_beigas = db.Column(db.Date, nullable=False)
    statuss = db.Column(db.String(20), default='gaida')
    
    # Link to the new Contract table
    ligums = db.relationship('Ligums', backref='request', uselist=False)
    
    listing = db.relationship('Listing', backref='requests')
    applicant = db.relationship('User', backref='my_requests')

# NEW: The Contract Table (N_Ligumi)
class Ligums(db.Model):
    __tablename__ = 'n_ligumi'
    id = db.Column(db.Integer, primary_key=True)
    pieteikuma_id = db.Column(db.Integer, db.ForeignKey('n_pieteikumi.id'), nullable=False)
    
    # We generate a unique contract number based on the ID later
    liguma_nummurs = db.Column(db.String(50), nullable=True) 
    saturs = db.Column(db.Text, nullable=True) # The terms text
    
    # Signature tracking
    nomnieks_parakstijis = db.Column(db.Boolean, default=False)
    irejs_parakstijis = db.Column(db.Boolean, default=False)
    
    statuss = db.Column(db.String(20), default='gaida') # gaida, dala, apstiprinats
    noslegts = db.Column(db.Boolean, default=False)
    ir_apmaksats = db.Column(db.Boolean, default=False)
    
    izveidots = db.Column(db.DateTime, default=datetime.utcnow)

# NEW: Admin Audit Log (From previous step)
class AuditLog(db.Model):
    __tablename__ = 'izmainu_vesture'
    id = db.Column(db.Integer, primary_key=True)
    admin_id = db.Column(db.Integer, db.ForeignKey('lietotaji.id'), nullable=False)
    target_user_id = db.Column(db.Integer, db.ForeignKey('lietotaji.id'), nullable=False)
    darbiba = db.Column(db.String(100), nullable=False)
    pamatojums = db.Column(db.Text, nullable=True)
    izveidots = db.Column(db.DateTime, default=datetime.utcnow)

    admin = db.relationship('User', foreign_keys=[admin_id])
    target_user = db.relationship('User', foreign_keys=[target_user_id])