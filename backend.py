from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.agents import create_agent

import sqlite3
import random
import os

load_dotenv()

def next_question():
    pass


def explain_answer():
    pass


def generate_flashcards(subject, topic, notes):

    conn = sqlite3.connect('flashcards.db')
    
    # connect to the Gemini model
    llm = ChatGoogleGenerativeAI(model = 'gemini-3.5-flash-lite')

    system_prompt = """
    If the user is asking to generate flashcard questions from the school notes given, create a MINIMUM of 10 and a MAXIMUM of 30 questions using only the school notes.
    If the user is asking to generate flashcard questions from the school notes given, use only the content from the school notes.
    If the user is asking to generate flashcard questions from the school notes given, your response should only be the list of questions. Do not add other sentences.
    If the user is asking to generate flashcard questions from the school notes given, return the questions as one sentence where each question is separated by commas. Do not include full stops.
    If the user is asking to generate flashcard questions from the school notes given, return the corresponding answers for the questions in a separate sentence. Separate the 2 sentences with a ; with no spaces between the ;
    This is an example for the output format: What is the formula for momentum?,What is the formula for average speed?;p = mv,Total distance / Total time
    
    """


    agent = create_agent(model = llm, system_prompt = system_prompt) 
    user_query = f'Generate flashcard questions from the following school notes: {notes}'
    response = agent.invoke({'messages':[{'role' : 'user', 'content' : user_query}]})

    # extract the model's response 
    content = response['messages'][-1].text
    #print(content)

    # split the response into the questions and answers
    content = content.split(';')

    questions = content[0]
    answers = content[1]

    # insert questions and answers into the database
    conn.execute(f"INSERT INTO {subject} (topic, questions, answers) VALUES (?, ?, ?)", (topic, questions ,answers))

    conn.commit()

    conn.close()

    return 'Flashcards created!'

    
def get_flashcard_data(subject, topic):
    conn = sqlite3.connect('flashcards.db')

    cur = conn.cursor()
    result = cur.execute(f"SELECT questions, answers FROM {subject} WHERE topic = ?", (topic,))
    result = list(result)
    #print(result)

    # Extract the questions and asnwers and shuffle them so they are not always in the same ord
    questions = result[0][0].split(',')
    answers = result[0][1].split(',')

    flashcards = dict(zip(questions, answers))
    flashcards = list(flashcards.items())
    #print(flashcards)

    conn.close()

    random.shuffle(flashcards)

    return flashcards


def create_table(subject):
    conn = sqlite3.connect('flashcards.db')

    conn.execute(f"""CREATE TABLE IF NOT EXISTS {subject} (
                    topic TEXT PRIMARY KEY,
                    questions TEXT,
                    answers TEXT)""")

    conn.commit()

    conn.close()


if __name__ == '__main__':
    result = get_flashcard_data('Computing', 'SQL Databases')
    print(result)
   