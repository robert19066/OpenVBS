__plugin__ = {
    "name": "Restore Utility",
    "version": "1.0",
    "author": "OpenVBS Core",
    "description": "Restores files from backup directories"
}

def register(cli, plugin_manager):
    cli.register_command("restore", run_restore)
    plugin_manager.register_extension("on_restore", restore_hook)
    plugin_manager.register_function("generate_restore_script", generate_restore_script)

def run_restore(args):
    print("♻️ Restoring files...")

def restore_hook():
    print("♻️ Restore hook triggered")

def generate_restore_script():
    print("📝 Generating restore VBScript...")
