"""
Entry point. Run with:  python main.py

Flow:
  1. GUI opens showing the orb (idle, blue).
  2. Background thread listens for the wake word.
  3. Once heard, listens for a command, sends it to the brain,
     speaks + shows the response, then goes back to listening
     for the wake word.
"""
import threading
import config
from speech_engine import SpeechEngine
from brain import Brain
from gui import run_gui


def voice_loop(signals):
    def on_state_change(state):
        signals.state_changed.emit(state)

    engine = SpeechEngine(on_state_change=on_state_change)
    brain = Brain()

    def loop():
        engine.speak(f"{config.ASSISTANT_NAME} online.")
        while True:
            heard_wake_word = engine.listen_for_wake_word()
            if not heard_wake_word:
                continue

            signals.transcript_changed.emit("...")
            command_text = engine.listen_for_command()
            if not command_text:
                engine.speak("I didn't catch that.")
                continue

            signals.transcript_changed.emit(f"You: {command_text}")
            signals.state_changed.emit("thinking")

            reply = brain.process(command_text)

            signals.transcript_changed.emit(reply)
            engine.speak(reply)

    threading.Thread(target=loop, daemon=True).start()


if __name__ == "__main__":
    run_gui(voice_loop)
