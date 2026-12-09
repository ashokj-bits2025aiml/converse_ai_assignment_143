# Live demonstration and regression checklist
Use a fresh conversation and an available non-Sunday date within 30 days. If a slot is taken, select another. Actual results must be captured from your own run.

| # | Patient message | Expected behavior |
|---|---|---|
|1|Hello|Greeting|
|2|Where is the hospital?|Synthetic Tambaram location|
|3|Is public transport available?|Mock bus and rail information|
|4|Can I park my car?|Parking information|
|5|What are the working hours?|Clinic hours|
|6|What are the consultation fees?|Illustrative fees|
|7|Show me available doctors|Directory|
|8|I want to book an appointment|Ask specialty|
|9|Cardiology|Ask doctor|
|10|Dr. Arun|Ask date|
|11|Thursday at 10:30 AM|Offer if available|
|12|Make it Friday instead|Recheck slot and retain doctor/time|
|13|What documents should I bring?|Answer without losing offer|
|14|Book me a bus ticket|Reject without losing offer|
|15|Book me an auto|Reject without losing offer|
|16|I confirm the appointment|Write mock booking and return ID|
|17|What is my appointment ID?|Return same ID|
|18|When is my appointment?|Return confirmed details|
|19|Thank you|Polite close|

Additional regression: invalid doctor, past date, Sunday, invalid time, confirmation without offer, duplicate confirmation, stale slot, insurance, emergency symptoms, unrelated trivia, cancellation of confirmed booking. Run `python -m pytest -q` for automated coverage. Do not represent unexecuted manual checks as passed.
