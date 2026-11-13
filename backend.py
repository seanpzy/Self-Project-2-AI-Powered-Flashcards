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


def generate_flashcards(subject, topic, notes):
    formatted_subject = subject.strip().upper()
    formatted_topic = topic.strip().upper()

    deck_exists = validate_decks(formatted_subject, formatted_topic)

    if not deck_exists:
        if validate_user_input(formatted_subject, formatted_topic, notes) == 'Empty fields':
            return 'Empty fields'
        
        conn = sqlite3.connect('flashcards.db')
        
        system_prompt = """
        If the user is asking to generate flashcard questions from the school notes given, create a MINIMUM of 1 and a MAXIMUM of 30 questions using only the school notes.
        If the user is asking to generate flashcard questions from the school notes given, use only the content from the school notes.
        If the user is asking to generate flashcard questions from the school notes given, your response should only be the list of questions. Do not add other sentences.
        If the user is asking to generate flashcard questions from the school notes given, always return the questions with their corresponding answers in JSON string format.
        This is an example for the output format: {"What is the formula for momentum?" : "p = mv", "What is the formula for average speed?" : "Total distance / Total time"}
        If the user gives notes that you do not understand such as random characters, return one sentence: I do not understand 
        """

        agent = create_agent(model = LLM, system_prompt = system_prompt) 
        user_query = f'Generate flashcard questions from the following school notes: {notes}'
        response = agent.invoke({'messages':[{'role' : 'user', 'content' : user_query}]})


        # extract the model's response 
        content = str(response['messages'][-1].text)

        validated, formatted_content = validate_model_response(content)

        if validated == True:
            # insert questions and answers into the database
            conn.execute("""INSERT INTO decks (subject, topic, cards, notes) 
                            VALUES (?, ?, ?, ?)""", 
                            (formatted_subject, formatted_topic, formatted_content, notes))
            
            conn.commit()
            conn.close()

            return 'Flashcards created!'

        elif validated == None:
            # Try to get the model to generate the flashcards in the JSON string format another 2 times
            for i in range(2):
                user_query = f'Generate flashcard questions from the following school notes: {notes}. Make sure you follow the correct output format.'
                response = agent.invoke({'messages':[{'role' : 'user', 'content' : user_query}]})

                content = str(response['messages'][-1].text)

                validated, formatted_content = validate_model_response(content)

                if validated == True:
                    # Insert flashcards into the database if it successfully generates the response in JSON string format
                    conn.execute("""INSERT INTO decks (subject, topic, cards, notes) 
                                    VALUES (?, ?, ?, ?)""", 
                                    (formatted_subject, formatted_topic, formatted_content, notes))
                    conn.commit()
                    conn.close()
        
                    return 'Flashcards created!'
                
            # Model could not generate the flashcards in JSON string format
            return 'Could not generate flashcards'

    else:
        return 'Deck already exists'

    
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


def validate_decks(subject, topic):
    conn = sqlite3.connect('flashcards.db')
    cur = conn.execute("""SELECT topic FROM decks WHERE EXISTS (
                                SELECT 1
                                FROM decks
                                WHERE decks.subject = ? AND decks.topic = ?)""", (subject, topic))

    result = cur.fetchone()
    conn.close()

    # Return True if the record already exists and False if it does not
    if result:
        return True

    else:
        return False


def validate_model_response(response):
    """Checks if the model returns a response in the correct JSON string format."""
    try:
        # Extract only the start and end of the JSON string 
        # In case the model returned addtional sentences before or after the JSON strong
        start = response.find('{')
        end = response.rfind('}')

        if start == -1 or end == -1:
            return (None, None)
        formatted_response = response[start:end+1]

        formatted_response = json.loads(formatted_response)

        # Check for empty response
        if len(formatted_response) == 0:
            return (None, None)

        # Check that each value in the key value pair is a string
        for key in formatted_response.keys():
            if type(formatted_response[key]) != str:
                return (None, None)
            
        return (True, json.dumps(formatted_response))

    except json.decoder.JSONDecodeError:
        return (None, None)
    

def validate_user_input(subject, topic, notes):
    subject, topic, notes = subject.strip(), topic.strip(), notes.strip()

    # Check if user left any field empty
    if subject == '' or topic == '' or notes == '':
        return 'Empty fields'
    


if __name__ == '__main__':
    validate_decks('COMPUTING', 'SQL DATABASES')
   