from flask import Blueprint, render_template, request, redirect, url_for, flash
from models import db, Listing, Request, Ligums
from flask_login import login_required, current_user
from datetime import datetime

requests_bp = Blueprint('requests', __name__)

@requests_bp.route('/my-requests')
@login_required
def my_requests():
    reqs = Request.query.filter_by(pieteikuma_autor_id=current_user.id).order_by(Request.id.desc()).all()
    return render_template('my_requests.html', requests=reqs)

@requests_bp.route('/create-request/<int:listing_id>', methods=['GET', 'POST'])
@login_required
def create_request(listing_id):
    listing = Listing.query.get_or_404(listing_id)
    
    if listing.lietotaja_id == current_user.id:
        flash('Jūs nevarat pieteikties savam sludinājumam!', 'error')
        return redirect(url_for('listings.view_listing', id=listing.id))

    if request.method == 'POST':
        date_from = request.form.get('nomas_sakums')
        date_to = request.form.get('nomas_beigas')
        
        try:
            start_date = datetime.strptime(date_from, '%Y-%m-%d').date()
            end_date = datetime.strptime(date_to, '%Y-%m-%d').date()
            
            if start_date > end_date:
                flash('Sākuma datumam jābūt pirms beigu datuma!', 'error')
                return redirect(url_for('requests.create_request', listing_id=listing.id))

            if start_date < listing.pieejams_no or end_date > listing.pieejams_lidz:
                flash('Izvēlētais datums neietilpst velosipēda piejamības periodā!', 'error')
                return redirect(url_for('requests.create_request', listing_id=listing.id))
                
            new_req = Request(
                sludinajuma_id=listing.id,
                pieteikuma_autor_id=current_user.id,
                nomas_sakums=start_date,
                nomas_beigas=end_date
            )
            db.session.add(new_req)
            db.session.commit()
            
            return redirect(url_for('requests.request_confirmation', req_id=new_req.id))
            
        except ValueError:
            flash('Lūdzu, ievadiet korektus datumus.', 'error')
            
    return render_template('request_form.html', listing=listing)

@requests_bp.route('/request-confirmation/<int:req_id>')
@login_required
def request_confirmation(req_id):
    req = Request.query.get_or_404(req_id)
    if req.pieteikuma_autor_id != current_user.id:
        return redirect(url_for('listings.index'))
    return render_template('request_success.html', req=req)

@requests_bp.route('/manage-request/<int:req_id>/<action>')
@login_required
def manage_request(req_id, action):
    req = Request.query.get_or_404(req_id)
    
    if req.listing.lietotaja_id != current_user.id:
        flash('Jums nav tiesību veikt šo darbību!', 'error')
        return redirect(url_for('listings.index'))

    if action == 'accept':
        req.statuss = 'apstiprinats'
        other_reqs = Request.query.filter(Request.sludinajuma_id == req.sludinajuma_id, Request.id != req.id, Request.statuss == 'gaida').all()
        for o in other_reqs:
            o.statuss = 'noraidits'
        flash('Pieteikums apstiprināts!', 'success')
        
    elif action == 'deny':
        req.statuss = 'noraidits'
        flash('Pieteikums noraidīts.', 'info')
    
    db.session.commit()
    return redirect(url_for('listings.my_listings'))


@requests_bp.route('/contract/create/<int:req_id>')
@login_required
def create_contract(req_id):
    req = Request.query.get_or_404(req_id)
    if current_user.id not in [req.pieteikuma_autor_id, req.listing.lietotaja_id]:
        flash('Nav tiesību!', 'error')
        return redirect(url_for('listings.index'))
        
    if req.statuss != 'apstiprinats':
        flash('Līgumu var veidot tikai pēc pieteikuma apstiprināšanas.', 'error')
        return redirect(url_for('requests.my_requests'))
    
    # Create the contract in the DB if it doesn't exist yet
    if not req.ligums:
        new_contract = Ligums(
            pieteikuma_id=req.id,
            liguma_nummurs=f"L-{req.id}-{datetime.now().year}",
            saturs="Pakalpojuma līgums par velosipēda nomu...",
            statuss='gaida'
        )
        db.session.add(new_contract)
        db.session.commit()
        req = Request.query.get(req_id) # Refresh to get the relationship
        
    # If current user already signed, push them to the terms page to view
    if (current_user.id == req.listing.lietotaja_id and req.ligums.nomnieks_parakstijis) or \
       (current_user.id == req.pieteikuma_autor_id and req.ligums.irejs_parakstijis):
        return redirect(url_for('requests.contract_terms', req_id=req.id))
        
    return render_template('contract_form.html', req=req)

@requests_bp.route('/contract/terms/<int:req_id>')
@login_required
def contract_terms(req_id):
    req = Request.query.get_or_404(req_id)
    if current_user.id not in [req.pieteikuma_autor_id, req.listing.lietotaja_id]:
        return redirect(url_for('listings.index'))
    
    if not req.ligums:
        return redirect(url_for('requests.create_contract', req_id=req.id))

    is_signed = False
    if current_user.id == req.listing.lietotaja_id:
        is_signed = req.ligums.nomnieks_parakstijis
    elif current_user.id == req.pieteikuma_autor_id:
        is_signed = req.ligums.irejs_parakstijis
        
    return render_template('contract_terms.html', req=req, is_signed=is_signed)

@requests_bp.route('/contract/sign/<int:req_id>', methods=['POST'])
@login_required
def sign_contract(req_id):
    req = Request.query.get_or_404(req_id)
    if current_user.id not in [req.pieteikuma_autor_id, req.listing.lietotaja_id] or not req.ligums:
        return redirect(url_for('listings.index'))

    if (current_user.id == req.listing.lietotaja_id and req.ligums.nomnieks_parakstijis) or \
       (current_user.id == req.pieteikuma_autor_id and req.ligums.irejs_parakstijis):
        flash('Jūs jau esat parakstījis šo līgumu.', 'error')
        return redirect(url_for('requests.contract_terms', req_id=req.id))

    if current_user.id == req.listing.lietotaja_id:
        req.ligums.nomnieks_parakstijis = True
    elif current_user.id == req.pieteikuma_autor_id:
        req.ligums.irejs_parakstijis = True
        
    # Check if both signed
    if req.ligums.nomnieks_parakstijis and req.ligums.irejs_parakstijis:
        req.ligums.statuss = 'apstiprinats'
        req.ligums.noslegts = True
    else:
        req.ligums.statuss = 'dala'
        
    db.session.commit()
    
    if req.ligums.noslegts:
        return render_template('contract_success.html', req=req, success=True)
    else:
        return render_template('contract_success.html', req=req, success=False)

@requests_bp.route('/contract/pay/<int:req_id>', methods=['GET', 'POST'])
@login_required
def pay_contract(req_id):
    req = Request.query.get_or_404(req_id)
    if not req.ligums or current_user.id != req.pieteikuma_autor_id:
        return redirect(url_for('requests.my_requests'))
        
    if req.ligums.ir_apmaksats:
        return redirect(url_for('requests.exchange_info', req_id=req.id))

    if request.method == 'POST':
        req.ligums.ir_apmaksats = True
        db.session.commit()
        flash('Maksājums veiksmīgi veikts!', 'success')
        return redirect(url_for('requests.exchange_info', req_id=req.id))
        
    return render_template('payment_form.html', req=req)

@requests_bp.route('/contract/exchange/<int:req_id>')
@login_required
def exchange_info(req_id):
    req = Request.query.get_or_404(req_id)
    if current_user.id not in [req.pieteikuma_autor_id, req.listing.lietotaja_id] or not req.ligums:
        return redirect(url_for('listings.index'))
        
    return render_template('exchange_info.html', req=req, current_user=current_user)

@requests_bp.route('/contract/cancel/<int:req_id>')
@login_required
def cancel_contract(req_id):
    req = Request.query.get_or_404(req_id)
    if current_user.id in [req.pieteikuma_autor_id, req.listing.lietotaja_id] and req.ligums:
        db.session.delete(req.ligums)
        db.session.commit()
        flash('Līguma izveide atcelta.', 'info')
    return redirect(url_for('listings.my_listings'))