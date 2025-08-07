import asyncio
import logging
from typing import Any, Union, TYPE_CHECKING
from collections.abc import Generator

from dify_plugin.entities.tool import ToolInvokeMessage
from core.salute_speech import SaluteSpeech

if TYPE_CHECKING:
    pass

logger = logging.getLogger(__name__)


class SaluteCommonMixin:
    """
    Mixin class providing common functionality for SaluteSpeech tools.
    Contains shared methods for authentication, error handling, and task polling.
    """

    def _invoke_common(
        self, tool_parameters: dict[str, Any], operation_name: str
    ) -> Generator[ToolInvokeMessage, None, None]:
        """
        Common entry point for Dify's sync plugin interface.
        Runs the async logic and yields ToolInvokeMessage responses.

        Args:
            tool_parameters (dict[str, Any]): Parameters passed to the tool.
            operation_name (str): Name of the operation for logging.

        Yields:
            ToolInvokeMessage: Either a text message for errors or a blob message for output.
        """

        logger.info(
            "Starting %s tool invocation with parameters: %s",
            operation_name,
            tool_parameters,
        )

        try:
            result = asyncio.run(
                self._invoke_async_common(tool_parameters, operation_name)
            )
        except Exception as e:
            logger.exception("Unexpected error during async process")
            yield self.create_text_message(f"Internal error occurred: {e}")
            return

        if isinstance(result, list):
            for msg in result:
                yield msg
        else:
            logger.warning("Unexpected result of async tool invocation: %s", result)
            # If result is SaluteSpeech, it means authentication succeeded
            # The actual tool logic should handle this case
            pass

    async def _invoke_async_common(
        self, tool_parameters: dict[str, Any], operation_name: str
    ) -> Union[SaluteSpeech, list[ToolInvokeMessage]]:
        """
        Common asynchronous orchestration logic.

        Args:
            tool_parameters (dict[str, Any]): Dictionary containing tool parameters.
            operation_name (str): Name of the operation for logging.

        Returns:
            Union[SaluteSpeech, list[ToolInvokeMessage]]: Either SaluteSpeech client or error messages.
        """

        authorization_key = self.runtime.credentials.get("authorization_key")
        if not authorization_key:
            logger.warning("Missing authorization key")
            return [self.create_text_message("Authorization key is missing.")]

        salute = SaluteSpeech(authorization_key=authorization_key)
        try:
            logger.info("Requesting access token")
            await salute.get_access_token()
        except Exception as e:
            logger.exception("Failed to get access token")
            return [self.create_text_message(f"Authentication failed: {e}")]

        return salute

    @classmethod
    async def _wait_for_response(
        cls, salute: SaluteSpeech, task_id: str, operation_name: str = "Task"
    ) -> bytes:
        """
        Polls the task until it completes or times out.

        Args:
            salute (SaluteSpeech): API client for polling status and downloading result.
            task_id (str): The ID of the task to monitor.
            operation_name (str): Name of the operation for logging.

        Returns:
            bytes: File content in binary.

        Raises:
            TimeoutError: If the task doesn't complete within the timeout window.
        """

        logger.info(
            "Polling %s status for task_id: %s", operation_name.lower(), task_id
        )

        for attempt in range(30):  # 30 seconds
            status = await salute.get_task_status(task_id=task_id)
            if status.response_file_id:
                logger.info("Response file ready: %s", status.response_file_id)
                return await salute.download_response_file(status.response_file_id)

            logger.debug("Task not ready yet. Attempt %d/30", attempt + 1)
            await asyncio.sleep(1)

        raise TimeoutError(f"{operation_name} timed out after 30 seconds.")

    @classmethod
    async def _wait_for_text_response(
        cls, salute: SaluteSpeech, task_id: str, operation_name: str = "Task"
    ) -> str:
        """
        Polls the task until it completes or times out and returns text content.

        Args:
            salute (SaluteSpeech): API client for polling status and downloading result.
            task_id (str): The ID of the task to monitor.
            operation_name (str): Name of the operation for logging.

        Returns:
            str: Text content from the response file.

        Raises:
            TimeoutError: If the task doesn't complete within the timeout window.
        """

        logger.info(
            "Polling %s status for task_id: %s", operation_name.lower(), task_id
        )

        for attempt in range(30):  # 30 seconds
            status = await salute.get_task_status(task_id=task_id)
            if status.response_file_id:
                logger.info("Response file ready: %s", status.response_file_id)
                file_content = await salute.download_response_file(
                    status.response_file_id
                )
                return file_content.decode("utf-8")

            logger.debug("Task not ready yet. Attempt %d/30", attempt + 1)
            await asyncio.sleep(1)

        raise TimeoutError(f"{operation_name} timed out after 30 seconds.")

    def _handle_operation_error(
        self, e: Exception, operation_name: str
    ) -> list[ToolInvokeMessage]:
        """
        Common error handling for operations.

        Args:
            e (Exception): The exception that occurred.
            operation_name (str): Name of the operation for error messages.

        Returns:
            list[ToolInvokeMessage]: Error message.
        """
        if isinstance(e, TimeoutError):
            logger.warning("%s timed out: %s", operation_name, e)
            return [self.create_text_message(str(e))]
        else:
            logger.exception("Unexpected error during %s", operation_name.lower())
            return [self.create_text_message(f"{operation_name} failed: {e}")]

    # Type hints for methods that will be available through Tool inheritance
    if TYPE_CHECKING:

        def create_text_message(self, text: str) -> ToolInvokeMessage: ...
        def create_blob_message(
            self, blob: bytes, meta: dict[str, Any]
        ) -> ToolInvokeMessage: ...
        @property
        def runtime(self) -> Any: ...
