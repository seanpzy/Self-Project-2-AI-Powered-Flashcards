from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.agents import create_agent

import sqlite3
import random
import json

load_dotenv()

 # connect to the Gemini model
LLM = ChatGoogleGenerativeAI(model = 'gemini-3.5-flash-lite')


def get_notes(subject, topic):
    """Get the notes of the chosen subject and topic"""

    conn = sqlite3.connect('flashcards.db')
    cur = conn.execute("SELECT notes FROM decks WHERE subject = ? AND topic = ?", (subject, topic))
    result = cur.fetchall()

    notes = result[0][0]
    conn.close()

    
    return notes


def explain_answer(subject, topic, question, answer, chat_history):
    notes = get_notes(subject, topic)

    system_prompt = """
    Pretend you are a teacher. Answer all the user's questions. 
    If the user is asking you to explain a question from a topic he is studying, use the get_notes function to reference the notes.
    Refer to the chat history that is part of the user's query for context every time the user asks a question. The last item in the chat history is the question the user is asking.
    Answer the latest question the user is asking.
    If the chat history is empty, explain the answer to a DEFAULT question. Both will be part of the user prompt. An empty chat history is as such: [].
    """
     
    agent = create_agent(model = LLM, tools = [get_notes,], system_prompt = system_prompt)

    user_query = f"""Explain the answer to this question: {question}. The answer to the question was: {answer}. 
                     This is the DEFAULT question, only explain it if the chat history is empty. 
                     This is the chat history: {chat_history}. These are the school notes: {notes}"""
    
    response = agent.invoke({'messages':[{'role' : 'user', 'content' : user_query}]})

    # extract the model's response 
    content = response['messages'][-1].text

    return content


def get_flashcard_data(subject, topic):
    conn = sqlite3.connect('flashcards.db')

    cur = conn.execute("SELECT cards FROM decks WHERE subject = ? AND topic = ?", (subject, topic))
    result = cur.fetchall()

    try:
        result = result[0][0]
        flashcards = list(json.loads(result).items())

        random.shuffle(flashcards)
        

        conn.close()

        return flashcards

    except IndexError:
        return []



def get_specific_topics(subject):
    conn = sqlite3.connect('flashcards.db')
    cur = conn.execute("SELECT topic FROM decks WHERE subject = ?", (subject,))

    topics = cur.fetchall()
    
    conn.close()

    return topics


def get_all_topics():
    conn = sqlite3.connect('flashcards.db')

    cur = conn.execute("SELECT topic FROM decks")
    
    topics = cur.fetchall()
    conn.close()

    return topics
    

def get_subjects():
    conn = sqlite3.connect('flashcards.db')

    cur = conn.execute("SELECT DISTINCT subject FROM decks ")
    
    subjects = cur.fetchall()
    conn.close()

    return subjects
