import asyncio
import logging
from typing import Any

from dify_plugin import ToolProvider
from dify_plugin.errors.tool import ToolProviderCredentialValidationError

from core.salute_speech import SaluteSpeech


logger = logging.getLogger(__name__)


class SaluteSpeechProvider(ToolProvider):
    """
    Tool provider for the Salute Speech API.

    This class is responsible for validating the provided authorization credentials
    and initializing the tool configuration.

    Expected credentials:
        - authorization_key (str): A valid API key for Salute Speech.
    """

    def _validate_credentials(self, credentials: dict[str, Any]) -> None:
        """
        Validates the Salute Speech credentials by checking for presence of the API key
        and making a test call to retrieve an access token.

        Args:
            credentials (dict[str, Any]): Dictionary containing 'authorization_key'.

        Raises:
            ToolProviderCredentialValidationError: If the key is missing or invalid.
        """

        authorization_key = credentials.get("authorization_key")
        if not authorization_key:
            logger.warning("Validation failed: missing 'authorization_key'")
            raise ToolProviderCredentialValidationError(
                "Salute Speech API key is required."
            )

        salute_speech = SaluteSpeech(authorization_key=authorization_key)
        try:
            logger.info("Attempting to validate Salute Speech API key")
            asyncio.run(salute_speech.get_access_token())
            logger.info("Authorization key validated successfully")
        except Exception as e:
            logger.exception("Authorization key validation failed")
            raise ToolProviderCredentialValidationError(
                f"Salute Speech authorization key is invalid: {e}"
            )
