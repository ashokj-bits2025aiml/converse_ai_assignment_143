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
        if re.fullmatch(r"(?:help|help & restrictions|restrictions|what can you do|supported questions)[?.! ]*",s):
            from guidance import HELP
            return HELP
        # Read-only appointment questions must precede generic booking extraction.
        info = information(message,state)
        # Preserve booking fields when a message also asks a clinic FAQ.
        if info is not None and re.search(r'\b(?:parking|public transport|documents|fees|facilities)\b',s) and not re.search(r'\b(?:cancel|refund|diagnose|bus ticket|auto|taxi)\b',s):
            fields=normalize({'intent':'other'},message)
            if len(fields)>1 and (state.get('booking_active') or re.search(r'\bbook\b',s)):
                return info + "\n\n" + self.manager.respond(state,fields,message)
        if info is not None and (re.search(r'\b(?:cancel|refund)\b',s) or not re.search(r"\b(?:change|modify|update|reschedule|switch|move)\b",s)): return info
        status = re.search(r'\b(?:slot|appointment|booking)\b', s) and re.search(r'\b(?:which|what|status|details|confirmation|confirmed|when|show|retrieve|get)\b', s)
        change = re.search(r'\b(?:change|modify|update|reschedule|switch|move)\b', s)
        if status and not change and quick_extract(message) != {'intent':'confirm'} and not re.search(r'how many|history|\b(?:appointments|bookings|slots)\b|previous|old', s):
            if re.search(r'\b(?:id|number|reference|confirmation)\b',s) and state.get('last_booking'):
                return self.manager.respond(state, {'intent':'lookup'}, message)
            if state.get('offer'):
                o=state['offer']
                return f"Current offered slot: {o['doctor']} | {o['day']} | {o['time']}. Not booked yet; please confirm to book."
            if any(state.get(k) for k in ('specialty','doctor','date','time')):
                return 'Your current booking is incomplete. No confirmed new appointment yet.'
            return self.manager.respond(state, {'intent':'lookup'}, message)
        if change and re.search(r'\b(?:time|timing|date|day|doctor|specialty|slot|appointment|booking)\b', s):
            if state.get('last_booking') and not any(state.get(k) for k in ('specialty','doctor','date','time','offer')):
                return 'Your appointment is already confirmed. Rescheduling confirmed appointments is not supported in this version. Your existing booking remains unchanged.'
            if not any(state.get(k) for k in ('specialty','doctor','date','time','offer')):
                return 'There is no current slot to change. Would you like to book an appointment?'
            fields=normalize({'intent':'other'},message)
            if len(fields)>1:
                return self.manager.respond(state,fields,message)
            state.pop('offer',None)
            for pattern,key,prompt in [(r'\b(?:time|timing)\b','time','What time would you prefer? Please enter a time such as 10:30 AM or 14:00.'),(r'\b(?:date|day)\b','date','Which new date would you prefer?'),(r'\bdoctor\b','doctor','Which doctor would you prefer?'),(r'\bspecialty\b','specialty','Which specialty would you prefer?')]:
                if re.search(pattern,s):
                    state.pop(key,None)
                    if key=='specialty': state.pop('doctor',None)
                    if key=='date':
                        from dialogue import date_prompt
                        prompt += ' '+date_prompt()
                    return prompt
            return 'What would you like to change: doctor, date or time?'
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
        response = self.manager.respond(state,data,message)
        if response.startswith("I can help with clinic appointments"):
            from guidance import next_step
            prompt, choices = next_step(state,self.manager.db)
            return response + "\n\n" + prompt + " Try: " + "; ".join(q for _,q in choices) + "."
        return response
