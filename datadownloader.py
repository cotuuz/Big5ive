import pandas as pd
import sqlite3

# Mappa dei campionati e URL (Stagione 25/26 dai tuoi dataset)
leagues = {
    'Serie_A': 'https://www.football-data.co.uk/mmz4281/2526/I1.csv',
    'Premier_League': 'https://www.football-data.co.uk/mmz4281/2526/E0.csv',
    'La_Liga': 'https://www.football-data.co.uk/mmz4281/2526/SP1.csv'
}

def build_database():
    conn = sqlite3.connect('calcio_oracle.db')
    print("Aggiornamento database dai dataset CSV in corso...")
    
    for name, url in leagues.items():
        try:
            df = pd.read_csv(url)
            # Colonne principali per i risultati
            cols = ['Date', 'HomeTeam', 'AwayTeam', 'FTHG', 'FTAG', 'FTR']
            df = df[cols].copy()
            df['League'] = name
            
            # Salvataggio: usiamo 'replace' per pulire vecchi dati API errati
            df.to_sql('match_history', conn, if_exists='replace', index=False)
            print(f"Dataset {name} caricato con successo.")
        except Exception as e:
            print(f"Errore su {name}: {e}")
            
    conn.close()
    print("Database calcio_oracle.db pronto per l'uso locale!")

if __name__ == "__main__":
    build_database()