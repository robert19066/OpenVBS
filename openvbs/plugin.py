# openvbs/plugin.py
import os
import importlib.util
import inspect


PLUGIN_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'files', 'plugins'))

# openvbs/plugin.py

class PluginManager:
    def __init__(self, cli):
        self.cli = cli
        self.plugins = []
        self.extensions = {}
        self.metadata = {}
        self.functions = {}  # key → callable

    def register_function(self, name: str, func):
        self.functions[name] = func

    def get_function(self, name: str):
        return self.functions.get(name)

    def register_extension(self, event: str, func):
        if event not in self.extensions:
            self.extensions[event] = []
        self.extensions[event].append(func)

    def get_extensions(self, event: str):
        return self.extensions.get(event, [])

    def load_plugins(self):
        for file in os.listdir(PLUGIN_DIR):
            if file.endswith('.py'):
                path = os.path.join(PLUGIN_DIR, file)
                try:
                    spec = importlib.util.spec_from_file_location(file[:-3], path)
                    module = importlib.util.module_from_spec(spec)
                    spec.loader.exec_module(module)

                    if hasattr(module, 'register'):
                        module.register(self.cli, self)
                        self.plugins.append(file)

                    # Grab metadata if available
                    if hasattr(module, '__plugin__'):
                        self.metadata[file] = module.__plugin__

                    print(f"✓ Loaded plugin: {file}")
                except Exception as e:
                    print(f"❌ Failed to load {file}: {e}")
    
    def inject_functions_into_main(self):
        main_path = os.path.join(os.path.dirname(__file__), 'main.py')
        if not os.path.exists(main_path):
            print("⚠️ main.py not found.")
            return

        with open(main_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()

        start_idx = end_idx = None
        for i, line in enumerate(lines):
            if "# === PLUGIN FUNCTIONS START ===" in line:
                start_idx = i
            if "# === PLUGIN FUNCTIONS END ===" in line:
                end_idx = i

        if start_idx is None or end_idx is None or start_idx >= end_idx:
            print("⚠️ Insertion markers not found or invalid.")
            return

        # Collect full source code from plugin functions
        injected_code = []
        for name, func in self.functions.items():
            try:
                source = inspect.getsource(func)
                injected_code.append(source)
            except Exception as e:
                print(f"❌ Failed to get source for {name}: {e}")

        # Replace lines between markers
        lines[start_idx+1:end_idx] = [line if line.endswith('\n') else line + '\n' for line in injected_code]

        with open(main_path, 'w', encoding='utf-8') as f:
            f.writelines(lines)

        print("✅ Plugin functions injected into main.py")
    def uninject_plugin_functions(self):
        main_path = os.path.join(os.path.dirname(__file__), 'main.py')
        if not os.path.exists(main_path):
            print("⚠️ main.py not found.")
            return

        with open(main_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()

        start_idx = end_idx = None
        for i, line in enumerate(lines):
            if "# === PLUGIN FUNCTIONS START ===" in line:
                start_idx = i
            if "# === PLUGIN FUNCTIONS END ===" in line:
                end_idx = i

        if start_idx is None or end_idx is None or start_idx >= end_idx:
            print("⚠️ Insertion markers not found or invalid.")
            return

    # Clear lines between markers
        lines[start_idx+1:end_idx] = []

        with open(main_path, 'w', encoding='utf-8') as f:
            f.writelines(lines)

        print("🧹 Removed all plugin-injected functions from main.py")


