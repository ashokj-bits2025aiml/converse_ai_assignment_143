from guidance import next_step, FAQ_ACTIONS
from assistant import ClinicAssistant
from database import ClinicDB
from nlu import today
from datetime import timedelta

def test_guided_flow(tmp_path):
    db=ClinicDB(str(tmp_path/'db')); a=ClinicAssistant(db); s={}
    for q in ['Book an appointment','Cardiology','Dr. Arun']:
        assert q in [v for _,v in next_step(s,db)[1]]; a.reply(s,q)
    d=next_step(s,db)[1][0][1]; a.reply(s,d)
    slot=db.slots('Dr. Arun',d)[0]; assert slot in [v for _,v in next_step(s,db)[1]]
    a.reply(s,slot); assert 'Confirm' in [v for _,v in next_step(s,db)[1]]
    before=s.copy()
    for _,q in FAQ_ACTIONS: assert a.reply(s,q) and s==before
    assert '30 days' in a.reply(s,'Help') and s==before
    assert 'confirmed' in a.reply(s,'Confirm')
    assert 'APT-' in a.reply(s,'Get me the appointment confirmation')

def test_unknown_preserves_offer(tmp_path):
    db=ClinicDB(str(tmp_path/'db')); a=ClinicAssistant(db); s={}
    d=today()+timedelta(days=1)
    while d.weekday()==6: d+=timedelta(days=1)
    a.reply(s,f'Book Dr. Arun on {d} at 10:30'); before=s.copy()
    assert 'Try:' in a.reply(s,'What is the capital of France?'); assert s==before


def test_mixed_faq_and_time(tmp_path):
    db=ClinicDB(str(tmp_path/'db')); a=ClinicAssistant(db); s={}
    d=today()+timedelta(days=1)
    while d.weekday()==6: d+=timedelta(days=1)
    a.reply(s,f'Book Dr. Arun on {d}')
    answer=a.reply(s,'10:30 AM. Is parking available?')
    assert 'parking' in answer.lower() and 'Available' in answer
    assert s['offer']['time']=='10:30'
