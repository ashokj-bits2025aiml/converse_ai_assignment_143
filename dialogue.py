from datetime import date, timedelta
import sqlite3
from database import DOCTORS
from nlu import today, is_confirmation
from response_engine import day_text, time_text

def date_prompt():
    example = (today()+timedelta(days=1)).strftime('%d-%m-%Y')
    return f'Please enter a date in DD-MM-YYYY format (e.g., {example}), or say tomorrow or 21 December. Choose today through 30 days ahead; Sundays are closed.'

class DialogueManager:
    def __init__(self, db):
        self.db = db

    def respond(self, state, data, message):
        # Only the dialogue manager can authorize a write.
        intent = data.get('intent')
        if intent == 'greet':
            return 'Hello! Welcome to ClinicCare AI. How can I help you book an appointment?' 
        if intent == 'lookup':
            booking = state.get('last_booking')
            if booking: booking = self.db.get_booking(booking['id'])
            if not booking:
                return 'No confirmed appointment in this conversation yet.'
            return 'Your confirmed appointment (mock): {} | {} ({}) | {} | {}.'.format(booking['id'], booking['doctor'], DOCTORS[booking['doctor']], booking['day'], booking['time'])
        fields = {k:v.strip() for k,v in data.items() if k in ('specialty','doctor','date','time') and isinstance(v,str) and v.strip()}
        if intent == 'decline':
            state.pop('offer',None)
            return 'No appointment was created. You can change your preferences.'
        if intent == 'list' and not fields:
            return 'Available specialties: '+', '.join(sorted(set(DOCTORS.values())))+'. Doctors: '+', '.join(DOCTORS)
        if intent == 'confirm' and not fields:
            offer = state.get('offer')
            if not offer or not is_confirmation(message):
                return 'Please review an available slot before confirming. If your requested time is unavailable, choose another time first.'
            try:
                ident = self.db.book(**offer)
            except sqlite3.IntegrityError:
                state.pop('offer',None)
                return 'Booking failed: that slot is no longer available. Please choose another time.'
            except ValueError:
                state.pop('offer',None)
                return 'Booking failed. No confirmation was issued. Please request another slot.'
            history = list(state.get("booking_ids", []))
            if state.get("last_booking") and state["last_booking"]["id"] not in history:
                history.append(state["last_booking"]["id"])
            state.clear()
            state["booking_ids"] = history + [ident]
            state['appointment_id'] = ident
            state['last_booking'] = dict(offer, id=ident)
            return f"Appointment confirmed (mock)!\n\n**Reference:** {ident}\n\n**Doctor:** {offer['doctor']} ({DOCTORS[offer['doctor']]})\n\n**When:** {day_text(offer['day'])} at {time_text(offer['time'])}.\n\nPlease keep your reference for future questions."
        if intent != 'book' and not fields:
            return 'I can help with clinic appointments, hospital information and doctor availability, not medical advice or unrelated services. What would you like to know about the clinic?'
        state.pop('appointment_id',None)
        state['booking_active']=True
        state.pop('offer',None)
        if 'specialty' in fields:
            matches = [s for s in set(DOCTORS.values()) if s.lower()==fields['specialty'].lower()]
            if not matches:
                state.pop('specialty',None); state.pop('doctor',None)
                return 'Unknown specialty. Choose '+', '.join(sorted(set(DOCTORS.values())))+'.'
            if state.get('specialty') != matches[0]:
                state.pop('doctor',None)
            state['specialty'] = matches[0]
        if 'doctor' in fields:
            name = fields['doctor'].lower().replace('dr.','').replace('dr ','').strip()
            matches = [d for d in DOCTORS if name and name in d.lower()]
            if len(matches)!=1:
                state.pop('doctor',None)
                return 'Doctor not uniquely identified. Please choose: '+', '.join(matches or DOCTORS)+'.'
            doctor = matches[0]
            if state.get('specialty') and DOCTORS[doctor]!=state['specialty']:
                state.pop('doctor',None)
                return 'That doctor belongs to '+DOCTORS[doctor]+'. Please specify the correct specialty and doctor.'
            state['doctor']=doctor; state['specialty']=DOCTORS[doctor]
        if 'date' in fields:
            state.pop('date',None)
            try:
                day = date.fromisoformat(fields['date'])
                if not today()<=day<=today()+timedelta(days=30):
                    raise ValueError()
                state['date']=day.isoformat()
            except ValueError:
                return 'Please choose a valid date within the next 30 days. '+date_prompt()
        if 'time' in fields:
            state.pop('time',None)
            t=fields['time'].lower()
            import re
            if t not in ('morning','afternoon','evening') and not re.fullmatch(r'(?:[01]\d|2[0-3]):[0-5]\d',t):
                return 'Please specify a valid time, such as 10:30 or morning.'
            state['time']=t
        if not state.get('specialty'):
            return 'Which specialty do you need? '+', '.join(sorted(set(DOCTORS.values())))+'.'
        if not state.get('doctor'):
            return 'Which doctor do you prefer? '+', '.join(d for d,s in DOCTORS.items() if s==state['specialty'])+'.'
        if not state.get('date'):
            return 'Which date would you prefer for your appointment? '+date_prompt()
        if not state.get('time'):
            slots = self.db.slots(state['doctor'],state['date'])
            return ('What time would you prefer? Available times: '+', '.join(slots)+'. Use HH:MM or AM/PM.' if slots else 'No slots available. Please change the date. '+date_prompt())
        slots=self.db.slots(state['doctor'],state['date'])
        t=state['time']
        matches=[s for s in slots if s==t or (t=='morning' and s<'12:00') or (t=='afternoon' and '12:00'<=s<'17:00') or (t=='evening' and s>='17:00')]
        if not matches:
            return f'Requested slot unavailable for {state["doctor"]} on {day_text(state["date"])}. '+('Available times: '+', '.join(slots)+'. Which time works for you?' if slots else 'Please choose another date. '+date_prompt())
        state['offer']={'doctor':state['doctor'],'day':state['date'],'time':matches[0]}
        return f"Available: **{state['doctor']}** ({state['specialty']}) on **{day_text(state['date'])} at {time_text(matches[0])}**.\n\nWould you like me to confirm this appointment, or change your preferences? This slot is not reserved until confirmation."
