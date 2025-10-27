# File: setup_simple.py
import os
import sys

print("=" * 60)
print("SETUP DATABASE")
print("=" * 60)

# Crea la cartella instance manualmente
instance_path = os.path.join(os.getcwd(), 'instance')
print(f"📁 Cartella instance: {instance_path}")

try:
    os.makedirs(instance_path, exist_ok=True)
    print(f"✅ Cartella verificata/creata")
except Exception as e:
    print(f"❌ Errore: {e}")
    sys.exit(1)

# Verifica permessi
if os.access(instance_path, os.W_OK):
    print(f"✅ Permessi di scrittura OK")
else:
    print(f"❌ Nessun permesso di scrittura!")
    sys.exit(1)

# Ora importa e crea il database
print("\n📦 Importazione app...")
from app import create_app
from app.extensions import db
from app.models.models import Utente
from werkzeug.security import generate_password_hash

print("🚀 Creazione app Flask...")
app = create_app()

print(f"🗄️  Database URI: {app.config['SQLALCHEMY_DATABASE_URI']}")

with app.app_context():
    print("\n🔨 Creazione tabelle...")
    db.create_all()
    print("✅ Tabelle create!")
    
    # Verifica il file
    db_file = os.path.join(instance_path, 'pratiche.db')
    if os.path.exists(db_file):
        print(f"✅ File database trovato: {db_file}")
        print(f"📊 Dimensione: {os.path.getsize(db_file)} bytes")
    else:
        print(f"❌ File database NON trovato!")
        sys.exit(1)
    
    # Crea utente admin
    print("\n👤 Creazione utente admin...")
    admin = Utente.query.filter_by(username='admin').first()
    
    if not admin:
        admin = Utente(
            username='admin',
            email='admin@apply4europe.com',
            password_hash=generate_password_hash('admin123'),
            ruolo='admin'
        )
        db.session.add(admin)
        db.session.commit()
        print("=" * 60)
        print("✅ UTENTE ADMIN CREATO!")
        print("=" * 60)
        print("   👤 Username: admin")
        print("   🔑 Password: admin123")
        print("   ⚠️  CAMBIA LA PASSWORD DOPO IL PRIMO LOGIN!")
        print("=" * 60)
    else:
        print("ℹ️  L'utente admin esiste già")

print("\n🎉 Setup completato con successo!")
print("=" * 60)

