from flask import Blueprint, render_template, redirect, url_for, flash, abort
from flask_login import login_required, current_user
from app.models.models import db, Pratica


dashboard_bp = Blueprint('dashboard', __name__, url_prefix='/dashboard')
@dashboard_bp.route('/calendario')
@login_required
def calendario():
    return render_template('calendario.html', user=current_user, title='Calendario')

@dashboard_bp.route('/')
@login_required
def dashboard_home():
    """Pagina principale della dashboard."""
   
    pratiche_count = Pratica.query.filter_by(utente_id=current_user.id).count()
    return render_template('dashboard/dashboard_home.html', pratiche_count=pratiche_count, title='Dashboard')

@dashboard_bp.route('/pratiche')
@login_required
def view_practices():
    """Visualizza la lista delle pratiche dell'utente."""
    
    pratiche_list = Pratica.query.filter_by(utente_id=current_user.id).order_by(Pratica.data_creazione.desc()).all()
    
    return render_template('dashboard/view_practices.html', pratiche=pratiche_list, title='Le tue Pratiche')

@dashboard_bp.route('/pratiche/<int:id>')
@login_required
def view_pratica(id):
    """Visualizza i dettagli di una singola pratica (solo se appartiene all'utente)."""
    
    pratica = Pratica.query.filter_by(id=id, utente_id=current_user.id).first_or_404()
    
    return render_template('dashboard/view_pratica_detail.html', pratica=pratica, title=f"Pratica #{pratica.id}")
