"""A ghost's voice: Amazon Polly makes an MP3, S3 holds it, and the TV plays the URL.

Off until AUDIO_BUCKET is set. The agent works without it: lines go out as text only, and a TV that can
speak locally uses the `voice` hint instead (see docs/ws-contract.md).
"""

from __future__ import annotations

import os
import uuid
from typing import Any, Protocol

from botocore.exceptions import BotoCoreError, ClientError
from cast import Ghost

URL_SECONDS = 900
DEFAULT_VOICE = "Joanna"

SPEAKER_ERRORS = (BotoCoreError, ClientError, OSError)


class Speaker(Protocol):
    def speak(self, ghost: Ghost, text: str) -> str | None:
        """An https URL of the spoken line, or None for text only."""
        ...


class NullSpeaker:
    def speak(self, ghost: Ghost, text: str) -> str | None:
        return None


class PollySpeaker:
    def __init__(self, bucket: str, polly: Any = None, s3: Any = None) -> None:
        self.bucket = bucket
        self._polly = polly
        self._s3 = s3

    def _clients(self) -> tuple[Any, Any]:
        if self._polly is None or self._s3 is None:
            import boto3  # noqa: PLC0415

            self._polly = self._polly or boto3.client("polly")
            self._s3 = self._s3 or boto3.client("s3")
        return self._polly, self._s3

    def speak(self, ghost: Ghost, text: str) -> str | None:
        polly, s3 = self._clients()
        voice = ghost.voice or {}
        response = polly.synthesize_speech(
            Text=text,
            VoiceId=voice.get("voiceId", DEFAULT_VOICE),
            Engine=voice.get("engine", "neural"),
            OutputFormat="mp3",
        )
        key = f"audio/{uuid.uuid4().hex}.mp3"
        s3.put_object(Bucket=self.bucket, Key=key, Body=response["AudioStream"].read(), ContentType="audio/mpeg")
        return s3.generate_presigned_url(
            "get_object", Params={"Bucket": self.bucket, "Key": key}, ExpiresIn=URL_SECONDS
        )


def default_speaker() -> Speaker:
    bucket = os.getenv("AUDIO_BUCKET")
    return PollySpeaker(bucket) if bucket else NullSpeaker()
