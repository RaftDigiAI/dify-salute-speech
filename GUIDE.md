# Sber Salute Speech Plugin - User Guide

## Overview

This guide provides detailed instructions for using the Sber Salute Speech Plugin in Dify applications. The plugin offers powerful text-to-speech and speech-to-text capabilities with support for Russian and English languages.

## Table of Contents

1. [Getting Started](#getting-started)
2. [Text-to-Speech (TTS)](#text-to-speech-tts)
3. [Speech-to-Text (STT)](#speech-to-text-stt)
4. [Advanced Features](#advanced-features)
5. [Best Practices](#best-practices)
6. [Troubleshooting](#troubleshooting)
7. [API Reference](#api-reference)

## Getting Started

### Prerequisites

Before using the plugin, ensure you have:

1. **Sber Salute Speech API Access**
   - Valid authorization key from Sber
   - Russian CA certificate installed

2. **Dify Environment**
   - Dify platform access
   - Plugin properly installed and configured

### Initial Setup

1. **Install the Plugin**
   ```bash
   # The plugin should be installed in your Dify plugins directory
   pip install -r requirements.txt
   ```

2. **Configure API Credentials**
   - Navigate to your Dify application settings
   - Find the Sber Salute Speech plugin configuration
   - Enter your authorization key

3. **Set Environment Variables**
   ```bash
   export RUSSIAN_CA_PATH=/path/to/russian_trusted_root_ca_pem.crt
   ```

## Text-to-Speech (TTS)

### Basic Usage

The TTS tool converts text into natural-sounding speech using Sber's advanced voice synthesis technology.

#### Parameters

- **Text** (Required): The text content to synthesize (max 5000 characters)
- **Voice** (Required): Select from available voices

#### Available Voices

| Voice | Code | Language | Quality | Description |
|-------|------|----------|---------|-------------|
| Natalia | Nec_24000 | Russian | 24kHz | Female, clear pronunciation |
| Natalia | Nec_8000 | Russian | 8kHz | Female, optimized for bandwidth |
| Boris | Bys_24000 | Russian | 24kHz | Male, professional tone |
| Boris | Bys_8000 | Russian | 8kHz | Male, optimized for bandwidth |
| Marfa | May_24000 | Russian | 24kHz | Female, warm tone |
| Marfa | May_8000 | Russian | 8kHz | Female, optimized for bandwidth |
| Taras | Tur_24000 | Russian | 24kHz | Male, authoritative |
| Taras | Tur_8000 | Russian | 8kHz | Male, optimized for bandwidth |
| Alexandra | Ost_24000 | Russian | 24kHz | Female, friendly |
| Alexandra | Ost_8000 | Russian | 8kHz | Female, optimized for bandwidth |
| Sergey | Pon_24000 | Russian | 24kHz | Male, conversational |
| Sergey | Pon_8000 | Russian | 8kHz | Male, optimized for bandwidth |
| Kira | Kin_24000 | English | 24kHz | Female, clear English |
| Kira | Kin_8000 | English | 8kHz | Female, optimized for bandwidth |

#### Example Usage

**Text Parameter:**
```
Привет, как дела?
```

**Voice Parameter:**
```
Nec_24000  # Russian Natalia, 24kHz
```

The plugin will return an audio file URL that you can download or play.

### Voice Selection Guidelines

- **24kHz voices**: Use for high-quality applications, podcasts, professional content
- **8kHz voices**: Use for bandwidth-constrained environments, mobile applications
- **Russian voices**: Optimized for Russian language with proper intonation
- **English voice**: Kira is optimized for English pronunciation

## Speech-to-Text (STT)

### Basic Usage

The STT tool converts audio files into text using advanced speech recognition technology.

#### Parameters

- **Audio File** (Required): Upload audio file for processing
- **Audio Encoding** (Required): Select audio format
- **Language** (Optional): Choose recognition language
- **Model** (Optional): Select recognition model type

#### Supported Audio Formats

| Format | Code | Description | Use Case |
|--------|------|-------------|----------|
| PCM 16-bit LE | PCM_S16LE | Uncompressed audio | High quality, large files |
| OPUS | OPUS | Compressed audio | Web applications |
| MP3 | MP3 | Compressed audio | General purpose |
| FLAC | FLAC | Lossless compression | Professional audio |
| A-Law | ALAW | Telephony standard | Call center applications |
| μ-Law | MULAW | Telephony standard | Call center applications |

#### Recognition Models

- **General**: Standard speech recognition for everyday use
- **Call Center**: Optimized for call center environments with background noise

#### Example Usage

**Audio File Parameter:**
```
Upload your audio file (WAV, MP3, FLAC, etc.)
```

**Audio Encoding Parameter:**
```
PCM_S16LE  # For high quality audio
```

**Language Parameter:**
```
ru-RU  # For Russian speech recognition
```

**Model Parameter:**
```
general  # For standard speech recognition
```

The plugin will return the transcribed text from your audio file.

## Advanced Features

### Speaker Separation

Enable speaker identification and separation in multi-speaker audio.

#### Parameters

- **Enable Speaker Separation**: Turn on speaker identification
- **Max Speakers Count**: Set maximum number of speakers (1-10)
- **Main Speaker Only**: Return only the main speaker's speech

#### Use Cases

- **Conference calls**: Identify different speakers
- **Interviews**: Separate interviewer and interviewee
- **Meetings**: Track multiple participants

### Recognition Hints

Improve recognition accuracy with context-specific vocabulary.

#### Parameters

- **Recognition Hints - Words**: Provide domain-specific terms
- **Enable Letters Recognition**: Improve recognition of letters and short words

#### Example

**For medical transcription:**
```
диагноз, лечение, пациент, врач, симптом
```

**For technical documentation:**
```
алгоритм, функция, переменная, класс, метод
```

### Customer Satisfaction Analysis

Built-in models for analyzing customer interactions.

#### Available Models

- **Customer Satisfaction Index (CSI)**: Assess overall satisfaction
- **Call Features**: Analyze call characteristics
- **Issue Resolution**: Determine if issues were resolved

#### Use Cases

- **Call center quality assurance**
- **Customer service evaluation**
- **Training and improvement**

### Profanity Filtering

Automatically filter inappropriate language from recognition results.

#### Parameters

- **Enable Profanity Filter**: Turn on content filtering

#### Benefits

- **Professional content**: Ensure appropriate language
- **Compliance**: Meet content guidelines
- **Quality control**: Maintain professional standards

## Best Practices

### Text-to-Speech

1. **Text Preparation**
   - Use proper punctuation for natural pauses
   - Avoid very long sentences (break into shorter ones)
   - Include phonetic hints for proper pronunciation

2. **Voice Selection**
   - Match voice to content type (formal vs. casual)
   - Consider target audience preferences
   - Test different voices for your specific use case

3. **Quality vs. Performance**
   - Use 24kHz for high-quality applications
   - Use 8kHz for bandwidth-constrained environments
   - Consider file size requirements

### Speech-to-Text

1. **Audio Quality**
   - Use high-quality audio recording equipment
   - Minimize background noise
   - Ensure proper audio levels

2. **Format Selection**
   - Use PCM for highest quality
   - Use OPUS for web applications
   - Use MP3 for general purpose

3. **Language Settings**
   - Set correct language for better accuracy
   - Use recognition hints for domain-specific terms
   - Enable speaker separation for multi-speaker content

### Performance Optimization

1. **Batch Processing**
   - Process multiple files in sequence
   - Use appropriate timeouts
   - Monitor API rate limits

2. **Error Handling**
   - Implement retry logic for failed requests
   - Log errors for debugging
   - Provide user-friendly error messages

3. **Caching**
   - Cache frequently used TTS results
   - Store processed audio files appropriately
   - Implement proper cache invalidation

## Troubleshooting

### Common Issues

#### TTS Issues

1. **Text Too Long**
   ```
   Error: Text exceeds 5000 character limit
   Solution: Break text into smaller chunks
   ```

2. **Voice Not Available**
   ```
   Error: Selected voice not found
   Solution: Check voice code and try again
   ```

3. **Audio Quality Issues**
   ```
   Problem: Poor audio quality
   Solution: Use 24kHz voices for better quality
   ```

#### STT Issues

1. **Audio Format Not Supported**
   ```
   Error: Unsupported audio format
   Solution: Convert to supported format (PCM, OPUS, MP3, FLAC)
   ```

2. **Poor Recognition Accuracy**
   ```
   Problem: Low recognition accuracy
   Solutions:
   - Improve audio quality
   - Use recognition hints
   - Set correct language
   - Enable appropriate model
   ```

3. **Speaker Separation Issues**
   ```
   Problem: Speaker separation not working
   Solutions:
   - Ensure clear audio separation
   - Adjust speaker count settings
   - Check audio quality
   ```

### Performance Issues

1. **Slow Processing**
   - Check network connectivity
   - Verify API credentials
   - Monitor server response times

2. **Memory Issues**
   - Process smaller audio files
   - Use appropriate audio formats
   - Implement proper cleanup

3. **API Rate Limits**
   - Implement request throttling
   - Use batch processing
   - Monitor API usage

### Debugging Tips

1. **Check Plugin Configuration**
   - Verify API credentials are correctly entered
   - Ensure environment variables are set
   - Test with simple parameters first

2. **Test with Sample Data**
   - Use known good audio files
   - Test with simple text first
   - Verify API credentials

3. **Check Configuration**
   - Verify environment variables
   - Confirm API credentials
   - Test network connectivity

## API Reference

### Text-to-Speech API

#### Input Parameters
- **Text**: Enter the text you want to synthesize
- **Voice**: Select from the available voice options

#### Output
The plugin will return an audio file URL that you can download or play.

### Speech-to-Text API

#### Input Parameters
- **Audio File**: Upload your audio file
- **Audio Encoding**: Select the audio format
- **Language**: Choose the recognition language
- **Model**: Select the recognition model type

#### Output
The plugin will return the transcribed text from your audio file.

### Error Codes

| Code | Description | Solution |
|------|-------------|----------|
| 400 | Bad Request | Check input parameters |
| 401 | Unauthorized | Verify API credentials |
| 403 | Forbidden | Check permissions |
| 429 | Rate Limited | Implement throttling |
| 500 | Server Error | Retry later |

## Support

For additional support:

- **Documentation**: [Sber Salute Speech API Docs](https://developers.sber.ru/docs/ru/salutespeech/api/authentication)
- **GitHub**: [Plugin Repository](https://github.com/RaftDigiAI)
- **Issues**: Create an issue on GitHub for bugs or feature requests

## Changelog

### Version 1.0.0
- Initial release
- Text-to-speech functionality
- Speech-to-text functionality
- Multi-language support
- Speaker separation
- Customer satisfaction analysis
- Advanced audio processing features