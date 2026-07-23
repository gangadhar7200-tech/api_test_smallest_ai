import os
from pathlib import Path

import requests


class SmallestAIClient:
    def __init__(self, base_url: str, authorization: str | None = None):
        self.base_url = base_url.rstrip("/")
        self.authorization = authorization or os.getenv("SMALLEST_AI_AUTHORIZATION", "")

    def create_voice_clone(self, display_name: str, file_path: str) -> requests.Response:
        file_path_obj = Path(file_path)
        if not file_path_obj.exists():
            raise FileNotFoundError(f"Audio file not found: {file_path_obj}")

        headers = {}
        if self.authorization:
            headers["Authorization"] = self.authorization

        with file_path_obj.open("rb") as audio_file:
            files = [("file", (file_path_obj.name, audio_file, "audio/mpeg"))]
            return requests.post(
                f"{self.base_url}/voice-cloning",
                headers=headers,
                data={"displayName": display_name},
                files=files,
                timeout=120,
            )

    def list_voice_clones(self) -> requests.Response:
        headers = {"Authorization": self.authorization, "Content-Type": "application/json"}
        return requests.get(f"{self.base_url}/voice-cloning", headers=headers, timeout=120)

    def generate_tts_audio(self, text: str, voice_id: str, model: str, sample_rate: int, speed: float, output_format: str) -> requests.Response:
        headers = {
            "Accept": "audio/wav",
            "Authorization": self.authorization,
            "Content-Type": "application/json",
        }
        payload = {
            "text": text,
            "voice_id": voice_id,
            "model": model,
            "sample_rate": sample_rate,
            "speed": speed,
            "output_format": output_format,
        }
        return requests.post(f"{self.base_url}/tts", headers=headers, json=payload, timeout=120)

    def transcribe_audio(self, audio_path: str) -> requests.Response:
        headers = {"Authorization": self.authorization, "Content-Type": "application/octet-stream"}
        with open(audio_path, "rb") as audio_file:
            return requests.post(
                f"{self.base_url}/stt/?model=pulse-pro&language=en",
                headers=headers,
                data=audio_file.read(),
                timeout=120,
            )

    def transcribe_audio_with_data(self, data: bytes, headers: dict | None = None) -> requests.Response:
        request_headers = {"Content-Type": "application/octet-stream"}
        if headers:
            request_headers.update(headers)
        return requests.post(
            f"{self.base_url}/stt/?model=pulse-pro&language=en",
            headers=request_headers,
            data=data,
            timeout=120,
        )

    def create_voice_clone_without_auth(self, display_name: str, file_path: str) -> requests.Response:
        file_path_obj = Path(file_path)
        if not file_path_obj.exists():
            raise FileNotFoundError(f"Audio file not found: {file_path_obj}")

        with file_path_obj.open("rb") as audio_file:
            files = [("file", (file_path_obj.name, audio_file, "audio/mpeg"))]
            return requests.post(
                f"{self.base_url}/voice-cloning",
                data={"displayName": display_name},
                files=files,
                timeout=120,
            )

    def delete_voice_clone(self, voice_id: str) -> requests.Response:
        headers = {"Authorization": self.authorization, "Content-Type": "application/json"}
        return requests.delete(f"{self.base_url}/voice-cloning/{voice_id}", headers=headers, timeout=120)

    def create_voice_clone_with_headers(self, display_name: str, file_path: str, headers: dict | None = None) -> requests.Response:
        file_path_obj = Path(file_path)
        if not file_path_obj.exists():
            raise FileNotFoundError(f"Audio file not found: {file_path_obj}")

        request_headers = headers.copy() if headers else {}
        with file_path_obj.open("rb") as audio_file:
            files = [("file", (file_path_obj.name, audio_file, "audio/mpeg"))]
            return requests.post(
                f"{self.base_url}/voice-cloning",
                headers=request_headers,
                data={"displayName": display_name},
                files=files,
                timeout=120,
            )
