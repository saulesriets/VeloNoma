from flask import Blueprint, render_template, request, redirect, url_for, flash
from models import db, Listing, Request
from flask_login import login_required, current_user

requests_bp = Blueprint('requests', __name__)

# User applies for a listing
@requests_bp.route('/apply/<int:listing_id>', methods=['POST'])
@login_required
def apply(listing_id):
    listing = Listing.query.get_or_404(listing_id)
    
    # Check if already applied
    existing = Request.query.filter_by(sludinajuma_id=listing_id, pieteikuma_autor_id=current_user.id).first()
    if existing:
        flash('Jūs jau esat pieteicies šim sludinājumam!', 'warning')
    else:
        new_req = Request(
            sludinajuma_id=listing_id,
            pieteikuma_autor_id=current_user.id
        )
        db.session.add(new_req)
        db.session.commit()
        flash('Pieteikums nosūtīts!', 'success')
    
    return redirect(url_for('listings.index'))

# User views their sent requests (L8)
@requests_bp.route('/my-requests')
@login_required
def my_requests():
    reqs = Request.query.filter_by(pieteikuma_autor_id=current_user.id).all()
    return render_template('my_requests.html', requests=reqs)

# Owner accepts/denies a request
@requests_bp.route('/manage-request/<int:req_id>/<action>')
@login_required
def manage_request(req_id, action):
    req = Request.query.get_or_404(req_id)
    # Ensure current user owns the listing
    if req.listing.lietotaja_id != current_user.id:
        flash('Nav tiesību!', 'error')
        return redirect(url_for('listings.index'))

    if action == 'accept':
        req.statuss = 'apstiprinats'
        # Optional: Reject all others for this listing
        other_reqs = Request.query.filter(Request.sludinajuma_id == req.sludinajuma_id, Request.id != req.id).all()
        for o in other_reqs:
            o.statuss = 'noraidits'
    elif action == 'deny':
        req.statuss = 'noraidits'
    
    db.session.commit()
    flash('Statuss atjaunināts', 'success')
    return redirect(url_for('listings.my_listings'))