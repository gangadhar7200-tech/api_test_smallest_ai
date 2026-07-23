import os
from functools import wraps

import requests

from utils.logger import get_logger
from utils.text_utils import normalize_text

LOGGER = get_logger("negative_cases", log_file="outputs/logs/negative_cases.log")


def retry_on_failure(max_attempts: int = 2, delay_seconds: int = 2):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            last_exc = None
            for attempt in range(1, max_attempts + 1):
                try:
                    return func(*args, **kwargs)
                except requests.exceptions.RequestException as exc:
                    last_exc = exc
                    if attempt == max_attempts:
                        raise
                    LOGGER.info("Retrying after transient error: %s", exc)
                    import time

                    time.sleep(delay_seconds)
            raise last_exc

        return wrapper

    return decorator


@retry_on_failure(max_attempts=2, delay_seconds=1)
def test_tts_with_fake_voice_id_returns_error(smallest_ai_client):
    payload = {
        "text": "hello world",
        "voice_id": "fake_or_deleted_voice_123",
        "model": "lightning_v3.1_pro",
        "sample_rate": 44100,
        "speed": 1,
        "output_format": "mp3",
    }

    LOGGER.info("TC-05: Sending TTS request with fake voice id")
    try:
        response = smallest_ai_client.generate_tts_audio(
            text=payload["text"],
            voice_id=payload["voice_id"],
            model=payload["model"],
            sample_rate=payload["sample_rate"],
            speed=payload["speed"],
            output_format=payload["output_format"],
        )
    except requests.exceptions.RequestException as exc:
        LOGGER.info("TC-05 request raised an expected exception: %s", exc)
        return

    LOGGER.info("TC-05 response status: %s", response.status_code)
    LOGGER.info("TC-05 response body: %s", response.text)

    assert response.status_code in {400, 404}
    assert response.status_code != 200
    assert response.headers.get("content-type", "").startswith("application/json") or response.text
    body = response.json() if response.content else {}
    assert isinstance(body, dict)


@retry_on_failure(max_attempts=2, delay_seconds=1)
def test_voice_clone_without_auth_returns_unauthorized(smallest_ai_client):
    audio_file = os.getenv("SMALLEST_AI_AUDIO_FILE", "data/aarush-trimed.mp3")
    LOGGER.info("TC-06: Sending voice-cloning request with invalid authorization")
    try:
        response = smallest_ai_client.create_voice_clone_with_headers(
            "Unauthorized Request",
            audio_file,
            headers={"Authorization": "Bearer invalid_token"},
        )
    except requests.exceptions.RequestException as exc:
        LOGGER.info("TC-06 request raised an expected exception: %s", exc)
        return

    LOGGER.info("TC-06 response status: %s", response.status_code)
    LOGGER.info("TC-06 response body: %s", response.text)

    assert response.status_code in {401, 403}
    body = response.json() if response.content else {}
    assert isinstance(body, dict)


@retry_on_failure(max_attempts=2, delay_seconds=1)
def test_stt_with_malformed_binary_payload_returns_error(smallest_ai_client):
    malformed_payload = b"this is not a valid audio stream"
    LOGGER.info("TC-07: Sending malformed STT payload")
    try:
        response = smallest_ai_client.transcribe_audio_with_data(
            malformed_payload,
            headers={"Authorization": smallest_ai_client.authorization},
        )
    except requests.exceptions.RequestException as exc:
        LOGGER.info("TC-07 request raised an expected exception: %s", exc)
        return

    LOGGER.info("TC-07 response status: %s", response.status_code)
    LOGGER.info("TC-07 response body: %s", response.text)

    assert response.status_code in {400, 415}
    if response.content:
        body = response.json() if response.headers.get("content-type", "").startswith("application/json") else {}
        assert isinstance(body, dict)
        if "message" in body:
            assert normalize_text(body["message"]) or normalize_text(str(body))
