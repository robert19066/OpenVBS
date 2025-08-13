from openvbs import main, runner, VBSExpr

main.clear_vbs()
main.comment("Visual Backup Tool")



# 📦 Add folder picker function
main.write_raw('''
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
''')

# 🗂️ Pick source and destination folders
main.define_variable("source_folder", VBSExpr('BrowseForFolder("Select folder to back up")'))
main.define_variable("backup_root", VBSExpr('BrowseForFolder("Select backup destination")'))

# 🕒 Format timestamp
main.define_variable("currentDateTime", VBSExpr('Replace(Now, "/", "-")'))
main.define_variable("currentDateTime", VBSExpr('Replace(currentDateTime, ":", "-")'))
main.define_variable("currentDateTime", VBSExpr('Replace(currentDateTime, " ", "_")'))

# 📁 Define full backup folder path
main.define_variable("backup_folder", VBSExpr('backup_root & "\\Backup_" & currentDateTime'))

# 🔍 Check if folder already exists
main.define_variable("exists", VBSExpr('CreateObject("Scripting.FileSystemObject").FolderExists(backup_folder)'))

# ❓ Ask user if they want to overwrite
main.define_variable("overwrite", VBSExpr('MsgBox("Backup folder already exists. Overwrite?", vbYesNo, "Backup Exists")'))
main.define_variable("proceed", VBSExpr('(Not exists) Or (overwrite = vbYes)'))

# ⚡ Run robocopy if confirmed
main.if_else(
    "proceed",
    '''
cmd = "robocopy """ & source_folder & """ """ & backup_folder & """ /MIR /R:3 /W:5"
Set shell = CreateObject("WScript.Shell")
shell.Run cmd, 0, True
MsgBox "Backup completed successfully!", vbInformation, "Backup Status"
'''
)

# 🛑 Show cancel message
main.if_else(
    "Not proceed",
    'MsgBox "Backup canceled.", vbExclamation, "Canceled"'
)

runner.execute_vbs()
