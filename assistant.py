import re
from clinic_info import information
from nlu import quick_extract, normalize
from dialogue import DialogueManager

class ClinicAssistant:
    def __init__(self, db, model_loader=None):
        self.manager=DialogueManager(db)
        self.model_loader=model_loader

    def reply(self,state,message):
        message=message.strip()
        if not message or len(message)>800: return 'Please enter a question of up to 800 characters.'
        s = message.lower()
        count = re.search(r'how many|number of|count|list|show|history', s) and re.search(r'booked|bookings|appointments|slots', s) and re.search(r'\b(my|i|history|booked)\b', s)
        previous = re.search(r'previous|old|earlier|original', s) and re.search(r'slot|appointment|booking', s) and re.search(r'delet|cancel|gone|remain|still|go away|happen|retain', s)
        if count or previous:
            ids = list(state.get('booking_ids', []))
            last = state.get('last_booking') or {}
            if last.get('id') and last['id'] not in ids: ids.append(last['id'])
            rows = [row for ident in dict.fromkeys(ids) if (row := self.manager.db.get_booking(ident))]
            pending = ' Your current offered slot is not booked until you confirm.' if state.get('offer') else ''
            if previous:
                return ('Changing an unconfirmed slot replaces the offer; it does not delete any confirmed appointment. Confirmed appointments remain booked. Rescheduling or cancellation of confirmed appointments is not supported in Phase I. ' + f'You have {len(rows)} confirmed appointment(s) in this conversation.' + pending)
            return f'You have {len(rows)} confirmed appointment(s) in this conversation.' + ''.join(f"\n- {r['id']} | {r['doctor']} | {r['day']} | {r['time']}" for r in rows) + pending
        data=quick_extract(message)
        if data is None:
            info=information(message,state)
            if info is not None: return info
            s=message.lower()
            if re.search(r'\b(?:appointment|booking)\b',s) and re.search(r'\b(?:id|number|reference|details|status)\b',s):
                data={'intent':'lookup'}
            elif re.search(r'\b(?:any doctor|no preference|anyone)\b',s) and state.get('specialty'):
                from database import DOCTORS
                data={'intent':'book','doctor':next(d for d,sp in DOCTORS.items() if sp==state['specialty'])}
            else:
                data=normalize({'intent':'other'},message)
                if len(data)==1 and re.search(r'\b(?:book|appointment|consultation)\b',s) and not re.search(r'\b(?:cancel|confirmed|my booking)\b',s): data={'intent':'book'}
                if data=={'intent':'other'} and self.model_loader:
                    try: data=self.model_loader().extract(message,state)
                    except Exception: data={'intent':'other'}
        return self.manager.respond(state,data,message)
