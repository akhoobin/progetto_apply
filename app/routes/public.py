from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app, abort
from flask_login import current_user
from datetime import datetime
from app.extensions import mail
from flask_mail import Message

public_bp = Blueprint('public', __name__, url_prefix='/')

COUNTRIES_RAW = [
    {'name': 'Italia', 'capital': 'Roma', 'flag': '🇮🇹', 'area': 'Europa meridionale'},
    {'name': 'Spagna', 'capital': 'Madrid', 'flag': '🇪🇸', 'area': 'Europa meridionale'},
    {'name': 'Germania', 'capital': 'Berlino', 'flag': '🇩🇪', 'area': 'Europa centrale'},
    {'name': 'Polonia', 'capital': 'Varsavia', 'flag': '🇵🇱', 'area': 'Europa orientale'},
    {'name': 'Olanda', 'capital': 'Amsterdam', 'flag': '🇳🇱', 'area': 'Europa occidentale', 'slugs': ['olanda', 'paesi-bassi']},
    {'name': 'Finlandia', 'capital': 'Helsinki', 'flag': '🇫🇮', 'area': 'Europa settentrionale'},
]

MOCK_ARTICLES = [
    {
        'id': 1,
        'titolo': 'Guida alle Borse di Studio Erasmus',
        'data_creazione': datetime(2025, 1, 15),
        'contenuto': 'Ecco i dettagli... <p>Continua a leggere.</p>',
        'autore': type('UtenteMock', (object,), {'username': 'Redazione', 'id': 1})()
    },
    {
        'id': 2,
        'titolo': 'Novità sul Visto Studentesco UE',
        'data_creazione': datetime(2025, 3, 1),
        'contenuto': 'Importanti aggiornamenti legali...',
        'autore': type('UtenteMock', (object,), {'username': 'Admin', 'id': 2})()
    },
]


@public_bp.route('/')
def homepage():
    return render_template('public/homepage.html', title='Homepage', articoli_recenti=MOCK_ARTICLES[:3])

@public_bp.route('/supporto')
def help_page():
    return render_template('public/help_page.html', title='Supporto')
@public_bp.route('/corsi')
def corsi():
    return render_template('corsi.html', title='Corsi')

@public_bp.route('/chi-siamo')
def chi_siamo():
    return render_template('public/chi_siamo.html', title='Chi Siamo')

@public_bp.route('/articoli')
def articoli():
    ruolo = current_user.ruolo if current_user.is_authenticated and hasattr(current_user, 'ruolo') else 'ospite'
    return render_template(
        'public/articles.html',
        articoli=MOCK_ARTICLES,
        title='News & Blog',
        ruolo=ruolo
    )

@public_bp.route('/contatti', methods=['GET', 'POST'])
def contatti():
    if request.method == 'POST':
        nome = request.form.get('nome', '').strip()
        email = request.form.get('email', '').strip()
        messaggio = request.form.get('messaggio', '').strip()

        if not nome or not email or not messaggio:
            flash("⚠️ Compila tutti i campi del form.", "warning")
            return render_template('public/contatti.html', nome=nome, email=email, messaggio=messaggio, title='Contatti')

        destinatario = current_app.config.get('MAIL_USERNAME')

        if not destinatario:
            flash("⚠️ Email non configurata. Contattaci direttamente a a.khoobin@gmail.com", "warning")
            print("❌ MAIL_USERNAME non configurato!")
            return redirect(url_for('public.contatti'))

        try:
            msg = Message(
                subject=f"Nuovo messaggio da {nome} (Apply4Europe)",
                recipients=['a.khoobin@gmail.com'],
                reply_to=email,
                body=(
                    f"Hai ricevuto un nuovo messaggio da Apply4Europe:\n\n"
                    f"Nome: {nome}\n"
                    f"Email: {email}\n\n"
                    f"Messaggio:\n{messaggio}\n\n"
                    f"---\n"
                    f"Puoi rispondere direttamente a questa email."
                )
            )

            mail.send(msg)
            flash("✅ Messaggio inviato con successo!", "success")
        except Exception as e:
            print(f"❌ Errore invio email: {e}")
            flash("❌ Errore durante l'invio del messaggio. Riprova più tardi.", "error")

        return redirect(url_for('public.contatti'))

    return render_template('public/contatti.html', title='Contatti')


def _build_paesi_map():
    paesi_map = {}
    def create_slug(name):
        return name.lower().replace(' ', '-').replace('.', '').replace(',', '')
    for country in COUNTRIES_RAW:
        default_slug = create_slug(country['name'])
        slugs = country.get('slugs', [default_slug])
        for slug in slugs:
            paesi_map[slug] = country
    return paesi_map

PAESI_MAP = _build_paesi_map()

@public_bp.route('/countries')
def countries_list():
    paesi_data_formatted = {}
    def create_slug(name):
        return name.lower().replace(' ', '-').replace('.', '').replace(',', '')
    for country in COUNTRIES_RAW:
        default_slug = country.get('slugs', [create_slug(country['name'])])[0]
        paesi_data_formatted[default_slug] = {
            'nome': f"{country['name']} {country['flag']}",
            'descrizione': f"Scopri le opportunità di studio a {country['capital']} ({country['area']}).",
            'flag': country['flag'],
            'capital': country['capital'],
            'area': country['area'],
            'slug': default_slug
        }
    return render_template('public/countries.html', paesi=paesi_data_formatted, title='Paesi Disponibili')

@public_bp.route('/country/<slug>')
def country_detail(slug):
    country_info = PAESI_MAP.get(slug)
    if not country_info:
        abort(404)

    slug_for_template = country_info.get('slugs', [slug])[0]
    paese_data = {
        'nome': country_info['name'],
        'slug': slug_for_template,
        'descrizione': (
            f"Scopri le opportunità di studio in {country_info['name']}, "
            f"con capitale {country_info['capital']} ({country_info['area']})."
        ),
        'flag': country_info['flag'],
        'capital': country_info['capital'],
        'area': country_info['area']
    }

    return render_template('public/country_detail.html', paese=paese_data, title=country_info['name'])




