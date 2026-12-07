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
