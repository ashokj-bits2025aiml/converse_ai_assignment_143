# V4.3 update: contextual slot changes and confirmation lookup. Confirmed rescheduling is not supported.
# ClinicCare AI — Group 143
Phase I prototype. Synthetic data only; no real bookings or medical advice.

## Setup (V3.0)
Deploy on Streamlit Community Cloud with Python 3.11. requirements.txt uses the Linux x86_64 manylinux wheel from V2.2; for macOS install a platform-compatible llama-cpp-python separately. Default model is Qwen/Qwen2.5-1.5B-Instruct-GGUF, qwen2.5-1.5b-instruct-q4_k_m.gguf. CPU, context 1024, batch 64, mmap. Greetings, bare booking requests and explicit confirmations bypass model loading. Other messages use the LLM and slot normalization. Model download and actual inference have not been tested in this build. If cloud memory is insufficient, set CLINIC_MODEL_REPO and CLINIC_MODEL_FILE environment variables to the previous 0.5B repository and filename. No API key needed.

## Modules
- database.py: synthetic doctors, schedule lookup, SQLite write with unique slot constraint.
- nlu.py: local LLM structured extraction, greedy generation, one request at a time, maximum 160 generated tokens.
- dialogue.py: state, validation, correction, explicit confirmation, backend errors.
- app.py: Streamlit UI and session state.
- tests/test_dialogue.py: backend/dialogue tests using supplied structured extraction fixtures.

## Demo
Ask to book Dr. Arun tomorrow at 10:30. If unavailable, choose a weekday within 30 days. Change the date to another weekday. Type `confirm` after reviewing the new offer. Verify the appointment in clinic.db. Try an unknown doctor, unavailable time and declining an offer. Sundays are closed; Friday has fewer slots.

## Tests
`python -m pytest -q`
Run the backend tests locally. Model inference and Streamlit cloud deployment have not been validated for this version. Run and record five actual natural-language transcripts in Prayogshala; measure extraction accuracy, completion rate and latency. Record actual model revision, installed versions (`python -m pip freeze`), GPU, quantization and repeated timings. Model extraction may misinterpret dates or fields; confirmation uses a strict allowlist. No patient identity, real scheduling, diagnosis, or post-booking cancellation. Schedule is generated from fixed synthetic rules.

## Submission
Adapt and understand the code, disclose AI assistance, assign actual modules and commits to four members, record lab screenshots and a 12–20 minute video. Tag the validated repository `assignment-1`.

V3.1: Natural confirmation phrases and session-local confirmed appointment lookup.

## V4.0 update (use these installation commands instead of earlier instructions)

```bash
python -m pip install -r requirements.txt
streamlit run app.py
python -m pytest -q
```
For the original optional Qwen GGUF extraction fallback, install `requirements-llm.txt` (llama-cpp-python may require a compiler). Set `CLINIC_USE_LLM=0` to disable model loading. Known questions and booking fields are handled deterministically; unsupported questions receive a scope response. The model is not used to invent hospital facts or authorize writes. The fictional hospital profile is in `clinic_info.py`; edit it only with authorized facts. SQLite stores mock appointments locally; Streamlit Cloud storage is not guaranteed durable across restarts. No live hospital or transport integration exists.

For Streamlit Community Cloud, push these files into the existing repository and deploy `app.py`. The default requirements install the deterministic mode; to enable the model, add a compatible llama-cpp-python dependency to requirements.txt. No API key is required. Cloud deployment and model download must be verified separately.

## Guided UI
V4.3 uses free-text chat only for booking, with contextual text guidance and a read-only supported-question panel. No booking buttons or date picker. Run `python -m pytest -q` for regression tests.
