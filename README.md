# ClinicCare AI — Group 143

Phase I academic conversational appointment assistant. All doctors, schedules and bookings are synthetic.

## Run locally
```bash
python -m pip install -r requirements.txt
streamlit run app.py
python -m pytest -q
```
Default mode uses deterministic intent and entity patterns. Optional Qwen GGUF extraction requires `requirements-llm.txt` and `CLINIC_USE_LLM=1`; it cannot authorize booking writes. Model inference and cloud deployment require separate validation.

## Architecture
Streamlit session state → assistant intent routing → NLU → dialogue manager → SQLite. The response engine reads confirmed appointment records and formats targeted answers. Pending offers and confirmed history are separate. Explicit confirmation is required, availability is rechecked, and SQLite enforces unique doctor/date/time slots. Database errors preserve prior conversation state; failed writes do not return confirmation.

## Limitations
Dates are limited to 30 days ahead (India time), Sundays closed, Friday slots reduced. Confirmed bookings cannot be cancelled or rescheduled. History is conversation-local; cloud storage may reset. Pattern-based language understanding is not unrestricted. No real medical advice, payments, patient identity or hospital integration.

## Evaluation
See DEMO_QUESTIONS.md and tests. Record actual execution evidence and individual contributions, disclose AI assistance and tag the validated submission `assignment-1`.
