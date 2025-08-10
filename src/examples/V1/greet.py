from openvbs import main, runner

# Clear old output
main.clear_vbs()

# Define a function to capture input and show a message in VBScript
vbs_code = """
userName = InputBox("Please enter your name:", "Input Needed")
MsgBox "Welcome, " & userName & "!", 0, "Greeting"
"""

# Write the whole script
main.define_variable('userName', '""')  # optional initialization, can be skipped
main._write(vbs_code)  # assuming you expose _write or make a new function to write raw content

# Or you can write raw like this, if _write is not exposed:
with open(main.VBS_OUTPUT_PATH, 'w', encoding='utf-8') as f:
    f.write(vbs_code)

# Now run the VBScript
runner.execute_vbs()
