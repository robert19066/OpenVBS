from openvbs import main, runner

main.clear_vbs()

function_body = """
Square = x * x
"""
main.define_function('Square', ['x'], function_body)

main.define_variable('num', main.input_prompt("Enter a number to square:", "Square Function"))
main.if_else('IsNumeric(num)',
             'result = Square(CInt(num))\nMsgBox "Square of " & num & " is " & result',
             'MsgBox "Invalid number!"')

runner.execute_vbs()
