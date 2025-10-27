import sys
import getpass
from app import create_app
from app.extensions import db
from app.models.models import Utente
from werkzeug.security import generate_password_hash

app = create_app()

with app.app_context():
    # Trova l'admin
    admin = Utente.query.filter_by(username='admin').first()
    
    if not admin:
        print("❌ Utente admin non trovato!")
        sys.exit(1)
    else:
        print(f"👤 Utente trovato: {admin.username} ({admin.email})")
        print("\n🔐 Inserisci la nuova password:")
        
        # Chiedi la password (nascosta)
        nuova_password = getpass.getpass("Nuova password: ")
        conferma_password = getpass.getpass("Conferma password: ")
        
        if nuova_password != conferma_password:
            print("❌ Le password non corrispondono!")
            sys.exit(1)
        elif len(nuova_password) < 8:
            print("❌ La password deve essere di almeno 8 caratteri!")
            sys.exit(1)
        else:
            # Aggiorna la password
            admin.password_hash = generate_password_hash(nuova_password)
            db.session.commit()
            print("\n" + "=" * 60)
            print("✅ PASSWORD AGGIORNATA CON SUCCESSO!")
            print("=" * 60)
            print(f"   👤 Username: {admin.username}")
            print("   🔒 Nuova password salvata")
            print("   ⚠️  Ricordati la nuova password!")
            print("=" * 60)