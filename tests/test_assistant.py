import pytest
from assistant import ClinicAssistant
from database import ClinicDB
from nlu import today
from datetime import timedelta

@pytest.mark.parametrize('q,expected',[
('Where is the hospital?','Tambaram'),('Is public transport available?','rail'),('Can I park my car?','parking'),('What are the consultation fees?','₹500'),('What are the working hours?','Sunday'),('What documents should I bring?','records'),('Do you accept insurance?','not implemented'),('What is your phone number?','no real'),('Is wheelchair access available?','wheelchair'),('Is there a pharmacy?','pharmacy'),('Can I walk in?','Walk-ins'),('Book me a bus ticket','cannot book'),('Book me an auto','cannot book'),('Can you diagnose me?','cannot diagnose'),('I have chest pain','emergency'),('Show me available doctors','Dr. Arun'),('What is my appointment ID?','No confirmed'),('What is the capital of France?','unrelated'),('Thank you','welcome')])
def test_questions(tmp_path,q,expected):
    a=ClinicAssistant(ClinicDB(str(tmp_path/'test.db'))); state={'specialty':'Cardiology'}
    assert expected.lower() in a.reply(state,q).lower()
    assert state=={'specialty':'Cardiology'}

def test_interruption_and_booking(tmp_path):
    a=ClinicAssistant(ClinicDB(str(tmp_path/'test.db'))); s={}
    d=today()+timedelta(days=1)
    while d.weekday()==6: d+=timedelta(days=1)
    assert 'Available' in a.reply(s,f'Book Dr. Arun on {d} at 10:30 AM')
    offer=s['offer'].copy()
    a.reply(s,'Where is the hospital?'); a.reply(s,'Book me an auto')
    assert s['offer']==offer
    assert 'confirmed' in a.reply(s,'I confirm the appointment')
    assert s['appointment_id'] in a.reply(s,'What is my appointment ID?')
