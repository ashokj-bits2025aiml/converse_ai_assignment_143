# Faculty demonstration — ClinicCare AI
Use a fresh demo database for rehearsal (do not delete existing bookings). Choose two future Monday–Thursday dates within 30 days with Dr. Arun available at 10:30. Replace DATE1 and DATE2 below with those dates in ISO format. Keep the same conversation for A and B.

## A. Booking and correction
1. Book Dr. Arun on DATE1 at 10:30 AM.
2. Can you change the date to DATE2 instead?
3. Make it 11 AM instead.
4. What is the closest available time?
5. Okay, 10:30 AM works for me.
6. Yes, I would like to confirm the appointment.
Expected: actual mock booking reference, no write before confirmation.

## B. Context
7. Could you give me my booking reference?
8. Who is my doctor?
9. Which department should I visit?
10. What time should I come?
11. Am I meeting a cardiologist?
12. Is my appointment confirmed?
13. Can you remind me of my appointment details?
14. How many appointments have I booked?
15. Can I change my appointment to Monday?
16. Thank you for your help.
Expected: consistent confirmed booking, no unintended new booking; rescheduling limitation explained.

## C. Negative tests (new conversation per question)
17. Book Dr. Suresh tomorrow.
18. Book Dr. Arun or Dr. Meera tomorrow.
19. Book Dr. Arun tomorrow at 14 PM.
20. Book Dr. Arun on 31 February.
21. Book Dr. Arun yesterday at 10 AM.
22. Book Dr. Arun Friday or Saturday.
23. Can you book a flight ticket to Delhi?

## D. Backend evidence
Run `python -m pytest -v tests/test_conversation_regression.py` to demonstrate simulated SQLite failures and recovery. Run the full suite with `python -m pytest -q`. Record actual outputs, not expected outputs.
