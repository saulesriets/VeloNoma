from flask import Blueprint, render_template, request, redirect, url_for, flash
from models import db, Listing
from flask_login import login_required, current_user
from datetime import datetime

listings_bp = Blueprint('listings', __name__)

@listings_bp.route('/')
def index():
    # Basic Filtering Logic
    query = Listing.query.filter_by(statuss='aktīvs')
    
    search = request.args.get('search')
    max_price = request.args.get('max_price')
    
    if search:
        query = query.filter(Listing.nosaukums.contains(search))
    if max_price:
        query = query.filter(Listing.cena <= float(max_price))
        
    listings = query.all()
    return render_template('listings.html', listings=listings)

@listings_bp.route('/create', methods=['GET', 'POST'])
@login_required
def create():
    if request.method == 'POST':
        new_listing = Listing(
            lietotaja_id=current_user.id,
            nosaukums=request.form.get('nosaukums'),
            apraksts=request.form.get('apraksts'),
            cena=float(request.form.get('cena')),
            pieejams_no=datetime.strptime(request.form.get('no'), '%Y-%m-%d').date(),
            pieejams_lidz=datetime.strptime(request.form.get('lidz'), '%Y-%m-%d').date()
        )
        db.session.add(new_listing)
        db.session.commit()
        flash('Sludinājums publicēts!', 'success')
        return redirect(url_for('listings.my_listings'))
    return render_template('listing_form.html')

@listings_bp.route('/my-listings')
@login_required
def my_listings():
    listings = Listing.query.filter_by(lietotaja_id=current_user.id, statuss='aktīvs').all()
    return render_template('my_listings.html', listings=listings)

@listings_bp.route('/delete/<int:id>')
@login_required
def delete(id):
    listing = Listing.query.get_or_404(id)
    if listing.lietotaja_id == current_user.id:
        listing.statuss = 'dzēsts' # Soft delete
        db.session.commit()
        flash('Sludinājums dzēsts', 'info')
    return redirect(url_for('listings.my_listings'))