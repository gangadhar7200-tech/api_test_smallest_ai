# api_test_smallest_ai

Smallest AI API automation framework built with Python, pytest, and requests. It covers voice-cloning, text-to-speech, speech-to-text, and negative/edge-case scenarios for the Smallest AI API.

## Project structure

- api_clients/: API client wrappers for the Smallest AI endpoints
- config/: environment configuration helpers
- data/: payload and schema data used by the tests
- outputs/: generated audio, voice IDs, logs, and HTML reports
- tests/: pytest test modules
- utils/: logging, text helpers, and shared test utilities

## Test suite overview

The current suite includes the following test modules and scenarios:

### Core smoke / basic flow
- test_voice_cloning.py
  - Verifies the voice-cloning workflow and basic API response handling

### End-to-end happy path
- test_e2e.py
  - Creates a voice clone, verifies it appears in the voice list, generates TTS audio, transcribes the audio, and compares the transcript to the original text

### Negative and edge cases
- test_negative_cases.py
  - Validates failure handling for invalid voice IDs, invalid authorization, and malformed STT payloads

### Extended happy-path and structural validations
- test_extended_e2e.py
  - TC-08: parameter tuning chain with custom TTS settings and WAV output validation
  - TC-09: complex lexicon roundtrip covering numbers, acronyms, and punctuation
  - TC-10: long-form audio validation to ensure no truncation occurs
  - TC-11: structural assertions such as audio signature validation, transcript consistency, confidence handling, and cleanup behavior

## Prerequisites

- Python 3.10+ recommended
- A working virtual environment
- A valid Smallest AI authorization token
- An audio file available locally for voice cloning

## Installation

1. Create and activate a virtual environment:
   ```powershell
   python -m venv .venv
   .venv\Scripts\Activate.ps1
   ```

2. Install dependencies:
   ```powershell
   pip install -r requirements.txt
   ```

## Environment configuration

Create a .env file in the project root with the values below:

```env
SMALLEST_AI_BASE_URL=https://api.smallest.ai/waves/v1
SMALLEST_AI_AUTHORIZATION=your_authorization_token
SMALLEST_AI_AUDIO_FILE=data/aarush-trimed.mp3
SMALLEST_AI_TEST_TEXT=Hello this is a sample text used for generating audio
```

You can also set optional values such as:

```env
APP_ENV=dev
API_BASE_URL=https://reqres.in/api
API_TOKEN=optional_token
```

## How to run the tests

Run the full suite:

```powershell
.venv\Scripts\python.exe -m pytest -q
```

Run a specific module:

```powershell
.venv\Scripts\python.exe -m pytest -q tests/test_e2e.py -s
.venv\Scripts\python.exe -m pytest -q tests/test_negative_cases.py -s
.venv\Scripts\python.exe -m pytest -q tests/test_extended_e2e.py -s
```

Run a specific test:

```powershell
.venv\Scripts\python.exe -m pytest -q tests/test_extended_e2e.py -k "TC-08" -s
```

## Reports and outputs

- HTML report: outputs/reports/pytest_report.html
- Logs: outputs/logs/
- Generated audio: outputs/
- Latest voice ID output: outputs/voice_ids.json

## Notes

- The framework uses shared fixtures and utility modules to keep the tests readable and reusable.
- Some cleanup assertions are tolerant of API behavior when a delete endpoint is not supported by the service.
- If you add new test cases, keep them in the tests/ folder and place reusable helpers in utils/.
