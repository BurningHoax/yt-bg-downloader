Set fso = CreateObject("Scripting.FileSystemObject")
dir = fso.GetParentFolderName(WScript.ScriptFullName)

Set shell = CreateObject("WScript.Shell")
shell.CurrentDirectory = dir
shell.Run "pythonw.exe app.py", 0, False

WScript.Sleep 1000
shell.Run "http://127.0.0.1:8765"