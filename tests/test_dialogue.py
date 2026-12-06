from datetime import date,timedelta
import pytest
from database import ClinicDB
from dialogue import DialogueManager

@pytest.fixture
def setup(tmp_path):
    db=ClinicDB(str(tmp_path/'test.db'))
    day=date.today()+timedelta(days=1)
    while day.weekday() not in (0,1,2,3): day+=timedelta(days=1)
    return db,DialogueManager(db),{},day.isoformat()

def offer(m,s,d):
    return m.respond(s,{'intent':'book','doctor':'Arun','date':d,'time':'10:30'},'book')

def test_booking(setup):
    db,m,s,d=setup
    assert 'Available' in offer(m,s,d)
    assert 'confirmed' in m.respond(s,{'intent':'confirm'},'confirm')
    assert '10:30' not in db.slots('Dr. Arun',d)

def test_missing(setup):
    _,m,s,d=setup
    assert 'specialty' in m.respond(s,{'intent':'book'},'book')

def test_correction(setup):
    _,m,s,d=setup
    offer(m,s,d)
    new=(date.fromisoformat(d)+timedelta(days=1)).isoformat()
    m.respond(s,{'intent':'book','date':new},'change date')
    assert s['offer']['day']==new and s['doctor']=='Dr. Arun'

def test_invalid_doctor(setup):
    _,m,s,d=setup
    assert 'not uniquely' in m.respond(s,{'intent':'book','doctor':'Unknown'},'book')

def test_no_confirmation(setup):
    db,m,s,d=setup
    offer(m,s,d)
    m.respond(s,{'intent':'decline'},'no')
    assert '10:30' in db.slots('Dr. Arun',d)

def test_unavailable(setup):
    db,m,s,d=setup
    db.book('Dr. Arun',d,'10:30')
    assert 'unavailable' in offer(m,s,d)

def test_out_of_scope(setup):
    _,m,s,d=setup
    assert 'not medical advice' in m.respond(s,{'intent':'other'},'diagnose me')

def test_stale_slot(setup):
    db,m,s,d=setup
    offer(m,s,d); db.book('Dr. Arun',d,'10:30')
    assert 'failed' in m.respond(s,{'intent':'confirm'},'confirm')
