# Jarvis — Free Voice Assistant for Windows

A voice-controlled desktop assistant with a dark, animated orb interface.
Say "Hey Jarvis", give a command, and it either runs it locally (open apps,
check time, search the web, control volume) or asks a **free local AI model**
(via Ollama) for anything open-ended. No API key, no subscription, no cost —
everything runs on your own PC.

## 1. Install Python

Download Python 3.10+ from https://python.org/downloads — **during install,
check "Add Python to PATH"**.

Verify in Command Prompt:
```
python --version
```

## 2. Install PyAudio

```
pip install pyaudio
```
PyAudio ships precompiled Windows wheels on PyPI, so this should just work.

## 3. Install Ollama (the free local AI)

1. Download and install Ollama from https://ollama.com (Windows installer).
2. Open Command Prompt and pull a small, fast model:
   ```
   ollama pull llama3.2
   ```
   This downloads a ~2GB model that runs entirely on your PC. First run takes
   a few minutes to download; after that it's instant and completely free.
3. Ollama runs a background service automatically after install — you don't
   need to manually start anything. You can test it with:
   ```
   ollama run llama3.2
   ```
   Type a message, confirm you get a reply, then type `/bye` to exit.

## 4. Download this project and install the rest of the dependencies

Unzip the project folder, then inside it run:
```
pip install -r requirements.txt
```

## 5. Run it

```
python main.py
```

A window opens with a glowing orb. Say **"Hey Jarvis"**, wait for it to turn
cyan (listening), then speak your command.

## Things you can say out of the box

| Say | It does |
|---|---|
| "Hey Jarvis" → "open chrome" | Opens Chrome |
| "Hey Jarvis" → "what time is it" | Tells you the time |
| "Hey Jarvis" → "search for weather in Bhopal" | Opens a Google search |
| "Hey Jarvis" → "set volume to 40" | Sets system volume |
| "Hey Jarvis" → "find the file resume" | Searches your user folder |
| "Hey Jarvis" → "lock my pc" | Locks the screen |
| "Hey Jarvis" → "explain quantum computing simply" | Routed to the local AI (Ollama) |

## Project structure

```
jarvis_assistant/
├── main.py            # entry point — starts GUI + voice loop
├── gui.py              # PyQt5 animated orb interface
├── speech_engine.py    # microphone input (STT) + voice output (TTS)
├── brain.py             # decides: local command vs local AI (Ollama)
├── commands.py          # actual Windows actions (open app, volume, etc.)
├── config.py             # settings (wake word, assistant name, model)
└── requirements.txt
```

## Extending it

- **Add a new local command**: add a function in `commands.py`, then a regex
  match for it in `brain.py`'s `try_local_command`.
- **Change the wake word**: edit `WAKE_WORD` in `config.py`.
- **Use a smarter (but slower) local model**: swap `OLLAMA_MODEL` in
  `config.py` — try `ollama pull llama3.1:8b` or `ollama pull mistral` for
  better answers if your PC has a decent GPU/CPU.
- **Change the assistant's voice**: `pyttsx3` uses your installed Windows
  voices. List them with:
  ```python
  import pyttsx3
  engine = pyttsx3.init()
  for v in engine.getProperty('voices'):
      print(v.id, v.name)
  ```
  then set the voice by ID in `speech_engine.py`.

## Troubleshooting

- **"ModuleNotFoundError: No module named 'aifc'"** → You're on Python 3.13,
  which removed this module from the standard library, but `speech_recognition`
  still needs it. Fix: `pip install standard-aifc audioop-lts` (already
  included in requirements.txt if you reinstall from scratch).
- **"ModuleNotFoundError: No module named 'distutils'"** → Python 3.12+
  removed this too. Fix: `pip install setuptools` (restores a compatible
  shim). Already included in requirements.txt if you reinstall from scratch.
- **"NameError: name '_compointer_base' is not defined"** (during pyttsx3 /
  text-to-speech startup) → your `comtypes` version is too old for Python
  3.13. Fix: `pip install --upgrade comtypes`.
- **"No module named pyaudio"** → run `pip install pyaudio`. Avoid `pipwin` —
  it's unmaintained and errors out on modern Python versions.
- **"Ollama isn't running" message** → make sure Ollama is installed and you
  ran `ollama pull llama3.2` at least once. Ollama's background service
  should start automatically on Windows startup after install; if not, just
  open the Ollama app from the Start menu.
- **Mic not picked up** → check Windows Settings → Privacy → Microphone →
  allow desktop apps to access it.
- **Local AI answers are slow** → normal on CPU-only machines, especially the
  first response. A GPU speeds this up a lot. You can also try a smaller
  model like `ollama pull llama3.2:1b`.
- **Recognition is inaccurate** → try in a quieter room; the free Google
  recognizer used here needs internet and works best with clear speech.
- **Nothing happens when you speak** → the app is always listening for the
  wake word first; make sure you say "Hey Jarvis" clearly before your command.

## Running it automatically (so you don't have to launch it every time)

The Startup folder method can be unreliable — Windows sometimes delays or
skips it. **Task Scheduler is more dependable** and lets us see errors if
something goes wrong, so use this instead:

1. Press `Win + R`, type `taskschd.msc`, press Enter to open Task Scheduler.
2. In the right-hand panel, click **Create Task...** (not "Create Basic Task").
3. **General tab:**
   - Name: `Jarvis Assistant`
   - Select **"Run only when user is logged on"**
   - Check **"Run with highest privileges"**
4. **Triggers tab** → **New...**
   - Begin the task: **At log on**
   - Specific user: your account (leave as default)
   - Click OK
5. **Actions tab** → **New...**
   - Action: **Start a program**
   - Program/script: browse to `start_jarvis_logged.bat` inside your
     jarvis_assistant folder
   - Start in (optional): paste the full path to your jarvis_assistant
     folder (e.g. `C:\JARVIS\jarvis_assistant`)
   - Click OK
6. Click **OK** to save the task. Windows may ask for your password — enter
   it if prompted.
7. Test it immediately without rebooting: find "Jarvis Assistant" in the
   Task Scheduler Library list, right-click it → **Run**. The terminal
   window should appear within a few seconds.
8. If it works, restart your PC to confirm it also launches on a real login.

**If it still doesn't appear:** open `jarvis_log.txt` (created automatically
in your jarvis_assistant folder after the first run attempt) — it will
contain the actual Python error, if any, which we can debug from there.

`start_jarvis.vbs` (the Startup-folder version) still works too if you'd
rather use that — but Task Scheduler is the more reliable option if it kept
failing silently.
