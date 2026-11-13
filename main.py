import streamlit as st
from backend import explain_answer, generate_flashcards, get_flashcard_data, get_subjects, get_specific_topics, get_all_topics, create_table

def change_session_state():
    st.session_state.show = True

def next_card():
    if st.session_state.counter == len(st.session_state.flashcards) -1:
        st.session_state.counter = 0
        st.session_state.finished = True
    else:
        st.session_state.counter += 1
        st.session_state.finished = False

    st.session_state.show = False


def start_chat():
    st.session_state.chat = True
    st.session_state.chat_history = []


def exit_chat():
    st.session_state.chat = False
    st.session_state.chat_history = []

    # Append the question the user did not understand to the end of st.session_state.flashcards so user can try again
    st.session_state.flashcards.append(flashcard_data[st.session_state.counter])
    next_card()


create_table()
SUBJECTS = [i[0] for i in get_subjects()]

with st.spinner('Loading Page...'):
    st.title('Flash, Flash 100 Yard Dash!', icon = '⚡')
    st.text('Turn your notes into flashcards with AI.')

    study_tab, create_tab = st.tabs(['Study', 'Create'])


    # Study Tab
    with study_tab:
        col1, col2 = st.columns([1,1])
        with col1:
            subject_selector = st.selectbox('Subject', SUBJECTS, placeholder = 'Select a subject', index = None, key = 'subject_selector', width = 'stretch')

        with col2:
            if subject_selector:
                topics = [i[0] for i in get_specific_topics(subject_selector)]

            else:
                topics = []

            topic_selector = st.selectbox('Topic', topics, placeholder = 'Select a topic', index = None, key = 'topic_selector', width = 'stretch')
            
        flashcard = st.container(border = True, height = 200)


        if subject_selector and topic_selector:
            selected_deck = (subject_selector, topic_selector)

            if st.session_state.get('current_deck') != selected_deck:

                with flashcard.spinner():
                    st.session_state.flashcards = get_flashcard_data(subject_selector, topic_selector)

                st.session_state.current_deck = selected_deck
                st.session_state.counter = 0
                st.session_state.show = False
                st.session_state.finished = False
                st.session_state.chat = False
                st.session_state.chat_history = []

            flashcard_data = st.session_state.flashcards
            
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

                if st.session_state.get('finished'):
                    flashcard.success("Congratulations! You've finshed all flashcards. Would you like to try another subject or topic?")

                if not st.session_state.show:
                    flashcard.subheader(flashcard_data[st.session_state.counter][0])
                    show_answer = st.button(label = 'Show answer', icon = ':material/search:', width = 'stretch', key = 'show_answer_button', on_click = change_session_state)

                else:
                    flashcard.empty()
                    flashcard.subheader(flashcard_data[st.session_state.counter][1])

                    if not st.session_state.chat:

                        col3, col4 = st.columns([1,1])

                        with col3:
                            knew_it_button = st.button(label = 'I knew it', icon = '✅', key = 'knew_it_button', width = 'stretch', on_click = next_card)
                
                        with col4:
                            did_not_button = st.button(label = "I didn't know it", icon = '❌', key = 'did_not_button', width = 'stretch', on_click = start_chat)

                    else:
                        question, answer = flashcard_data[st.session_state.counter]

                        if not st.session_state.chat_history:
                            with st.spinner('Initialising your tutor...'):
                                bot_reply = explain_answer(subject_selector, topic_selector, question, answer, st.session_state.chat_history)

                            st.session_state.chat_history.append({'role' : 'assistant', 'content' : bot_reply})


                        chat_box = st.container()
                        user_message = st.chat_input('Write a message...', key = 'user_input')

                        if user_message:
                            st.session_state.chat_history.append({'role' : 'user', 'content' : user_message})
                            with st.spinner('Thinking...'):
                                bot_reply = explain_answer(subject_selector, topic_selector, question, answer, st.session_state.chat_history)

                            st.session_state.chat_history.append({'role' : 'assistant', 'content' : bot_reply})

                        with chat_box:
                            for message in st.session_state.chat_history:
                                with st.chat_message(message['role']):
                                    st.markdown(message['content'])

                        st.button(label = 'Got it now', key = 'got_it_button', width = 'stretch', on_click = exit_chat)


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

            create_flashcards_button = st.form_submit_button(label = 'Create flashcards', icon = '✨', width = 'stretch', key = 'create_flashcards')

        if create_flashcards_button:
            with st.spinner('Creating your flashcards...'):

                subject = st.session_state['create_subject_box']
                topic = st.session_state['create_topic_box']
                notes = st.session_state['notes']
                result = generate_flashcards(subject, topic, notes)

                if result == True:
                    st.error('Oops! This topic already exists for this subject. Head over to the Edit tab to delete or edit your flashcards.')

                elif result == 'Could not understand notes':
                    st.error('Sorry! We could not understand your notes. Please upload a valid set of notes.')

                elif result == 'Empty fields':
                    st.error('Please do not leave empty fields.')

                else:
                    st.write(result)
        



    st.session_state