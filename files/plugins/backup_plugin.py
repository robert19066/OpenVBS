__plugin__ = {
    "name": "Backup Utility",
    "version": "1.0",
    "author": "OpenVBS Core",
    "description": "Provides backup CLI and VBScript generation"
}

def register(cli, plugin_manager):
    cli.register_command("backup", run_backup)
    plugin_manager.register_extension("on_backup", backup_hook)
    plugin_manager.register_function("generate_backup_script", generate_backup_script)

def run_backup(args):
    print("🔄 Running backup...")

def backup_hook():
    print("🔄 Backup hook triggered")

def generate_backup_script():
    print("📝 Generating backup VBScript...")
