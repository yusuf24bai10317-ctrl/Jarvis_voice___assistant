' Launches Jarvis silently in the background (no console window popping up).
' Works from Windows Startup because it explicitly sets the working folder
' to wherever THIS script lives, instead of relying on Windows to guess it.

Set objShell = CreateObject("WScript.Shell")
Set fso = CreateObject("Scripting.FileSystemObject")

strScriptPath = WScript.ScriptFullName
strScriptDir = fso.GetParentFolderName(strScriptPath)

objShell.CurrentDirectory = strScriptDir
objShell.Run "pythonw.exe main.py", 0, False
