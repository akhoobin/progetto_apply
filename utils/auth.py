from flask import redirect, url_for, flash
from flask_login import current_user
from functools import wraps

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated:
            flash("Effettua il login per accedere.", "warning")
            return redirect(url_for('auth.login'))  # nome corretto del blueprint
        elif current_user.ruolo != 'admin':
            flash("Accesso riservato agli amministratori.", "danger")
            return redirect(url_for('public.homepage'))  # es. nome blueprint pubblico
        return f(*args, **kwargs)
    return decorated_function
