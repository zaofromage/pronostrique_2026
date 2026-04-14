import pandas as pd
import sqlite3

# connexion à la db (ça crée le fichier direct s'il existe pas)
conn = sqlite3.connect('pronos.db')
cursor = conn.cursor()

# 1. création des tables comme sur ton schéma
cursor.executescript('''
CREATE TABLE IF NOT EXISTS user (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    pseudo TEXT UNIQUE,
    password TEXT,
    total_points INTEGER DEFAULT 0,
    id_match_prono_en_cours INTEGER DEFAULT 1
);

CREATE TABLE IF NOT EXISTS match (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    tour INTEGER,
    numero INTEGER,
    equipe1 TEXT,
    equipe2 TEXT,
    score1 INTEGER,
    score2 INTEGER,
    score_peno1 INTEGER,
    score_peno2 INTEGER
);

CREATE TABLE IF NOT EXISTS prono (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    match_id INTEGER,
    prono_score1 INTEGER,
    prono_score2 INTEGER,
    prono_score_peno1 INTEGER,
    prono_score_peno2 INTEGER,
    FOREIGN KEY(user_id) REFERENCES user(id),
    FOREIGN KEY(match_id) REFERENCES match(id)
);
''')

# 2. remplissage avec pandas (exemple pour les matchs de poule)
# on charge le csv
df = pd.read_csv('Fichier_coupe_du_monde_2026_v2.xlsx - Résultats_Groupes.csv')

# on injecte tout dans la table matchs d'un coup de cuillère à pot
df.to_sql('match', conn, if_exists='append', index=False)

print("c'est bon, la db est prête et les matchs sont importés !")

conn.commit()
conn.close()