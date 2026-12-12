import os
import random
import requests
from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app
from models import db, Listing, Attels, Request
from flask_login import login_required, current_user
from datetime import date, datetime

listings_bp = Blueprint('listings', __name__)

# List of random placeholder images for bikes
RANDOM_BIKE_IMAGES = [
    "https://images.unsplash.com/photo-1485965120184-e220f721d03e?w=500&q=80",
    "https://images.unsplash.com/photo-1532298229144-0ec0c57515c7?w=500&q=80",
    "https://images.unsplash.com/photo-1571068316344-75bc76f77890?w=500&q=80",
    "https://images.unsplash.com/photo-1502744688674-c619d1586c9e?w=500&q=80",
    "https://images.unsplash.com/photo-1511994298241-608e28f14fde?w=500&q=80"
]

@listings_bp.route('/')
@login_required
def index():
    query = Listing.query.filter_by(statuss='aktīvs')
    
    search = request.args.get('search')
    max_price = request.args.get('max_price')
    city = request.args.get('city')
    rental_date = request.args.get('date_from')
    
    if search:
        query = query.filter(Listing.nosaukums.contains(search))
    if max_price:
        try:
            query = query.filter(Listing.cena <= float(max_price))
        except ValueError:
            pass
    if city:
        query = query.filter(Listing.pilseta.contains(city))

    if rental_date:
        try:
            selected_date = datetime.strptime(rental_date, '%Y-%m-%d').date()
            query = query.filter(
                Listing.pieejams_no <= selected_date,
                Listing.pieejams_lidz >= selected_date
            )
        except ValueError:
            pass
        
    listings = query.all()
    return render_template('listings.html', listings=listings)

@listings_bp.route('/listing/<int:id>')
@login_required
def view_listing(id):
    listing = Listing.query.get_or_404(id)
    
    already_applied = False
    if current_user.is_authenticated:
        existing_req = Request.query.filter_by(sludinajuma_id=listing.id, pieteikuma_autor_id=current_user.id).first()
        if existing_req:
            already_applied = True

    return render_template('listing_detail.html', listing=listing, already_applied=already_applied)

@listings_bp.route('/create', methods=['GET', 'POST'])
@login_required
def create():
    if request.method == 'POST':
        try:
            available_from = datetime.strptime(request.form.get('no'), '%Y-%m-%d').date()
            available_until = datetime.strptime(request.form.get('lidz'), '%Y-%m-%d').date()
        except (TypeError, ValueError):
            flash('Lūdzu, norādiet derīgus pieejamības datumus.', 'error')
            return render_template('listing_form.html', today=date.today().isoformat())

        today = date.today()
        if available_from < today or available_until < today:
            flash('Pieejamības datumi nevar būt agrāki par šodienu.', 'error')
            return render_template('listing_form.html', today=today.isoformat())
        if available_from > available_until:
            flash('Sākuma datums nevar būt vēlāk par beigu datumu.', 'error')
            return render_template('listing_form.html', today=today.isoformat())

        address = request.form.get('pilseta')
        
        lat, lon = None, None
        if address:
            try:
                headers = {'User-Agent': 'VeloNomaApp/1.0'}
                geo_url = f"https://nominatim.openstreetmap.org/search?q={address}&format=json&limit=1"
                response = requests.get(geo_url, headers=headers)
                data = response.json()
                if data:
                    lat = float(data[0]['lat'])
                    lon = float(data[0]['lon'])
            except Exception as e:
                print(f"Geocoding error: {e}")

        new_listing = Listing(
            lietotaja_id=current_user.id,
            nosaukums=request.form.get('nosaukums'),
            apraksts=request.form.get('apraksts'),
            cena=float(request.form.get('cena')),
            pieejams_no=available_from,
            pieejams_lidz=available_until,
            pilseta=address,
            lat=lat,
            lon=lon
        )
        db.session.add(new_listing)
        db.session.commit()

        random_image_url = random.choice(RANDOM_BIKE_IMAGES)
        new_image = Attels(
            sludinajuma_id=new_listing.id, 
            fails=random_image_url,
            galvenais=True
        )
        db.session.add(new_image)
        db.session.commit()

        flash('Sludinājums publicēts!', 'success')
        return redirect(url_for('listings.my_listings'))
    
    return render_template('listing_form.html', today=date.today().isoformat())

@listings_bp.route('/my-listings')
@login_required
def my_listings():
    # Get user's listings
    listings = Listing.query.filter_by(lietotaja_id=current_user.id, statuss='aktīvs').all()
    
    # Get all requests made TO the user's listings
    received_requests = Request.query.join(Listing).filter(Listing.lietotaja_id == current_user.id).all()
    
    # Get all requests SENT BY the user
    sent_requests = Request.query.filter_by(pieteikuma_autor_id=current_user.id).all()
    
    return render_template('my_listings.html', 
                           listings=listings, 
                           received_requests=received_requests,
                           sent_requests=sent_requests)

@listings_bp.route('/edit/<int:id>', methods=['GET', 'POST'])
@login_required
def edit_listing(id):
    listing = Listing.query.get_or_404(id)
    if listing.lietotaja_id != current_user.id:
        flash('Jums nav tiesību rediģēt šo sludinājumu.', 'error')
        return redirect(url_for('listings.my_listings'))

    if request.method == 'POST':
        listing.nosaukums = request.form.get('nosaukums')
        listing.apraksts = request.form.get('apraksts')
        listing.cena = float(request.form.get('cena'))
        listing.pilseta = request.form.get('pilseta')
        listing.pieejams_no = datetime.strptime(request.form.get('no'), '%Y-%m-%d').date()
        listing.pieejams_lidz = datetime.strptime(request.form.get('lidz'), '%Y-%m-%d').date()
        
        if listing.pilseta:
            try:
                headers = {'User-Agent': 'VeloNomaApp/1.0'}
                geo_url = f"https://nominatim.openstreetmap.org/search?q={listing.pilseta}&format=json&limit=1"
                response = requests.get(geo_url, headers=headers)
                data = response.json()
                if data:
                    listing.lat = float(data[0]['lat'])
                    listing.lon = float(data[0]['lon'])
            except Exception:
                pass

        db.session.commit()
        flash('Sludinājums atjaunināts!', 'success')
        return redirect(url_for('listings.my_listings'))
        
    return render_template('edit_listing.html', listing=listing)

@listings_bp.route('/delete/<int:id>')
@login_required
def delete(id):
    listing = Listing.query.get_or_404(id)
    if listing.lietotaja_id == current_user.id:
        listing.statuss = 'dzēsts'
        db.session.commit()
        flash('Sludinājums dzēsts', 'info')
    return redirect(url_for('listings.my_listings'))