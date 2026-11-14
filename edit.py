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



def update_cards(df, subject, topic):
    updated_cards = list(df.itertuples(index = False, name = None))

    validated = validate_updated_cards(updated_cards)

    if len(validated) == 0:
        updated_cards = json.dumps(dict(updated_cards))

        conn = sqlite3.connect('flashcards.db')
        conn.execute("""UPDATE decks 
                        SET cards = ? WHERE subject = ? AND topic = ?""", 
                        (updated_cards, subject, topic))
        
        conn.commit()
        conn.close()

        return True

    else:
        return validated


def validate_updated_cards(cards):
    index = []
    for i in range(len(cards)):
        if cards[i][0].strip() == '' or cards[i][1].strip() == '':
            index.append(i + 1)

    return index


def delete_cards(df, subject, topic):
    cards = list(df.itertuples(index = False, name = None))
    updated_cards = []

    for card in cards:
        if card[0] == False:
            updated_cards.append(card[1:])

    updated_cards = json.dumps(dict(updated_cards))

    conn = sqlite3.connect('flashcards.db')

    conn.execute("""UPDATE decks 
                    SET cards = ? WHERE subject = ? AND topic = ?""", (updated_cards, subject, topic))

    conn.commit()
    conn.close()

    return 
    




