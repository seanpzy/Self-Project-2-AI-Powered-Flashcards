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
        if pd.isna(cards[i][0]) or pd.isna(cards[i][1]):
            index.append(i + 1)

        elif cards[i][0].strip() == '' or cards[i][1].strip() == '':
            index.append(i + 1)

    return index


def delete_cards(df, subject, topic):
    conn = sqlite3.connect('flashcards.db')
    cur = conn.execute("SELECT cards FROM decks WHERE subject = ? AND topic = ?", (subject, topic))

    result = cur.fetchone()

    current_deck = list(json.loads(result[0]).items())
    edited_deck = list(df.itertuples(index = False, name = None))
    to_delete= []
    

    for i in range(len(edited_deck)):
        if edited_deck[i][0] == True:
            if edited_deck[i][1:] != current_deck[i]:
                to_delete.append(current_deck[i])

    if len(to_delete) > 0:
        for card in to_delete:
            current_deck.remove(card)

        new_deck = json.dumps(dict(current_deck))
        conn.execute("""UPDATE decks 
                        SET cards = ? WHERE subject = ? AND topic = ?""", (new_deck, subject, topic))

        conn.commit()
    conn.close()

    return 
    




