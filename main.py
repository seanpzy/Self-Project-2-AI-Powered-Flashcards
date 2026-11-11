import streamlit as st
from backend import next_question, explain_answer, generate_flashcards

st.title('Flash, Flash 100 Yard Dash!', icon = '⚡')
st.text('Turn your notes into flashcards with AI.')

study_tab, create_tab, progress_tab = st.tabs(['Study', 'Create', 'Progress'])

with study_tab:
    topic_selector = st.selectbox('Topic', ['Kinematics', 'Circular Motion'], key = 'topic_selector', width = 200)

    flashcard = st.container(border = True, height = 200)


    show_answer = st.button(label = 'Show answer', icon = ':material/search:', width = 'stretch', key = 'show_answer_button')

    if not st.session_state['show_answer_button']:
        flashcard.subheader('Why does an object in unifrom circular motion accelerate?')

    else:
        flashcard.subheader('Answer')
        col1, col2 = st.columns([1, 1])
        
        with col1:
            knew_it_button = st.button(label = 'I knew it', icon = '✅', key = 'knew_it_button', width = 'stretch', on_click = next_question)
    
        with col2:
            did_not_button = st.button(label = "I didn't", icon = '❌', key = 'did_not_button', width = 'stretch', on_click = explain_answer)
        

with create_tab: 
    create_topic = st.form('Create a topic', clear_on_submit = True, border = False)

    with create_topic:
        topic = st.text_input(label = 'Topic', placeholder = 'Enter a topic...', key = 'create_topic_box')

        create_topic_button = st.form_submit_button(label = 'Create topic', key = 'create_topic_button')

    notes = st.text_area(label = 'Your notes', placeholder = 'Paste your notes here...', width = 'stretch', height = 300)

    create_flashcards_button = st.button(label = 'Make flashcards', icon = '✨', width = 'stretch', on_click = generate_flashcards)

    
    



st.session_state