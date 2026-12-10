import sqlite3
from copy import deepcopy
from datetime import timedelta
import pytest
from assistant import ClinicAssistant
from database import ClinicDB
from nlu import today

@pytest.fixture
def setup(tmp_path):
    db=ClinicDB(str(tmp_path/'clinic.db')); a=ClinicAssistant(db); s={}
    d=next(today()+timedelta(days=i) for i in range(1,8) if (today()+timedelta(days=i)).weekday()<4)
    return db,a,s,d

def test_context(setup):
    db,a,s,d=setup
    assert 'Available' in a.reply(s,f'Book Dr. Arun on {d} at 10:30 AM')
    assert 'confirmed' in a.reply(s,'Yes, I would like to confirm the appointment.')
    before=deepcopy(s); ident=s['appointment_id']
    for q,expected in [('Who is my doctor?','Dr. Arun'),('Which department should I visit?','Cardiology'),('What time should I come?','10:30 AM'),('Am I meeting a cardiologist?','Cardiology'),('Is my appointment confirmed?',ident),('Can you remind me of my appointment details?',ident),('Could you give me my booking reference?',ident),('Can I change my appointment to Monday?','unchanged'),('Thank you for your help.','welcome')]:
        assert expected in a.reply(s,q); assert s==before
    assert db.get_booking(ident)

@pytest.mark.parametrize('q,expected',[('Book Dr. Suresh tomorrow','not in'),('Book Dr. Arun or Dr. Meera tomorrow','more than one doctor'),('Book Dr. Arun Friday or Saturday','more than one date'),('Book Dr. Arun tomorrow at 14 PM','valid time'),('Book Dr. Arun on 31 February','valid date'),('Book Dr. Arun yesterday at 10 AM','valid date')])
def test_invalid(setup,q,expected):
    db,a,s,d=setup
    assert expected in a.reply(s,q); assert not s.get('offer')

@pytest.mark.parametrize('method',['slots','book','get_booking'])
def test_backend_failure(setup,monkeypatch,method):
    db,a,s,d=setup
    a.reply(s,f'Book Dr. Arun on {d} at 10:30 AM')
    if method=='get_booking': a.reply(s,'confirm')
    before=deepcopy(s)
    def fail(*args,**kwargs): raise sqlite3.OperationalError('simulated outage')
    with monkeypatch.context() as m:
        m.setattr(db,method,fail)
        q={'slots':'Make it 2 PM instead','book':'Yes, please confirm the appointment','get_booking':'Who is my doctor?'}[method]
        assert 'temporarily unavailable' in a.reply(s,q); assert s==before
    if method=='book': assert 'confirmed' in a.reply(s,'confirm')
    if method=='slots': assert 'Available' in a.reply(s,'Make it 2 PM instead')
    if method=='get_booking': assert 'Dr. Arun' in a.reply(s,'Who is my doctor?')

def test_alternative(setup):
    db,a,s,d=setup
    a.reply(s,f'Book Dr. Arun on {d} at 11 AM')
    assert '10:30 AM' in a.reply(s,'What is the closest available time?')
    assert 'review' in a.reply(s,'Yes, I would like to confirm the appointment.')
    assert not s.get('last_booking')
