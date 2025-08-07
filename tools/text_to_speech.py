import logging
from typing import Any
from collections.abc import Generator

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from core.salute_speech import SaluteSpeech
from core.models import SaluteSpeechVoices, UploadFileResponse
from tools import SaluteCommonMixin

logger = logging.getLogger(__name__)


class TextToSpeechTool(Tool, SaluteCommonMixin):
    """
    A Dify plugin tool that converts input text into speech
    using the SaluteSpeech API. It supports selectable voices
    and returns an OGG audio blob upon successful synthesis.
    """

    def _invoke(
        self, tool_parameters: dict[str, Any]
    ) -> Generator[ToolInvokeMessage, None, None]:
        """
        Entry point for Dify's sync plugin interface.
        Runs the async logic and yields ToolInvokeMessage responses.

        Args:
            tool_parameters (dict[str, Any]): Parameters passed to the tool, including 'text' and 'voice'.

        Yields:
            ToolInvokeMessage: Either a text message for errors or a blob message for audio output.
        """
        yield from self._invoke_common(tool_parameters, "TTS")

    async def _invoke_async_common(
        self, tool_parameters: dict[str, Any], operation_name: str
    ) -> list[ToolInvokeMessage]:
        """
        Asynchronous orchestration logic for text-to-speech synthesis.

        Args:
            tool_parameters (dict[str, Any]): Dictionary containing 'text' and 'voice'.
            operation_name (str): Name of the operation for logging.

        Returns:
            list[ToolInvokeMessage]: A list of ToolInvokeMessages (error or final audio blob).
        """

        salute = await super()._invoke_async_common(tool_parameters, operation_name)
        if isinstance(salute, list):  # Error occurred
            return salute

        try:
            text, voice_enum = self._validate_parameters(tool_parameters)
        except ValueError as e:
            logger.warning("Invalid input parameters: %s", e)
            return [self.create_text_message(str(e))]

        try:
            logger.info("Running text-to-speech synthesis")
            audio_bytes = await self._run_synthesis(salute, text, voice_enum)
        except Exception as e:
            return self._handle_operation_error(e, "Text-to-speech")

        logger.info("Synthesis completed successfully")
        return [
            self.create_blob_message(
                blob=audio_bytes,
                meta={
                    "mime_type": "audio/ogg",
                    "name": "speech.ogg",
                    "filename": "speech.ogg",
                    "extension": ".ogg",
                },
            )
        ]

    @classmethod
    def _validate_parameters(
        cls, params: dict[str, Any]
    ) -> tuple[str, SaluteSpeechVoices]:
        """
        Validates and extracts the 'text' and 'voice' parameters from input.

        Args:
            params (dict[str, Any]): Input dictionary expected to contain 'text' and 'voice' keys.

        Returns:
            tuple[str, SaluteSpeechVoices]: Validated text and voice enum.

        Raises:
            ValueError: If any parameter is missing or invalid.
        """

        text = params.get("text")
        if not isinstance(text, str):
            raise ValueError("Missing or invalid 'text' parameter.")

        voice = params.get("voice")
        if not isinstance(voice, str):
            raise ValueError("Missing or invalid 'voice' parameter.")

        try:
            voice_enum = SaluteSpeechVoices(voice)
        except ValueError:
            valid_voices = ", ".join(v.value for v in SaluteSpeechVoices)
            raise ValueError(f"Invalid voice: {voice}. Choose from: {valid_voices}")

        return text, voice_enum

    async def _run_synthesis(
        self, salute: SaluteSpeech, text: str, voice: SaluteSpeechVoices
    ) -> bytes:
        """
        Executes the synthesis pipeline: upload text, create task, wait for result.

        Args:
            salute (SaluteSpeech): Initialized SaluteSpeech API client.
            text (str): The input text to convert to speech.
            voice (SaluteSpeechVoices): Enum representing the selected voice.

        Returns:
            bytes: The binary audio data in OGG format.

        Raises:
            RuntimeError: If the upload step fails.
            TimeoutError: If synthesis does not complete within the expected time.
        """

        upload_result = await salute.upload_raw_text_file(text=text)
        if not isinstance(upload_result, UploadFileResponse):
            raise RuntimeError(f"Upload failed. Unexpected response: {upload_result}")

        logger.info(
            "Text uploaded successfully, request_file_id: %s",
            upload_result.request_file_id,
        )

        task = await salute.create_synthesize_task(
            request_file_id=upload_result.request_file_id, voice=voice
        )

        logger.info("Synthesis task created with ID: %s", task.id)
        return await self._wait_for_response(salute, task.id, "Synthesis")
