from datetime import timedelta
from assistant import ClinicAssistant
from database import ClinicDB
from nlu import today

def test_history(tmp_path):
    db=ClinicDB(str(tmp_path/'history.db')); a=ClinicAssistant(db); s={}
    d=today()+timedelta(days=1)
    while d.weekday() not in (0,1,2,3): d+=timedelta(days=1)
    assert 'Available' in a.reply(s,f'Book Dr. Arun on {d} at 10:30 AM')
    assert '0 confirmed' in a.reply(s,'how many slots i have booked')
    assert 'Available' in a.reply(s,'09 AM')
    assert '10:30' in db.slots('Dr. Arun',str(d))
    assert 'confirmed' in a.reply(s,'confirm')
    first=s['appointment_id']
    assert 'Available' in a.reply(s,f'Book Dr. Meera on {d} at 10:30 AM')
    offer=s['offer'].copy()
    assert '1 confirmed' in a.reply(s,'how many slots i have booked')
    assert 'remain booked' in a.reply(s,'does previous slot is deleted?')
    assert s['offer']==offer
    assert 'confirmed' in a.reply(s,'confirm')
    assert '2 confirmed' in a.reply(s,'show my bookings')
    assert db.get_booking(first)
    assert '0 confirmed' in a.reply({},'show my bookings')
