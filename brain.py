"""
The 'brain': decides whether a command is a simple local action
(open app, tell time, set volume...) or needs the local LLM's reasoning
(open-ended questions, summarizing, writing, planning...).
Uses Ollama running on your own PC — free, no API key, no internet needed
for this part.
"""
import re
import requests
import config
import commands


class Brain:
    def __init__(self):
        self.history = []  # rolling conversation memory
        self.ollama_available = self._check_ollama()

    def _check_ollama(self):
        try:
            requests.get("http://localhost:11434", timeout=2)
            return True
        except requests.exceptions.ConnectionError:
            return False

    # ---------- Rule-based fast path ----------
    def try_local_command(self, text: str):
        t = text.lower().strip()

        m = re.search(r"open (.+)", t)
        if m:
            return commands.open_app(m.group(1))

        m = re.search(r"close (.+)", t)
        if m:
            return commands.close_app(m.group(1))

        if "what time" in t or "current time" in t:
            return commands.get_time()

        if "what's the date" in t or "today's date" in t or "what date" in t:
            return commands.get_date()

        m = re.search(r"search (?:the web for |for )?(.+)", t)
        if m:
            return commands.search_web(m.group(1))

        m = re.search(r"set volume to (\d+)", t)
        if m:
            return commands.set_volume(int(m.group(1)))

        m = re.search(r"find (?:the )?file (.+)", t)
        if m:
            return commands.find_file(m.group(1))

        if "lock" in t and ("pc" in t or "computer" in t or "screen" in t):
            return commands.lock_pc()

        if "shut down" in t or "shutdown" in t:
            confirm = "confirm" in t
            return commands.shutdown_pc(confirm=confirm)

        return None  # no local match, escalate to the LLM

    # ---------- Local LLM fallback for anything open-ended ----------
    def ask_llm(self, text: str) -> str:
        if not self.ollama_available:
            self.ollama_available = self._check_ollama()
        if not self.ollama_available:
            return ("Ollama isn't running, so I can only handle basic "
                    "commands right now. Start Ollama and make sure you've "
                    f"pulled the {config.OLLAMA_MODEL} model.")

        self.history.append({"role": "user", "content": text})
        self.history = self.history[-10:]  # keep it snappy

        system_prompt = {
            "role": "system",
            "content": (
                f"You are {config.ASSISTANT_NAME}, a helpful voice assistant "
                "running on the user's Windows PC. Keep answers short and "
                "conversational since they will be spoken aloud (2-4 "
                "sentences unless asked for detail)."
            ),
        }

        try:
            response = requests.post(
                config.OLLAMA_URL,
                json={
                    "model": config.OLLAMA_MODEL,
                    "messages": [system_prompt] + self.history,
                    "stream": False,
                },
                timeout=60,
            )
            response.raise_for_status()
            reply = response.json()["message"]["content"]
        except Exception as e:
            return f"I hit an error talking to the local model: {e}"

        self.history.append({"role": "assistant", "content": reply})
        return reply

    # ---------- Entry point ----------
    def process(self, text: str) -> str:
        local_result = self.try_local_command(text)
        if local_result is not None:
            return local_result
        return self.ask_llm(text)
