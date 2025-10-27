from flask import Blueprint, render_template, request, url_for, redirect, flash, current_app
from flask_login import login_user, logout_user, current_user, login_required
from app.models.models import db, Utente
from datetime import datetime
from itsdangerous import URLSafeTimedSerializer, BadSignature, SignatureExpired
from werkzeug.security import generate_password_hash

auth_bp = Blueprint('auth', __name__, url_prefix='/auth')


def get_serializer():
    return URLSafeTimedSerializer(current_app.config['SECRET_KEY'])

@auth_bp.route('/login', methods=['GET','POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard.dashboard_home'))

    if request.method == 'POST':
        username_or_email = request.form.get('username')
        password = request.form.get('password')

        user = Utente.query.filter(
            (Utente.username == username_or_email) | (Utente.email == username_or_email)
        ).first()

        if user and user.check_password(password):
            if hasattr(user, 'attivo') and user.attivo is False:
                flash('Il tuo account è stato disabilitato. Contatta l’amministratore.', 'error')
                return render_template('auth/login.html', title='Accedi')
            login_user(user, remember=True)
            if hasattr(user, 'ultimo_accesso'):
                user.ultimo_accesso = datetime.utcnow()
                db.session.commit()
            flash(f'Accesso effettuato con successo. Benvenuto, {user.username}!', 'success')
            next_page = request.args.get('next')
            return redirect(next_page or url_for('dashboard.dashboard_home'))
        else:
            flash('Credenziali non valide. Riprova.', 'error')

    return render_template('auth/login.html', title='Accedi')

@auth_bp.route('/logout')
def logout():
    logout_user()
    flash('Sei stato disconnesso con successo.', 'info')
    return redirect(url_for('public.homepage'))

@auth_bp.route('/register', methods=['GET','POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard.dashboard_home'))

    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        nome_completo = request.form.get('nome_completo', '')

        if Utente.query.filter((Utente.username == username) | (Utente.email == email)).first():
            flash('Username o Email già in uso.', 'error')
            return redirect(url_for('auth.register'))

        nuovo_utente = Utente(
            username=username,
            email=email,
            nome_completo=nome_completo,
            attivo=True
        )
        nuovo_utente.set_password(password)
        db.session.add(nuovo_utente)
        try:
            db.session.commit()
            flash('Registrazione completata! Ora puoi accedere.', 'success')
            return redirect(url_for('auth.login'))
        except Exception as e:
            db.session.rollback()
            print(f"Errore durante la registrazione: {e}")
            flash('Si è verificato un errore durante la registrazione.', 'error')
            return redirect(url_for('auth.register'))

    return render_template('auth/register.html', title='Registrazione')

@auth_bp.route('/reset-password', methods=['GET','POST'])
def reset_password_request():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard.dashboard_home'))

    if request.method == 'POST':
        email = request.form.get('email', '').strip()
        user = Utente.query.filter_by(email=email).first()
        if user:
        
            s = get_serializer()
            token = s.dumps(user.id, salt='password-reset-salt')
          
            reset_url = url_for('auth.reset_password_token', token=token, _external=True)
          
            print(f"DEBUG – link reset: {reset_url}")  # rimuovi in produzione

    
        flash('Se esiste un account associato a questa email, riceverai un link per reimpostare la password.', 'success')
        return redirect(url_for('auth.login'))

    return render_template('auth/reset_password_request.html', title='Reset Password')
@auth_bp.route('/cambio-password', methods=['GET', 'POST'])
@login_required
def cambio_password():
    if request.method == 'POST':
        old_password = request.form.get('old_password')
        new_password = request.form.get('new_password')
        confirm_password = request.form.get('confirm_password')
        
        if not current_user.check_password(old_password):
            flash('Password attuale non corretta', 'error')
            return redirect(url_for('auth.cambio_password'))
        
        if new_password != confirm_password:
            flash('Le nuove password non coincidono', 'error')
            return redirect(url_for('auth.cambio_password'))
        
        if len(new_password) < 6:
            flash('La password deve essere di almeno 6 caratteri', 'error')
            return redirect(url_for('auth.cambio_password'))
        
        current_user.set_password(new_password)
        db.session.commit()
        
        flash('Password cambiata con successo!', 'success')
        return redirect(url_for('dashboard.dashboard_home'))
    
    return render_template('cambio_password.html', title='Cambia Password')


@auth_bp.app_errorhandler(401)
def unauthorized(e):
    flash('Devi effettuare l\'accesso per visualizzare questa pagina', 'error')
    return redirect(url_for('auth.login'))

@auth_bp.route('/reset-password/<token>', methods=['GET','POST'])
def reset_password_token(token):
    if current_user.is_authenticated:
        return redirect(url_for('dashboard.dashboard_home'))

    s = get_serializer()
    try:
        user_id = s.loads(token, salt='password-reset-salt', max_age=3600)  # link valido 1 ora
    except SignatureExpired:
        flash('Il link è scaduto. Richiedi nuovamente il reset della password.', 'error')
        return redirect(url_for('auth.reset_password_request'))
    except BadSignature:
        flash('Token non valido. Richiedi nuovamente il reset della password.', 'error')
        return redirect(url_for('auth.reset_password_request'))

    user = Utente.query.get(user_id)
    if not user:
        flash('Utente non trovato. Richiedi nuovamente il reset.', 'error')
        return redirect(url_for('auth.reset_password_request'))

    if request.method == 'POST':
        new_password = request.form.get('password', '')
        confirm = request.form.get('confirm_password', '')
        if not new_password or new_password != confirm or len(new_password) < 8:
            flash('Le password non corrispondono o sono troppo corte (minimo 8 caratteri).', 'error')
            return render_template('auth/reset_password_token.html', token=token, title='Imposta nuova password')
       
        user.password = generate_password_hash(new_password)
        db.session.commit()
        flash('La password è stata aggiornata con successo! Ora puoi accedere.', 'success')
        return redirect(url_for('auth.login'))

    return render_template('auth/reset_password_token.html', token=token, title='Imposta nuova password')
