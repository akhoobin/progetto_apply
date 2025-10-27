from flask import session
from app.models import Utente


def get_current_user():
    
    user_id = session.get('user_id')
    if not user_id:
        return None
    return Utente.query.get(user_id)

def login_user(user):
   
    session['user_id'] = user.id

def logout_user():
    
    session.pop('user_id', None)
