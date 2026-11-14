from create import generate_flashcards, create_table
from study import explain_answer, get_flashcard_data, get_subjects, get_specific_topics
from edit import display_cards, update_cards, delete_cards, update_names

import streamlit as st
import time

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

    # Remove the flashcard the user did not understand from the deck
    card = st.session_state.flashcards.pop(st.session_state.counter)

    # Append the flashcard the user did not understand to the end of st.session_state.flashcards so user can try again
    st.session_state.flashcards.append(card)
    st.session_state.show = False


create_table()
SUBJECTS = [i[0] for i in get_subjects()]

with st.spinner('Loading Page...'):
    st.title('Flash, Flash 100 Yard Dash!', icon = '⚡')
    st.text('Turn your notes into flashcards with AI.')

    study_tab, create_tab, edit_tab = st.tabs(['Study', 'Create', 'Edit'])


    # Study Tab
    with study_tab:
        col1, col2 = st.columns([1,1])
        with col1:
            subject_selector = st.selectbox('Subject', SUBJECTS, placeholder = 'Select a subject', 
                                            index = None, key = 'subject_selector', width = 'stretch')

        with col2:
            if subject_selector:
                topics = [i[0] for i in get_specific_topics(subject_selector)]

            else:
                topics = []

            topic_selector = st.selectbox('Topic', topics, placeholder = 'Select a topic', 
                                          index = None, key = 'topic_selector', width = 'stretch')
            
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
            if flashcard_data == []:
                 flashcard.subheader('This deck is empty')
            
            else:
                max_length = len(flashcard_data)

                if max_length != 0:
                    st.progress(value = st.session_state.counter / max_length, text = f'{st.session_state.counter}/{max_length} questions')

                if st.session_state.get('finished'):
                    flashcard.success("Congratulations! You've finshed all flashcards. Would you like to try another subject or topic?")

                if not st.session_state.show:
                    flashcard.subheader(flashcard_data[st.session_state.counter][0])
                    show_answer = st.button(label = 'Show answer', icon = ':material/search:', width = 'stretch', key = 'show_answer_button', on_click = change_session_state)

                else:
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

                if result == 'Deck already exists':
                    st.error('Oops! This topic already exists for this subject. Head over to the Edit tab to delete or edit your flashcards.')

                elif result == 'Could not understand notes':
                    st.error('Sorry! We could not understand your notes. Please upload a valid set of notes.')

                elif result == 'Empty fields':
                    st.error('Please do not leave empty fields.')

                elif result == 'Could not generate flashcards':
                    st.error('Sorry! We encountered some errors while generating your flashcards. Edit your notes or try again later.')

                else:
                    st.write(result)


    with edit_tab:
        col7, col8 = st.columns([1, 1])

        with col7:
            delete_subject_selector = st.selectbox('Subject', SUBJECTS, index = None, placeholder = 'Select a subject...', 
                                                   width = 'stretch', key = 'delete_subject')

        with col8:
            if delete_subject_selector:
                topics = [i[0] for i in get_specific_topics(delete_subject_selector)]

            else:
                topics = []

            delete_topic_selector = st.selectbox('Topic', topics, index = None, placeholder = 'Select a topic...', 
                                                 width = 'stretch', key = 'delete_topic')

        if delete_subject_selector and delete_topic_selector:

            with st.form('Edit subject and topic', border = True):
                col9, col10  = st.columns([1, 1])
                with col9:
                    edit_subject_box = st.text_input(label = 'Subject to edit', value = delete_subject_selector, 
                                                     width = 'stretch', key = 'edit_subject')

                with col10:
                    edit_topic_box = st.text_input(label = 'Topic to edit', value = delete_topic_selector, 
                                                   width = 'stretch', key = 'edit_topic')

                update = st.form_submit_button(label = 'Save changes', key = 'update')

                if update:
                    result = update_names(edit_subject_box, edit_topic_box, delete_subject_selector, delete_topic_selector)
                    if result == False:
                        st.error('Cannot have blank inputs')

                    elif result == None:
                        st.error('Deck already exists!')

                    else:
                        st.success('Changes saved!')
                        time.sleep(2)
                        st.rerun()



            df = display_cards(delete_subject_selector, delete_topic_selector)
            df['Selected'] = False
            df = df[['Selected', 'Question', 'Answer']]

            table_df = st.data_editor(df, num_rows = 'fixed', 
                                    column_config = {'Selected': st.column_config.CheckboxColumn('Selected', default = False)}, 
                                    hide_index = False, width = 1400, height = 400, key = 'edit_table')

            col11, col12 = st.columns([1, 1])

            with col11:
                delete_button = st.button(label = 'Delete', key = 'delete', width = 'stretch', 
                                          help = 'Click the checkboxes of the cards you want to delete and press Delete.')

            with col12:
                save_edits_button = st.button(label = 'Save Edits', key = 'save_edits', width = 'stretch', 
                                              help = 'Edit your cards in the table and press Save Edits.')

            if save_edits_button:
                edited_df = table_df[['Question', 'Answer']]
                result = update_cards(edited_df, st.session_state.delete_subject, st.session_state.delete_topic)
                if result == True:
                    st.success('Changes saved')
                    
                else:
                    st.error(f'You left some items blank at questions {result}. Please check your edits again.')
                
            if st.session_state.get('deletion_errors') == False:
                st.session_state.deletion_errors = False

            @st.dialog('Are you sure you want to delete these cards?')
            def confirm_deletion():
                    col13, col14 = st.columns([1, 1])

                    with col13:
                        yes = st.button(label = 'Yes', width = 'stretch', key = 'yes_button')

                    with col14:
                        no = st.button(label = 'No', width = 'stretch', key = 'no_button')

                    if no:
                        st.rerun()
                        
                    if yes:
                        with st.spinner('Deleting cards...'):
                            delete_cards(table_df, delete_subject_selector, delete_topic_selector)
                            time.sleep(1)

                        st.success('Successfully deleted cards')
                        time.sleep(2)
                        st.rerun()

            if delete_button:
                confirm_deletion()


                                  
st.session_state
    