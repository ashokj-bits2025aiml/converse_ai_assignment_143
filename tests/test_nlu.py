from nlu import quick_extract, normalize, today
from datetime import timedelta

def test_greeting(): assert quick_extract('Hi')=={'intent':'greet'}
def test_booking(): assert quick_extract('I want to book an appointment')=={'intent':'book'}
def test_phantom_doctor(): assert normalize({'intent':'book','doctor':'Dr. Arun','time':'10:30'},'I want a cardiologist')=={'intent':'book','specialty':'Cardiology'}
def test_placeholder(): assert normalize({'intent':'book','doctor':'unknown'},'appointment')=={'intent':'book'}
def test_date_change():
    r=normalize({'intent':'book','doctor':'Arun','time':'10:30'},'Make it Friday instead.')
    assert set(r)=={'intent','date'}
def test_time(): assert normalize({'intent':'book'},'10:30 AM')['time']=='10:30'
def test_confirmation(): assert quick_extract('Confirm')=={'intent':'confirm'}
def test_model_cannot_confirm(): assert normalize({'intent':'confirm'},'maybe')['intent']=='other'

def test_full_dialogue(tmp_path):
    from database import ClinicDB
    from dialogue import DialogueManager
    manager=DialogueManager(ClinicDB(str(tmp_path/'demo.db'))); state={}
    assert 'Hello' in manager.respond(state,quick_extract('Hi'),'Hi')
    assert 'specialty' in manager.respond(state,quick_extract('I want to book an appointment'),'I want to book an appointment')
    assert 'doctor' in manager.respond(state,normalize({'intent':'book'},'cardiology'),'cardiology')
    manager.respond(state,normalize({'intent':'book'},'Dr. Arun'),'Dr. Arun')
    assert 'Available' in manager.respond(state,normalize({'intent':'book'},'Thursday at 10:30 AM'),'Thursday at 10:30 AM')
    assert 'Available' in manager.respond(state,normalize({'intent':'book'},'Make it Friday instead'),'Make it Friday instead')
    assert state['offer']['time']=='10:30'
    assert 'confirmed' in manager.respond(state,quick_extract('Confirm'),'Confirm')

import pytest
@pytest.mark.parametrize('phrase',['I confirm the appointment.','Yes, confirm my appointment.','Yes, please book it.','Please proceed with the booking.','Go ahead and book it.'])
def test_natural_confirmation(phrase,tmp_path):
    from database import ClinicDB
    from dialogue import DialogueManager
    db=ClinicDB(str(tmp_path/'test.db')); m=DialogueManager(db); s={}
    day=today()+timedelta(days=1)
    while day.weekday()==6: day+=timedelta(days=1)
    assert 'Available' in m.respond(s,{'intent':'book','doctor':'Arun','date':day.isoformat(),'time':'10:30'},'book')
    assert 'confirmed' in m.respond(s,quick_extract(phrase),phrase)
    ident=s['appointment_id']
    for q in ['What is my appointment ID?','When is my appointment?','Which doctor did I book?']:
        assert ident in m.respond(s,quick_extract(q),q)
    assert 'review' in m.respond(s,quick_extract(phrase),phrase)

@pytest.mark.parametrize('phrase',['Do not confirm','Can I confirm later?','Confirm?','Confirm but change the date'])
def test_unsafe_confirmation(phrase):
    from nlu import is_confirmation
    assert not is_confirmation(phrase)

def test_lookup_without_booking(tmp_path):
    from database import ClinicDB
    from dialogue import DialogueManager
    q='What is my appointment ID?'
    assert 'No confirmed' in DialogueManager(ClinicDB(str(tmp_path/'test.db'))).respond({},quick_extract(q),q)
