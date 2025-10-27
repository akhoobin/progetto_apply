
from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from functools import wraps
from app.extensions import db
from app.models.models import Utente, Pratica
from werkzeug.security import generate_password_hash

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or current_user.ruolo != 'admin':
            flash('Accesso negato. Solo gli amministratori possono accedere.', 'error')
            return redirect(url_for('public.homepage'))
        return f(*args, **kwargs)
    return decorated_function

@admin_bp.route('/')
@login_required
@admin_required
def admin_dashboard():
    """Dashboard principale amministratore"""
    try:
       
        stats = {
            'utenti_totali': Utente.query.count(),
            'utenti_attivi': Utente.query.filter_by(attivo=True).count(),
            'pratiche_totali': Pratica.query.count(),
            'pratiche_attesa': Pratica.query.filter_by(stato='in_attesa').count()
        }
        
       
        pratiche = Pratica.query.order_by(Pratica.data_creazione.desc()).limit(5).all()
        
        return render_template('admin/dashboard.html', stats=stats, pratiche=pratiche)
    except Exception as e:
        print(f"Errore dashboard admin: {e}")
      
        return render_template('admin/dashboard.html', 
                             stats={'utenti_totali': 0, 'utenti_attivi': 0, 'pratiche_totali': 0, 'pratiche_attesa': 0},
                             pratiche=[])

@admin_bp.route('/users')
@login_required
@admin_required
def manage_users():
   
    page = request.args.get('page', 1, type=int)
    utenti = Utente.query.order_by(Utente.id.desc()).paginate(page=page, per_page=20, error_out=False)
    return render_template('admin/users/list.html', utenti=utenti)

@admin_bp.route('/users/create', methods=['GET', 'POST'])
@login_required
@admin_required
def admin_create_user():
  
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        email = request.form.get('email', '').strip()
        nome_completo = request.form.get('nome_completo', '').strip()
        
   
        if not username or not password:
            flash('Username e password sono obbligatori.', 'error')
            return redirect(url_for('admin.admin_create_user'))
        
        if Utente.query.filter_by(username=username).first():
            flash('Username già esistente.', 'error')
            return redirect(url_for('admin.admin_create_user'))
        
        if email and Utente.query.filter_by(email=email).first():
            flash('Email già registrata.', 'error')
            return redirect(url_for('admin.admin_create_user'))
     
        nuovo_utente = Utente(
            username=username,
            email=email or None,
            nome_completo=nome_completo or None,
            ruolo='utente',
            attivo=True
        )
        nuovo_utente.set_password(password)
        
        db.session.add(nuovo_utente)
        db.session.commit()
        
        flash(f'Utente "{username}" creato con successo!', 'success')
        return redirect(url_for('admin.manage_users'))
    
    return render_template('admin/users/create.html')

@admin_bp.route('/users/toggle/<int:id>', methods=['POST'])
@login_required
@admin_required
def admin_toggle_user(id):
   
    utente = Utente.query.get_or_404(id)
    
    if utente.id == current_user.id:
        flash('Non puoi disattivare il tuo stesso account!', 'error')
        return redirect(url_for('admin.manage_users'))
    
    utente.attivo = not utente.attivo
    db.session.commit()
    
    stato = 'attivato' if utente.attivo else 'disabilitato'
    flash(f'Utente "{utente.username}" {stato} con successo!', 'success')
    return redirect(url_for('admin.manage_users'))

@admin_bp.route('/users/reset-password/<int:id>', methods=['POST'])
@login_required
@admin_required
def admin_reset_password(id):
   
    utente = Utente.query.get_or_404(id)
    new_password = request.form.get('new_password', '')
    
    if not new_password or len(new_password) < 8:
        flash('La password deve essere di almeno 8 caratteri.', 'error')
        return redirect(url_for('admin.manage_users'))
    
    utente.set_password(new_password)
    db.session.commit()
    
    flash(f'Password per "{utente.username}" aggiornata con successo!', 'success')
    return redirect(url_for('admin.manage_users'))


@admin_bp.route('/practices')
@login_required
@admin_required
def admin_practices():
   
    page = request.args.get('page', 1, type=int)
    stato_filtro = request.args.get('stato', None)
    
    query = Pratica.query
    if stato_filtro:
        query = query.filter_by(stato=stato_filtro)
    
    pratiche = query.order_by(Pratica.data_creazione.desc()).paginate(page=page, per_page=20, error_out=False)
    return render_template('admin/practices/list.html', pratiche=pratiche, stato_filtro=stato_filtro)

@admin_bp.route('/practices/create', methods=['GET', 'POST'])
@login_required
@admin_required
def admin_create_practice():
    
    if request.method == 'POST':
        utente_id = request.form.get('utente_id', type=int)
        tipo_pratica = request.form.get('tipo_pratica', '').strip()
        
        if not utente_id or not tipo_pratica:
            flash('Utente e tipo pratica sono obbligatori.', 'error')
            return redirect(url_for('admin.admin_create_practice'))
        
        nuova_pratica = Pratica(
            utente_id=utente_id,
            tipo_pratica=tipo_pratica,
            titolo=request.form.get('titolo', '').strip() or None,
            paese=request.form.get('paese', '').strip() or None,
            universita=request.form.get('universita', '').strip() or None,
            corso=request.form.get('corso', '').strip() or None,
            stato=request.form.get('stato', 'in_attesa'),
            note=request.form.get('note', '').strip() or None,
            documenti=request.form.get('documenti', '').strip() or None
        )
        
        db.session.add(nuova_pratica)
        db.session.commit()
        
        flash('Pratica creata con successo!', 'success')
        return redirect(url_for('admin.admin_practices'))
    
    utenti = Utente.query.filter_by(attivo=True).order_by(Utente.username).all()
    return render_template('admin/practices/create.html', utenti=utenti)

@admin_bp.route('/practices/edit/<int:id>', methods=['GET', 'POST'])
@login_required
@admin_required
def admin_edit_practice(id):
  
    pratica = Pratica.query.get_or_404(id)
    
    if request.method == 'POST':
        pratica.tipo_pratica = request.form.get('tipo_pratica', pratica.tipo_pratica)
        pratica.titolo = request.form.get('titolo', '').strip() or None
        pratica.paese = request.form.get('paese', '').strip() or None
        pratica.universita = request.form.get('universita', '').strip() or None
        pratica.corso = request.form.get('corso', '').strip() or None
        pratica.stato = request.form.get('stato', pratica.stato)
        pratica.note = request.form.get('note', '').strip() or None
        pratica.documenti = request.form.get('documenti', '').strip() or None
        
        db.session.commit()
        flash('Pratica aggiornata con successo!', 'success')
        return redirect(url_for('admin.admin_practices'))
    
    utenti = Utente.query.filter_by(attivo=True).order_by(Utente.username).all()
    return render_template('admin/practices/edit.html', pratica=pratica, utenti=utenti)

@admin_bp.route('/practices/delete/<int:id>', methods=['POST'])
@login_required
@admin_required
def admin_delete_practice(id):
    """Elimina pratica"""
    pratica = Pratica.query.get_or_404(id)
    db.session.delete(pratica)
    db.session.commit()
    
    flash('Pratica eliminata con successo!', 'success')
    return redirect(url_for('admin.admin_practices'))

@admin_bp.route('/practices/detail/<int:id>')
@login_required
@admin_required
def admin_practice_detail(id):
    """Dettaglio pratica"""
    pratica = Pratica.query.get_or_404(id)
    return render_template('admin/practices/detail.html', pratica=pratica)