__plugin__ = {
    "name": "Template Generator",
    "version": "1.0",
    "author": "OpenVBS Core",
    "description": "Generates reusable VBScript templates"
}

def register(cli, plugin_manager):
    cli.register_command("template", generate_template)
    plugin_manager.register_function("generate_template", generate_template)

def generate_template(args):
    templates = {
        "open_browser": 'Set IE = CreateObject("InternetExplorer.Application")\nIE.Visible = True\nIE.Navigate "https://example.com"',
        "send_keys": 'Set WshShell = CreateObject("WScript.Shell")\nWshShell.SendKeys "Hello World"',
        "launch_app": 'Set WshShell = CreateObject("WScript.Shell")\nWshShell.Run "notepad.exe"'
    }

    if not args:
        print("📄 Available templates: open_browser, send_keys, launch_app")
        return

    key = args[0]
    if key in templates:
        print(f"📄 VBScript Template for '{key}':\n")
        print(templates[key])
    else:
        print(f"⚠️ Unknown template: {key}")
