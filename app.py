import logging
import os
import streamlit as st
from database import ClinicDB, DOCTORS
from assistant import ClinicAssistant
from nlu import LocalNLU
from booking_view import booking_view
from guidance import HELP, FAQ_ACTIONS, next_step
from datetime import timedelta
from nlu import today

st.set_page_config(page_title='ClinicCare AI | Patient assistant',page_icon='🏥',layout='wide')
st.markdown('''<style>
.block-container {max-width: 1150px; padding-top: 2rem;}
[data-testid="stChatMessage"] {border: 1px solid #8293a32b; border-radius: 16px; padding: 12px; margin-bottom: 8px;}
.hero {background:linear-gradient(115deg,#123c55,#087f82);color:white;padding:25px;border-radius:18px;margin-bottom:16px;}
.hero h1 {color:white;margin:0;font-size:2rem;} .hero p {margin:8px 0 0;color:#e0f5f5;}
</style>''',unsafe_allow_html=True)
@st.cache_resource
def load_model(): return LocalNLU()
if 'state' not in st.session_state:
    st.session_state.state={}
    st.session_state.messages=[{'role':'assistant','content':'Hello! Welcome to ClinicCare AI. I can help you find a doctor, check appointment availability, or answer questions about our demo hospital. How can I help you today? Type your question in your own words. Type Help for booking rules and limitations.'}]
state=st.session_state.state
with st.sidebar:
    st.title('🏥 ClinicCare AI')
    st.caption('Group 143 · Phase I · V4.3')
    if st.button('＋ New conversation',use_container_width=True):
        st.session_state.clear(); st.rerun()
    st.subheader('Booking progress')
    values, progress, confirmed = booking_view(state)
    st.progress(progress, text=f'{progress:.0%} details collected')
    for k, value in values.items():
        st.markdown(f'**{k.title()}**: {value or "Not selected"}')
    if confirmed:
        st.success('Appointment confirmed: '+state['last_booking']['id'])
    elif state.get('offer'):
        st.info('Slot offered — awaiting confirmation')
    elif progress == 1:
        st.warning('Details collected — slot not yet confirmed')
    if state.get('last_booking') and not confirmed:
        st.caption('Previous booking: '+state['last_booking']['id'])
    with st.expander('Doctor directory'):
        for d,sp in DOCTORS.items(): st.write(f'{d} · {sp}')
    st.caption('Synthetic hospital and schedules. No real appointments or payments.')
st.markdown('<div class="hero"><h1>ClinicCare AI</h1><p>Your conversational clinic appointment assistant</p></div>',unsafe_allow_html=True)
st.caption('Appointment booking  •  Hospital information  •  Doctor directory')
with st.expander('Supported clinic questions and restrictions'):
    st.markdown(HELP)
    st.markdown('**Example questions**')
    for _, q in FAQ_ACTIONS: st.write(q)
for item in st.session_state.messages:
    with st.chat_message(item['role'],avatar='🏥' if item['role']=='assistant' else None): st.write(item['content'])
message=st.chat_input('Ask about appointments, doctors or hospital facilities…',max_chars=800)
if message:
    st.session_state.messages.append({'role':'user','content':message})
    with st.chat_message('user'): st.write(message)
    with st.spinner('Checking your request…'):
        try:
            assistant=ClinicAssistant(ClinicDB(),load_model if os.getenv('CLINIC_USE_LLM','0')=='1' else None)
            response=assistant.reply(state,message)
        except Exception:
            logging.exception('ClinicCare request failed')
            response='The clinic service is temporarily unavailable. Please try again. Check your booking details before retrying a confirmation.'
    st.session_state.messages.append({'role':'assistant','content':response}); st.rerun()
