from openvbs import main

main.define_variable("x", 42)
main.message_prompt("Hello from a module!")

main.export()  # Save this as module #0
