from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, Field, field_validator


class AccessTokenResponse(BaseModel):
    """
    Response model for access token API endpoint.
    Contains authentication token and expiration information.
    """

    access_token: str = Field(description="Access token for API requests")
    expires_at: datetime = Field(
        description="Token expiration date and time in Unix timestamp format",
    )

    @field_validator("expires_at", mode="before")
    @classmethod
    def parse_expires_at(cls, v):
        if isinstance(v, int):
            if v > 1e12:
                v = v / 1000
            return datetime.fromtimestamp(v)
        return v


class UploadFileResponse(BaseModel):
    """
    Response model for file upload API endpoint.
    Contains the unique identifier for the uploaded file.
    """

    request_file_id: UUID


class SaluteSpeechTaskResponse(BaseModel):
    """
    Response model for speech synthesis task status API endpoint.
    Contains task information including status and associated file ID.
    """

    id: str
    created_at: datetime
    updated_at: datetime
    status: Literal["NEW", "RUNNING", "CANCELED", "DONE", "ERROR"]
    response_file_id: UUID | None = None


class Hints(BaseModel):
    """
    Model for speech recognition hints and optimization settings.
    Contains parameters to improve recognition accuracy for specific words or phrases.
    """

    words: list[str] | None = Field(
        default=None,
        description="A list of words or phrases whose recognition we want to enhance",
    )
    enable_letters: bool | None = Field(
        default=None,
        description="A short phrase model that improves recognition of individual letters and short words",
    )
    eou_timeout: str | None = Field(
        default=None, description="Setting up End of Utterance (eou) recognition (e.g., '5s', '1h')"
    )


class SpeakerSeparationOptions(BaseModel):
    """
    Model for speaker separation and identification settings.
    Contains parameters to handle multiple speakers in audio recordings.
    """

    enable: bool | None = Field(
        default=None, description="Enabling the Speaker Split feature"
    )
    enable_only_main_speaker: bool | None = Field(
        default=None, description="Return of only the main speaker"
    )
    count: int | None = Field(
        default=None, ge=1, le=10, description="Maximum number of speakers"
    )


class Options(BaseModel):
    """
    Model for speech recognition configuration options.
    Contains all parameters for customizing speech recognition behavior,
    including audio format, language, timeouts, and advanced features.
    """

    model: Literal["general", "callcenter"] | None = Field(
        default=None, description="Name of the model for explaining speech"
    )
    audio_encoding: Literal["PCM_S16LE", "OPUS", "MP3", "FLAC", "ALAW", "MULAW"] = (
        Field(description="Audio codec")
    )
    sample_rate: int | None = Field(default=None, description="Sampling frequency")
    language: Literal["ru-RU", "en-US"] | None = Field(
        default=None, description="Language for speech recognition"
    )
    enable_profanity_filter: bool | None = Field(
        default=None, description="Filter for obscene language"
    )
    hypotheses_count: int | None = Field(
        default=None,
        ge=0,
        le=10,
        description="Number of reported alternative hypotheses for recognized speech",
    )
    no_speech_timeout: str | None = Field(
        default=None, description="User speech wait interval (e.g., '5s', '1h')"
    )
    max_speech_timeout: str | None = Field(
        default=None,
        description="Specifies the maximum length of an utterance before EOU is forced (e.g., '5s', '1h')",
    )
    hints: Hints | None = Field(default=None, description="Hints")
    channels_count: int | None = Field(
        default=None,
        ge=1,
        le=10,
        description="Number of channels in multichannel audio",
    )
    speaker_separation_options: SpeakerSeparationOptions | None = Field(
        default=None,
        description="Speaker separation parameters for simultaneous speech fragments",
    )
    insight_models: (
        Literal["csi", "call_features", "is_solved", "csi, call_features, is_solved"]
        | None
    ) = Field(
        default=None,
        description="Assessing Customer Satisfaction from Audio Using Insights Models",
    )


class RecognizeTaskBodyRequest(BaseModel):
    """
    Request model for creating speech recognition tasks.
    Contains the uploaded file ID and recognition configuration options.
    """
    
    options: Options
    request_file_id: UUID
