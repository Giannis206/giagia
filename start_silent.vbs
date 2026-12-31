Set fso = CreateObject("Scripting.FileSystemObject")
folder = fso.GetParentFolderName(WScript.ScriptFullName)
Set WshShell = CreateObject("WScript.Shell")
WshShell.CurrentDirectory = folder
' Run the same start script; window stays hidden. Errors are written by start.bat only when visible.
WshShell.Run "cmd /c """ & folder & "\start.bat""", 0, False
