import pytest
from assistant import ClinicAssistant
from database import ClinicDB
from nlu import today
from datetime import timedelta

@pytest.mark.parametrize('question',['change the timing','change the booking timing'])
def test_change_and_confirmation(tmp_path,question):
    db=ClinicDB(str(tmp_path/'test.db')); a=ClinicAssistant(db); s={}
    d=today()+timedelta(days=1)
    while d.weekday() not in (0,1,2,3): d+=timedelta(days=1)
    assert 'Available' in a.reply(s,f'Book Dr. Kumar on {d} at 09:00')
    assert 'Not booked yet' in a.reply(s,'which slot i have booked now')
    assert 'What time' in a.reply(s,question)
    assert s['doctor']=='Dr. Kumar' and s['date']==str(d) and 'offer' not in s
    assert 'Please review' in a.reply(s,'confirm')
    assert 'Available' in a.reply(s,'14:00')
    assert 'confirmed' in a.reply(s,'confirm')
    ident=s['appointment_id']; before=s.copy()
    for q in ['get me the appointment confirmation','which slot i have booked now','what is my current booking','is my appointment confirmed?']:
        assert ident in a.reply(s,q)
        assert s==before
    assert db.get_booking(ident)['time']=='14:00'
    assert 'unchanged' in a.reply(s,'change the timing')
    assert s==before
