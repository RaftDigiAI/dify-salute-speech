import json
import logging
from typing import Any
from collections.abc import Generator

import aiohttp
from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from core.models.salute_speech_api import Options
from core.salute_speech import SaluteSpeech
from core.models import RecognizeTaskBodyRequest
from dify_plugin.file.file import File
from tools import SaluteCommonMixin

logger = logging.getLogger(__name__)


class SpeechToTextTool(Tool, SaluteCommonMixin):
    """
    A Dify plugin tool that converts speech into text
    using the SaluteSpeech API. It supports audio file upload
    and returns recognized text upon successful recognition.
    """

    def _invoke(
        self, tool_parameters: dict[str, Any]
    ) -> Generator[ToolInvokeMessage, None, None]:
        """
        Entry point for Dify's sync plugin interface.
        Runs the async logic and yields ToolInvokeMessage responses.

        Args:
            tool_parameters (dict[str, Any]): Parameters passed to the tool, including 'audio_file_url'.

        Yields:
            ToolInvokeMessage: Either a text message for errors or a text message for recognized text.
        """

        yield from self._invoke_common(tool_parameters, "STT")

    async def _invoke_async_common(
        self, tool_parameters: dict[str, Any], operation_name: str
    ) -> list[ToolInvokeMessage]:
        """
        Asynchronous orchestration logic for speech-to-text recognition.

        Args:
            tool_parameters (dict[str, Any]): Dictionary containing 'audio_file_url'.
            operation_name (str): Name of the operation for logging.

        Returns:
            list[ToolInvokeMessage]: A list of ToolInvokeMessages (error or final text).
        """

        salute = await super()._invoke_async_common(tool_parameters, operation_name)
        if isinstance(salute, list):  # Error occurred
            return salute

        try:
            audio_file_url, mime_type = self._validate_parameters(tool_parameters)
        except ValueError as e:
            logger.warning("Invalid input parameters: %s", e)
            return [self.create_text_message(str(e))]

        try:
            logger.info("Running speech-to-text recognition")
            recognition_data = await self._run_recognition(
                salute=salute,
                audio_file_url=audio_file_url,
                mime_type=mime_type,
                tool_parameters=tool_parameters,
            )
        except Exception as e:
            return self._handle_operation_error(e, "Speech-to-text")

        logger.info("Recognition completed successfully")
        return [self.create_json_message(json=recognition_data[0])]

    @classmethod
    def _validate_parameters(cls, params: dict[str, Any]) -> tuple[str, str]:
        """
        Validates and extracts the 'audio_file_url' parameter from input.

        Args:
            params (dict[str, Any]): Input dictionary expected to contain 'audio_file_url' key.

        Returns:
            tuple[str, str]: Validated audio file URL and mime type.

        Raises:
            ValueError: If any parameter is missing or invalid.
        """

        audio_file_meta = params.get("audio_file_url")
        if not isinstance(audio_file_meta, File):
            raise ValueError("Missing or invalid 'audio_file' parameter.")

        audio_file_url = audio_file_meta.url
        if not audio_file_url:
            raise ValueError("Broken audio file parameter. No url provided.")

        mime_type = audio_file_meta.mime_type
        if not mime_type:
            raise ValueError("Missing mime type for audio file.")

        return audio_file_url, mime_type

    async def download_audio_file(self, url: str) -> bytes:
        """
        Downloads audio file from the given URL.

        Args:
            url (str): URL of the audio file to download.

        Returns:
            bytes: Audio file content in binary format.
        """
        async with aiohttp.ClientSession() as session:
            async with session.get(url) as response:
                file_data = await response.read()
                return file_data

    async def _run_recognition(
        self,
        salute: SaluteSpeech,
        audio_file_url: str,
        mime_type: str,
        tool_parameters: dict[str, Any],
    ) -> list[dict]:
        """
        Executes the recognition pipeline: download audio, upload file, create task, wait for result.

        Args:
            salute (SaluteSpeech): Initialized SaluteSpeech API client.
            audio_file_url (str): URL of the audio file to recognize.
            mime_type (str): MIME type of the audio file.
            tool_parameters (dict[str, Any]): All tool parameters for recognition options.

        Returns:
            str: The recognized text.

        Raises:
            RuntimeError: If the upload step fails.
            TimeoutError: If recognition does not complete within the expected time.
        """

        audio_file_in_bytes = await self.download_audio_file(url=audio_file_url)

        upload_result = await salute.upload_audio_file(
            file_data=audio_file_in_bytes, file_format=mime_type
        )

        options_data = self._build_options_data(tool_parameters)

        body = RecognizeTaskBodyRequest(
            request_file_id=upload_result.request_file_id,
            options=Options(**options_data),
        )
        task = await salute.create_recognize_task(body=body)

        logger.info("Recognition task created with ID: %s", task.id)
        result = await self._wait_for_text_response(salute, task.id, "Recognition")
        return json.loads(result)

    def _build_options_data(self, tool_parameters: dict[str, Any]) -> dict[str, Any]:
        """
        Builds the options data dictionary from tool parameters.

        Args:
            tool_parameters (dict[str, Any]): Tool parameters from Dify.

        Returns:
            dict[str, Any]: Options data for the API request.
        """
        options_data: dict[str, Any] = {}

        self._add_basic_options(options_data, tool_parameters)
        self._add_hints_options(options_data, tool_parameters)
        self._add_speaker_separation_options(options_data, tool_parameters)

        return options_data

    def _add_basic_options(
        self, options_data: dict[str, Any], tool_parameters: dict[str, Any]
    ) -> None:
        """
        Adds basic recognition options to the options data.

        Args:
            options_data (dict[str, Any]): Options data to modify.
            tool_parameters (dict[str, Any]): Tool parameters from Dify.
        """
        basic_params = [
            "audio_encoding",
            "language",
            "model",
            "sample_rate",
            "hypotheses_count",
            "no_speech_timeout",
            "max_speech_timeout",
            "channels_count",
            "insight_models",
        ]

        for param in basic_params:
            if tool_parameters.get(param) and tool_parameters[param] != "":
                options_data[param] = tool_parameters[param]

        if tool_parameters.get("enable_profanity_filter") is not None:
            options_data["enable_profanity_filter"] = tool_parameters[
                "enable_profanity_filter"
            ]

    def _add_hints_options(
        self, options_data: dict[str, Any], tool_parameters: dict[str, Any]
    ) -> None:
        """
        Adds hints options to the options data.

        Args:
            options_data (dict[str, Any]): Options data to modify.
            tool_parameters (dict[str, Any]): Tool parameters from Dify.
        """
        hints_data = {}

        if tool_parameters.get("hints_words") and tool_parameters["hints_words"] != "":
            hints_words = tool_parameters["hints_words"].strip()
            if hints_words:
                hints_data["words"] = [word.strip() for word in hints_words.split(",")]

        if tool_parameters.get("hints_enable_letters") is not None:
            hints_data["enable_letters"] = tool_parameters["hints_enable_letters"]

        if (
            tool_parameters.get("hints_eou_timeout")
            and tool_parameters["hints_eou_timeout"] != ""
        ):
            hints_data["eou_timeout"] = tool_parameters["hints_eou_timeout"]

        if hints_data:
            options_data["hints"] = hints_data

    def _add_speaker_separation_options(
        self, options_data: dict[str, Any], tool_parameters: dict[str, Any]
    ) -> None:
        """
        Adds speaker separation options to the options data.

        Args:
            options_data (dict[str, Any]): Options data to modify.
            tool_parameters (dict[str, Any]): Tool parameters from Dify.
        """
        speaker_separation_data = {}

        if tool_parameters.get("speaker_separation_enable") is not None:
            speaker_separation_data["enable"] = tool_parameters[
                "speaker_separation_enable"
            ]

        if (
            tool_parameters.get("speaker_separation_enable_only_main_speaker")
            is not None
        ):
            speaker_separation_data["enable_only_main_speaker"] = tool_parameters[
                "speaker_separation_enable_only_main_speaker"
            ]

        if (
            tool_parameters.get("speaker_separation_count")
            and tool_parameters["speaker_separation_count"] != ""
        ):
            speaker_separation_data["count"] = tool_parameters[
                "speaker_separation_count"
            ]

        if speaker_separation_data:
            options_data["speaker_separation_options"] = speaker_separation_data
