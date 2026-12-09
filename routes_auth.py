from flask import Blueprint, render_template, request, redirect, url_for, flash
from models import db, User
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')
        phone = request.form.get('phone')
        
        # Check if passwords match
        if password != confirm_password:
            flash('Paroles nesakrīt!', 'error')
            return redirect(url_for('auth.register'))

        # Check if user exists
        user = User.query.filter((User.lietotajvards == username) | (User.e_pasts == email)).first()
        if user:
            flash('Lietotājvārds vai e-pasts jau aizņemts', 'error')
            return redirect(url_for('auth.register'))

        # Determine which button was clicked based on the 'action' value
        action = request.form.get('action')
        is_verified = True if action == 'verify' else False

        new_user = User(
            lietotajvards=username,
            vards=request.form.get('vards'),
            uzvards=request.form.get('uzvards'),
            e_pasts=email,
            telefons=phone,
            parole=generate_password_hash(password, method='pbkdf2:sha256'),
            autorizets=is_verified # Set the boolean here
        )
        db.session.add(new_user)
        db.session.commit()
        
        flash('Konts izveidots! Lūdzu piesakies.', 'success')
        return redirect(url_for('auth.login'))
        
    return render_template('register.html')

# ... keep the login, logout, and profile routes exactly as they were ...
@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        login_input = request.form.get('email') 
        password = request.form.get('password')
        user = User.query.filter((User.lietotajvards == login_input) | (User.e_pasts == login_input)).first()
        
        if user and check_password_hash(user.parole, password):
            login_user(user)
            # NEW: Redirect admin straight to their dashboard
            if user.admin:
                return redirect(url_for('admin.user_list'))
            return redirect(url_for('listings.index'))
        flash('Nepareizs lietotājvārds/e-pasts vai parole', 'error')
    return render_template('login.html')

@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('auth.login'))

@auth_bp.route('/profile')
@login_required
def profile():
    return render_template('profile.html', user=current_user)

@auth_bp.route('/profile/edit', methods=['GET', 'POST'])
@login_required
def edit_profile():
    if request.method == 'POST':
        new_username = request.form.get('lietotajvards')
        
        # Check if username is taken by someone else
        if new_username != current_user.lietotajvards:
            existing_user = User.query.filter_by(lietotajvards=new_username).first()
            if existing_user:
                flash('Šis lietotājvārds jau ir aizņemts!', 'error')
                return redirect(url_for('auth.edit_profile'))

        # Update fields
        current_user.lietotajvards = new_username
        current_user.vards = request.form.get('vards')
        current_user.uzvards = request.form.get('uzvards')
        current_user.e_pasts = request.form.get('e_pasts')
        current_user.telefons = request.form.get('telefons')
        
        # Optional: Password change
        new_password = request.form.get('parole')
        if new_password and new_password.strip() != "":
            current_user.parole = generate_password_hash(new_password, method='pbkdf2:sha256')

        db.session.commit()
        flash('Profila informācija atjaunināta!', 'success')
        return redirect(url_for('auth.profile'))
        
    return render_template('edit_profile.html', user=current_user)

@auth_bp.route('/profile/verify', methods=['POST'])
@login_required
def verify_identity():
    # Auto-verify the user
    current_user.autorizets = True
    db.session.commit()
    flash('Jūsu identitāte ir veiksmīgi verificēta!', 'success')
    return redirect(url_for('auth.profile'))