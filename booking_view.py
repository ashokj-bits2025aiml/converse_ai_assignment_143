from database import DOCTORS

FIELDS = ('specialty', 'doctor', 'date', 'time')

def booking_view(state):
    booking = state.get('last_booking') or {}
    confirmed = bool(state.get('appointment_id') and booking.get('id') == state.get('appointment_id'))
    if confirmed:
        values = dict(specialty=DOCTORS.get(booking.get('doctor')), doctor=booking.get('doctor'), date=booking.get('day'), time=booking.get('time'))
    else:
        values = {k: state.get(k) for k in FIELDS}
        if state.get('offer'):
            values['time'] = state['offer']['time']
    return values, sum(bool(v) for v in values.values()) / len(FIELDS), confirmed
