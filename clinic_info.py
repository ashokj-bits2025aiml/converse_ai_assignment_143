import re
from database import DOCTORS

FAQ = [
('location', r'where.*(?:hospital|clinic)|address|location|directions|how.*(?:reach|get to)', 'Our fictional ClinicCare hospital is located in Tambaram, Chennai (demo location only; no real street address is assigned).'),
('transport', r'public transport|bus stop|railway|train station|metro|by bus|by train|transport', 'In our simulated hospital profile, bus and suburban rail access are available. No actual routes, stops or travel times have been verified.'),
('parking', r'parking|park.*(?:car|bike)', 'The mock clinic provides car and two-wheeler parking, subject to space.'),
('fees', r'fee|cost|charge|price|payment', 'The illustrative consultation fee is ₹500 for General Medicine and ₹800 for other specialties. Payment is simulated; no money is collected.'),
('hours', r'opening|working hours|open|closing|hospital hours|clinic hours', 'Demo clinic hours are Monday–Saturday, 9 AM–5 PM. Sunday is closed. Individual doctor slots vary.'),
('documents', r'document|bring|carry|medical record|prescription', 'For a real visit, bring relevant medical records, prescriptions and identification if requested by your provider. Do not enter private documents into this demo.'),
('insurance', r'insurance|cashless', 'Insurance verification is not implemented in this synthetic clinic. Please check with your actual provider.'),
('contact', r'phone|contact|email|helpline', 'This academic demo has no real hospital phone number or email address.'),
('access', r'wheelchair|accessible|accessibility|lift', 'The fictional clinic profile includes wheelchair access and a lift.'),
('facilities', r'pharmacy|laboratory|lab test|canteen|facilities', 'The demo profile includes a pharmacy and laboratory. Their services cannot be booked here.'),
('walkin', r'walk.?in|without.*appointment', 'Walk-ins are part of the fictional clinic profile, but availability is not guaranteed. You can check a mock appointment slot here.'),
('cancel', r'cancel|refund|reschedule.*(?:confirmed|my appointment)', 'I cannot cancel or reschedule a confirmed appointment in Phase I. I can change an offered slot before confirmation or help you make a new mock booking.'),
('thanks', r'^(?:thank you|thanks|thank you so much|bye|goodbye)[.! ]*$', 'You’re welcome! I’m here if you need clinic information or appointment assistance.'),
]

def information(message, state):
    s=message.lower()
    if re.search(r'chest pain|difficulty breathing|cannot breathe|unconscious|severe bleeding|stroke symptoms',s):
        return 'If this is happening now, seek emergency medical help immediately (112 in India). This demo cannot assess emergencies or provide a diagnosis.'
    if re.search(r'\b(?:book|reserve|arrange|hire|order)\b.{0,45}\b(?:bus|auto|cab|taxi|train|flight|hotel|food|ticket)\b',s):
        return 'I can help with clinic appointments and hospital travel information, but I cannot book transport, tickets or other external services.'
    if re.search(r'\b(?:diagnose|dosage|medicine for|prescribe|treatment for|cure)\b',s):
        return 'I cannot diagnose conditions or prescribe treatment. I can help you arrange a consultation with a doctor.'
    if re.search(r'\b(?:doctors|specialties|departments)\b',s) and re.search(r'which|what|list|show|available|have',s) and not re.search(r'\b(?:tomorrow|today|monday|tuesday|wednesday|thursday|friday|saturday|sunday)\b',s):
        return 'Our demo doctor directory:\n\n'+'\n'.join(f'- {d} — {sp}' for d,sp in DOCTORS.items())
    for _,pattern,answer in FAQ:
        if re.search(pattern,s): return answer
    return None
