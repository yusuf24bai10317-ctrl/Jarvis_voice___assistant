"""
Handles listening (speech-to-text) and speaking (text-to-speech).
"""
import speech_recognition as sr
import pyttsx3
import config


class SpeechEngine:
    def __init__(self, on_state_change=None):
        self.recognizer = sr.Recognizer()
        self.recognizer.energy_threshold = 300
        self.recognizer.dynamic_energy_threshold = True
        self.microphone = sr.Microphone()

        self.tts = pyttsx3.init()
        self.tts.setProperty("rate", config.TTS_RATE)
        self.tts.setProperty("volume", config.TTS_VOLUME)

        # optional callback(state: "idle"|"listening"|"speaking"|"thinking")
        # used by the GUI to animate the orb
        self.on_state_change = on_state_change

        with self.microphone as source:
            self.recognizer.adjust_for_ambient_noise(source, duration=1)

    def _set_state(self, state):
        if self.on_state_change:
            self.on_state_change(state)

    def listen_for_wake_word(self):
        """Blocks until the wake word is heard. Returns True when detected."""
        with self.microphone as source:
            try:
                audio = self.recognizer.listen(
                    source, timeout=None, phrase_time_limit=4
                )
                text = self.recognizer.recognize_google(audio).lower()
                return config.WAKE_WORD in text
            except (sr.UnknownValueError, sr.WaitTimeoutError):
                return False
            except sr.RequestError:
                return False

    def listen_for_command(self):
        """Listens for a single command and returns the transcribed text (or None)."""
        self._set_state("listening")
        with self.microphone as source:
            try:
                audio = self.recognizer.listen(
                    source,
                    timeout=config.MIC_TIMEOUT,
                    phrase_time_limit=config.PHRASE_TIME_LIMIT,
                )
            except sr.WaitTimeoutError:
                self._set_state("idle")
                return None

        try:
            text = self.recognizer.recognize_google(audio)
            return text
        except (sr.UnknownValueError, sr.RequestError):
            return None
        finally:
            self._set_state("idle")

    def speak(self, text):
        self._set_state("speaking")
        self.tts.say(text)
        self.tts.runAndWait()
        self._set_state("idle")
