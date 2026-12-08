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
        
        # Check if user exists
        user = User.query.filter_by(lietotajvards=username).first()
        if user:
            flash('Lietotājvārds jau aizņemts', 'error')
            return redirect(url_for('auth.register'))

        new_user = User(
            lietotajvards=username,
            vards=request.form.get('vards'),
            uzvards=request.form.get('uzvards'),
            e_pasts=email,
            parole=generate_password_hash(password, method='pbkdf2:sha256')
        )
        db.session.add(new_user)
        db.session.commit()
        flash('Konts izveidots! Lūdzu piesakies.', 'success')
        return redirect(url_for('auth.login'))
    return render_template('register.html')

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        user = User.query.filter_by(e_pasts=request.form.get('email')).first()
        if user and check_password_hash(user.parole, request.form.get('password')):
            login_user(user)
            return redirect(url_for('listings.index'))
        flash('Nepareizs e-pasts vai parole', 'error')
    return render_template('login.html')

@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('auth.login'))

@auth_bp.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    if request.method == 'POST':
        current_user.vards = request.form.get('vards')
        current_user.uzvards = request.form.get('uzvards')
        db.session.commit()
        flash('Profils atjaunināts!', 'success')
    return render_template('profile.html', user=current_user)