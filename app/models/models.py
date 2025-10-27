from app.extensions import db
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

class Utente(db.Model, UserMixin):
    __tablename__ = 'utenti'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(256), nullable=False)
    nome_completo = db.Column(db.String(200))
    ruolo = db.Column(db.String(20), default='utente')  # 'utente' o 'admin'
    attivo = db.Column(db.Boolean, default=True)
    data_creazione = db.Column(db.DateTime, default=datetime.utcnow)
    ultimo_accesso = db.Column(db.DateTime)
    
    pratiche = db.relationship('Pratica', backref='utente', lazy='dynamic', cascade='all, delete-orphan')
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    @property
    def password(self):
        raise AttributeError('La password non è un attributo leggibile')
    
    @password.setter
    def password(self, password):
        self.set_password(password)
    
    def __repr__(self):
        return f'<Utente {self.username}>'


class Pratica(db.Model):
    __tablename__ = 'pratiche'
    
    id = db.Column(db.Integer, primary_key=True)
    utente_id = db.Column(db.Integer, db.ForeignKey('utenti.id'), nullable=False, index=True)
    
    tipo_pratica = db.Column(db.String(100), nullable=False)  
    titolo = db.Column(db.String(200))
    descrizione = db.Column(db.Text)
    
    paese = db.Column(db.String(100))
    universita = db.Column(db.String(200))
    corso = db.Column(db.String(200))
  
    stato = db.Column(db.String(50), default='in_attesa')  
    priorita = db.Column(db.String(20), default='normale') 
    
    note = db.Column(db.Text)
    documenti = db.Column(db.Text)  
    
   
    data_creazione = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    data_aggiornamento = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    data_scadenza = db.Column(db.DateTime)
    data_completamento = db.Column(db.DateTime)
    
    def __repr__(self):
        return f'<Pratica {self.id} - {self.titolo or self.tipo_pratica}>'
    
    @property
    def is_scaduta(self):
        if self.data_scadenza and self.stato not in ['completata', 'rifiutata']:
            return datetime.utcnow() > self.data_scadenza
        return False
    
    @property
    def giorni_rimanenti(self):
        if self.data_scadenza and self.stato not in ['completata', 'rifiutata']:
            delta = self.data_scadenza - datetime.utcnow()
            return delta.days
        return None