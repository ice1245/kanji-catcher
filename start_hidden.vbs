Set WshShell = CreateObject("WScript.Shell")
WshShell.CurrentDirectory = "C:\Users\MOTOCLE-OFFICE-talha\PycharmProjects\kanji-catcher"
WshShell.Run "pythonw main.py", 0, False
