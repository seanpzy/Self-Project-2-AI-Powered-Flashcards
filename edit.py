import pandas as pd
import sqlite3
import json

def display_cards(subject, topic):
    conn = sqlite3.connect('flashcards.db')
    cur = conn.execute("SELECT cards FROM decks WHERE subject = ? AND topic = ?", (subject, topic))

    result = cur.fetchone()
    cards = list(json.loads(result[0]).items())
    
    df = pd.DataFrame(cards, columns = ['Question', 'Answer'])

    conn.close()

    return df


