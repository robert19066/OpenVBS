__plugin__ = {
    "name": "Logger",
    "version": "1.0",
    "author": "OpenVBS Core",
    "description": "Tracks CLI usage and plugin events"
}

log_file = "files/logs/plugin_log.txt"

def register(cli, plugin_manager):
    cli.register_command("log", handle_log)
    plugin_manager.register_extension("on_shutdown", log_shutdown)

def handle_log(args):
    if not args:
        print("📜 Usage: log [view|clear]")
        return
    cmd = args[0]
    if cmd == "view":
        try:
            with open(log_file, 'r') as f:
                print(f.read())
        except FileNotFoundError:
            print("📜 No logs found.")
    elif cmd == "clear":
        open(log_file, 'w').close()
        print("🧹 Logs cleared.")
    else:
        print("⚠️ Unknown log command.")

def log_shutdown():
    with open(log_file, 'a') as f:
        f.write("Shutdown event triggered\n")
