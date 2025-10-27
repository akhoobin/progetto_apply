import sqlite3

conn = sqlite3.connect('instance/pratiche.db')
c = conn.cursor()

try:
    c.execute("ALTER TABLE utenti ADD COLUMN email TEXT;")
    print("Colonna 'email' aggiunta correttamente!")
except sqlite3.OperationalError:
    print("La colonna 'email' esiste già!")

# Chiudi connessione
conn.commit()
conn.close()



