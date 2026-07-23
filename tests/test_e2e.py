import json
import os
from pathlib import Path

from utils.logger import get_logger
from utils.schema_validator import load_json_data
from utils.text_utils import calculate_text_similarity

LOGGER = get_logger("e2e_voice_flow", log_file="outputs/logs/e2e_voice_flow.log")


def test_e2e_voice_clone_flow(smallest_ai_client):
    config = load_json_data("payloads.json")
    display_name = config.get("create_user", {}).get("name", "Test Voice Clone")
    audio_file = os.getenv("SMALLEST_AI_AUDIO_FILE", "data/aarush-trimed.mp3")
    output_path = Path("outputs/generated_audio.mp3")
    test_text = os.getenv("SMALLEST_AI_TEST_TEXT", "Hello this is a sample text used for generating audio")

    LOGGER.info("Step 1: Creating voice clone")
    response = smallest_ai_client.create_voice_clone(display_name, audio_file)
    response.raise_for_status()
    body = response.json()
    LOGGER.info("Raw API response: %s", body)

    voice_id = body.get("data", {}).get("voiceId")
    assert voice_id, "Could not extract Voice ID from the response"

    LOGGER.info("Step 2: Verifying voice clone exists in list")
    list_response = smallest_ai_client.list_voice_clones()
    list_response.raise_for_status()
    assert voice_id in list_response.text, "Voice ID not found in the list response"

    LOGGER.info("Step 3: Generating TTS audio")
    tts_response = smallest_ai_client.generate_tts_audio(
        text=test_text,
        voice_id=voice_id,
        model="lightning_v3.1_pro",
        sample_rate=44100,
        speed=1,
        output_format="mp3",
    )
    tts_response.raise_for_status()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_bytes(tts_response.content)
    LOGGER.info("Audio saved to %s", output_path)

    LOGGER.info("Step 4: Transcribing generated audio")
    transcription_response = smallest_ai_client.transcribe_audio(str(output_path))
    transcription_response.raise_for_status()
    transcription_body = transcription_response.json()
    transcription = transcription_body.get("transcription", "").strip()

    LOGGER.info("Original text: %s", test_text)
    LOGGER.info("Transcription: %s", transcription)

    similarity_pct = calculate_text_similarity(test_text, transcription)
    LOGGER.info("Text similarity: %.2f%%", similarity_pct)
    assert similarity_pct >= 85.0, f"Transcription similarity too low: {similarity_pct:.2f}%"

    output_file = Path("outputs/voice_ids.json")
    output_file.parent.mkdir(parents=True, exist_ok=True)
    existing_data = {}
    if output_file.exists():
        existing_data = json.loads(output_file.read_text(encoding="utf-8"))

    existing_data["latest_voice_id"] = voice_id
    output_file.write_text(json.dumps(existing_data, indent=2), encoding="utf-8")
    LOGGER.info("Saved latest voiceId to %s", output_file)
