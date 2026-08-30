"""
Concrete actions the assistant can perform on a Windows machine.
Each function returns a string that gets spoken back to the user.
"""
import os
import subprocess
import webbrowser
import datetime
import glob

# Common apps -> Windows executable/registered name
APP_MAP = {
    "chrome": "chrome",
    "notepad": "notepad",
    "calculator": "calc",
    "word": "winword",
    "excel": "excel",
    "spotify": "spotify",
    "vscode": "code",
    "file explorer": "explorer",
    "settings": "ms-settings:",
    "task manager": "taskmgr",
}


def open_app(app_name: str) -> str:
    app_name = app_name.lower().strip()
    target = APP_MAP.get(app_name, app_name)
    try:
        os.system(f"start {target}")
        return f"Opening {app_name}."
    except Exception as e:
        return f"I couldn't open {app_name}: {e}"


def close_app(app_name: str) -> str:
    try:
        subprocess.run(["taskkill", "/IM", f"{app_name}.exe", "/F"],
                        capture_output=True)
        return f"Closed {app_name}."
    except Exception as e:
        return f"Couldn't close {app_name}: {e}"


def search_web(query: str) -> str:
    url = f"https://www.google.com/search?q={query.replace(' ', '+')}"
    webbrowser.open(url)
    return f"Here's what I found for {query}."


def get_time() -> str:
    now = datetime.datetime.now().strftime("%I:%M %p")
    return f"It's {now}."


def get_date() -> str:
    today = datetime.datetime.now().strftime("%A, %B %d, %Y")
    return f"Today is {today}."


def set_volume(level: int) -> str:
    """level: 0-100. Requires pycaw."""
    try:
        from ctypes import cast, POINTER
        from comtypes import CLSCTX_ALL
        from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume

        devices = AudioUtilities.GetSpeakers()
        interface = devices.Activate(
            IAudioEndpointVolume._iid_, CLSCTX_ALL, None
        )
        volume = cast(interface, POINTER(IAudioEndpointVolume))
        volume.SetMasterVolumeLevelScalar(max(0, min(level, 100)) / 100, None)
        return f"Volume set to {level} percent."
    except Exception as e:
        return f"Couldn't change volume: {e}"


def find_file(filename: str, search_root: str = os.path.expanduser("~")) -> str:
    matches = glob.glob(f"{search_root}/**/*{filename}*", recursive=True)
    if not matches:
        return f"I couldn't find anything matching {filename}."
    top = matches[:5]
    return "I found: " + "; ".join(os.path.basename(m) for m in top)


def lock_pc() -> str:
    os.system("rundll32.exe user32.dll,LockWorkStation")
    return "Locking your PC."


def shutdown_pc(confirm: bool = False) -> str:
    if not confirm:
        return "Say 'confirm shutdown' if you really want to shut down."
    os.system("shutdown /s /t 5")
    return "Shutting down in 5 seconds."
