
import click
from app.extensions import db
from app.models.models import Utente, Pratica
from werkzeug.security import generate_password_hash

def register_commands(app):
    """Registra i comandi personalizzati della CLI di Flask."""
    
    @app.cli.command("create-admin")
    @click.argument('username')
    @click.argument('email')
    @click.argument('password')
    def create_admin(username, email, password):
        """Crea un utente amministratore.
        
        Uso: flask create-admin <username> <email> <password>
        """
        with app.app_context():
         
            if Utente.query.filter_by(username=username).first():
                click.echo(f"❌ Errore: L'utente '{username}' esiste già!")
                return
            
            if Utente.query.filter_by(email=email).first():
                click.echo(f"❌ Errore: L'email '{email}' è già registrata!")
                return
         
            admin = Utente(
                username=username,
                email=email,
                ruolo='admin',
                attivo=True
            )
            admin.set_password(password)
            
            db.session.add(admin)
            db.session.commit()
            
            click.echo(f"✅ Admin '{username}' creato con successo!")
    
    @app.cli.command("create-test-data")
    def create_test_data():
        """Crea dati fittizi per testing."""
        with app.app_context():
          
            if not Utente.query.filter_by(username='testuser').first():
                test_user = Utente(
                    username='testuser',
                    email='test@example.com',
                    ruolo='utente',
                    attivo=True
                )
                test_user.set_password('password123')
                db.session.add(test_user)
                db.session.commit()
                click.echo("✅ Utente di test 'testuser' creato (password: password123)")
            else:
                click.echo("ℹ️ Utente di test già esistente")
      
            user = Utente.query.filter_by(username='testuser').first()
            if user and Pratica.query.filter_by(utente_id=user.id).count() == 0:
                test_pratica = Pratica(
                    utente_id=user.id,
                    tipo_pratica='visto_studio',
                    titolo='Pratica di test',
                    paese='Italia',
                    stato='in_attesa'
                )
                db.session.add(test_pratica)
                db.session.commit()
                click.echo("✅ Pratica di test creata")
            else:
                click.echo("ℹ️ Pratica di test già esistente")
    
    @app.cli.command("list-users")
    def list_users():
        """Elenca tutti gli utenti registrati."""
        with app.app_context():
            utenti = Utente.query.all()
            if not utenti:
                click.echo("📭 Nessun utente trovato")
                return
            
            click.echo(f"\n📋 Totale utenti: {len(utenti)}\n")
            for u in utenti:
                stato = "✅ Attivo" if u.attivo else "❌ Disattivo"
                click.echo(f"  • {u.username} ({u.email}) - Ruolo: {u.ruolo} - {stato}")
            click.echo()
    
    @app.cli.command("reset-db")
    @click.confirmation_option(prompt='⚠️ Sei sicuro? Questo eliminerà TUTTI i dati!')
    def reset_db():
        """Resetta completamente il database (ATTENZIONE: elimina tutti i dati!)."""
        with app.app_context():
            db.drop_all()
            db.create_all()
            click.echo("✅ Database resettato con successo!")