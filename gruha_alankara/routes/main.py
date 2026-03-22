from flask import Blueprint, render_template, redirect, url_for
from flask_login import login_required, current_user
from gruha_alankara.models.models import DesignProject

main_bp = Blueprint('main', __name__)

@main_bp.route('/')
def index():
    from flask_login import current_user
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
    return render_template('index.html')

@main_bp.route('/dashboard')
@login_required
def dashboard():
    projects = DesignProject.query.filter_by(user_id=current_user.id)\
        .order_by(DesignProject.created_at.desc()).limit(6).all()
    return render_template('dashboard.html', projects=projects)

@main_bp.route('/history')
@login_required
def history():
    projects = DesignProject.query.filter_by(user_id=current_user.id)\
        .order_by(DesignProject.created_at.desc()).all()
    return render_template('history.html', projects=projects)
