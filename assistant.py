import re
import sqlite3
import logging
from copy import deepcopy
from response_engine import appointment_answer, time_text
from database import DOCTORS
from clinic_info import information
from nlu import quick_extract, normalize
from dialogue import DialogueManager

class ClinicAssistant:
    def __init__(self, db, model_loader=None):
        self.manager=DialogueManager(db)
        self.model_loader=model_loader

    def reply(self,state,message):
        before=deepcopy(state)
        try:
            return self._reply(state,message)
        except sqlite3.Error:
            logging.exception('Clinic backend unavailable')
            state.clear(); state.update(before)
            return 'The clinic service is temporarily unavailable. Your previous preferences are retained. Please try again. No new confirmation was issued.'

    def _reply(self,state,message):
        message=message.strip()
        if not message or len(message)>800: return 'Please enter a question of up to 800 characters.'
        s = message.lower()
        if re.fullmatch(r"(?:help|help & restrictions|restrictions|what can you do|supported questions)[?.! ]*",s):
            from guidance import HELP
            return HELP
        if re.fullmatch(r"(?:thank you|thanks)(?: so much| for (?:your help|helping me))?[.! ]*|(?:bye|goodbye)[.! ]*",s):
            return 'You’re welcome! I’m here whenever you need appointment assistance.'
        fast=quick_extract(message)
        if fast and fast['intent'] in ('confirm','decline'):
            return self.manager.respond(state,fast,message)
        if re.search(r"\b(?:do not|don't|never)\s+(?:confirm|book)\b",s):
            return self.manager.respond(state,{'intent':'decline'},message)
        answer=appointment_answer(self.manager.db,state,message)
        if answer is not None: return answer
        if re.search(r'closest|nearest',s) and re.search(r'time|slot',s) and state.get('doctor') and state.get('date'):
            slots=self.manager.db.slots(state['doctor'],state['date'])
            t=state.get('time','')
            if slots and re.fullmatch(r'\d{2}:\d{2}',t):
                minutes=lambda x:int(x[:2])*60+int(x[3:])
                nearest=min(slots,key=lambda x:abs(minutes(x)-minutes(t)))
                return f'The closest available time is {time_text(nearest)}. Would you like that time? Please enter your preferred time.'
        # Read-only appointment questions must precede generic booking extraction.
        info = information(message,state)
        # Preserve booking fields when a message also asks a clinic FAQ.
        if info is not None and re.search(r'\b(?:parking|public transport|documents|fees|facilities)\b',s) and not re.search(r'\b(?:cancel|refund|diagnose|bus ticket|auto|taxi)\b',s):
            fields=normalize({'intent':'other'},message)
            if len(fields)>1 and (state.get('booking_active') or re.search(r'\bbook\b',s)):
                return info + "\n\n" + self.manager.respond(state,fields,message)
        if info is not None and (re.search(r'\b(?:cancel|refund)\b',s) or not re.search(r"\b(?:change|modify|update|reschedule|switch|move)\b",s)): return info
        # Validate competing entities before any state mutation.
        names=re.findall(r'\b(?:arun|meera|ravi|priya|kumar)\b',s)
        days=re.findall(r'\b(?:today|tomorrow|yesterday|monday|tuesday|wednesday|thursday|friday|saturday|sunday)\b',s)
        clocks=re.findall(r'\b(?:\d{1,2}:\d{2}(?:\s*[ap]m)?|\d{1,2}\s*[ap]m)\b',s)
        for values,label in [(names,'doctor'),(days,'date'),(clocks,'time')]:
            if len(set(values))>1:
                return f'I found more than one {label} preference. Which {label} would you prefer?'
        unknown=re.findall(r'\bdr\.?\s+([a-z]+)',s)
        if any(n not in ('arun','meera','ravi','priya','kumar') for n in unknown):
            return 'That doctor is not in our demo clinic directory. Available doctors: '+', '.join(DOCTORS)+'.'
        status = re.search(r'\b(?:slot|appointment|booking)\b', s) and re.search(r'\b(?:which|what|status|details|confirmation|confirmed|when|show|retrieve|get)\b', s)
        change = re.search(r'\b(?:change|modify|update|reschedule|switch|move)\b', s)
        if status and not change and quick_extract(message) != {'intent':'confirm'} and not re.search(r'how many|history|\b(?:appointments|bookings|slots)\b|previous|old', s):
            if re.search(r'\b(?:id|number|reference|confirmation)\b',s) and state.get('last_booking'):
                return self.manager.respond(state, {'intent':'lookup'}, message)
            if state.get('offer'):
                o=state['offer']
                return f"Current offered slot: {o['doctor']} | {o['day']} | {o['time']}. Not booked yet; please confirm to book."
            if any(state.get(k) for k in ('specialty','doctor','date','time')):
                return self.manager.respond(state, {'intent':'lookup'}, message) + ' A separate booking is incomplete.' if state.get('last_booking') else 'Your current booking is incomplete. No confirmed new appointment yet.'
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
        if state.get('last_booking') and not state.get('booking_active') and not re.search(r'\b(?:book|arrange|schedule|new appointment|consultation)\b',s) and ('?' in s or re.match(r'^(?:am i|is|who|what|when|which|where|can i)\b',s)):
            return 'Are you asking about your confirmed appointment or looking to make a new booking? Your existing appointment remains unchanged.'
        if re.search(r'\b(?:try again|retry|check again)\b',s) and state.get('booking_active'):
            return self.manager.respond(state,{'intent':'book'},message)
        data=quick_extract(message)
        if data is None:
            info=information(message,state)
            if info is not None: return info
            s=message.lower()
            if re.search(r'\b(?:appointment|booking)\b',s) and re.search(r'\b(?:id|number|reference|details|status)\b',s):
                data={'intent':'lookup'}
            elif re.search(r'\b(?:any doctor|no preference|anyone)\b',s) and state.get('specialty'):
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
