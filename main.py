import streamlit as st
from backend import next_question, explain_answer, generate_flashcards, create_table

st.title('Flash, Flash 100 Yard Dash!', icon = '⚡')
st.text('Turn your notes into flashcards with AI.')

study_tab, create_tab, progress_tab = st.tabs(['Study', 'Create', 'Progress'])


# Study Tab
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


# Create Tab
with create_tab: 
    create_flashcard = st.form('Create Flashcards', clear_on_submit = True, border = False)

    with create_flashcard:

        col3, col4 = st.columns([1,1])
        with col3:
            subject = st.text_input(label = 'Subject', placeholder = 'Enter a subject name...', width = 'stretch', key = 'create_subject_box')

        with col4:
            topic = st.text_input(label = 'Topic', placeholder = 'Enter a topic...', width = 'stretch', key = 'create_topic_box')

        notes = st.text_area(label = 'Your notes', placeholder = 'Paste your notes here...', width = 'stretch', height = 300, key = 'notes')

        create_flashcards_button = st.form_submit_button(label = 'Make flashcards', icon = '✨', width = 'stretch')

    if create_flashcards_button:
        with st.spinner('Creating your flashcards...'):

            subject = st.session_state['create_subject_box']
            topic = st.session_state['create_topic_box']
            notes = st.session_state['notes']

            create_table(subject)
            result = generate_flashcards(subject, topic, notes)
            st.write(result)
    



st.session_state