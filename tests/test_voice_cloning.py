import json
import os
from pathlib import Path

import pytest

from utils.logger import get_logger

LOGGER = get_logger("voice_cloning_test", log_file="outputs/logs/voice_cloning.log")


def test_smallest_ai_voice_cloning_creates_voice_id(smallest_ai_client):
    audio_file = os.getenv("SMALLEST_AI_AUDIO_FILE")
    if not audio_file:
        pytest.skip("Set SMALLEST_AI_AUDIO_FILE to run the Smallest AI voice-cloning test")

    LOGGER.info("Running voice-cloning test with audio file: %s", audio_file)
    response = smallest_ai_client.create_voice_clone("Test Voice Clone", audio_file)
    LOGGER.info("Status code: %s", response.status_code)
    LOGGER.info("Response body: %s", response.text)

    assert response.status_code in {200, 201}

    body = response.json()
    LOGGER.info("Parsed body: %s", body)
    assert "data" in body
    assert "voiceId" in body["data"]
    assert body["data"]["status"] in {"completed", "processing"}

    output_file = Path("outputs/voice_ids.json")
    output_file.parent.mkdir(parents=True, exist_ok=True)
    existing_data = {}
    if output_file.exists():
        existing_data = json.loads(output_file.read_text(encoding="utf-8"))

    existing_data["latest_voice_id"] = body["data"]["voiceId"]
    output_file.write_text(json.dumps(existing_data, indent=2), encoding="utf-8")
    LOGGER.info("Saved latest voiceId to %s", output_file)
