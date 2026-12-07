import logging
import streamlit as st
from database import ClinicDB
from dialogue import DialogueManager
from nlu import LocalNLU, quick_extract

st.set_page_config(page_title='ClinicCare AI',page_icon='🏥')
@st.cache_resource
def load_model():
    return LocalNLU()

st.title('ClinicCare AI')
st.caption('Group 143 · Academic demonstration · Synthetic data only')
if 'state' not in st.session_state:
    st.session_state.state={}
    st.session_state.messages=[{'role':'assistant','content':'Hello! Which clinic appointment would you like to book?'}]
with st.sidebar:
    st.header('Appointment details')
    if st.button('New conversation'):
        st.session_state.clear(); st.rerun()
    st.json(st.session_state.state)
    st.caption('No real medical appointments are made.')
for item in st.session_state.messages:
    with st.chat_message(item['role']):
        st.write(item['content'])
if message := st.chat_input('Tell me your appointment preferences'):
    st.session_state.messages.append({'role':'user','content':message})
    with st.chat_message('user'):
        st.write(message)
    with st.spinner('Processing your request...'):
        try:
            data=quick_extract(message)
            if data is None:
                data=load_model().extract(message,st.session_state.state)
            response=DialogueManager(ClinicDB()).respond(st.session_state.state,data,message)
        except Exception as exc:
            st.session_state.state.pop('offer',None)
            response='Unable to process the request. Please try again. No booking confirmation was issued.'
            logging.exception('ClinicCare request failed')
    st.session_state.messages.append({'role':'assistant','content':response})
    st.rerun()
