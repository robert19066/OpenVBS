# src/examples/V3/aiTest.py
import os
import tempfile
from openvbs import main, runner, ai
#the compiler will run twice
MODEL_NAME = "models/gemini-1.5-pro"  # use a valid model from your list

def _vbs_escape(s: str) -> str:
    return (s or "").replace('"', '""')

def build_prompt(user_text: str) -> str:
    return (
        "You are a friendly, concise assistant. Reply in one short sentence.\n\n"
        f"User: {user_text}\nAssistant:"
    )

if __name__ == "__main__":
    # Ensure your ai.py uses MODEL_NAME above, or pass it if your setup supports it
    ai.setup_ai()

    # Stage 1: Ask for input via VBScript and persist to a temp file
    tmp_path = os.path.join(tempfile.gettempdir(), "openvbs_user_input.txt")

    main.clear_vbs()

    # If your main.input_prompt supports naming the variable, use this:
    # main.input_prompt("What would you like to say to the AI?", var_name="USER_TEXT")

    # Otherwise it likely stores into a default variable; to be bulletproof,
    # just write the input box yourself (uncomment this block if needed):
    main.raw_vbs(r'''
Option Explicit
Dim USER_TEXT
USER_TEXT = InputBox("What would you like to say to the AI?", "Ask the bot")
If USER_TEXT = "" Then WScript.Quit 0

Dim fso, f
Set fso = CreateObject("Scripting.FileSystemObject")
Set f = fso.CreateTextFile("''' + tmp_path.replace('"', '""') + r'''", True)
f.Write USER_TEXT
f.Close
''')

    runner.execute_vbs()

    # Read the user input that VBScript saved
    user_text = ""
    if os.path.exists(tmp_path):
        with open(tmp_path, "r", encoding="utf-8") as f:
            user_text = f.read().strip()
        try:
            os.remove(tmp_path)
        except OSError:
            pass

    if not user_text:
        print("[OpenVBS] No input provided. Exiting.")
        raise SystemExit(0)

    # Stage 2: Call the AI with the captured input
    prompt = build_prompt(user_text)
    reply = ai.promptAI(prompt)  # ensure your ai.py uses a valid model name

    # Stage 3: Show the AI's reply in a MsgBox
    main.clear_vbs()
    main.raw_vbs(f'''
Option Explicit
MsgBox "{_vbs_escape(reply)}", 64, "Bot response"
''')

    runner.execute_vbs()
