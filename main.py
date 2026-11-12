import streamlit as st
from backend import explain_answer, generate_flashcards, create_table, get_flashcard_data

def change_session_state():
    st.session_state.show = True

def next_card():
    if st.session_state.counter == max_length-1:
        st.session_state.counter = 0
        flashcard.success("Congratulations! You've finshed all flashcards. Would you like to try another subject or topic?")
    
    else:
        st.session_state.counter += 1

    st.session_state.show = False


def launch_chatbot():
    st.switch_page('pages/chat_page.py')
    

st.title('Flash, Flash 100 Yard Dash!', icon = '⚡')
st.text('Turn your notes into flashcards with AI.')

study_tab, create_tab, progress_tab = st.tabs(['Study', 'Create', 'Progress'])


# Study Tab
with study_tab:
    col1, col2 = st.columns([1,1])
    with col1:
        subject_selector = st.selectbox('Subject', ['Physics', 'Computing'], placeholder = 'Select a subject', index = None, key = 'subject_selector', width = 'stretch')

    with col2:
        topic_selector = st.selectbox('Topic', ['Kinematics', 'SQL Databases'], placeholder = 'Select a topic', index = None, key = 'topic_selector', width = 'stretch')
        
    flashcard = st.container(border = True, height = 200)


    if subject_selector and topic_selector:
        with flashcard.spinner():
            flashcard_data = get_flashcard_data(subject_selector, topic_selector)

        if flashcard_data == 'No such topic or subject':
            flashcard.error('Oops! This topic does not exist in this subject.')

        else:

            if 'counter' not in st.session_state:
                st.session_state.counter = 0
            max_length = len(flashcard_data)

            if max_length != 0:
                st.progress(value = st.session_state.counter / max_length, text = f'{st.session_state.counter}/{max_length} questions')

            if 'show' not in st.session_state:
                st.session_state.show = False

            if not st.session_state.show:
                flashcard.subheader(flashcard_data[st.session_state.counter][0])
                show_answer = st.button(label = 'Show answer', icon = ':material/search:', width = 'stretch', key = 'show_answer_button', on_click = change_session_state)

            else:
                flashcard.empty()
                flashcard.subheader(flashcard_data[st.session_state.counter][1])
            

                col3, col4 = st.columns([1,1])

                with col3:
                    knew_it_button = st.button(label = 'I knew it', icon = '✅', key = 'knew_it_button', width = 'stretch', on_click = next_card)
        
                with col4:
                    did_not_button = st.button(label = "I didn't", icon = '❌', key = 'did_not_button', width = 'stretch', on_click = launch_chatbot)


# Create Tab
with create_tab: 
    create_flashcard = st.form('Create Flashcards', clear_on_submit = True, border = False)

    with create_flashcard:

        col5, col6 = st.columns([1,1])
        with col5:
            subject = st.text_input(label = 'Subject', placeholder = 'Enter a subject name...', width = 'stretch', key = 'create_subject_box')

        with col6:
            topic = st.text_input(label = 'Topic', placeholder = 'Enter a topic...', width = 'stretch', key = 'create_topic_box')

        notes = st.text_area(label = 'Your notes', placeholder = 'Paste your notes here...', width = 'stretch', height = 300, key = 'notes')

        create_flashcards_button = st.form_submit_button(label = 'Make flashcards', icon = '✨', width = 'stretch', key = 'create_flashcards')

    if create_flashcards_button:
        with st.spinner('Creating your flashcards...'):

            subject = st.session_state['create_subject_box']
            topic = st.session_state['create_topic_box']
            notes = st.session_state['notes']
            result = generate_flashcards(subject, topic, notes)
            st.write(result)
    



st.session_state