# ClinicCare AI — Group 143
Phase I prototype. Synthetic data only; no real bookings or medical advice.

## Setup
Use Python 3.10–3.12 if available, or an existing compatible lab environment.
`python -m venv .venv` then `source .venv/bin/activate`.
`python -m pip install -r requirements.txt`
`python -m streamlit run app.py`
First message downloads the Qwen/Qwen2.5-1.5B-Instruct model; internet access or a populated Hugging Face cache is required. CPU mode uses FP32; CUDA mode uses FP16. For optional NF4, install a bitsandbytes version compatible with your CUDA/PyTorch environment, then run `CLINIC_NF4=1 python -m streamlit run app.py`.

## Modules
- database.py: synthetic doctors, schedule lookup, SQLite write with unique slot constraint.
- nlu.py: local LLM structured extraction, greedy generation, batch size 1, maximum 180 generated tokens.
- dialogue.py: state, validation, correction, explicit confirmation, backend errors.
- app.py: Streamlit UI and session state.
- tests/test_dialogue.py: backend/dialogue tests using supplied structured extraction fixtures.

## Demo
Ask to book Dr. Arun tomorrow at 10:30. If unavailable, choose a weekday within 30 days. Change the date to another weekday. Type `confirm` after reviewing the new offer. Verify the appointment in clinic.db. Try an unknown doctor, unavailable time and declining an offer. Sundays are closed; Friday has fewer slots.

## Tests
`python -m pytest -q`
Eight tests passed in the authoring environment. Model inference and Streamlit have not been executed there. Run and record five actual natural-language transcripts in Prayogshala; measure extraction accuracy, completion rate and latency. Record actual model revision, installed versions (`python -m pip freeze`), GPU, quantization and repeated timings. Model extraction may misinterpret dates or fields; confirmation uses a strict allowlist. No patient identity, real scheduling, diagnosis, or post-booking cancellation. Schedule is generated from fixed synthetic rules.

## Submission
Adapt and understand the code, disclose AI assistance, assign actual modules and commits to four members, record lab screenshots and a 12–20 minute video. Tag the validated repository `assignment-1`.
