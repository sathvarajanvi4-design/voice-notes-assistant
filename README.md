# Multilingual Voice Assistant

Ask a question by voice in English, Hindi or Gujarati and hear the answer.

**Live demo:** https://voice-notes-assistant-sbhzgq3opbbd8lmrd7tfah.streamlit.app

## How it works
1. Speech is converted to text (Google speech recognition)
2. Gemini API writes a short answer
3. gTTS reads the answer aloud

## Tools
Python, Streamlit, SpeechRecognition, Gemini API, gTTS

## Limitations
- Answers can be wrong
- Limited by the free API quota
- Don't share private information
