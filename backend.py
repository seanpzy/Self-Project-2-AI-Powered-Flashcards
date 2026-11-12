from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.agents import create_agent
from langgraph.checkpoint.sqlite import SqliteSaver
from langchain_tavily import TavilySearch 
from dotenv import load_dotenv

import gradio as gr 
import uuid
import sqlite3
import random
import os
import json

load_dotenv()

def next_question():
    pass


def explain_answer():
    pass

def get_notes(subject, topic):
    conn = sqlite3.connect('flashcards.db')

    cur = conn.cursor()
    cur.execute(f"SELECT notes FROM {subject} WHERE topic = ?", (topic,))

    conn.close()

    

def generate_flashcards(subject, topic, notes):

    conn = sqlite3.connect('flashcards.db')
    create_table()
    
    # connect to the Gemini model
    llm = ChatGoogleGenerativeAI(model = 'gemini-3.5-flash-lite')

    system_prompt = """
    If the user is asking to generate flashcard questions from the school notes given, create a MINIMUM of 10 and a MAXIMUM of 30 questions using only the school notes.
    If the user is asking to generate flashcard questions from the school notes given, use only the content from the school notes.
    If the user is asking to generate flashcard questions from the school notes given, your response should only be the list of questions. Do not add other sentences.
    If the user is asking to generate flashcard questions from the school notes given, return the questions with their corresponding answers in JSON format.
    This is an example for the output format: {'What is the formula for momentum?' : 'p = mv', 'What is the formula for average speed?' : 'Total distance / Total time'}
    
    """


    agent = create_agent(model = llm, system_prompt = system_prompt) 
    user_query = f'Generate flashcard questions from the following school notes: {notes}'
    response = agent.invoke({'messages':[{'role' : 'user', 'content' : user_query}]})

    # extract the model's response 
    content = response['messages'][-1].text
    #print(content)


    # insert questions and answers into the database
    conn.execute("INSERT INTO decks (subject, topic, cards, notes) VALUES (?, ?, ?, ?)", (subject, topic, content, notes))

    conn.commit()

    conn.close()

    return 'Flashcards created!'

    
def get_flashcard_data(subject, topic):
    conn = sqlite3.connect('flashcards.db')

    cur = conn.cursor()
    result = cur.execute("SELECT cards FROM decks WHERE subject = ? AND topic = ?", (subject, topic))

    try:
        result = list(result)[0][0]

        flashcards = list(json.loads(result).items())

        random.shuffle(flashcards)
        

        conn.close()

        return flashcards

    except IndexError:
        return 'No such topic or subject'


def create_table():
    conn = sqlite3.connect('flashcards.db')

    conn.execute(f"""CREATE TABLE IF NOT EXISTS decks(
                    subject TEXT,
                    topic TEXT,
                    cards TEXT,
                    notes TEXT, 
                    PRIMARY KEY (subject, topic)
                    )""")

    conn.commit()

    conn.close()


if __name__ == '__main__':
    result = get_flashcard_data('Computing', 'SQL Databases')
    print(result)
   