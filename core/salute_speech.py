import json
import os
import ssl
import logging
from uuid import uuid4, UUID

import aiohttp

from core.models import (
    SaluteSpeechVoices,
    AccessTokenResponse,
    UploadFileResponse,
    SaluteSpeechTaskResponse,
    RecognizeTaskBodyRequest,
)

ca_path = os.getenv("RUSSIAN_CA_PATH") or "russian_trusted_root_ca_pem.crt"
ssl_context = ssl.create_default_context(cafile=ca_path)
logger = logging.getLogger(__name__)


class SaluteSpeech:
    """
    Asynchronous client for interacting with the SBER Salute Speech API.

    Provides methods for authentication, uploading text,
    managing synthesis tasks, and downloading the final audio result.
    """

    GET_ACCESS_TOKEN_URL = "https://ngw.devices.sberbank.ru:9443/api/v2/oauth"
    SALUTE_SPEECH_API_URL = "https://smartspeech.sber.ru/rest/v1"
    UPLOAD_FILE_URL = SALUTE_SPEECH_API_URL + "/data:upload"
    SYNTHESIZE_CREATE_URL = SALUTE_SPEECH_API_URL + "/text:async_synthesize"
    RECOGNIZE_CREATE_URL = SALUTE_SPEECH_API_URL + "/speech:async_recognize"
    TASK_STATUS_URL = SALUTE_SPEECH_API_URL + "/task:get"
    DOWNLOAD_FILE_URL = SALUTE_SPEECH_API_URL + "/data:download"

    def __init__(self, authorization_key: str) -> None:
        """
        Initialize the SaluteSpeech API client.

        Args:
            authorization_key (str): Base64-encoded authorization key.
        """

        self.__authorization_key: str = authorization_key
        self.__access_token: str | None = None

    def _ensure_token(self) -> None:
        """
        Ensure the access token has been set before making authenticated requests.
        """

        if not self.__access_token:
            raise RuntimeError("Access token not set. Call `get_access_token()` first.")

    async def get_access_token(self) -> AccessTokenResponse:
        """
        Request an access token from Salute Speech API.

        Returns:
            AccessTokenResponse: The parsed access token response.

        Raises:
            aiohttp.ClientResponseError: On failed request.
        """

        logger.info("Requesting access token...")

        headers = {
            "Authorization": f"Basic {self.__authorization_key}",
            "RqUID": str(uuid4()),
            "Content-Type": "application/x-www-form-urlencoded",
        }

        body = {"scope": "SALUTE_SPEECH_CORP"}

        async with aiohttp.ClientSession() as session:
            async with session.post(
                url=self.GET_ACCESS_TOKEN_URL,
                headers=headers,
                data=body,
                ssl=ssl_context,
            ) as response:
                response.raise_for_status()
                response_body = await response.json()

        self.__access_token = response_body["access_token"]
        logger.info("Access token obtained successfully.")

        return AccessTokenResponse.model_validate(response_body)

    async def upload_raw_text_file(self, text: str) -> UploadFileResponse:
        """
        Uploads raw text to the Salute Speech API for synthesis.

        Args:
            text (str): The text to convert to speech.

        Returns:
            UploadFileResponse: Response with request_file_id.

        Raises:
            ValueError: If text is too short.
            RuntimeError: If access token is not available.
        """

        self._ensure_token()

        encoded_text = text.encode("utf-8")
        if len(encoded_text) < 400:
            raise ValueError("Text must be at least 400 bytes (UTF-8 encoded).")

        headers = {
            "Authorization": f"Bearer {self.__access_token}",
            "Content-Type": "text/plain",
            "Accept": "application/json",
        }

        async with aiohttp.ClientSession() as session:
            async with session.post(
                url=self.UPLOAD_FILE_URL,
                headers=headers,
                data=text,
                ssl=ssl_context,
            ) as response:
                response.raise_for_status()
                response_body = await response.json()

        logger.info(
            "Text uploaded. Received request_file_id: %s",
            response_body["result"]["request_file_id"],
        )

        return UploadFileResponse.model_validate(response_body["result"])

    async def upload_audio_file(
        self, file_data: bytes, file_format: str
    ) -> UploadFileResponse:
        if file_format not in ["audio/mpeg", "audio/flac", "audio/ogg"]:
            raise ValueError(
                f"Unsupported file format: {file_format}. Choose from 'mpeg', 'flac', 'ogg'."
            )

        self._ensure_token()

        headers = {
            "Authorization": f"Bearer {self.__access_token}",
            "Content-Type": f"audio/{file_format}",
            "Accept": "application/json",
        }

        async with aiohttp.ClientSession() as session:
            async with session.post(
                url=self.UPLOAD_FILE_URL,
                headers=headers,
                data=file_data,
                ssl=ssl_context,
            ) as response:
                response.raise_for_status()
                response_body = await response.json()

        logger.info(
            "Audio file uploaded. Received request_file_id: %s",
            response_body["result"]["request_file_id"],
        )

        return UploadFileResponse.model_validate(response_body["result"])

    async def create_recognize_task(
        self, body: RecognizeTaskBodyRequest
    ) -> SaluteSpeechTaskResponse:
        self._ensure_token()

        headers = {
            "Authorization": f"Bearer {self.__access_token}",
            "Accept": "application/json",
        }

        json_body = body.model_dump_json(exclude_none=True)

        async with aiohttp.ClientSession() as session:
            async with session.post(
                url=self.RECOGNIZE_CREATE_URL,
                headers=headers,
                data=json_body,
                ssl=ssl_context,
            ) as response:
                response.raise_for_status()
                response_body = await response.json()

        logger.info(
            "Recognition task created with ID: %s", response_body["result"]["id"]
        )

        return SaluteSpeechTaskResponse.model_validate(response_body["result"])

    async def create_synthesize_task(
        self, request_file_id: UUID, voice: SaluteSpeechVoices
    ) -> SaluteSpeechTaskResponse:
        """
        Create an asynchronous synthesis task.

        Args:
            request_file_id (UUID): ID from the previous upload step.
            voice (SaluteSpeechVoices): Selected voice.

        Returns:
            SaluteSpeechTaskResponse: Task ID and metadata.
        """

        self._ensure_token()

        headers = {
            "Authorization": f"Bearer {self.__access_token}",
            "Accept": "application/json",
        }

        body = json.dumps(
            {
                "request_file_id": str(request_file_id),
                "audio_encoding": "Opus",
                "voice": voice,
            }
        )

        async with aiohttp.ClientSession() as session:
            async with session.post(
                url=self.SYNTHESIZE_CREATE_URL,
                headers=headers,
                data=body,
                ssl=ssl_context,
            ) as response:
                response.raise_for_status()
                response_body = await response.json()

        logger.info("Synthesis task created with ID: %s", response_body["result"]["id"])

        return SaluteSpeechTaskResponse.model_validate(response_body["result"])

    async def get_task_status(self, task_id: str) -> SaluteSpeechTaskResponse:
        """
        Poll the status of an existing synthesis task.

        Args:
            task_id (str): The task identifier.

        Returns:
            SaluteSpeechTaskResponse: Status, including response_file_id if ready.
        """

        self._ensure_token()

        headers = {
            "Authorization": f"Bearer {self.__access_token}",
            "Accept": "application/json",
        }

        params = {"id": task_id}

        async with aiohttp.ClientSession() as session:
            async with session.get(
                url=self.TASK_STATUS_URL,
                headers=headers,
                ssl=ssl_context,
                params=params,
            ) as response:
                response.raise_for_status()
                response_body = await response.json()

        return SaluteSpeechTaskResponse.model_validate(response_body["result"])

    async def download_response_file(self, response_file_id: UUID) -> bytes:
        """
        Download the resulting audio file by ID.

        Args:
            response_file_id (UUID): ID of the synthesized response.

        Returns:
            bytes: Audio file in Opus-encoded OGG format.
        """

        self._ensure_token()

        headers = {
            "Authorization": f"Bearer {self.__access_token}",
        }

        params = {"response_file_id": str(response_file_id)}

        async with aiohttp.ClientSession() as session:
            async with session.get(
                url=self.DOWNLOAD_FILE_URL,
                headers=headers,
                ssl=ssl_context,
                params=params,
            ) as response:
                response.raise_for_status()
                return await response.content.read()
