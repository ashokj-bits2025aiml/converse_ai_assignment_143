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
                iso=re.search(r'\b\d{4}-\d{2}-\d{2}\b',s)
                if iso: data.update(intent='book',date=iso.group())
                if len(data)==1 and re.search(r'\b(?:book|appointment|consultation)\b',s) and not re.search(r'\b(?:cancel|confirmed|my booking)\b',s): data={'intent':'book'}
                if data=={'intent':'other'} and self.model_loader:
                    try: data=self.model_loader().extract(message,state)
                    except Exception: data={'intent':'other'}
        return self.manager.respond(state,data,message)
