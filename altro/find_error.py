# File: find_all_manage_users.py
import os

print("🔍 Cercando 'manage_users' in TUTTI i file (Python + HTML)...\n")
print("=" * 70)

found = False

for root, dirs, files in os.walk('.'):
    # Salta le cartelle venv e __pycache__
    if 'venv' in root or '__pycache__' in root or 'node_modules' in root:
        continue
    
    for file in files:
        if file.endswith(('.py', '.html', '.htm')):
            filepath = os.path.join(root, file)
            try:
                with open(filepath, 'r', encoding='utf-8') as f:
                    content = f.read()
                    if 'manage_users' in content:
                        found = True
                        print(f"\n📍 TROVATO in: {filepath}")
                        print("-" * 70)
                        # Mostra tutte le righe che contengono manage_users
                        lines = content.split('\n')
                        for line_num, line in enumerate(lines, 1):
                            if 'manage_users' in line:
                                print(f"   Riga {line_num}: {line.strip()}")
                        print("-" * 70)
            except Exception as e:
                pass

if not found:
    print("✅ Nessun 'manage_users' trovato!")
else:
    print("\n" + "=" * 70)
    print("⚠️  AZIONE RICHIESTA: Sostituisci 'manage_users' con 'admin_users'")
    print("=" * 70)