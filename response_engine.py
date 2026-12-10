"""Read-only, grounded appointment answers and human-readable formatting."""
import re
from datetime import datetime
from database import DOCTORS

def day_text(day):
    return datetime.fromisoformat(day).strftime('%A, %d %B %Y')

def time_text(time):
    return datetime.strptime(time,'%H:%M').strftime('%I:%M %p').lstrip('0')

def appointment_answer(db,state,message):
    s=message.lower()
    if re.search(r'\b(change|modify|update|reschedule|switch|move|cancel|book another|new appointment)\b',s): return None
    if re.search(r'how many|history|show my bookings|previous|old',s): return None
    kind=None
    if re.search(r'\b(?:booking|appointment)\s+(?:id|reference|number)\b|booking reference',s): kind='id'
    elif re.search(r'who is my doctor|which doctor did i book|who (?:am i|will i be) (?:seeing|meeting|consulting)',s): kind='doctor'
    elif re.search(r'which (?:department|specialty)|am i (?:meeting|seeing|consulting) (?:a|an) \w+',s): kind='specialty'
    elif re.search(r'what time should i (?:come|arrive|visit)|when is my appointment|what time is my appointment',s): kind='time'
    elif re.search(r'is my appointment confirmed|appointment details|appointment confirmation|my current booking',s): kind='summary'
    if not kind: return None
    last=state.get('last_booking')
    if not last: return None
    if state.get('offer') and kind=='summary': return None
    b=db.get_booking(last['id'])
    if not b: return 'I could not find your confirmed appointment record. No new booking was made.'
    sp=DOCTORS[b['doctor']]; when=f"{day_text(b['day'])} at {time_text(b['time'])}"
    answers={'id':f"Your booking reference is **{b['id']}**.", 'doctor':f"You will be consulting **{b['doctor']}**, a {sp} specialist.", 'specialty':f"Your confirmed appointment is with **{b['doctor']}** in the **{sp}** department.", 'time':f"Your appointment is scheduled for **{when}**.", 'summary':f"Your mock appointment is confirmed: **{b['id']}** — {b['doctor']} ({sp}), {when}."}
    # Include reference in date replies for traceability.
    if kind=='time': return answers[kind]+f" (Reference: {b['id']})"
    return answers[kind]
