from flask import Blueprint, render_template, request, redirect, url_for, flash
from models import db, User, Listing, AuditLog
from flask_login import login_required, current_user

admin_bp = Blueprint('admin', __name__)

# Decorator to ensure only admins can access these routes
def admin_required(f):
    from functools import wraps
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.admin:
            flash('Nav administratora tiesību!', 'error')
            return redirect(url_for('listings.index'))
        return f(*args, **kwargs)
    return decorated_function

@admin_bp.route('/admin/users')
@login_required
@admin_required
def user_list():
    # Get search parameters
    search_id = request.args.get('user_id', '')
    search_listing = request.args.get('listing_id', '')
    
    query = User.query.filter_by(admin=False) # Don't show other admins
    
    if search_id:
        query = query.filter(User.id.contains(search_id))
        
    users = query.all()
    
    # If searching by listing ID, filter users who own that listing
    if search_listing:
        users = [u for u in users if any(str(l.id) == search_listing for l in u.listings)]
        
    return render_template('admin_users.html', users=users)

@admin_bp.route('/admin/user/<int:user_id>')
@login_required
@admin_required
def user_detail(user_id):
    user = User.query.get_or_404(user_id)
    return render_template('admin_user_detail.html', user=user)

@admin_bp.route('/admin/action/<int:user_id>/<action>', methods=['POST'])
@login_required
@admin_required
def take_action(user_id, action):
    user = User.query.get_or_404(user_id)
    reason = request.form.get('reason', '')
    
    if action == 'limit':
        user.konta_statuss = 'ierobežots'
        darbiba = 'ierobežots konts'
    elif action == 'close':
        user.konta_statuss = 'slēgts'
        darbiba = 'slēgts konts'
    else:
        return redirect(url_for('admin.user_detail', user_id=user.id))
        
    # Log the action
    log = AuditLog(
        admin_id=current_user.id,
        target_user_id=user.id,
        darbiba=darbiba,
        pamatojums=reason
    )
    db.session.add(log)
    db.session.commit()
    
    flash(f'Lietotāja konts tika {darbiba}.', 'success')
    return redirect(url_for('admin.user_list'))

@admin_bp.route('/admin/history')
@login_required
@admin_required
def history():
    search_user = request.args.get('user_id', '')
    search_admin = request.args.get('admin_id', '')
    
    query = AuditLog.query
    
    if search_user:
        query = query.filter(AuditLog.target_user_id.contains(search_user))
    if search_admin:
        query = query.filter(AuditLog.admin_id.contains(search_admin))
        
    logs = query.order_by(AuditLog.izveidots.desc()).all()
    return render_template('admin_history.html', logs=logs)