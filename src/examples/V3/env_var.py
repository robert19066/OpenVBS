from openvbs import define_variable, set_env_var, message_prompt, VBSExpr, main, runner


define_variable("value", VBSExpr('InputBox("Enter a value for TEST_ENV:")'))
set_env_var("TEST_ENV", VBSExpr("value"))
define_variable("msg", VBSExpr('"Environment variable TEST_ENV set to: " & value'))
message_prompt(VBSExpr("msg"))
runner.execute_vbs()
main.clear_vbs()