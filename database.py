import sqlite3
from datetime import date, timedelta
from uuid import uuid4
from nlu import today

DOCTORS = {'Dr. Arun':'Cardiology','Dr. Meera':'Cardiology','Dr. Ravi':'Dermatology','Dr. Priya':'General Medicine','Dr. Kumar':'Orthopedics'}

class ClinicDB:
    def __init__(self, path='clinic.db'):
        self.path = path
        with sqlite3.connect(path) as con:
            con.execute('CREATE TABLE IF NOT EXISTS appointments (id TEXT PRIMARY KEY, doctor TEXT, day TEXT, time TEXT, UNIQUE(doctor,day,time))')

    def slots(self, doctor, day):
        if doctor not in DOCTORS:
            return []
        d = date.fromisoformat(day)
        if not today() <= d <= today()+timedelta(days=30) or d.weekday()==6:
            return []
        times = ['09:00','10:30','14:00','16:00'] if d.weekday()!=4 else ['10:30','14:00']
        with sqlite3.connect(self.path) as con:
            taken = {r[0] for r in con.execute('SELECT time FROM appointments WHERE doctor=? AND day=?',(doctor,day))}
        return [t for t in times if t not in taken]

    def book(self, doctor, day, time):
        if time not in self.slots(doctor,day):
            raise ValueError('Slot no longer available')
        ident = 'APT-'+uuid4().hex[:12].upper()
        with sqlite3.connect(self.path) as con:
            con.execute('INSERT INTO appointments VALUES (?,?,?,?)',(ident,doctor,day,time))
        return ident

    def get_booking(self, ident):
        with sqlite3.connect(self.path) as con:
            row = con.execute('SELECT id, doctor, day, time FROM appointments WHERE id=?', (ident,)).fetchone()
        return dict(zip(('id','doctor','day','time'), row)) if row else None
