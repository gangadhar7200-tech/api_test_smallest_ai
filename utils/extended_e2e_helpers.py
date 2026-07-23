import io
import re
import wave

from utils.logger import get_logger
from utils.schema_validator import load_json_data
from utils.text_utils import normalize_text

LOGGER = get_logger("extended_e2e", log_file="outputs/logs/extended_e2e.log")


def build_display_name(prefix: str) -> str:
    config = load_json_data("payloads.json")
    base_name = config.get("create_user", {}).get("name", "Extended Voice Clone")
    return f"{prefix} - {base_name}"


def assert_audio_signature(audio_bytes: bytes, expected_format: str) -> None:
    if expected_format == "wav":
        assert audio_bytes.startswith(b"RIFF"), "WAV signature missing"
    elif expected_format == "mp3":
        assert audio_bytes.startswith((b"ID3", b"\xFF\xFB", b"\xFF\xFA")), "MP3 signature missing"
    else:
        raise AssertionError(f"Unsupported expected format: {expected_format}")


def assert_semantic_tokens(original_text: str, transcript: str, minimum_matches: int = 5) -> None:
    original_tokens = {token for token in re.findall(r"[a-z0-9]+", normalize_text(original_text)) if len(token) > 1}
    transcript_tokens = {token for token in re.findall(r"[a-z0-9]+", normalize_text(transcript)) if len(token) > 1}
    overlap = original_tokens.intersection(transcript_tokens)
    assert len(overlap) >= minimum_matches, f"Not enough semantic overlap: {sorted(overlap)}"


def extract_confidence_score(payload: dict) -> float | None:
    for key in ("confidence_score", "confidence", "overall_confidence"):
        value = payload.get(key)
        if isinstance(value, (int, float)):
            return float(value)
    if "results" in payload and isinstance(payload["results"], list) and payload["results"]:
        first = payload["results"][0]
        if isinstance(first, dict):
            for key in ("confidence_score", "confidence", "overall_confidence"):
                value = first.get(key)
                if isinstance(value, (int, float)):
                    return float(value)
    return None


def read_wav_sample_rate(audio_bytes: bytes) -> int:
    with wave.open(io.BytesIO(audio_bytes), "rb") as wav_file:
        return wav_file.getframerate()


def delete_voice_clone(smallest_ai_client, voice_id: str) -> None:
    if not voice_id:
        return
    response = smallest_ai_client.delete_voice_clone(voice_id)
    LOGGER.info("Cleanup status for %s: %s", voice_id, response.status_code)
