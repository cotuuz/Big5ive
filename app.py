import streamlit as st
import ollama
import sqlite3
import pandas as pd
from datetime import datetime

# --- CONFIGURAZIONE LOCALE ---
DATABASE_FILE = "calcio_oracle.db"

st.set_page_config(page_title="Calcio Oracle Local", page_icon="⚽", layout="wide")
st.title("⚽ Calcio Oracle: Dataset Locale 2025/2026")

# --- FUNZIONE DI RECUPERO DATI DAL DB ---
def get_local_data(query_text):
    """Interroga il database locale invece delle API esterne"""
    conn = sqlite3.connect(DATABASE_FILE)
    # Cerchiamo nelle squadre (HomeTeam o AwayTeam)
    sql_query = f"""
    SELECT Date, HomeTeam, AwayTeam, FTHG, FTAG, FTR 
    FROM match_history 
    WHERE HomeTeam LIKE '%{query_text}%' OR AwayTeam LIKE '%{query_text}%'
    ORDER BY Date DESC LIMIT 10
    """
    try:
        df = pd.read_sql_query(sql_query, conn)
        conn.close()
        return df
    except Exception as e:
        conn.close()
        st.error(f"Errore nella lettura del DB: {e}")
        return pd.DataFrame()

# --- INTERFACCIA ---
prompt = st.text_input("Chiedi i risultati della stagione 25/26 (es. Juventus, Inter, Milan):")

if prompt:
    with st.spinner("Consultando il database interno..."):
        # Ricerca nel database basata sull'input
        df_results = get_local_data(prompt)
        
        if not df_results.empty:
            context_data = df_results.to_string(index=False)
        else:
            context_data = "Nessun dato trovato nel database locale per questa squadra."

        # Prompt per Llama 3 ottimizzato per i tuoi dati
        full_prompt = f"""
        Sei un esperto di calcio. Oggi è il {datetime.now().strftime('%d/%m/%Y')}.
        Usa esclusivamente questi DATI ESTRATTI DAL TUO DATABASE (Stagione 25/26):
        {context_data}
        
        Domanda utente: {prompt}
        
        Rispondi in italiano. Se i dati mostrano punteggi (FTHG/FTAG), riportali con precisione. 
        Sii cordiale e sintetico come nei tuoi aggiornamenti precedenti.
        """

        # Chiamata al modello Llama 3 locale
        response = ollama.chat(model='llama3', messages=[{'role': 'user', 'content': full_prompt}])
        st.markdown(response['message']['content'])
        
        with st.expander("Vedi dati grezzi consultati"):
            st.dataframe(df_results)