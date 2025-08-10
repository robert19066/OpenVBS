from openvbs import main, runner

main.clear_vbs()

main.define_variable('inputValue', main.input_prompt("Enter a number:", "Number Check"))

true_branch = 'MsgBox "You entered a valid number: " & inputValue'
false_branch = 'MsgBox "That\'s not a valid number!"'
main.if_else('IsNumeric(inputValue)', true_branch, false_branch)

runner.execute_vbs()
