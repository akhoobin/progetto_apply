import getpass
from app import create_app
from app.extensions import db
from app.models import Utente

app = create_app()

with app.app_context():
    username = 'admin'
    new_password = getpass.getpass("🔐 Inserisci nuova password per l'admin: ").strip()

    if not new_password:
        print("⚠️  Password vuota. Operazione annullata.")
        exit(1)

    admin = Utente.query.filter_by(username=username).first()

    if not admin:
        print("➕ Creazione nuovo utente admin...")
        admin = Utente(
            username=username,
            nome_completo='Amministratore',
            ruolo='admin',
            attivo=True
        )
        admin.set_password(new_password)
        db.session.add(admin)
        db.session.commit()
        print("✅ Admin creato: admin/[la password che hai inserito]")
    else:
        print("♻️  Admin esistente trovato. Aggiorno la password...")
        admin.set_password(new_password)
        admin.attivo = True
        db.session.commit()
        print("✅ Password aggiornata: admin/[la password che hai inserito]")

