from openvbs import main, runner

main.clear_vbs()

main.define_variable('counter', '1')
loop_body = 'MsgBox "Counter value: " & counter\ncounter = counter + 1'
main.do_while('counter <= 5', loop_body)

runner.execute_vbs()
