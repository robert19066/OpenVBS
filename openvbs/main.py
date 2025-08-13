import os
from openvbs import runner
import uuid
import json
import base64
import hashlib

from openvbs.runner import NextLevelCLI
from openvbs.plugin import PluginManager

cli = NextLevelCLI()
plugin_manager = PluginManager(cli)
plugin_manager.load_plugins()

# Call injected function
func = plugin_manager.get_function("generate_backup_script")
if func:
    func()
else:
    print("⚠️ No plugin function named 'generate_backup_script'")


class VBSExpr:
    def __init__(self, code):
        self.code = code

    def __str__(self):
        return self.code


# ===== PATHS =====
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
VBS_OUTPUT_PATH = os.path.join(BASE_DIR, 'files', 'windows', 'output.vbs')
MODULES_DIR = os.path.join(BASE_DIR, 'files', 'modules')
CONFIG_PATH = os.path.join(BASE_DIR, 'files', 'config.json')
SNIPPETS_DIR = os.path.join(BASE_DIR, 'files', 'snippets')

os.makedirs(MODULES_DIR, exist_ok=True)
os.makedirs(SNIPPETS_DIR, exist_ok=True)
os.makedirs(os.path.dirname(CONFIG_PATH), exist_ok=True)

# ===== INTERNAL HELPERS =====
def _write(content, mode='a'):
    os.makedirs(os.path.dirname(VBS_OUTPUT_PATH), exist_ok=True)
    with open(VBS_OUTPUT_PATH, mode, encoding='utf-8') as file:
        file.write(content + "\n")

def _read_vbs():
    if not os.path.exists(VBS_OUTPUT_PATH):
        return ""
    with open(VBS_OUTPUT_PATH, 'r', encoding='utf-8') as file:
        return file.read()

def _escape_string(text):
    """Escape quotes in VBS strings"""
    return str(text).replace('"', '""')

def _format_value(value):
    """Format Python values for VBS"""
    if isinstance(value, str):
        return f'"{_escape_string(value)}"'
    elif isinstance(value, bool):
        return "True" if value else "False"
    elif value is None:
        return "Null"
    else:
        return str(value)

def _generate_unique_name(prefix="var"):
    """Generate unique variable name"""
    return f"{prefix}_{uuid.uuid4().hex[:8]}"


# === PLUGIN FUNCTIONS START ===
def generate_backup_script():
    print("📝 Generating backup VBScript...")
def generate_diagnostics_script():
    print("📝 Generating diagnostics VBScript...")
def generate_restore_script():
    print("📝 Generating restore VBScript...")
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
# === PLUGIN FUNCTIONS END ===




# ===== MODULE FUNCTIONS =====

def export(name=None): #please fix my indentation plsss
    """Save current VBS code as a module file."""
    content = _read_vbs().strip()
    if not content:
        print("[OpenVBS] No VBS code to export.")
        return

    if name is None:
        name = f"module_{len(os.listdir(MODULES_DIR))}.vbs"

    module_path = os.path.join(MODULES_DIR, name)
    with open(module_path, 'w', encoding='utf-8') as f:
        f.write(content)

    print(f"[OpenVBS] Exported module '{name}' ({len(content.splitlines())} lines)")

def get(name):
    """Append a module's code into the current VBS output."""
    module_path = os.path.join(MODULES_DIR, name)
    if not os.path.exists(module_path):
        print(f"[OpenVBS] Module '{name}' not found.")
        return

    with open(module_path, 'r', encoding='utf-8') as f:
        _write(f.read().strip())

    print(f"[OpenVBS] Imported module '{name}'")

def clear_modules():
    """Delete all stored modules."""
    for file in os.listdir(MODULES_DIR):
        os.remove(os.path.join(MODULES_DIR, file))
    print("[OpenVBS] Cleared all modules.")

# ===== CONFIGURATION SYSTEM =====
def load_config(config_file=None):
    """Load configuration from JSON file."""
    file_path = config_file or CONFIG_PATH
    if os.path.exists(file_path):
        with open(file_path, 'r') as f:
            return json.load(f)
    return {}

def save_config(config_dict, config_file=None):
    """Save configuration to JSON file."""
    file_path = config_file or CONFIG_PATH
    with open(file_path, 'w') as f:
        json.dump(config_dict, f, indent=2)

def get_setting(key, default=None):
    """Get a configuration setting."""
    config = load_config()
    return config.get(key, default)

def set_setting(key, value):
    """Set a configuration setting."""
    config = load_config()
    config[key] = value
    save_config(config)

# ===== CORE FUNCTIONS =====
def clear_vbs():
    _write("", mode='w')

def clean_compile():
    print("[OpenVBS] Clearing previous VBS output.")
    clear_vbs()
    runner.execute_vbs()

def comment(text):
    """Add a comment to the VBS code."""
    _write(f"' {text}")

def code_block(label, code):
    """Add a labeled code block for organization."""
    _write(f"' === {label} ===")
    _write(code)
    _write(f"' === End {label} ===")

def raw_vbs(code):
    """Insert raw VBScript code directly."""
    _write(code)

def multiline_comment(text):
    """Add multiline comment."""
    lines = text.strip().split('\n')
    for line in lines:
        _write(f"' {line}")

# ===== VARIABLES =====
def define_variable(name, value):
    if isinstance(value, VBSExpr):
        _write(f'{name} = {value.code}\n')
    else:
        _write(f'{name} = "{_escape_string(str(value))}"\n')

def const_variable(name, value):
    _write(f'Const {name} = {_format_value(value)}')

def dim_variable(name, size=None):
    """Declare a variable with optional array size."""
    if size is not None:
        _write(f'Dim {name}({size})')
    else:
        _write(f'Dim {name}')

def redim_array(name, new_size, preserve=False):
    """Redimension an array."""
    preserve_keyword = "Preserve " if preserve else ""
    _write(f'ReDim {preserve_keyword}{name}({new_size})')

def public_variable(name, value=None):
    """Declare public variable."""
    if value is not None:
        _write(f'Public {name}')
        _write(f'{name} = {_format_value(value)}')
    else:
        _write(f'Public {name}')

def private_variable(name, value=None):
    """Declare private variable."""
    if value is not None:
        _write(f'Private {name}')
        _write(f'{name} = {_format_value(value)}')
    else:
        _write(f'Private {name}')

# ===== ARRAYS AND COLLECTIONS =====
def define_array(name, size_or_items):
    """Define an array with size or initial items."""
    if isinstance(size_or_items, (list, tuple)):
        items = ', '.join(_format_value(item) for item in size_or_items)
        _write(f'Dim {name}')
        _write(f'{name} = Array({items})')
    else:
        _write(f'Dim {name}({size_or_items})')

def array_push(array_name, item):
    """Add item to the end of an array."""
    _write(f'ReDim Preserve {array_name}(UBound({array_name}) + 1)')
    _write(f'{array_name}(UBound({array_name})) = {_format_value(item)}')

def array_length(array_name):
    """Get array length."""
    _write(f'UBound({array_name}) + 1')

def array_sort(array_name, ascending=True):
    """Sort an array using bubble sort."""
    order = ">" if ascending else "<"
    _write(f'For i = 0 To UBound({array_name}) - 1')
    _write(f'    For j = i + 1 To UBound({array_name})')
    _write(f'        If {array_name}(i) {order} {array_name}(j) Then')
    _write(f'            temp = {array_name}(i)')
    _write(f'            {array_name}(i) = {array_name}(j)')
    _write(f'            {array_name}(j) = temp')
    _write('        End If')
    _write('    Next')
    _write('Next')

def array_join(array_name, delimiter=","):
    """Join array elements into string."""
    _write(f'Join({array_name}, {_format_value(delimiter)})')

def array_filter(array_name, filter_value, include=True):
    """Filter array elements."""
    include_flag = "True" if include else "False"
    _write(f'Filter({array_name}, {_format_value(filter_value)}, {include_flag})')

def create_dictionary():
    """Create a dictionary object."""
    _write('Set dict = CreateObject("Scripting.Dictionary")')

def dict_add(dict_name, key, value):
    """Add item to dictionary."""
    _write(f'{dict_name}.Add {_format_value(key)}, {_format_value(value)}')

def dict_exists(dict_name, key):
    """Check if key exists in dictionary."""
    _write(f'{dict_name}.Exists({_format_value(key)})')

def dict_remove(dict_name, key):
    """Remove item from dictionary."""
    _write(f'{dict_name}.Remove({_format_value(key)})')

def dict_keys(dict_name):
    """Get all dictionary keys."""
    _write(f'{dict_name}.Keys')

def dict_items(dict_name):
    """Get all dictionary items."""
    _write(f'{dict_name}.Items')

def write_raw(code):
    """Write raw code without formatting."""
    _write(code)

# ===== LOOPS =====
def do_while(condition, body, until=False):
    loop_type = "Until" if until else "While"
    _write(f'Do {loop_type} {condition}')
    _write(body)
    _write("Loop")

def do_loop(body, condition=None, until=False):
    """Do...Loop with optional exit condition."""
    _write('Do')
    _write(body)
    if condition:
        loop_type = "Until" if until else "While"
        _write(f'Loop {loop_type} {condition}')
    else:
        _write('Loop')

def for_loop(variable, start, end, step=1, body=""):
    """Create a for loop."""
    step_clause = f" Step {step}" if step != 1 else ""
    _write(f'For {variable} = {start} To {end}{step_clause}')
    if body:
        _write(body)
    _write("Next")

def for_each(variable, collection, body=""):
    """Create a for each loop."""
    _write(f'For Each {variable} In {collection}')
    if body:
        _write(body)
    _write("Next")

def while_loop(condition, body):
    """Create a while loop."""
    _write(f'While {condition}')
    _write(body)
    _write('Wend')

def loop_exit():
    """Exit current loop."""
    _write('Exit For')

def loop_continue():
    """Continue to next iteration (simulate with goto)."""
    label = _generate_unique_name("continue")
    _write(f'GoTo {label}')
    _write(f'{label}:')

# ===== DECISIONS =====
def if_else(condition, true_content, false_content=""):
    _write(f'If {condition} Then')
    _write(true_content)
    if false_content:
        _write("Else")
        _write(false_content)
    _write("End If")

def if_then_else_inline(condition, true_value, false_value):
    """Inline if-then-else expression."""
    _write(f'IIf({condition}, {_format_value(true_value)}, {_format_value(false_value)})')

def select_case(variable, cases):
    """Create a Select Case statement."""
    _write(f'Select Case {variable}')
    for value, code in cases.items():
        if value == "default":
            _write("Case Else")
        else:
            _write(f'Case {_format_value(value)}')
        _write(f'    {code}')
    _write("End Select")

def switch_case(variable, *cases):
    """Alternative switch-case syntax."""
    _write(f'Select Case {variable}')
    for i in range(0, len(cases), 2):
        if i + 1 < len(cases):
            case_value = cases[i]
            case_code = cases[i + 1]
            if case_value == "default":
                _write("Case Else")
            else:
                _write(f'Case {_format_value(case_value)}')
            _write(f'    {case_code}')
    _write("End Select")

# ===== ERROR HANDLING =====
def on_error_resume_next():
    """Enable error handling - continue on error."""
    _write("On Error Resume Next")

def on_error_goto_zero():
    """Disable error handling."""
    _write("On Error Goto 0")

def error_handling(try_block, catch_block):
    """Try/catch style error handling."""
    _write("On Error Resume Next")
    _write(try_block)
    _write("If Err.Number <> 0 Then")
    _write(f"    {catch_block}")
    _write("    Err.Clear")
    _write("End If")
    _write("On Error Goto 0")

def throw_error(error_number, description="Custom error"):
    """Raise a custom error."""
    _write(f'Err.Raise {error_number}, , {_format_value(description)}')

def clear_error():
    """Clear current error."""
    _write('Err.Clear')

def get_error_info():
    """Get error information."""
    _write('errorNumber = Err.Number')
    _write('errorDescription = Err.Description')
    _write('errorSource = Err.Source')

# ===== EVENTS =====
def on_event(event_name, content):
    _write(f'On {event_name}')
    _write(content)
    _write("End On")

# ===== FUNCTIONS =====
def define_function(name, parameters, body, return_value=None):
    params = ', '.join(parameters) if parameters else ""
    _write(f'Function {name}({params})')
    _write(body)
    if return_value:
        _write(f'    {name} = {_format_value(return_value)}')
    _write("End Function")

def define_subroutine(name, parameters, body):
    """Define a subroutine (procedure)."""
    params = ', '.join(parameters) if parameters else ""
    _write(f'Sub {name}({params})')
    _write(body)
    _write("End Sub")

def call_function(name, *args):
    """Call a function with arguments."""
    if args:
        args_str = ', '.join(_format_value(arg) for arg in args)
        _write(f'{name}({args_str})')
    else:
        _write(f'{name}()')

def call_subroutine(name, *args):
    """Call a subroutine."""
    if args:
        args_str = ', '.join(_format_value(arg) for arg in args)
        _write(f'Call {name}({args_str})')
    else:
        _write(f'Call {name}')

def return_from_function(value=None):
    """Return from function early."""
    if value:
        _write(f'Exit Function')
    else:
        _write('Exit Function')

def return_from_sub():
    """Return from subroutine early."""
    _write('Exit Sub')

def byref_parameter(name):
    """Create ByRef parameter."""
    return f'ByRef {name}'

def byval_parameter(name):
    """Create ByVal parameter."""
    return f'ByVal {name}'

# ===== ADVANCED FUNCTION FEATURES =====
def lambda_function(parameters, expression):
    """Create lambda-like function."""
    func_name = _generate_unique_name("lambda")
    params = ', '.join(parameters) if parameters else ""
    _write(f'Function {func_name}({params})')
    _write(f'    {func_name} = {expression}')
    _write('End Function')
    return func_name

def recursive_function(name, parameters, base_case, recursive_case):
    """Create recursive function template."""
    params = ', '.join(parameters) if parameters else ""
    _write(f'Function {name}({params})')
    _write(f'If {base_case} Then')
    _write(f'    {name} = [BASE_RESULT]')
    _write('Else')
    _write(f'    {name} = {recursive_case}')
    _write('End If')
    _write('End Function')

# ===== MESSAGE BOXES AND INPUT =====
def message_prompt(prompt="Undefined", buttonstyle=0, title="Undefined"):
    msg = prompt.code if isinstance(prompt, VBSExpr) else _format_value(prompt)
    _write(f'MsgBox {msg}, {buttonstyle}, {_format_value(title)}')


def input_prompt(prompt="Undefined", title="Undefined", default=""):
    default_clause = f', {_format_value(default)}' if default else ""
    _write(f'InputBox {_format_value(prompt)}, {_format_value(title)}{default_clause}')

def custom_dialog(title, message, buttons=None):
    """Create a custom dialog box."""
    if buttons is None:
        buttons = ["OK", "Cancel"]
    
    if len(buttons) == 1:
        button_style = 0  # OK only
    elif len(buttons) == 2:
        button_style = 1  # OK/Cancel
    else:
        button_style = 3  # Yes/No/Cancel
    
    _write(f'MsgBox {_format_value(message)}, {button_style}, {_format_value(title)}')

def progress_dialog(title, message, max_value=100):
    """Create progress dialog using IE."""
    prog_html = f'''
    Set objIE = CreateObject("InternetExplorer.Application")
    objIE.Visible = True
    objIE.Navigate "about:blank"
    objIE.Document.Body.innerHTML = "<h3>{message}</h3><progress id='prog' max='{max_value}'></progress>"
    '''
    _write(prog_html)

def update_progress(value):
    """Update progress dialog."""
    _write(f'objIE.Document.getElementById("prog").value = {value}')

def close_progress():
    """Close progress dialog."""
    _write('objIE.Quit')

# ===== ADVANCED UI COMPONENTS =====
def create_html_gui(title, html_content, width=800, height=600):
    """Create HTML-based GUI."""
    gui_code = f'''
    Set objIE = CreateObject("InternetExplorer.Application")
    objIE.Visible = True
    objIE.Navigate "about:blank"
    objIE.Document.Title = {_format_value(title)}
    objIE.Width = {width}
    objIE.Height = {height}
    objIE.Document.Body.innerHTML = {_format_value(html_content)}
    '''
    _write(gui_code)

def create_form_gui():
    """Create Windows Forms GUI."""
    _write('Set objShell = CreateObject("WScript.Shell")')
    _write('Set objFSO = CreateObject("Scripting.FileSystemObject")')
    _write('Set objIE = CreateObject("InternetExplorer.Application")')

def toast_notification(message, duration=3):
    """Show toast notification."""
    _write(f'Set objShell = CreateObject("WScript.Shell")')
    _write(f'objShell.Popup {_format_value(message)}, {duration}, "Notification", 64')

# ===== FILE SYSTEM OPERATIONS =====
def file_system_object():
    """Create a FileSystemObject."""
    _write('Set fso = CreateObject("Scripting.FileSystemObject")')

def create_file(path, content=""):
    """Create a new file with content."""
    file_system_object()
    _write(f'Set file = fso.CreateTextFile({_format_value(path)}, True)')
    if content:
        _write(f'file.Write {_format_value(content)}')
    _write('file.Close')

def read_file(path, encoding="ASCII"):
    """Read file content with encoding support."""
    file_system_object()
    if encoding.upper() == "UTF8":
        _write('Set adoStream = CreateObject("ADODB.Stream")')
        _write('adoStream.Open')
        _write('adoStream.Type = 2')
        _write('adoStream.Charset = "UTF-8"')
        _write(f'adoStream.LoadFromFile {_format_value(path)}')
        _write('content = adoStream.ReadText')
        _write('adoStream.Close')
    else:
        _write(f'Set file = fso.OpenTextFile({_format_value(path)}, 1)')
        _write('content = file.ReadAll')
        _write('file.Close')

def write_file(path, content, append=False, encoding="ASCII"):
    """Write content to file with encoding support."""
    file_system_object()
    if encoding.upper() == "UTF8":
        _write('Set adoStream = CreateObject("ADODB.Stream")')
        _write('adoStream.Open')
        _write('adoStream.Type = 2')
        _write('adoStream.Charset = "UTF-8"')
        _write(f'adoStream.WriteText {_format_value(content)}')
        _write(f'adoStream.SaveToFile {_format_value(path)}, 2')
        _write('adoStream.Close')
    else:
        mode = 8 if append else 2
        _write(f'Set file = fso.OpenTextFile({_format_value(path)}, {mode}, True)')
        _write(f'file.Write {_format_value(content)}')
        _write('file.Close')

def read_file_lines(path):
    """Read file line by line."""
    file_system_object()
    _write(f'Set file = fso.OpenTextFile({_format_value(path)}, 1)')
    _write('Dim lines()')
    _write('ReDim lines(-1)')
    _write('Do Until file.AtEndOfStream')
    _write('    ReDim Preserve lines(UBound(lines) + 1)')
    _write('    lines(UBound(lines)) = file.ReadLine')
    _write('Loop')
    _write('file.Close')

def copy_file(source, destination, overwrite=True):
    """Copy file."""
    file_system_object()
    overwrite_flag = "True" if overwrite else "False"
    _write(f'fso.CopyFile {_format_value(source)}, {_format_value(destination)}, {overwrite_flag}')

def move_file(source, destination):
    """Move file."""
    file_system_object()
    _write(f'fso.MoveFile {_format_value(source)}, {_format_value(destination)}')

def delete_file(path):
    """Delete a file."""
    file_system_object()
    _write(f'fso.DeleteFile {_format_value(path)}')

def file_exists(path):
    """Check if file exists."""
    file_system_object()
    _write(f'fso.FileExists({_format_value(path)})')

def get_file_size(path):
    """Get file size."""
    file_system_object()
    _write(f'Set file = fso.GetFile({_format_value(path)})')
    _write('fileSize = file.Size')

def get_file_date(path, date_type="modified"):
    """Get file date."""
    file_system_object()
    _write(f'Set file = fso.GetFile({_format_value(path)})')
    if date_type == "created":
        _write('fileDate = file.DateCreated')
    elif date_type == "accessed":
        _write('fileDate = file.DateLastAccessed')
    else:
        _write('fileDate = file.DateLastModified')

def get_file_attributes(path):
    """Get file attributes."""
    file_system_object()
    _write(f'Set file = fso.GetFile({_format_value(path)})')
    _write('fileAttributes = file.Attributes')

def set_file_attributes(path, attributes):
    """Set file attributes."""
    file_system_object()
    _write(f'Set file = fso.GetFile({_format_value(path)})')
    _write(f'file.Attributes = {attributes}')

# ===== FOLDER OPERATIONS =====
def folder_exists(path):
    """Check if folder exists."""
    file_system_object()
    _write(f'fso.FolderExists({_format_value(path)})')

def create_folder(path):
    """Create a folder."""
    file_system_object()
    _write(f'fso.CreateFolder {_format_value(path)}')

def delete_folder(path):
    """Delete a folder."""
    file_system_object()
    _write(f'fso.DeleteFolder {_format_value(path)}')

def copy_folder(source, destination):
    """Copy folder."""
    file_system_object()
    _write(f'fso.CopyFolder {_format_value(source)}, {_format_value(destination)}')

def move_folder(source, destination):
    """Move folder."""
    file_system_object()
    _write(f'fso.MoveFolder {_format_value(source)}, {_format_value(destination)}')

def get_files_in_folder(path):
    """Get all files in a folder."""
    file_system_object()
    _write(f'Set folder = fso.GetFolder({_format_value(path)})')
    _write('Set files = folder.Files')

def get_subfolders(path):
    """Get all subfolders."""
    file_system_object()
    _write(f'Set folder = fso.GetFolder({_format_value(path)})')
    _write('Set subfolders = folder.SubFolders')

def get_folder_size(path):
    """Get folder size recursively."""
    file_system_object()
    _write(f'''
Function GetFolderSize(folderPath)
    Dim totalSize, folder, file, subfolder
    totalSize = 0
    Set folder = fso.GetFolder(folderPath)
    For Each file In folder.Files
        totalSize = totalSize + file.Size
    Next
    For Each subfolder In folder.SubFolders
        totalSize = totalSize + GetFolderSize(subfolder.Path)
    Next
    GetFolderSize = totalSize
End Function
''')
    _write(f'folderSize = GetFolderSize({_format_value(path)})')

def get_temp_folder():
    """Get temporary folder path."""
    file_system_object()
    _write('tempFolder = fso.GetSpecialFolder(2)')

def current_datetime():
    """Get current date and time."""
    file_system_object()
    _write('currentDateTime = Now')

def string_replace(string, find, replace):
    """Replace all occurrences of a substring."""
    file_system_object()
    _write(f'result = Replace({_format_value(string)}, {_format_value(find)}, {_format_value(replace)})')

def get_variable(name):
    """Get a variable value."""
    file_system_object()
    _write(f'varValue = {name}')

def get_windows_folder():
    """Get Windows folder path."""
    file_system_object()
    _write('windowsFolder = fso.GetSpecialFolder(0)')

def get_system_folder():
    """Get System folder path."""
    file_system_object()
    _write('systemFolder = fso.GetSpecialFolder(1)')

# ===== WINDOWS INTEGRATION =====
def create_wsh_shell():
    """Create Windows Script Host Shell object."""
    _write('Set WshShell = CreateObject("WScript.Shell")')

def registry_read(key, value_name=""):
    """Read from Windows registry."""
    create_wsh_shell()
    full_key = f"{key}\\{value_name}" if value_name else key
    _write(f'regValue = WshShell.RegRead({_format_value(full_key)})')

def registry_write(key, value_name, value, reg_type="REG_SZ"):
    """Write to Windows registry."""
    create_wsh_shell()
    full_key = f"{key}\\{value_name}" if value_name else key
    _write(f'WshShell.RegWrite {_format_value(full_key)}, {_format_value(value)}, {_format_value(reg_type)}')

def registry_delete(key, value_name=""):
    """Delete registry key or value."""
    create_wsh_shell()
    full_key = f"{key}\\{value_name}" if value_name else key
    _write(f'WshShell.RegDelete {_format_value(full_key)}')

def get_env_var(name):
    """Get environment variable."""
    create_wsh_shell()
    _write(f'envVar = WshShell.ExpandEnvironmentStrings("%{name}%")')

def set_env_var(name, value, scope="PROCESS"):
    create_wsh_shell()
    val_str = value.code if isinstance(value, VBSExpr) else _format_value(value)
    _write(f'WshShell.Environment("{scope}")({_format_value(name)}) = {val_str}')


def shell_execute(command):
    """Run a shell command (VBS expression or variable)."""
    if isinstance(command, VBSExpr):
        _write(f'Set WshShell = CreateObject("WScript.Shell")\n')
        _write(f'returnCode = WshShell.Run({command.expr}, 1, True)\n')
    elif isinstance(command, str) and command.isidentifier():
        _write(f'Set WshShell = CreateObject("WScript.Shell")\n')
        _write(f'returnCode = WshShell.Run({command}, 1, True)\n')
    else:
        # fallback: treat as string literal
        _write(f'Set WshShell = CreateObject("WScript.Shell")\n')
        _write(f'returnCode = WshShell.Run("{command}", 1, True)\n')


def run_program(path, args="", wait=True, window_style=1):
    """Run a program with arguments."""
    command = f'"{path}" {args}'.strip()
    shell_execute(command, window_style, wait_on_return=wait)

def create_shortcut(target, shortcut_path, description="", working_dir=""):
    """Create a shortcut."""
    create_wsh_shell()
    _write(f'Set link = WshShell.CreateShortcut({_format_value(shortcut_path)})')
    _write(f'link.TargetPath = {_format_value(target)}')
    if description:
        _write(f'link.Description = {_format_value(description)}')
    if working_dir:
        _write(f'link.WorkingDirectory = {_format_value(working_dir)}')
    _write('link.Save')

def send_keys(keys, app_title=""):
    """Send keystrokes to application."""
    create_wsh_shell()
    if app_title:
        _write(f'WshShell.AppActivate {_format_value(app_title)}')
        _write('WScript.Sleep 500')
    _write(f'WshShell.SendKeys {_format_value(keys)}')

def get_current_directory():
    """Get current working directory."""
    create_wsh_shell()
    _write('currentDir = WshShell.CurrentDirectory')
