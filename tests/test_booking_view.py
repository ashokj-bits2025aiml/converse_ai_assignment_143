from booking_view import booking_view
from assistant import ClinicAssistant
from database import ClinicDB
from nlu import today
from datetime import timedelta

def test_progress():
    state = {}
    for i, (k,v) in enumerate([('specialty','Cardiology'),('doctor','Dr. Arun'),('date','2026-12-10'),('time','morning')]):
        state[k]=v
        assert booking_view(state)[1:] == ((i+1)/4, False)
    state['offer']={'time':'09:00'}
    assert booking_view(state)[0]['time']=='09:00'

def test_confirmation_and_new_booking(tmp_path):
    db=ClinicDB(str(tmp_path/'test.db'))
    assistant=ClinicAssistant(db)
    state={}
    day=next((today()+timedelta(days=i)).isoformat() for i in range(1,8) if (today()+timedelta(days=i)).weekday() not in (4,6))
    for message in ['Cardiology','Dr. Arun',day,'10:30','confirm']:
        assistant.reply(state,message)
    values, progress, confirmed=booking_view(state)
    assert confirmed and progress==1
    assert values==dict(specialty='Cardiology',doctor='Dr. Arun',date=day,time='10:30')
    assistant.reply(state,'Where is the hospital?')
    assert booking_view(state)[2]
    assistant.reply(state,'I want to book an appointment')
    assert booking_view(state)[1:]==(0,False)
    assert booking_view({})[1:]==(0,False)
