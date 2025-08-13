# openvbs/cli.py


import importlib
import os
import requests
from openvbs.runner import NextLevelCLI
from openvbs.plugin import PluginManager

PLUGIN_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'files', 'plugins'))

def validate_plugin_file(path):
    try:
        spec = importlib.util.spec_from_file_location("temp_plugin", path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return hasattr(module, '__plugin__') and hasattr(module, 'register')
    except Exception:
        return False


def launch_cli():
    cli = NextLevelCLI()
    plugin_manager = PluginManager(cli)

    colors = cli.theme_manager.colors
    cli.print_animated_banner()

    print(f"\n{colors['secondary']}Welcome to OpenVBS Plugin Management Console(PMC) 🌟 V2")
    print(f"Type 'help' for commands, 'exit' to quit.\n")

    while True:
        try:
            cmd = input(f"{colors['primary']}PMC> {colors['text']}").strip()
            if not cmd:
                continue

            cmd_name, *args = cmd.split()

            if cmd_name == 'exit':
                print(f"{colors['success']}Goodbye! 👋")
                break
            elif cmd_name == 'help':
                print_help()
            elif cmd_name == 'plugin':
                handle_plugin_command(args, plugin_manager)
            elif cmd_name == 'hook':
                run_hook(args, plugin_manager)
            elif cmd_name in cli.commands:
                cli.commands[cmd_name](args)
            else:
                print(f"{colors['error']}Unknown command: {cmd_name}")
        except KeyboardInterrupt:
            print(f"\n{colors['warning']}Use 'exit' to quit.")
        except Exception as e:
            print(f"{colors['error']}Error: {e}")

def print_help():
    help_text = """
🔧 Available Commands:
─────────────────────
  help               - Show this help message
  exit               - Quit the CLI
  plugin load        - Load all plugins
  plugin list        - Show loaded plugins
  plugin install <url> - Install plugin from URL(WARNING,IT MAY NOT INSTALL THE FILE WITH .PY)
  plugin remove <name> - Remove plugin by filename
  plugin info <name>   - Show plugin comments
  hook <name>        - Run extension hook manually
  plugin include     - Write plugin functions into main.py
  plugin incinerate  - Remove plugin functions from main.py


📦 Plugins can add their own commands and hooks dynamically!
"""
    print(help_text)

def handle_plugin_command(args, plugin_manager):
    if not args:
        print("Usage: plugin [list|load|install|remove|info] ...")
        return

    subcmd = args[0]
    if subcmd == "load":
        plugin_manager.load_plugins()
    elif subcmd == "list":
        print("🔌 Loaded Plugins:")
        for plugin in plugin_manager.plugins:
            print(f"  • {plugin}")
    elif subcmd == "install" and len(args) > 1:
        url = args[1]
        install_plugin_from_url(url)
    elif subcmd == "remove" and len(args) > 1:
        name = args[1]
        remove_plugin(name)
    elif subcmd == "info" and len(args) > 1:
        show_plugin_info(args[1], plugin_manager)
    elif subcmd == 'include':
        plugin_manager.inject_functions_into_main()
    elif subcmd == "incinerate":
        plugin_manager.uninject_plugin_functions()
    else:
        print("Invalid plugin command.")

def run_hook(args, plugin_manager):
    if not args:
        print("Usage: hook <hook_name>")
        return
    hook_name = args[0]
    hooks = plugin_manager.get_extensions(hook_name)
    if not hooks:
        print(f"⚠️ No hooks registered for: {hook_name}")
        return
    print(f"🔧 Running hook: {hook_name}")
    for func in hooks:
        try:
            func()
        except Exception as e:
            print(f"❌ Error in hook: {e}")

def install_plugin_from_url(url):
    try:
        # Extract and sanitize filename
        name = url.split('/')[-1]
        if not name.endswith('.py'):
            name += '.py'
        path = os.path.join(PLUGIN_DIR, name)

        # Fetch plugin content
        response = requests.get(url)
        response.raise_for_status()

        # Save plugin file
        with open(path, 'w', encoding='utf-8') as f:
            f.write(response.text)

        print(f"✅ Installed plugin: {name}")

        # Optional: Validate plugin structure
        if not validate_plugin_file(path):
            print(f"⚠️ Warning: {name} may not be a valid plugin (missing __plugin__ or register())")

    except Exception as e:
        print(f"❌ Failed to install plugin: {e}")

def remove_plugin(name):
    path = os.path.join(PLUGIN_DIR, name)
    if os.path.exists(path):
        os.remove(path)
        print(f"🗑️ Removed plugin: {name}")
    else:
        print(f"⚠️ Plugin not found: {name}")

def show_plugin_info(name, plugin_manager):
    path = os.path.join(PLUGIN_DIR, name)
    if not os.path.exists(path):
        print(f"⚠️ Plugin not found: {name}")
        return

    metadata = plugin_manager.metadata.get(name)
    if metadata:
        print(f"📄 Metadata for {name}:")
        for key, value in metadata.items():
            print(f"  {key.capitalize()}: {value}")
    else:
        print("⚠️ No metadata found. Showing comments:")
        with open(path, 'r', encoding='utf-8') as f:
            for line in f:
                if line.strip().startswith("#"):
                    print(line.strip())

if __name__ == "__main__":
    launch_cli()
