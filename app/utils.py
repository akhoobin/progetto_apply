from itsdangerous import URLSafeTimedSerializer
from flask import current_app
from flask_mail import Message
from app import mail

def generate_reset_token(email):
   
    serializer = URLSafeTimedSerializer(current_app.config['SECRET_KEY'])
    return serializer.dumps(email, salt='password-reset')

def send_reset_email(user):
  
    token = generate_reset_token(user.email)
    reset_url = f"{current_app.config['APP_URL']}/reset-password/{token}"

    msg = Message(
        subject="Reset della tua password",
        recipients=[user.email],
        html=f'<p>Clicca sul seguente link per reimpostare la tua password:</p><p><a href="{reset_url}">{reset_url}</a></p>'
    )

    try:
        mail.send(msg)
        print(f"✅ Email inviata a {user.email}")
    except Exception as e:
        print(f"❌ Errore nell'invio dell'email: {e}")
