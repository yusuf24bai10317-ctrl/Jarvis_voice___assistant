"""
Central configuration for the assistant.
"""

# --- Identity ---
ASSISTANT_NAME = "Jarvis"          # what it calls itself
WAKE_WORD = "hey jarvis"           # phrase that activates listening

# --- Speech settings ---
TTS_RATE = 175          # words per minute
TTS_VOLUME = 1.0        # 0.0 - 1.0
MIC_TIMEOUT = 5         # seconds to wait for speech to start
PHRASE_TIME_LIMIT = 10  # max seconds for a single command

# --- Local AI brain (Ollama) ---
# Ollama runs a free, local LLM on your own PC — no API key, no cost.
# Install from https://ollama.com, then run: ollama pull llama3.2
OLLAMA_URL = "http://localhost:11434/api/chat"
OLLAMA_MODEL = "llama3.2"   # small, fast, good enough for a voice assistant

