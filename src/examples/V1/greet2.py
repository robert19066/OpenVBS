from openvbs import main, runner

main.clear_vbs()

main.define_variable('userName', main.input_prompt("What's your name?", "Input Needed"))
main.message_prompt('Hello, " & userName & "! Welcome to OpenVBS.', 0, "Greeting")

runner.execute_vbs()
