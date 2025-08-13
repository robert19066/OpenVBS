
' Visual Backup Tool

Function BrowseForFolder(prompt)
    Dim shell, folder
    Set shell = CreateObject("Shell.Application")
    Set folder = shell.BrowseForFolder(0, prompt, 0, 0)
    If Not folder Is Nothing Then
        BrowseForFolder = folder.Items().Item().Path
    Else
        BrowseForFolder = ""
    End If
End Function

source_folder = BrowseForFolder("Select folder to back up")

backup_root = BrowseForFolder("Select backup destination")

currentDateTime = Replace(Now, "/", "-")

currentDateTime = Replace(currentDateTime, ":", "-")

currentDateTime = Replace(currentDateTime, " ", "_")

backup_folder = backup_root & "\Backup_" & currentDateTime

exists = CreateObject("Scripting.FileSystemObject").FolderExists(backup_folder)

overwrite = MsgBox("Backup folder already exists. Overwrite?", vbYesNo, "Backup Exists")

proceed = (Not exists) Or (overwrite = vbYes)

If proceed Then

cmd = "robocopy """ & source_folder & """ """ & backup_folder & """ /MIR /R:3 /W:5"
Set shell = CreateObject("WScript.Shell")
shell.Run cmd, 0, True
MsgBox "Backup completed successfully!", vbInformation, "Backup Status"

End If
If Not proceed Then
MsgBox "Backup canceled.", vbExclamation, "Canceled"
End If
