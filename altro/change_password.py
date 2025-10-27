from app import create_app
from app.extensions import db
from app.models import Utente

from werkzeug.security import generate_password_hash

app = create_app()

with app.app_context():
    admin = Utente.query.filter_by(username='admin').first()
    if admin:
        print("Admin già esiste!")
    else:
        admin = Utente(
            username='admin',
            password_hash=generate_password_hash('MnMn2525!!')  # cambia con la tua password
        )
        db.session.add(admin)
        db.session.commit()
        print("Admin creato con successo!")


