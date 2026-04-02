---
title: Speech-to-Text API (Whisper)
emoji: 🎙️
colorFrom: blue
colorTo: purple
sdk: docker
app_port: 7860
pinned: false
---

# 🎙️ Speech-to-Text API

Backend for speech transcription using OpenAI Whisper Tiny.

## Endpoints

- `POST /transcribe` - Upload audio file → get transcription
- `GET /health` - Health check

## Supported Formats
WAV, MP3, M4A, OGG, WebM, FLAC

*Powered by Hugging Face Spaces + Docker*