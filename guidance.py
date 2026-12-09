from datetime import timedelta
from database import DOCTORS
from nlu import today

HELP = '''**What I can help with**
- Book a mock doctor appointment; change specialty, doctor, date or time before confirmation.
- View current slot, appointment confirmation and booking history in this conversation.
- Ask about location, public transport, parking, fees, hours, documents, insurance, accessibility, facilities or walk-ins.

**Booking rules and limitations**
- Choose a listed specialty and doctor. Dates: today through 30 days ahead (India time); Sundays closed. Fridays have fewer slots.
- Times must match available doctor slots. An offer is not a reservation; availability is checked again at confirmation.
- Confirm explicitly using “Confirm” or “I confirm my appointment”. Confirmed bookings cannot be cancelled or rescheduled here; another booking creates a separate ID.
- History is limited to this conversation. Starting a new conversation clears the chat and its history view, not confirmed database records. Demo storage may reset on redeployment.
- Synthetic hospital only: no real address, verified travel routes, contact details, payments, insurance verification, transport bookings, lab bookings, diagnosis or prescriptions. Do not share personal or medical records.
- For emergencies seek real medical assistance; this is not an emergency service.'''
FAQ_ACTIONS = [('Location','Where is the hospital?'),('Transport','Is public transport available?'),('Parking','Is parking available?'),('Fees','What are the consultation fees?'),('Hours','What are the working hours?'),('Documents','What documents should I bring?'),('Insurance','Do you accept insurance?'),('Accessibility','Is wheelchair access available?'),('Facilities','What facilities are available?'),('Walk-ins','Can I visit without an appointment?'),('Contact','What is the hospital phone number?')]

def next_step(state, db):
    if state.get('offer'):
        return 'Review the offered slot. Confirm only if the details are correct, or change your preferences.', [('Confirm','Confirm'),('Change time','Change the timing'),('Change date','Change the date'),('Change doctor','Change the doctor'),('Change specialty','Change the specialty'),('Decline','No')]
    if state.get('appointment_id') or not state.get('booking_active') and not any(state.get(k) for k in ('specialty','doctor','date','time')):
        return 'Type a clinic question in your own words.', [('Book appointment','Book an appointment'),('Doctor directory','Show me available doctors'),('My bookings','Show my bookings'),('Confirmation','Get me the appointment confirmation'),('Help & restrictions','Help')]
    if not state.get('specialty'):
        return 'Choose a supported specialty.', [(x,x) for x in sorted(set(DOCTORS.values()))]
    if not state.get('doctor'):
        return 'Choose a doctor in your selected specialty.', [(x,x) for x,v in DOCTORS.items() if v==state['specialty']]
    if not state.get('date'):
        return 'Choose today through 30 days ahead, excluding Sundays. Format: DD-MM-YYYY.', [(d.strftime('%d %b'),d.isoformat()) for i in range(1,8) if (d:=today()+timedelta(days=i)).weekday()!=6]
    slots=db.slots(state['doctor'],state['date'])
    return ('Choose an available time (HH:MM, 24-hour format).' if slots else 'No slots available on this date. Choose another date.'), [(x,x) for x in slots]+[('Change date','Change the date'),('Change doctor','Change the doctor')]
