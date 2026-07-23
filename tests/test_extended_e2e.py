import os
import time
from pathlib import Path

from utils.extended_e2e_helpers import (
    assert_audio_signature,
    assert_semantic_tokens,
    build_display_name,
    delete_voice_clone,
    extract_confidence_score,
    read_wav_sample_rate,
)
from utils.logger import get_logger
from utils.text_utils import calculate_text_similarity, normalize_text

LOGGER = get_logger("extended_e2e", log_file="outputs/logs/extended_e2e.log")


def test_parameter_tuning_chain_applies_audio_parameters_and_transcribes(smallest_ai_client):
    voice_id = None
    try:
        display_name = build_display_name("TC-08")
        audio_file = os.getenv("SMALLEST_AI_AUDIO_FILE", "data/aarush-trimed.mp3")
        test_text = "Hello from parameter tuning"

        LOGGER.info("TC-08: Creating voice clone")
        create_response = smallest_ai_client.create_voice_clone(display_name, audio_file)
        create_response.raise_for_status()
        voice_id = create_response.json().get("data", {}).get("voiceId")
        assert voice_id, "Voice ID missing from create response"

        LOGGER.info("TC-08: Generating TTS with tuned parameters")
        started_at = time.perf_counter()
        tts_response = smallest_ai_client.generate_tts_audio(
            text=test_text,
            voice_id=voice_id,
            model="lightning_v3.1_pro",
            sample_rate=24000,
            speed=1.5,
            output_format="wav",
        )
        elapsed_ms = (time.perf_counter() - started_at) * 1000
        tts_response.raise_for_status()

        assert tts_response.headers.get("content-type", "").startswith("audio/"), "Unexpected TTS content type"
        assert_audio_signature(tts_response.content, "wav")
        assert read_wav_sample_rate(tts_response.content) == 24000, "Unexpected WAV sample rate"
        LOGGER.info("TC-08: TTS latency %.2f ms", elapsed_ms)
        assert elapsed_ms < 8000, f"TTS took too long: {elapsed_ms:.2f} ms"

        output_path = Path("outputs/parameter_tuning.wav")
        output_path.write_bytes(tts_response.content)
        stt_response = smallest_ai_client.transcribe_audio(str(output_path))
        stt_response.raise_for_status()
        stt_body = stt_response.json()
        transcription = stt_body.get("transcription", "").strip()
        LOGGER.info("TC-08 transcription: %s", transcription)
        similarity_pct = calculate_text_similarity(test_text, transcription)
        assert similarity_pct >= 60.0, f"TC-08 similarity too low: {similarity_pct:.2f}%"
    finally:
        delete_voice_clone(smallest_ai_client, voice_id)


def test_complex_lexicon_chain_preserves_meaning(smallest_ai_client):
    voice_id = None
    try:
        display_name = build_display_name("TC-09")
        audio_file = os.getenv("SMALLEST_AI_AUDIO_FILE", "data/aarush-trimed.mp3")
        test_text = "At 10:30 AM, Dr. Smith bought 500 shares of IBM for $1,200.50!"

        LOGGER.info("TC-09: Creating voice clone")
        create_response = smallest_ai_client.create_voice_clone(display_name, audio_file)
        create_response.raise_for_status()
        voice_id = create_response.json().get("data", {}).get("voiceId")
        assert voice_id, "Voice ID missing from create response"

        LOGGER.info("TC-09: Generating lexicon-heavy TTS")
        tts_response = smallest_ai_client.generate_tts_audio(
            text=test_text,
            voice_id=voice_id,
            model="lightning_v3.1_pro",
            sample_rate=44100,
            speed=1,
            output_format="mp3",
        )
        tts_response.raise_for_status()
        assert_audio_signature(tts_response.content, "mp3")

        output_path = Path("outputs/complex_lexicon.mp3")
        output_path.write_bytes(tts_response.content)
        stt_response = smallest_ai_client.transcribe_audio(str(output_path))
        stt_response.raise_for_status()
        stt_body = stt_response.json()
        transcription = stt_body.get("transcription", "").strip()
        LOGGER.info("TC-09 transcription: %s", transcription)
        assert_semantic_tokens(test_text, transcription, minimum_matches=4)
    finally:
        delete_voice_clone(smallest_ai_client, voice_id)


def test_long_form_audio_roundtrip_is_not_truncated(smallest_ai_client):
    voice_id = None
    try:
        display_name = build_display_name("TC-10")
        audio_file = os.getenv("SMALLEST_AI_AUDIO_FILE", "data/aarush-trimed.mp3")
        long_text = (
            "This opening paragraph explains the product vision clearly and gives the listener a strong overview. "
            "The second paragraph adds practical details about deployment, reliability, and user experience. "
            "The final paragraph closes the message by summarizing the benefits and inviting the audience to continue the journey."
        )

        LOGGER.info("TC-10: Creating voice clone")
        create_response = smallest_ai_client.create_voice_clone(display_name, audio_file)
        create_response.raise_for_status()
        voice_id = create_response.json().get("data", {}).get("voiceId")
        assert voice_id, "Voice ID missing from create response"

        LOGGER.info("TC-10: Generating long-form TTS")
        tts_response = smallest_ai_client.generate_tts_audio(
            text=long_text,
            voice_id=voice_id,
            model="lightning_v3.1_pro",
            sample_rate=44100,
            speed=1,
            output_format="mp3",
        )
        tts_response.raise_for_status()
        assert len(tts_response.content) > 50000, f"Generated audio too small: {len(tts_response.content)} bytes"
        assert_audio_signature(tts_response.content, "mp3")

        output_path = Path("outputs/long_form_audio.mp3")
        output_path.write_bytes(tts_response.content)
        stt_response = smallest_ai_client.transcribe_audio(str(output_path))
        stt_response.raise_for_status()
        stt_body = stt_response.json()
        transcription = stt_body.get("transcription", "").strip()
        normalized_transcription = normalize_text(transcription)
        LOGGER.info("TC-10 transcription: %s", transcription)
        for keyword in ("opening", "deployment", "benefits"):
            assert keyword in normalized_transcription, f"Expected keyword '{keyword}' missing from transcript"
    finally:
        delete_voice_clone(smallest_ai_client, voice_id)


def test_default_chain_adds_structural_assertions(smallest_ai_client):
    voice_id = None
    try:
        display_name = build_display_name("TC-11")
        audio_file = os.getenv("SMALLEST_AI_AUDIO_FILE", "data/aarush-trimed.mp3")
        test_text = "This is a structural verification chain"

        LOGGER.info("TC-11: Creating voice clone")
        create_response = smallest_ai_client.create_voice_clone(display_name, audio_file)
        create_response.raise_for_status()
        voice_id = create_response.json().get("data", {}).get("voiceId")
        assert voice_id, "Voice ID missing from create response"

        LOGGER.info("TC-11: Generating TTS twice for idempotency check")
        first_response = smallest_ai_client.generate_tts_audio(
            text=test_text,
            voice_id=voice_id,
            model="lightning_v3.1_pro",
            sample_rate=44100,
            speed=1,
            output_format="mp3",
        )
        first_response.raise_for_status()
        assert_audio_signature(first_response.content, "mp3")

        second_response = smallest_ai_client.generate_tts_audio(
            text=test_text,
            voice_id=voice_id,
            model="lightning_v3.1_pro",
            sample_rate=44100,
            speed=1,
            output_format="mp3",
        )
        second_response.raise_for_status()

        first_path = Path("outputs/structural_a.mp3")
        second_path = Path("outputs/structural_b.mp3")
        first_path.write_bytes(first_response.content)
        second_path.write_bytes(second_response.content)

        if first_response.content != second_response.content:
            LOGGER.info("TC-11: Audio payloads differed; checking transcript consistency")
            first_transcription = smallest_ai_client.transcribe_audio(str(first_path)).json().get("transcription", "").strip()
            second_transcription = smallest_ai_client.transcribe_audio(str(second_path)).json().get("transcription", "").strip()
            assert normalize_text(first_transcription) == normalize_text(second_transcription), "Transcripts diverged across identical TTS inputs"
        else:
            LOGGER.info("TC-11: Audio payloads were identical")

        stt_response = smallest_ai_client.transcribe_audio(str(first_path))
        stt_response.raise_for_status()
        stt_body = stt_response.json()
        confidence_score = extract_confidence_score(stt_body)
        if confidence_score is not None:
            assert confidence_score > 0.85, f"Confidence score too low: {confidence_score}"

        LOGGER.info("TC-11: Checking cleanup state")
        delete_response = smallest_ai_client.delete_voice_clone(voice_id)
        if delete_response.status_code in {404, 405}:
            LOGGER.info("TC-11: Delete endpoint not supported by the API (%s); skipping cleanup-state assertion", delete_response.status_code)
        else:
            assert delete_response.status_code in {200, 204}, f"Unexpected delete status: {delete_response.status_code}"
            list_response = smallest_ai_client.list_voice_clones()
            list_response.raise_for_status()
            assert voice_id not in list_response.text, "Voice clone still present after deletion"
    finally:
        if voice_id:
            try:
                smallest_ai_client.delete_voice_clone(voice_id)
            except Exception as exc:  # pragma: no cover - cleanup guard
                LOGGER.info("TC-11 cleanup guard failed: %s", exc)
